"""Chapter 9, advanced undergraduate tier: the standard families, in and out.

A longer lecture that follows the undergraduate pages and their Going deeper
section. It teaches what neither the undergraduate lecture (each family built
from its experiment, the Poisson limit, memorylessness, gamma as a sum, beta,
uniform, sums of normals) nor the postgraduate lecture (the exponential-family
template, cumulants, curved and location-scale families, conjugacy, the
uniform counterexample) covers: moments by indicators and tail sums, the
Gaussian integral and chi-square as a gamma, the converse of memorylessness
and hazard rates, the Poisson process, overdispersion, and how good the
Poisson approximation is.

Numbers (checked with numpy and scipy; simulated values are filled in from
the seeded simulations below):

- Meteors: a Poisson process at 6 an hour (0.1 a minute). 20-minute windows
  have Poisson(2) counts; gaps are exponential with mean 10 minutes.
  The two-hour timeline uses seed 9104.
- Hearts in a 5-card hand (N = 52, K = 13, n = 5, p = 1/4): E[X] = 1.25.
  P(both of two draws hearts) = 13/52 x 12/51 = 0.0588 against p^2 = 0.0625.
  Cov(I_i, I_j) = -p(1-p)/(N-1) = -0.00368 (correlation -1/51 = -0.0196).
  np(1-p) = 0.9375, covariance term n(n-1) Cov = -0.0735, Var(X) = 0.8640.
  Finite population correction (N-n)/(N-1) = 47/51 = 0.922; with N = 520,
  0.992. The dealt hand uses seed 9123 (two hearts). 200,000 simulated hands (seed 9117):
  mean 1.252, variance 0.865.
- Die until a six (p = 1/6): P(X >= j) = (5/6)^(j-1); E[X] = 6;
  E[X(X-1)] = 2(1-p)/p^2 = 60; Var = 60 + 6 - 36 = 30, SD 5.48. The first
  20 tail bars sum to 6(1 - (5/6)^20) = 5.84.
- Maximum of two dice: P(max >= j) = 1 - ((j-1)/6)^2, sum 6 - 55/36 = 4.47.
- Gaussian integral sqrt(2 pi) = 2.5066; Gamma(1/2) = sqrt(pi) = 1.7725;
  Gamma(3/2) = 0.8862.
- Z^2: P(Z^2 <= y) = 2 Phi(sqrt y) - 1; density at 0.5 is 0.4394. 20,000
  draws (seed 9106). Sum of 3 squares (seed 9107): Gamma(3/2, rate 1/2),
  mean 3, variance 6; simulated mean 3.00, variance 5.99.
- Memorylessness with G(1) = a = 0.8: G(1/2) = 0.894, lambda = -ln 0.8 = 0.223.
- Weibull bearing, shape 2, scale 1000 hours: P(T > 200) = 0.961;
  P(T > 600 | T > 400) = 0.819; P(T > 1000 | T > 800) = 0.698. Mean
  1000 Gamma(1.5) = 886 hours; an exponential with that mean survives 200
  more hours with probability 0.798 at every age. Hazards per thousand
  hours: Weibull 2t (t in thousands), exponential 1/0.886 = 1.13.
- Counting process picture: one hour at 6 an hour, seed 9109.
- Gaps: 5,000 simulated gaps (seed 9110), mean 10.09 minutes.
- Fourth meteor within 30 minutes: P(N(1/2) >= 4) with mean 3,
  1 - 13 e^-3 = 0.3528 = Gamma(4, rate 6) cdf at 0.5 hour.
- Thinning with q = 0.25: bright meteors at 1.5 an hour (colours seed 9111).
  500 simulated hours (seed 9112): correlation of bright and faint counts
  -0.058.
- Given 6 meteors in an hour: P(none in the first 15 minutes) = (3/4)^6 =
  0.178. Rows of uniforms, seed 9113. Third of six arrivals: Beta(3, 4),
  mean 3/7 hour = 25.7 minutes; 20,000 draws (seed 9114).
- Buses in pairs: 2 x Poisson(3) has mean 6, variance 12; P(0) = 0.050,
  P(2) = 0.149, P(4) = P(6) = 0.224.
- Inspection paradox: scheduled every 10 minutes, mean wait 5; Poisson buses
  with mean gap 10, mean wait 10; the gap containing a random moment has
  mean 20 (density x e^(-x/10)/100). Simulation (seed 9115): 5.01,
  9.99, 19.97.
- Insurance claims, mean 0.5, variance 0.8: beta = 5/3, alpha = 5/6,
  p = beta/(1+beta) = 0.625. Poisson: P(0) = 0.607, P(>= 3) = 0.0144.
  Negative binomial: P(0) = 0.676, P(>= 3) = 0.0402 (2.8 times). pmf k = 0..4:
  Poisson 0.607, 0.303, 0.076, 0.013, 0.002; NB 0.676, 0.211, 0.073, 0.026,
  0.009. 10,000 simulated policies (seed 9116): mean 0.514, variance
  0.826.
- Total variation, np = 4: (20, 0.2) 0.056, (200, 0.02) 0.0051,
  (2000, 0.002) 0.0005; bound (1 - e^-4) p = 0.196, 0.0196, 0.00196.
- Ambulances at 3 an hour: P(N(2) >= 5) = 0.715 = P(T_5 <= 2), Gamma(5, 3);
  E[T_5] = 5/3 hour = 100 minutes. Further wait after 30 quiet minutes:
  mean 20 minutes. Trauma 20%: rate 0.6 an hour, P(none in 4 hours) =
  e^-2.4 = 0.091. Given 4 in an hour, P(all in the first half) = 1/16 = 0.0625.
"""

from manim import *
from scipy import stats
from scipy.special import gamma as gamma_fn

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

# Simulations BEGIN -------------------------------------------------------------

RATE = 0.1  # meteors a minute (6 an hour)


def meteor_times(seed: int, t_max: float, rate: float = RATE) -> np.ndarray:
    r = kit.rng(seed)
    gaps = r.exponential(1 / rate, size=200)
    times = np.cumsum(gaps)
    return times[times < t_max]


STREAM = meteor_times(9104, 120.0)


def _hearts():
    r = kit.rng(9117)
    keys = r.random((200_000, 52))
    hand = np.argsort(keys, axis=1)[:, :5]
    x = (hand < 13).sum(1)
    return float(x.mean()), float(x.var(ddof=1))


HEART_MEAN, HEART_VAR = _hearts()


def _z2():
    r = kit.rng(9106)
    return r.standard_normal(20_000) ** 2


def _chi3():
    r = kit.rng(9107)
    return (r.standard_normal((20_000, 3)) ** 2).sum(1)


Z2 = _z2()
CHI3 = _chi3()


def _gaps():
    r = kit.rng(9110)
    return r.exponential(1 / RATE, size=5000)


GAPS = _gaps()


def _thin():
    r = kit.rng(9112)
    total = r.poisson(6, size=500)
    bright = r.binomial(total, 0.25)
    faint = total - bright
    jx = r.uniform(-0.28, 0.28, size=500)
    jy = r.uniform(-0.28, 0.28, size=500)
    return bright, faint, jx, jy, float(np.corrcoef(bright, faint)[0, 1])


BRIGHT, FAINT, JX, JY, THIN_CORR = _thin()


def _order3():
    r = kit.rng(9114)
    u = np.sort(r.random((20_000, 6)), axis=1)
    return u[:, 2]


U3 = _order3()


def _inspection():
    r = kit.rng(9115)
    horizon = 200_000.0
    buses = np.cumsum(r.exponential(10.0, size=30_000))
    buses = buses[buses < horizon]
    arrive = r.uniform(0, buses[-2], size=100_000)
    idx = np.searchsorted(buses, arrive)
    wait_p = buses[idx] - arrive
    prev = np.where(idx > 0, buses[np.maximum(idx - 1, 0)], 0.0)
    gap_hit = buses[idx] - prev
    wait_s = 10.0 - np.mod(arrive, 10.0)
    return float(wait_s.mean()), float(wait_p.mean()), float(gap_hit.mean())


WAIT_SCHED, WAIT_POIS, GAP_HIT = _inspection()

ALPHA_C, BETA_C = 5 / 6, 5 / 3  # insurance gamma mixture, rate beta


def _policies():
    r = kit.rng(9116)
    lam = r.gamma(ALPHA_C, 1 / BETA_C, size=10_000)
    return r.poisson(lam)


POLICIES = _policies()

# Simulations END ---------------------------------------------------------------

NB = stats.nbinom(ALPHA_C, BETA_C / (1 + BETA_C))
PO = stats.poisson(0.5)


def f2(v: float) -> str:
    return f"{v:.2f}"


def f3(v: float) -> str:
    return f"{v:.3f}"


def pmf_bars(ax, ks, probs, color, width=0.62, opacity=0.35, stroke=1.5):
    group = VGroup()
    for k, p in zip(ks, probs):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, max(p, 0))
        h = max(p1[1] - p0[1], 1e-3)
        r = Rectangle(width=p1[0] - p0[0], height=h, fill_color=color, fill_opacity=opacity,
                      stroke_color=color, stroke_width=stroke if p > 0 else 0)
        r.move_to([(p0[0] + p1[0]) / 2, p0[1] + h / 2, 0])
        group.add(r)
    return group


def outline_bars(ax, ks, probs, color, width=0.62):
    return pmf_bars(ax, ks, probs, color, width=width, opacity=0.0, stroke=2.5)


def ticks(ax, times, color, height=0.38, stroke=3):
    """Event marks on a timeline axis, a fixed screen height above the baseline."""
    return VGroup(*[Line(ax.c2p(v, 0), ax.c2p(v, 0) + UP * height, color=color, stroke_width=stroke)
                    for v in times])


def timeline(t_max, step, width, numbers, label=r"\text{minutes}"):
    return kit.axes([0, t_max, step], [0, 1, 1], width=width, height=0.8, show_y_axis=False,
                    x_numbers=numbers, x_label=label)


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        # PRONUNCIATIONS reads ν as "new" and has no rule for η; spell them out for the voice.
        if say is None and ("η" in text or "ν" in text):
            plain = text.replace("η", "eta").replace("ν", "nu")
            say = " ".join(spoken(x) for x in split_sentences(plain))
        return super().narrate(text, say=say, **kwargs)

    def construct(self):
        self.title_slide(
            narration=(
                "The standard families, in and out. Which distributions keep appearing, and why those?"
            )
        )
        self.recap()
        self.found_families()
        self.found_stream()
        self.plan()
        # Moments without summing the pmf.
        self.ind_sum()
        self.ind_cov()
        self.ind_var()
        self.fpc_line()
        self.tail_staircase()
        self.tail_geometric()
        self.tail_beyond()
        # The Gaussian integral and chi-square.
        self.gauss_problem()
        self.gauss_polar()
        self.gamma_half()
        self.z_squared()
        self.chi_gamma()
        self.chi_sim()
        # Memorylessness and hazard rates.
        self.memoryless_equation()
        self.memoryless_rationals()
        self.hazard()
        self.weibull_hazard()
        self.wearout()
        # The Poisson process.
        self.pp_def()
        self.pp_gaps()
        self.pp_duality()
        self.pp_telescope()
        self.pp_gamma_check()
        self.thinning()
        self.thin_independent()
        self.pp_uniform()
        self.order_beta()
        self.batches()
        self.inspection()
        self.inspection_why()
        self.three_kinds()
        # Overdispersion.
        self.overdisp_symptom()
        self.gamma_mix()
        self.nb_moments()
        self.insurance_fit()
        self.both_ends()
        # How good is the Poisson approximation?
        self.tv_def()
        self.tv_rate()
        # Worked example.
        self.worked_question()
        self.worked_ab()
        self.worked_cde()
        self.checklist()
        self.closing_slide(
            [
                r"Indicators give variances without the pmf; tail sums give means.",
                r"$\chi^2_k$ is Gamma$(k/2,\ 1/2)$, because $\Gamma(\tfrac12) = \sqrt\pi$.",
                r"Memorylessness forces the exponential; the hazard names the wait.",
                r"One Poisson process holds the Poisson, exponential, gamma, and beta.",
                r"Variance above the mean: let the rate vary, and fit a negative binomial.",
            ],
            narration=(
                "Here is what to keep. "
                "Write a count as a sum of indicators, and its variance needs only pairs of draws; write a mean "
                "as a sum of tail probabilities, and the pmf drops out. "
                "Chi-square with k degrees of freedom is a gamma with shape k over 2 and rate one half, and the "
                "reason is that gamma of one half is root pi. "
                "Memorylessness forces the exponential, and the hazard rate tells you which waiting time you "
                "have. "
                "One Poisson process carries the Poisson, the exponential, the gamma, and the beta. "
                "And when counts vary more than their mean, let the rate vary too, and fit a negative binomial. "
                "The next chapter, Several variables at once, studies quantities that are measured together."
            ),
            stepping_up=(
                r"The postgraduate lecture puts these families into one template, the exponential family, "
                r"and shows why Uniform$(0, \theta)$ refuses to fit."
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
                  r"Each family built from its experiment: binomial, geometric, negative binomial, "
                  r"hypergeometric; the Poisson as a limit; the memoryless exponential; the gamma as a sum; "
                  r"beta, uniform, and sums of normals.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"One template, the exponential family: natural parameter, sufficient statistic, moments "
                  r"from $A$; curved and location-scale families; conjugacy; why Uniform$(0,\theta)$ "
                  r"does not fit.")
        me = card("New in this lecture", self.color,
                  r"Moments by indicators and tail sums; the Gaussian integral and chi-square; why memory"
                  r"lessness forces the exponential; hazard rates; the Poisson process; overdispersion; "
                  r"how good the Poisson approximation is.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture builds each family from the experiment that produces it: the binomial "
            "and its relatives from Bernoulli trials, the hypergeometric from drawing without replacement, the "
            "Poisson as a limit of binomials, the memoryless exponential, and the gamma as a sum of exponential "
            "waits. "
            "The postgraduate lecture puts the families into one template, the exponential family, reads their "
            "moments off a single function, and shows why the uniform on zero to θ refuses to fit. "
            "Everything after this slide is new material. "
            "It proves what the short lectures state, and it shows the families working together: moments "
            "without the pmf, the Gaussian integral, hazard rates, the Poisson process, and counts that vary "
            "more than a Poisson allows. "
            "If the families themselves are new to you, watch the undergraduate lecture first, especially its "
            "slides on Bernoulli trials, the Poisson limit, the memoryless exponential, and the gamma as a sum. "
            "The next two slides give you the minimum to follow along."
        ) as t:
            t.wait_until("The undergraduate lecture builds")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture puts")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Everything after")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def found_families(self):
        self.slide("found-families", "Five families this lecture leans on",
                   book_section="s-bernoulli-trials-binomial-geometric-negative-binomial")
        rows = [
            [r"Binomial$(n,p)$", r"successes in $n$ trials", r"$\binom{n}{k}p^k(1-p)^{n-k}$", r"$np$",
             r"$np(1-p)$"],
            [r"Geometric$(p)$", r"trials to the first success", r"$(1-p)^{k-1}p$", r"$1/p$", r"$(1-p)/p^2$"],
            [r"Poisson$(\lambda)$", r"count of scattered events", r"$e^{-\lambda}\lambda^k/k!$", r"$\lambda$",
             r"$\lambda$"],
            [r"Exponential$(\lambda)$", r"wait for one event", r"$\lambda e^{-\lambda x}$", r"$1/\lambda$",
             r"$1/\lambda^2$"],
            [r"Gamma$(\alpha,\lambda)$", r"wait for $\alpha$ events",
             r"$\lambda^\alpha x^{\alpha-1}e^{-\lambda x}/\Gamma(\alpha)$", r"$\alpha/\lambda$",
             r"$\alpha/\lambda^2$"],
        ]
        tab = kit.table(rows, header=["family", "story", "pmf or density", "mean", "variance"],
                        align=["l", "l", "l", "c", "c"], size=th.SIZE_SMALL, col_gap=0.5)
        foot = kit.prose(r"$\lambda$ is a rate throughout: events per unit time.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(tab, foot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Five families do most of the work in this lecture, so here they are in one table. "
            "The binomial counts successes in n independent trials, each with chance p. "
            "The geometric counts the trials up to the first success. "
            "The Poisson counts scattered events, with mean and variance both equal to λ. "
            "The exponential is the wait for one event at rate λ, with mean one over λ. "
            "And the gamma with shape α is the wait for α events, with mean α over λ. "
            "Throughout, λ is a rate: events per unit of time."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            for i, frag in enumerate(["The binomial counts", "The geometric counts", "The Poisson counts",
                                      "The exponential is", "And the gamma"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("Throughout")
            self.play(FadeIn(foot), run_time=0.6)

    def found_stream(self):
        self.slide("found-stream", "Counts and gaps: one stream, two views",
                   book_section="s-the-poisson-process-one-story-four-families")
        ax = timeline(120, 10, 12.0, [0, 20, 40, 60, 80, 100, 120])
        notes = VGroup(
            kit.prose(r"Count in each 20-minute window: Poisson, mean $2$.", size=th.SIZE_SMALL, width=None),
            kit.prose(r"Gap between meteors: exponential, mean $10$ minutes.", size=th.SIZE_SMALL, width=None,
                      color=th.ORANGE),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(ax, notes).arrange(DOWN, buff=1.0)
        self.place(col)
        notes.shift(DOWN * 0.3)
        marks = ticks(ax, STREAM, th.INK)
        walls = VGroup(*[DashedLine(ax.c2p(v, 0), ax.c2p(v, 0) + UP * 1.6, color=th.INK_4,
                                    stroke_width=th.STROKE_HAIRLINE) for v in range(20, 120, 20)])
        counts = VGroup()
        for a in range(0, 120, 20):
            c = int(np.sum((STREAM >= a) & (STREAM < a + 20)))
            counts.add(kit.math_label(str(c), size=th.SIZE_SMALL, color=self.color).move_to(
                ax.c2p(a + 10, 0) + UP * 1.25))
        gaps = VGroup()
        pts = np.concatenate([[0.0], STREAM])
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            col_ = th.ORANGE if i % 2 == 0 else th.tint(th.ORANGE, 0.55)
            gaps.add(Line(ax.c2p(a, 0) + UP * 0.6, ax.c2p(b, 0) + UP * 0.6, color=col_, stroke_width=6))
        with self.narrate(
            "Here is a fresh example to carry through the lecture. "
            "On a clear night, meteors cross the sky at an average of 6 an hour. "
            "Here are two hours of them, simulated. "
            "You can look at this stream in two ways. "
            "Cut the time into 20-minute windows and count: each count is Poisson, with mean 2. "
            "Or measure the gaps between one meteor and the next: each gap is exponential, with mean 10 "
            "minutes. "
            "Counts and gaps are two descriptions of the same random pattern, and the Poisson process later "
            "in the lecture makes that exact."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here are two hours")
            self.play(LaggedStart(*[Create(m) for m in marks], lag_ratio=0.15), run_time=2.0)
            t.wait_until("Cut the time")
            self.play(Create(walls), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in counts], lag_ratio=0.2), FadeIn(notes[0]),
                      run_time=1.2)
            t.wait_until("Or measure the gaps")
            self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.12), FadeIn(notes[1]), run_time=2.0)

    def plan(self):
        self.slide("plan", "Six themes", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"Moments without summing the pmf: indicators and tail sums.",
                r"Where $\sqrt{2\pi}$ comes from, and why chi-square is a gamma.",
                r"Why memorylessness forces the exponential, and what a hazard rate says.",
                r"The Poisson process: gaps, arrival times, thinning, and a paradox.",
                r"Overdispersion: counts whose rate itself varies.",
                r"How good the Poisson approximation is.",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked example at the end uses every theme.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six themes organise the rest of the lecture. "
            "First, two tricks that give moments without summing a pmf. "
            "Second, where the root two pi in the normal density comes from, and why chi-square is a gamma. "
            "Third, why a memoryless waiting time must be exponential, and how a hazard rate describes every "
            "other waiting time. "
            "Fourth, the Poisson process, which joins counts and waits into one object. "
            "Fifth, what to do when counts vary more than a Poisson allows. "
            "Sixth, how to measure how good the Poisson approximation is. "
            "A worked example at the end uses every theme."
        ) as t:
            for row, frag in zip(rows, ["First, two", "Second, where", "Third, why", "Fourth, the",
                                        "Fifth, what", "Sixth, how"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked example")
            self.play(FadeIn(foot), run_time=0.6)

    # Moments without summing the pmf ----------------------------------------

    def ind_sum(self):
        self.slide("ind-sum", "Write a count as a sum of indicators",
                   book_section="s-moments-without-summing-the-pmf")
        r = kit.rng(9123)
        hand = r.permutation(52)[:5]
        suits = [r"\heartsuit", r"\spadesuit", r"\diamondsuit", r"\clubsuit"]
        cards = VGroup()
        tags = VGroup()
        for c in hand:
            s = int(c // 13)
            box = RoundedRectangle(width=1.05, height=1.45, corner_radius=0.1, fill_color=th.RAISE,
                                   fill_opacity=1, stroke_color=th.RULE_STRONG, stroke_width=2)
            sym = MathTex(suits[s], font_size=70, color=th.BAD if s in (0, 2) else th.INK)
            if s == 0:
                box.set_stroke(color=th.BAD, width=3.5)
            cards.add(VGroup(box, sym))
        cards.arrange(RIGHT, buff=0.35)
        for card, c in zip(cards, hand):
            v = 1 if c < 13 else 0
            tag = kit.math_label(rf"I = {v}", size=th.SIZE_LABEL, color=th.BAD if v else th.INK_3)
            tag.next_to(card, DOWN, buff=0.2)
            tags.add(tag)
        f1 = kit.formula(r"X = I_1 + I_2 + \dots + I_5", size=th.SIZE_MATH_SMALL)
        f2_ = kit.formula(r"\mathbb{E}[X] = \sum_{i=1}^{5} P(I_i = 1) = 5 \times \tfrac{13}{52} = 1.25",
                          size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"Each position is a heart with chance $1/4$ by symmetry, dependent or not.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        top = VGroup(cards, tags)
        col = VGroup(top, f1, f2_, note).arrange(DOWN, buff=0.4)
        self.place(col)
        n_hearts = int(np.sum(hand < 13))
        with self.narrate(
            "The first trick writes a count as a sum of indicators. "
            "Deal five cards from a shuffled deck, and let X be the number of hearts. "
            f"This deal has {n_hearts} {'heart' if n_hearts == 1 else 'hearts'}. "
            "Give each card an indicator: 1 if it is a heart, 0 if not. "
            "Then X is the sum of the five indicators. "
            "The mean of an indicator is the chance that it equals 1. "
            "By symmetry, every position in the deal is a heart with chance one quarter, even though the draws "
            "depend on each other. "
            "So the mean number of hearts is 5 times a quarter, 1.25, with no pmf in sight."
        ) as t:
            t.wait_until("Deal five cards")
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cards], lag_ratio=0.25), run_time=1.6)
            t.wait_until("Give each card")
            self.play(LaggedStart(*[FadeIn(g) for g in tags], lag_ratio=0.2), run_time=1.0)
            t.wait_until("Then X is")
            self.play(Write(f1), run_time=0.9)
            t.wait_until("By symmetry")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("So the mean")
            self.play(Write(f2_), run_time=1.2)

    def ind_cov(self):
        self.slide("ind-cov", "Two draws are negatively correlated",
                   book_section="s-moments-without-summing-the-pmf")
        d = kit.Derivation([
            r"P(I_i = 1,\ I_j = 1) &= \frac{13}{52}\cdot\frac{12}{51} = 0.0588",
            r"P(I_i = 1)\,P(I_j = 1) &= \tfrac14 \cdot \tfrac14 = 0.0625",
            r"\operatorname{Cov}(I_i, I_j) &= \frac{K(K-1)}{N(N-1)} - \frac{K^2}{N^2} = -\frac{p(1-p)}{N-1}",
            r"&= -\frac{0.1875}{51} = -0.0037",
        ])
        note = kit.prose(r"A heart on one draw leaves fewer hearts for the others.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For the variance you need pairs of indicators, because the draws are not independent. "
            "The chance that two given cards are both hearts is 13 over 52, times 12 over 51: the second card "
            "sees one fewer heart in one fewer card. "
            "That is 0.0588. "
            "Under independence it would be a quarter squared, 0.0625. "
            "The gap is the covariance, and in general it equals minus p times one minus p, over N minus 1. "
            "Here that is about minus 0.0037. "
            "It is negative because a heart on one draw leaves fewer hearts for the others."
        ) as t:
            t.wait_until("The chance that two")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Under independence")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The gap is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Here that is")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("It is negative")
            self.play(FadeIn(note), run_time=0.6)

    def ind_var(self):
        self.slide("ind-var", "Variances and covariances add up to the correction",
                   book_section="s-moments-without-summing-the-pmf")
        d = kit.Derivation([
            r"\operatorname{Var}(X) &= \sum_{i} \operatorname{Var}(I_i) + \sum_{i \ne j}"
            r"\operatorname{Cov}(I_i, I_j)",
            r"&= np(1-p) - n(n-1)\frac{p(1-p)}{N-1}",
            r"&= np(1-p)\,\frac{N-n}{N-1}",
            r"&= 0.9375 \times \tfrac{47}{51} = 0.864",
        ])
        sim = kit.prose(rf"Two hundred thousand simulated deals: mean ${HEART_MEAN:.3f}$, variance "
                        rf"${HEART_VAR:.3f}$.", size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(d, sim).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The variance of a sum is the sum of all the variances and all the covariances. "
            "There are n variance terms, each p times one minus p, and n times n minus 1 covariance terms. "
            "Factor out n p times one minus p, and what is left is N minus n, over N minus 1. "
            "That is the finite population correction, and you have derived it, not quoted it. "
            "For five cards it is 47 over 51, so the variance is 0.864, a little below the binomial's 0.94. "
            "A simulation of two hundred thousand deals agrees."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("There are n variance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Factor out")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("For five cards")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("A simulation")
            self.play(FadeIn(sim), run_time=0.6)

    def fpc_line(self):
        self.slide("fpc-line", "The correction runs from 1 down to 0",
                   book_section="s-moments-without-summing-the-pmf")
        ax = kit.axes([0, 52, 4], [0, 1.05, 0.25], width=7.4, height=4.0, x_numbers=[0, 10, 20, 30, 40, 50],
                      y_numbers=[0, 0.5, 1], decimals=0, x_label=r"n \text{ cards drawn}",
                      y_label=r"\frac{N-n}{N-1}")
        ax.remove(ax.number_labels)
        nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                        for v in [0, 10, 20, 30, 40, 50]])
        nums.add(*[kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14)
                   for v, s in [(0.5, "0.5"), (1.0, "1")]])
        ax.add(nums)
        side = VGroup(
            kit.prose(r"$N = 52$: a straight line from $1$ at $n = 1$ to $0$ at $n = 52$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"$n = 52$: always $13$ hearts, so no variance at all.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"$N = 520$: close to $1$ throughout, so the binomial is close.", size=th.SIZE_SMALL,
                      width=4.6, color=th.ORANGE),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        l52 = ax.plot(lambda n: (52 - n) / 51, x_range=[1, 52, 1], color=self.color, stroke_width=th.STROKE_CURVE)
        l520 = ax.plot(lambda n: (520 - n) / 519, x_range=[1, 52, 1], color=th.ORANGE, stroke_width=3)
        p5 = Dot(ax.c2p(5, 47 / 51), radius=0.08, color=self.color)
        t5 = kit.math_label(r"n = 5:\ 0.92", color=self.color).move_to(ax.c2p(13, 0.42))
        t5 = VGroup(t5, Line(t5.get_top() + UP * 0.08, p5.get_center() + DOWN * 0.1, color=self.color,
                             stroke_width=1.5))
        p52 = Dot(ax.c2p(52, 0), radius=0.08, color=self.color)
        with self.narrate(
            "Plot the correction against the number of cards drawn. "
            "For a deck of 52 it is a straight line. "
            "It starts at 1 for a single card, which is a plain Bernoulli trial. "
            "At five cards it is 0.92. "
            "At 52 cards it reaches zero: deal the whole deck and you always get exactly 13 hearts, so there "
            "is no variance left. "
            "Make the population ten times larger, 520 cards, and draw the same numbers. "
            "The correction stays close to 1, and the binomial, which ignores the dependence, is a good "
            "approximation."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("For a deck")
            self.play(Create(l52), FadeIn(side[0]), run_time=1.2)
            t.wait_until("At five cards")
            self.play(FadeIn(p5, scale=0.5), FadeIn(t5), run_time=0.6)
            t.wait_until("At 52 cards")
            self.play(FadeIn(p52, scale=0.5), FadeIn(side[1]), run_time=0.6)
            t.wait_until("Make the population")
            self.play(Create(l520), FadeIn(side[2]), run_time=1.2)

    def tail_staircase(self):
        self.slide("tail-staircase", "A mean as a sum of tail probabilities",
                   book_section="s-moments-without-summing-the-pmf")
        d = kit.Derivation([
            r"\mathbb{E}[X] &= \sum_{k \ge 1} k\,P(X = k)",
            r"&= \sum_{k \ge 1}\ \sum_{j=1}^{k} P(X = k)",
            r"&= \sum_{j \ge 1} P(X \ge j)",
        ])
        cond = kit.prose(r"For $X$ taking values $1, 2, 3, \dots$", size=th.SIZE_SMALL, color=th.INK_3,
                         width=None)
        left = VGroup(cond, d).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([0, 20, 1], [0, 1.05, 0.25], width=6.0, height=3.6, x_numbers=[1, 5, 10, 15, 20],
                      show_y_axis=False, x_label="j")
        q = 5 / 6
        heights = [q ** (j - 1) for j in range(1, 21)]
        bars = pmf_bars(ax, list(range(1, 21)), heights, self.color, width=0.9, opacity=0.35)
        lab = kit.math_label(r"P(X \ge j) = (5/6)^{j-1}", color=self.color).move_to(ax.c2p(13, 0.85))
        area = kit.math_label(r"\text{total area} = 6", color=th.INK).move_to(ax.c2p(13, 0.6))
        right = VGroup(ax, bars, lab, area)
        group = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The second trick writes a mean as a sum of tail probabilities. "
            "Take any count X that takes the values 1, 2, 3, and so on. "
            "Its mean is the sum of k times the chance of k. "
            "Write each k as a sum of k ones. "
            "Then swap the order of summation, which is allowed because every term is positive. "
            "What comes out is the sum, over j, of the chance that X is at least j. "
            "Here is the example: roll a die until a six appears, and let X be the number of rolls. "
            "Each bar is the chance that you need at least j rolls. Continue the bars without end, and their total area is the mean, 6."
        ) as t:
            self.play(FadeIn(cond), d.show(0), run_time=1.0)
            t.wait_until("Write each k")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("What comes out")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Here is the example")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.08), FadeIn(lab),
                      run_time=1.8)
            t.wait_until("Each bar")
            self.play(FadeIn(area), run_time=0.6)

    def tail_geometric(self):
        self.slide("tail-geometric", "A six takes six rolls on average",
                   book_section="s-moments-without-summing-the-pmf")
        d = kit.Derivation([
            r"P(X \ge j) &= (1-p)^{j-1} \quad\text{(the first } j-1 \text{ rolls fail)}",
            r"\mathbb{E}[X] &= \sum_{j \ge 1} (1-p)^{j-1} = \frac{1}{p} = 6",
            r"\mathbb{E}[X(X-1)] &= \frac{2(1-p)}{p^2} = 60",
            r"\operatorname{Var}(X) &= 60 + 6 - 6^2 = 30, \quad \text{SD} \approx 5.5",
        ])
        note = kit.prose(r"The second line comes from differentiating $\sum_k q^k = 1/(1-q)$ twice.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "For the die, you need at least j rolls exactly when the first j minus 1 rolls all fail, which "
            "has chance five sixths to the power j minus 1. "
            "The tail sum is a single geometric series, and it adds up to one over p, which is 6. "
            "For the variance, differentiate the geometric series twice. "
            "That gives the mean of X times X minus 1: two times one minus p, over p squared, which is 60. "
            "Add the mean and subtract its square, and the variance is 30. "
            "So the standard deviation is about 5.5 rolls, almost as large as the mean: some sixes come at "
            "once, and some take twenty rolls."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The tail sum")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("For the variance")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("That gives")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Add the mean")
            self.play(d.show(3), run_time=1.0)

    def tail_beyond(self):
        self.slide("tail-beyond", "Tail sums work beyond the geometric",
                   book_section="s-moments-without-summing-the-pmf")
        ax = kit.axes([0, 6.8, 1], [0, 1.08, 0.25], width=5.4, height=3.4, x_numbers=[1, 2, 3, 4, 5, 6],
                      show_y_axis=False, x_label="j")
        hs = [1 - ((j - 1) / 6) ** 2 for j in range(1, 7)]
        bars = pmf_bars(ax, list(range(1, 7)), hs, self.color, width=0.8, opacity=0.35)
        vals = VGroup(*[kit.math_label(f"{h:.2f}", size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(
            ax.c2p(j, h), UP, buff=0.08) for j, h in zip(range(1, 7), hs)])
        cap = kit.math_label(r"P(\max \ge j) = 1 - \left(\tfrac{j-1}{6}\right)^2", color=self.color)
        plot = VGroup(ax, bars, vals)
        lefts = VGroup(cap, plot).arrange(DOWN, buff=0.35)
        right = VGroup(
            kit.formula(r"\mathbb{E}[\max] = \sum_{j=1}^{6} P(\max \ge j) = 6 - \tfrac{55}{36} \approx 4.47",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"For $X \ge 0$ continuous, the sum becomes an integral:", size=th.SIZE_SMALL, width=None),
            kit.formula(r"\mathbb{E}[X] = \int_0^\infty P(X > t)\,dt", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{exponential: } \int_0^\infty e^{-\lambda t}\,dt = \frac{1}{\lambda}",
                        size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(lefts, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The tail sum pays off most when the tails are easier than the pmf. "
            "Roll two dice and keep the larger. "
            "The larger is at least j unless both dice show less than j, and that has chance j minus 1 over "
            "6, squared. "
            "So each tail probability is one minus that square. "
            "Add the six bars, and the expected maximum is 6 minus 55 over 36, about 4.47. "
            "For a continuous variable that cannot be negative, the sum becomes an integral of the survival "
            "function. "
            "For the exponential, that integral is one over λ, the mean, with no integration by parts."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            t.wait_until("So each tail")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(vals),
                      run_time=1.4)
            t.wait_until("Add the six")
            self.play(Write(right[0]), run_time=1.2)
            t.wait_until("For a continuous")
            self.play(FadeIn(right[1]), Write(right[2]), run_time=1.0)
            t.wait_until("For the exponential")
            self.play(Write(right[3]), run_time=1.0)

    # The Gaussian integral and chi-square ------------------------------------

    def gauss_problem(self):
        self.slide("gauss-problem", "Where does root two pi come from?",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        dens = kit.formula(r"\phi(x) = ", r"\frac{1}{\sqrt{2\pi}}", r"\, e^{-x^2/2}", size=th.SIZE_MATH)
        dens[1].set_color(th.ORANGE)
        integral = kit.formula(r"I = \int_{-\infty}^{\infty} e^{-x^2/2}\,dx = \ ?", size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"$e^{-x^2/2}$ has no antiderivative in elementary functions.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        left = VGroup(dens, integral, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        ax = kit.axes([-3.5, 3.5, 1], [0, 1.1, 0.25], width=5.4, height=3.0, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="x")
        curve = kit.density(ax, lambda x: np.exp(-x * x / 2), color=self.color, fill_opacity=0.2)
        lab = kit.math_label(r"\text{area } I", color=self.color).move_to(ax.c2p(0, 0.4))
        right = VGroup(ax, curve, lab)
        group = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The normal density carries a constant, one over root two pi, and the short lectures never "
            "explain the pi. "
            "The constant is there to make the area under e to the minus x squared over 2 equal to 1. "
            "So the question is the value of this integral, I. "
            "The usual route fails: the integrand has no antiderivative you can write down. "
            "The trick is to make the problem bigger. "
            "Instead of I, compute I squared."
        ) as t:
            self.play(Write(dens), run_time=1.2)
            t.wait_until("The constant is there")
            self.play(Create(ax), Create(curve.curve), FadeIn(curve.area), FadeIn(lab), run_time=1.4)
            t.wait_until("So the question")
            self.play(Write(integral), run_time=1.0)
            t.wait_until("The usual route")
            self.play(FadeIn(note), run_time=0.6)

    def gauss_polar(self):
        self.slide("gauss-polar", "Square it, and go polar",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        unit = 0.95
        rings = VGroup()
        n = 36
        for i in range(n, 0, -1):
            r0 = 3.0 * (i - 1) / n
            r1 = 3.0 * i / n
            mid = (r0 + r1) / 2
            ring = Annulus(inner_radius=r0 * unit, outer_radius=r1 * unit, fill_color=self.color,
                           fill_opacity=0.75 * np.exp(-mid * mid / 2), stroke_width=0)
            rings.add(ring)
        cross = VGroup(Line(LEFT * 3.0 * unit, RIGHT * 3.0 * unit, color=th.INK_4, stroke_width=1.5),
                       Line(DOWN * 3.0 * unit, UP * 3.0 * unit, color=th.INK_4, stroke_width=1.5))
        hl = Annulus(inner_radius=1.42 * unit, outer_radius=1.58 * unit, fill_color=th.ORANGE, fill_opacity=0.9,
                     stroke_width=0)
        hl_t = kit.math_label(r"\text{ring area} \approx 2\pi r\,dr", color=th.ORANGE)
        disc = VGroup(rings, cross, hl)
        hl_t.next_to(disc, DOWN, buff=0.2)
        fig = VGroup(disc, hl_t)
        d = kit.Derivation([
            r"I^2 &= \int\!\!\int e^{-(x^2+y^2)/2}\,dx\,dy",
            r"&= \int_0^{2\pi}\!\!\int_0^\infty e^{-r^2/2}\,r\,dr\,d\theta",
            r"&= 2\pi\left[-e^{-r^2/2}\right]_0^\infty = 2\pi",
            r"I &= \sqrt{2\pi} \approx 2.507",
        ])
        group = VGroup(fig, d).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Multiply I by itself, using y as the variable in the second copy. "
            "The product is a double integral over the whole plane of e to the minus x squared plus y squared, "
            "over 2. "
            "That integrand depends only on the distance r from the centre, so the picture is a set of rings. "
            "Switch to polar coordinates. "
            "A thin ring of radius r has area about 2 pi r times its width, and that extra factor r is what "
            "makes the integral easy. "
            "The integrand r e to the minus r squared over 2 has an antiderivative, and the radial integral "
            "is 1. "
            "So I squared is 2 pi, and I is root two pi, about 2.507. "
            "The pi is the circle that the polar substitution sweeps out."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That integrand depends")
            self.play(FadeIn(rings), Create(cross), run_time=1.4)
            t.wait_until("Switch to polar")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("A thin ring")
            self.play(FadeIn(hl), FadeIn(hl_t), run_time=0.8)
            t.wait_until("The integrand r")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So I squared")
            self.play(d.show(3), run_time=0.9)

    def gamma_half(self):
        self.slide("gamma-half", "The same integral gives Γ(1/2) = √π",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        d = kit.Derivation([
            r"\Gamma(\tfrac12) &= \int_0^\infty t^{-1/2}e^{-t}\,dt",
            r"t = x^2/2:\quad dt &= x\,dx,\quad t^{-1/2} = \sqrt2/x",
            r"\Gamma(\tfrac12) &= \sqrt2\int_0^\infty e^{-x^2/2}\,dx = \sqrt2\cdot\frac{\sqrt{2\pi}}{2} = \sqrt\pi",
            r"\Gamma(\tfrac32) &= \tfrac12\,\Gamma(\tfrac12) = \tfrac{\sqrt\pi}{2} \approx 0.886",
        ])
        note = kit.prose(r"$\Gamma(\alpha) = \int_0^\infty t^{\alpha-1}e^{-t}\,dt$, and "
                         r"$\Gamma(\alpha+1) = \alpha\,\Gamma(\alpha)$.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=None)
        col = VGroup(note, d).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The gamma function is the integral of t to the α minus 1, times e to the minus t. "
            "At α equal to one half, substitute t equal to x squared over 2. "
            "Then d t is x d x, and t to the minus one half is root 2 over x. "
            "The x cancels, and what is left is root 2 times half the Gaussian integral. "
            "That is root pi, about 1.77. "
            "The recursion gamma of α plus 1 equals α times gamma of α then gives every half-integer value, "
            "such as gamma of three halves, root pi over 2. "
            "You need these values for the next step."
        ) as t:
            self.play(FadeIn(note), d.show(0), run_time=1.0)
            t.wait_until("At α equal")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The x cancels")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("The recursion")
            self.play(d.show(3), run_time=1.0)

    def z_squared(self):
        self.slide("z-squared", "The square of a standard normal",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        d = kit.Derivation([
            r"P(Z^2 \le y) &= P(-\sqrt y \le Z \le \sqrt y) = 2\Phi(\sqrt y) - 1",
            r"f_{Z^2}(y) &= 2\phi(\sqrt y)\cdot\frac{1}{2\sqrt y}",
            r"&= \frac{1}{\sqrt{2\pi}}\,y^{-1/2}e^{-y/2}, \quad y > 0",
        ])
        ptr = kit.prose(r"The cdf method from \textit{Random variables}.", size=th.SIZE_SMALL, color=th.INK_3,
                        width=None)
        left = VGroup(d, ptr).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 4, 0.5], [0, 1.6, 0.4], width=4.6, height=3.4, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4], x_label="y")
        edges = np.arange(0, 4.01, 0.2)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda y: stats.chi2.pdf(y, 1) if y > 0.05 else stats.chi2.pdf(0.05, 1),
                            x_range=[0.1, 4], color=th.ORANGE, fill_opacity=0)
        lab = kit.math_label(r"20{,}000\ Z^2", color=self.color).move_to(ax.c2p(2.8, 1.3))
        right = VGroup(ax, hist.bars, curve, lab)
        group = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Next, square a standard normal Z. "
            "Z squared is at most y exactly when Z lies between minus root y and root y, which has chance two "
            "Φ of root y, minus 1. "
            "Differentiate with the chain rule, and the density is y to the minus one half, times e to the "
            "minus y over 2, over root two pi. "
            "This is the cdf method from the chapter on random variables. "
            "Draw twenty thousand normals, square them, and the histogram matches. "
            "Most of the mass sits near zero, and the density rises without bound there, because small values "
            "of Z all crowd together once they are squared."
        ) as t:
            self.play(d.show(0), run_time=1.1)
            t.wait_until("Differentiate with")
            self.play(d.show(1), run_time=0.9)
            self.play(d.show(2), run_time=0.9)
            t.wait_until("This is the cdf")
            self.play(FadeIn(ptr), run_time=0.6)
            t.wait_until("Draw twenty")
            self.play(Create(ax), FadeIn(hist.bars), FadeIn(lab), run_time=0.6)
            for chunk in np.array_split(np.clip(Z2, 0, 3.999), 5):
                hist.add(chunk[chunk < 4])
                self.play(hist.update(), run_time=0.45)
            self.play(Create(curve.curve), run_time=0.8)

    def chi_gamma(self):
        self.slide("chi-gamma", "Chi-square is a gamma",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        d = kit.Derivation([
            r"\text{Gamma}(\alpha,\lambda):\ &\frac{\lambda^\alpha y^{\alpha-1}e^{-\lambda y}}{\Gamma(\alpha)}",
            r"\alpha = \lambda = \tfrac12:\ &\frac{y^{-1/2}e^{-y/2}}{\sqrt2\,\Gamma(\frac12)} = "
            r"\frac{y^{-1/2}e^{-y/2}}{\sqrt{2\pi}}",
            r"Z^2 \sim \text{Gamma}(\tfrac12, \tfrac12):\ &M(t) = (1-2t)^{-1/2}",
            r"\textstyle\sum_{i=1}^k Z_i^2:\ &M(t) = (1-2t)^{-k/2}",
            r"\chi^2_k &= \text{Gamma}(\tfrac{k}{2}, \tfrac12)",
        ])
        self.place(d)
        with self.narrate(
            "Compare that density with the gamma family. "
            "A gamma with shape α and rate λ has density λ to the α, times y to the α minus 1, times e to the "
            "minus λ y, over gamma of α. "
            "Set both α and λ to one half. "
            "Gamma of one half is root pi, so the constant becomes one over root two pi, and the two densities "
            "are the same function. "
            "So Z squared is a gamma with shape one half and rate one half, and its moment generating "
            "function is one minus 2 t, to the minus one half. "
            "Add k independent squares and multiply their generating functions. "
            "The result is a gamma with shape k over 2 and rate one half, and that sum of squares is the "
            "definition of chi-square with k degrees of freedom."
        ) as t:
            t.wait_until("A gamma with shape")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Set both")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("So Z squared")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Add k independent")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("The result is")
            self.play(d.show(4), run_time=1.0)

    def chi_sim(self):
        self.slide("chi-sim", "Three squares, simulated",
                   book_section="s-the-gaussian-integral-and-why-chi-square-is-a-gamma")
        ax = kit.axes([0, 14, 1], [0, 0.32, 0.1], width=7.6, height=3.8, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14], x_label="y")
        edges = np.arange(0, 14.01, 0.5)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda y: stats.gamma.pdf(y, 1.5, scale=2), x_range=[0.01, 14], color=th.ORANGE,
                            fill_opacity=0)
        tag = kit.math_label(r"\text{Gamma}(\tfrac32, \tfrac12)", color=th.ORANGE).move_to(ax.c2p(6.2, 0.2))
        side = VGroup(
            kit.prose(r"$Z_1^2 + Z_2^2 + Z_3^2$, twenty thousand times.", size=th.SIZE_SMALL, width=4.3),
            kit.prose(r"Gamma moments: mean $\alpha/\lambda = k = 3$, variance $\alpha/\lambda^2 = 2k = 6$.",
                      size=th.SIZE_SMALL, width=4.3),
            kit.prose(rf"Simulated: mean ${CHI3.mean():.2f}$, variance ${CHI3.var():.2f}$.", size=th.SIZE_SMALL,
                      width=4.3, color=th.INK_3),
            kit.prose(r"\textit{Sampling distributions} uses this result on every page.", size=th.SIZE_SMALL,
                      width=4.3, color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, hist.bars, curve, tag), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Check it by simulation. "
            "Add the squares of three independent standard normals, twenty thousand times. "
            "The histogram settles onto the gamma with shape three halves and rate one half. "
            "The gamma formulas give the moments at once: the mean is α over λ, which is k, here 3, and the "
            "variance is α over λ squared, which is 2 k, here 6. "
            f"The simulation gives a mean of {CHI3.mean():.2f} and a variance of {CHI3.var():.2f}. "
            "The chapter on sampling distributions uses this result on every page, so it is worth knowing "
            "where it comes from."
        ) as t:
            self.play(Create(ax), FadeIn(hist.bars), FadeIn(side[0]), run_time=0.8)
            for chunk in np.array_split(CHI3, 5):
                hist.add(chunk[chunk < 14])
                self.play(hist.update(), run_time=0.45)
            t.wait_until("The histogram settles")
            self.play(Create(curve.curve), FadeIn(tag), run_time=1.0)
            t.wait_until("The gamma formulas")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("The simulation gives")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("The chapter on sampling")
            self.play(FadeIn(side[3]), run_time=0.6)

    # Memorylessness and hazard rates -----------------------------------------

    def memoryless_equation(self):
        self.slide("memoryless-equation", "Memorylessness is an equation for G",
                   book_section="s-memorylessness-forces-the-exponential")
        d = kit.Derivation([
            r"G(t) &= P(X > t)",
            r"P(X > s + t \mid X > s) &= P(X > t)",
            r"\frac{G(s+t)}{G(s)} &= G(t)",
            r"G(s + t) &= G(s)\,G(t) \qquad \text{for all } s, t \ge 0",
        ])
        q = kit.callout("note", r"The undergraduate lecture showed that the exponential satisfies this. "
                                r"The question here is the converse: which survival functions $G$ do?",
                        self.tier, title="The converse", width=11.0, size=th.SIZE_SMALL)
        col = VGroup(d, q).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Turn next to waiting times. "
            "Write G of t for the survival function, the chance that the wait lasts longer than t. "
            "Memorylessness says that, having waited s already, the chance of waiting t more is the same as for "
            "a fresh start. "
            "Write the conditional probability as a ratio, and memorylessness becomes an equation: G of s plus "
            "t equals G of s times G of t, for every s and t. "
            "The undergraduate lecture showed that the exponential satisfies this. "
            "The stronger statement is the converse: the exponential is the only continuous waiting time that "
            "does."
        ) as t:
            t.wait_until("Write G of t")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Memorylessness says")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Write the conditional")
            self.play(d.show(2), run_time=0.9)
            self.play(d.show(3), run_time=1.0)
            t.wait_until("The undergraduate lecture showed")
            self.play(FadeIn(q, shift=UP * 0.1), run_time=0.8)

    def memoryless_rationals(self):
        self.slide("memoryless-rationals", "The equation pins G down, point by point",
                   book_section="s-memorylessness-forces-the-exponential")
        a = 0.8
        ax = kit.axes([0, 4, 0.5], [0, 1.05, 0.25], width=6.4, height=3.8, x_numbers=[0, 1, 2, 3, 4],
                      y_numbers=[0, 1], x_label="t", y_label="G(t)")
        ghost = DashedVMobject(ax.plot(lambda v: a ** v, x_range=[0, 4, 0.02], color=th.INK_4, stroke_width=2),
                               num_dashes=50)
        levels = []
        seen = set()
        for n in (1, 2, 4, 8):
            pts = VGroup()
            for m in range(0, 4 * n + 1):
                v = m / n
                if v in seen:
                    continue
                seen.add(v)
                pts.add(Dot(ax.c2p(v, a ** v), radius=0.07 if n < 8 else 0.05,
                            color=self.color if n < 8 else th.tint(self.color, 0.7)))
            levels.append(pts)
        side = VGroup(
            kit.formula(r"G(1) = a", size=th.SIZE_MATH_SMALL),
            kit.formula(r"G(1) = G(\tfrac1n)^n \Rightarrow G(\tfrac1n) = a^{1/n}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"G(\tfrac mn) = a^{m/n}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$a = 0$ and $a = 1$ are impossible; right-continuity fills the gaps:",
                      size=th.SIZE_SMALL, width=5.2),
            kit.formula(r"G(t) = e^{-\lambda t}, \quad \lambda = -\ln a", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, ghost, *levels), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Call G of 1 a, and take a equal to 0.8 for the picture. "
            "The equation fixes G at every whole number: G of 2 is a squared, G of 3 is a cubed. "
            "Apply it n times to steps of one over n, and G of one over n must be the n-th root of a. "
            "So G at every fraction m over n is a to the m over n. "
            "Watch the halves, the quarters, and the eighths fill in. "
            "The value a cannot be 0, because then the wait would be zero at once, and it cannot be 1, because "
            "then the wait would never end. "
            "A survival function is continuous from the right, so the fractions pin down every t, and G of t is "
            "e to the minus λ t: the exponential. "
            "On the whole numbers alone the argument stops at the first step, and gives the geometric."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The equation fixes")
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in levels[0]], lag_ratio=0.2), run_time=1.0)
            t.wait_until("Apply it n times")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("So G at every")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("Watch the halves")
            for lv in levels[1:]:
                self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in lv], lag_ratio=0.05), run_time=0.8)
            t.wait_until("The value a cannot")
            self.play(FadeIn(side[3]), run_time=0.7)
            t.wait_until("A survival function")
            self.play(Create(ghost), FadeIn(side[4]), run_time=1.2)

    def hazard(self):
        self.slide("hazard", "The hazard rate: risk among the survivors",
                   book_section="s-memorylessness-forces-the-exponential")
        d = kit.Derivation([
            r"h(t) &= \frac{f(t)}{G(t)}",
            r"&= -\frac{d}{dt}\ln G(t)",
            r"G(t) &= \exp\left\{-\int_0^t h(u)\,du\right\}",
            r"h(t) = \lambda \ &\Rightarrow\ G(t) = e^{-\lambda t}",
        ])
        notes = kit.bullets([
            r"$h(t)\,dt \approx$ chance of failing in the next $dt$, given survival to $t$.",
            r"The hazard determines the whole distribution.",
            r"Memoryless means a constant hazard: the item never ages.",
        ], size=th.SIZE_SMALL, width=5.6, marker_color=self.color)
        group = VGroup(d, notes).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "Every other waiting time is described best by its hazard rate. "
            "The hazard at time t is the density divided by the survival function. "
            "Read it as a rate among survivors: times a short interval, it is the chance of failing in that "
            "interval, given that you have lasted until t. "
            "Because the density is minus the derivative of G, the hazard is minus the derivative of log G. "
            "Integrate and exponentiate, and you get G back from the hazard. "
            "So the hazard determines the whole distribution. "
            "A constant hazard gives the exponential, and that is memorylessness in another language: the item "
            "never ages."
        ) as t:
            t.wait_until("The hazard at time")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Read it as")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Because the density")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Integrate and")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("So the hazard determines")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A constant hazard")
            self.play(d.show(3), FadeIn(notes[2], shift=RIGHT * 0.15), run_time=1.0)

    def weibull_hazard(self):
        self.slide("weibull-hazard", "Weibull hazards fall, stay flat, or rise",
                   book_section="s-memorylessness-forces-the-exponential")
        ax = kit.axes([0, 3, 0.5], [0, 3.2, 0.5], width=6.4, height=4.0, x_numbers=[0, 1, 2, 3],
                      y_numbers=[0, 1, 2, 3], x_label=r"t/\eta", y_label=r"\eta\, h(t)")
        k05 = ax.plot(lambda v: 0.5 * v ** -0.5, x_range=[0.025, 3, 0.01], color=th.ORANGE, stroke_width=3.5)
        k1 = ax.plot(lambda v: 1.0, x_range=[0, 3, 0.05], color=th.INK_3, stroke_width=3.5)
        k2 = ax.plot(lambda v: 2 * v, x_range=[0, 1.58, 0.01], color=self.color, stroke_width=3.5)
        l05 = kit.math_label(r"\kappa = 0.5", color=th.ORANGE).next_to(ax.c2p(2.6, 0.5 * 2.6 ** -0.5), UP,
                                                                       buff=0.12)
        l1 = kit.math_label(r"\kappa = 1", color=th.INK_3).next_to(ax.c2p(2.6, 1.0), UP, buff=0.12)
        l2 = kit.math_label(r"\kappa = 2", color=self.color).next_to(ax.c2p(1.58, 3.16), RIGHT, buff=0.15)
        side = VGroup(
            kit.formula(r"G(t) = e^{-(t/\eta)^\kappa}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"h(t) = \frac{\kappa}{\eta}\left(\frac{t}{\eta}\right)^{\kappa - 1}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\kappa < 1$: early failures, then stability.", size=th.SIZE_SMALL, width=4.8,
                      color=th.ORANGE),
            kit.prose(r"$\kappa = 1$: the exponential.", size=th.SIZE_SMALL, width=4.8, color=th.INK_3),
            kit.prose(r"$\kappa > 1$: wear-out.", size=th.SIZE_SMALL, width=4.8, color=self.color),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, k05, k1, k2, l05, l1, l2), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The Weibull family lets the hazard change with age. "
            "Its survival function is e to the minus t over η, raised to a power kappa, where η is a scale and "
            "kappa is a shape. "
            "Its hazard is a power of t. "
            "With kappa equal to 1 the hazard is flat, and you are back at the exponential. "
            "With kappa above 1 the hazard rises: the item wears out, and an old one is riskier than a fresh "
            "one. "
            "With kappa below 1 the hazard falls: weak items fail early, and the survivors are sturdy. "
            "Which shape fits is a question about the physics of failure, not only about the histogram."

        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Its hazard is")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("With kappa equal to 1")
            self.play(Create(k1), FadeIn(l1), FadeIn(side[3]), run_time=0.9)
            t.wait_until("With kappa above 1")
            self.play(Create(k2), FadeIn(l2), FadeIn(side[4]), run_time=0.9)
            t.wait_until("With kappa below 1")
            self.play(Create(k05), FadeIn(l05), FadeIn(side[2]), run_time=0.9)

    def wearout(self):
        self.slide("wearout", "A bearing that wears out has a memory",
                   book_section="s-memorylessness-forces-the-exponential")
        G = lambda v: np.exp(-(v / 1000.0) ** 2)
        mean_w = 1000 * gamma_fn(1.5)
        tab = kit.table(
            [
                [r"unused", f"${f3(G(200))}$", f"${f3(np.exp(-200 / mean_w))}$"],
                [r"after $400$ hours", f"${f3(G(600) / G(400))}$", f"${f3(np.exp(-200 / mean_w))}$"],
                [r"after $800$ hours", f"${f3(G(1000) / G(800))}$", f"${f3(np.exp(-200 / mean_w))}$"],
            ],
            header=[r"$P(\text{lasts } 200 \text{ more hours})$", r"Weibull, $\kappa = 2$",
                    r"exponential"],
            align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Both have mean life $1000\,\Gamma(1.5) \approx 886$ hours; scale $\eta = 1000$ hours.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        ax = kit.axes([0, 1.5, 0.25], [0, 3.2, 0.5], width=4.6, height=2.8, x_numbers=[0, 0.5, 1, 1.5],
                      y_numbers=[0, 1, 2, 3], x_label=r"\text{thousand hours}", y_label=r"h(t)")
        ax.remove(ax.number_labels)
        nums = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                        for v, s in [(0, "0"), (0.5, "0.5"), (1, "1"), (1.5, "1.5")]])
        nums.add(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v), LEFT, buff=0.14)
                   for v in [1, 2, 3]])
        ax.add(nums)
        hw = ax.plot(lambda v: 2 * v, x_range=[0, 1.5, 0.01], color=self.color, stroke_width=3.5)
        he = ax.plot(lambda v: 1000 / mean_w, x_range=[0, 1.5, 0.05], color=th.ORANGE, stroke_width=3.5)
        lw = kit.math_label(r"\text{Weibull}", color=self.color).next_to(ax.c2p(1.2, 2.4), RIGHT, buff=0.25)
        lw.shift(DOWN * 0.35)
        le = kit.math_label(r"\text{exponential}", color=th.ORANGE).next_to(ax.c2p(1.5, 1.13), UP, buff=0.1)
        le.align_to(ax.c2p(1.5, 0), RIGHT)
        plot = VGroup(ax, hw, he, lw, le)
        top = VGroup(tab, plot).arrange(RIGHT, buff=0.6)
        col = VGroup(top, note).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here is what a rising hazard means in numbers. "
            "A bearing has a Weibull lifetime with shape 2 and a scale of a thousand hours, so its mean life is "
            "about 886 hours. "
            "An unused bearing lasts another 200 hours with chance 0.96. "
            "After 400 hours of use, that chance has fallen to 0.82. "
            "After 800 hours, it is 0.70. "
            "An exponential lifetime with the same mean gives 0.80 at every age, because it has no memory. "
            "The plot shows why: the Weibull hazard climbs steadily, while the exponential hazard stays flat. "
            "If you model a wearing part as exponential, you overrate old parts and underrate fresh ones."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("An unused bearing")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), run_time=0.6)
            t.wait_until("After 400")
            self.play(FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.6)
            t.wait_until("After 800")
            self.play(FadeIn(VGroup(*tab.cells[3][:2])), run_time=0.6)
            t.wait_until("An exponential lifetime")
            self.play(*[FadeIn(r[2]) for r in tab.cells[1:]], FadeIn(note), run_time=0.8)
            t.wait_until("The plot shows")
            self.play(Create(ax), Create(hw), Create(he), FadeIn(lw), FadeIn(le), run_time=1.4)

    # The Poisson process -----------------------------------------------------

    def pp_def(self):
        self.slide("pp-def", "The Poisson process",
                   book_section="s-the-poisson-process-one-story-four-families")
        times = meteor_times(9109, 60.0)
        ax = kit.axes([0, 60, 5], [0, len(times) + 1, 1], width=6.4, height=3.6, x_numbers=[0, 20, 40, 60],
                      y_numbers=list(range(0, len(times) + 2, 2)), x_label=r"t \text{ (minutes)}",
                      y_label=r"N(t)")
        pts = [0.0, *times, 60.0]
        steps = VGroup()
        for i in range(len(pts) - 1):
            steps.add(Line(ax.c2p(pts[i], i), ax.c2p(pts[i + 1], i), color=self.color, stroke_width=3.5))
        marks = VGroup(*[Dot(ax.c2p(v, 0), radius=0.06, color=th.INK) for v in times])
        rules = kit.bullets([
            r"Counts in disjoint intervals are independent.",
            r"An interval of length $t$ holds a Poisson$(\lambda t)$ count.",
            r"Events arrive one at a time: $P(N(h) \ge 2)$ is negligible next to $h$.",
        ], size=th.SIZE_SMALL, width=5.6, marker_color=self.color)
        names = kit.prose(r"$N(t)$: count in $[0, t]$. $T_k$: time of the $k$-th event.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=5.6)
        side = VGroup(rules, names).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, steps, marks), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The Poisson process is the object that joins counts and waits. "
            "Here is one hour of meteors, drawn as a count that climbs by one at each event. "
            "Three conditions define the process. "
            "Counts in intervals that do not overlap are independent. "
            "An interval of length t holds a Poisson count with mean λ t, so the rate never changes. "
            "And events arrive one at a time: in a very short interval, two events are far less likely than "
            "one. "
            "Write N of t for the count up to time t, and T k for the time of the k-th event."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is one hour")
            self.play(LaggedStart(*[FadeIn(m, scale=0.5) for m in marks], lag_ratio=0.1),
                      Create(steps, lag_ratio=1.0), run_time=2.2)
            for row, frag in zip(rules, ["Counts in intervals", "An interval of length", "And events arrive"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Write N of t")
            self.play(FadeIn(names), run_time=0.6)

    def pp_gaps(self):
        self.slide("pp-gaps", "The gaps are exponential",
                   book_section="s-the-poisson-process-one-story-four-families")
        f = kit.formula(r"P(T_1 > t) = P(N(t) = 0) = e^{-\lambda t}", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(r"After each event the process starts afresh, so every gap is a fresh exponential.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Five thousand simulated gaps: mean ${GAPS.mean():.1f}$ minutes; $1/\lambda = 10$.",
                      size=th.SIZE_SMALL, width=5.2, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        ax = kit.axes([0, 50, 5], [0, 0.11, 0.02], width=6.2, height=3.6, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40, 50], x_label=r"\text{gap (minutes)}")
        edges = np.arange(0, 50.01, 2.5)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda v: RATE * np.exp(-RATE * v), color=th.ORANGE, fill_opacity=0)
        group = VGroup(side, VGroup(ax, hist.bars, curve)).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The first event comes after time t exactly when the interval up to t holds no events. "
            "That chance is the Poisson probability of zero, e to the minus λ t, which is the exponential "
            "survival function. "
            "After each event, independence means the process starts afresh, so every gap is a fresh "
            "exponential with the same rate. "
            "Simulate five thousand gaps at 6 meteors an hour, and they pile up on the exponential density. "
            f"Their mean is {GAPS.mean():.1f} minutes, against one over λ, which is 10."
        ) as t:
            self.play(Write(f), run_time=1.2)
            t.wait_until("After each event")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Simulate five")
            self.play(Create(ax), FadeIn(hist.bars), run_time=0.6)
            for chunk in np.array_split(GAPS, 5):
                hist.add(chunk[chunk < 50])
                self.play(hist.update(), run_time=0.45)
            self.play(Create(curve.curve), run_time=0.8)
            t.wait_until("Their mean")
            self.play(FadeIn(side[2]), run_time=0.6)

    def pp_duality(self):
        self.slide("pp-duality", "An arrival time and a count are one event",
                   book_section="s-the-poisson-process-one-story-four-families")
        rows = VGroup()
        cases = [([6, 14, 22, 41, 52], r"N(t) = 3:\ T_3 \le t"), ([9, 33, 47, 55], r"N(t) = 1:\ T_3 > t")]
        for times, text in cases:
            ax = timeline(60, 10, 8.0, [0, 30, 60])
            marks = ticks(ax, times, th.INK)
            t3 = Dot(ax.c2p(times[2], 0) + UP * 0.19, radius=0.1, color=th.ORANGE)
            t3l = kit.math_label("T_3", color=th.ORANGE).next_to(ax.c2p(times[2], 0) + UP * 0.38, UP, buff=0.08)
            cut = DashedLine(ax.c2p(30, 0) + DOWN * 0.1, ax.c2p(30, 0) + UP * 0.9, color=self.color,
                             stroke_width=2.5)
            lab = kit.math_label(text, color=th.INK_2, size=th.SIZE_SMALL)
            row = VGroup(ax, marks, t3, t3l, cut)
            lab.next_to(row, RIGHT, buff=0.5)
            rows.add(VGroup(row, lab))
        rows.arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        tl = kit.math_label(r"t = 30", color=self.color)
        f = kit.formula(r"P(T_k \le t) = P(N(t) \ge k) = 1 - \sum_{j=0}^{k-1} e^{-\lambda t}\frac{(\lambda t)^j}{j!}",
                        size=th.SIZE_MATH_SMALL)
        col = VGroup(rows, f).arrange(DOWN, buff=0.55)
        self.place(col)
        tl.next_to(rows[0][0][4], UP, buff=0.08)
        with self.narrate(
            "The next fact turns a question about times into a question about counts. "
            "The third meteor has arrived by time t exactly when at least three meteors have fallen in the "
            "interval up to t. "
            "In the top line, three meteors come before minute 30, so the third arrival is before the cut. "
            "In the bottom line, only one does, so the third arrival is later. "
            "So the chance that the k-th arrival time is at most t equals the chance that the count up to t "
            "is at least k. "
            "The right-hand side is a Poisson tail, one minus a finite sum, and you can differentiate it."
        ) as t:
            t.wait_until("In the top line")
            self.play(FadeIn(rows[0][0][:2]), Create(rows[0][0][4]), FadeIn(tl), run_time=0.9)
            self.play(FadeIn(rows[0][0][2:4]), FadeIn(rows[0][1]), run_time=0.7)
            t.wait_until("In the bottom line")
            self.play(FadeIn(rows[1][0][:2]), Create(rows[1][0][4]), run_time=0.8)
            self.play(FadeIn(rows[1][0][2:4]), FadeIn(rows[1][1]), run_time=0.7)
            t.wait_until("So the chance")
            self.play(Write(f), run_time=1.4)

    def pp_telescope(self):
        self.slide("pp-telescope", "Differentiate, and the sum telescopes",
                   book_section="s-the-poisson-process-one-story-four-families")
        d = kit.Derivation([
            r"f_{T_k}(t) &= -\frac{d}{dt}\sum_{j=0}^{k-1} e^{-\lambda t}\frac{(\lambda t)^j}{j!}",
            r"&= \sum_{j=0}^{k-1}\left[\lambda e^{-\lambda t}\frac{(\lambda t)^j}{j!} - "
            r"\lambda e^{-\lambda t}\frac{(\lambda t)^{j-1}}{(j-1)!}\right]",
            r"&= \lambda e^{-\lambda t}\frac{(\lambda t)^{k-1}}{(k-1)!} = "
            r"\frac{\lambda^k t^{k-1} e^{-\lambda t}}{(k-1)!}",
        ])
        notes = kit.bullets([
            r"The second term is absent for $j = 0$; each one cancels the first term of the line before.",
            r"The result is the Gamma$(k, \lambda)$ density: the $k$-th arrival time is a gamma.",
            r"So a gamma cdf with whole-number shape is a Poisson tail.",
        ], size=th.SIZE_SMALL, width=11.4, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Differentiate the Poisson tail with respect to t to get the density of the k-th arrival. "
            "Each term of the sum gives two pieces by the product rule. "
            "The negative piece from term j cancels the positive piece from term j minus 1, so almost "
            "everything cancels. "
            "Only the positive piece of the top term survives. "
            "What is left is λ to the k, t to the k minus 1, e to the minus λ t, over k minus 1 factorial: the "
            "gamma density with shape k and rate λ. "
            "The undergraduate lecture got this from moment generating functions. "
            "This route gives something extra: a gamma probability with a whole-number shape is a Poisson tail, "
            "which is how software computes it."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Each term")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The negative piece")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Only the positive")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("What is left")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("This route")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.7)

    def pp_gamma_check(self):
        self.slide("pp-gamma-check", "The fourth meteor within half an hour",
                   book_section="s-the-poisson-process-one-story-four-families")
        val = stats.poisson.sf(3, 3)
        f = kit.formula(rf"P(T_4 \le \tfrac12) = P(N(\tfrac12) \ge 4) = 1 - 13e^{{-3}} = {val:.3f}",
                        size=th.SIZE_MATH_SMALL)
        ax1 = kit.axes([-0.7, 9.7, 1], [0, 0.26, 0.05], width=5.2, height=3.0, show_y_axis=False,
                       x_numbers=[0, 2, 4, 6, 8], x_label="k")
        ks = np.arange(0, 10)
        pk = stats.poisson.pmf(ks, 3)
        low = pmf_bars(ax1, ks[:4], pk[:4], th.INK_4, opacity=0.25)
        high = pmf_bars(ax1, ks[4:], pk[4:], self.color, opacity=0.45)
        c1 = kit.math_label(r"N(\tfrac12) \sim \text{Poisson}(3)", color=th.INK_2).next_to(ax1, UP, buff=0.2)
        ax2 = kit.axes([0, 1.5, 0.25], [0, 1.05, 0.25], width=5.2, height=3.0, x_numbers=[0, 0.5, 1, 1.5],
                       y_numbers=[0, 1], decimals=0, x_label=r"t \text{ (hours)}")
        ax2.remove(ax2.number_labels)
        nums = VGroup(*[kit.math_label(s, size=th.SIZE_LABEL - 2).next_to(ax2.c2p(v, 0), DOWN, buff=0.16)
                        for v, s in [(0, "0"), (0.5, "0.5"), (1, "1"), (1.5, "1.5")]])
        nums.add(kit.math_label("1", size=th.SIZE_LABEL - 2).next_to(ax2.c2p(0, 1), LEFT, buff=0.14))
        ax2.add(nums)
        cdf = ax2.plot(lambda v: stats.gamma.cdf(v, 4, scale=1 / 6), x_range=[0, 1.5, 0.01], color=th.ORANGE,
                       stroke_width=3.5)
        c2 = kit.math_label(r"T_4 \sim \text{Gamma}(4, 6)\text{ cdf}", color=th.INK_2).next_to(ax2, UP, buff=0.2)
        pt = Dot(ax2.c2p(0.5, val), radius=0.08, color=self.color)
        g1 = DashedLine(ax2.c2p(0.5, 0), ax2.c2p(0.5, val), color=self.color, stroke_width=2)
        g2 = DashedLine(ax2.c2p(0, val), ax2.c2p(0.5, val), color=self.color, stroke_width=2)
        pl = kit.math_label(f"{val:.3f}", color=self.color).next_to(pt, DR, buff=0.12)
        plots = VGroup(VGroup(c1, ax1, low, high), VGroup(c2, ax2, cdf, g1, g2, pt, pl)).arrange(RIGHT, buff=0.9,
                                                                                                   aligned_edge=DOWN)
        col = VGroup(f, plots).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Try it on the meteors, at 6 an hour. "
            "What is the chance that the fourth meteor appears within half an hour? "
            "As a waiting time, that is a gamma probability with shape 4 and rate 6. "
            "As a count, it is the chance of at least four meteors in half an hour, where the count is Poisson "
            "with mean 3. "
            "Add the Poisson bars from 4 upwards, or work out one minus 13 times e to the minus 3. "
            f"Either way the answer is {val:.3f}. "
            "The gamma curve passes through exactly the same point."
        ) as t:
            t.wait_until("As a waiting time")
            self.play(Create(ax2), FadeIn(c2), Create(cdf), run_time=1.2)
            t.wait_until("As a count")
            self.play(Create(ax1), FadeIn(c1), FadeIn(low), FadeIn(high), run_time=1.2)
            t.wait_until("Add the Poisson")
            self.play(Write(f), run_time=1.2)
            t.wait_until("The gamma curve")
            self.play(Create(g1), Create(g2), FadeIn(pt, scale=0.5), FadeIn(pl), run_time=0.9)

    def thinning(self):
        self.slide("thinning", "Thinning keeps it Poisson",
                   book_section="s-the-poisson-process-one-story-four-families")
        r = kit.rng(9111)
        bright = r.random(len(STREAM)) < 0.25
        ax = timeline(120, 10, 12.0, [0, 20, 40, 60, 80, 100, 120])
        faint_m = ticks(ax, STREAM[~bright], th.INK_4)
        bright_m = ticks(ax, STREAM[bright], th.ORANGE, height=0.55, stroke=5)
        key = kit.legend([(r"\text{bright, chance } q = 0.25", th.ORANGE), (r"\text{faint}", th.INK_4)])
        d = kit.Derivation([
            r"P(M = m) &= \sum_{n \ge m} e^{-\lambda}\frac{\lambda^n}{n!}\binom{n}{m}q^m(1-q)^{n-m}",
            r"&= e^{-\lambda q}\frac{(\lambda q)^m}{m!}",
        ])
        res = kit.prose(r"Bright meteors: a Poisson process at $6 \times 0.25 = 1.5$ an hour.",
                        size=th.SIZE_SMALL, width=None, color=th.ORANGE)
        top = VGroup(VGroup(ax, faint_m, bright_m), key).arrange(DOWN, buff=0.35, aligned_edge=RIGHT)
        col = VGroup(top, d, res).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Suppose each meteor, independently, is a bright fireball with chance one quarter. "
            "Here is the same two-hour stream, with the bright ones picked out. "
            "Let M count the bright ones in an interval. "
            "Condition on the total, n, which is Poisson, and given n the bright count is binomial. "
            "Sum over n, and the binomial and Poisson factors rearrange into one exponential series. "
            "What survives is a Poisson pmf with mean λ times q. "
            "So the bright meteors form a Poisson process of their own, at 1.5 an hour."
        ) as t:
            self.play(Create(ax), FadeIn(faint_m), run_time=1.0)
            t.wait_until("Here is the same")
            self.play(LaggedStart(*[GrowFromEdge(m, DOWN) for m in bright_m], lag_ratio=0.15), FadeIn(key),
                      run_time=1.4)
            t.wait_until("Condition on the total")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("What survives")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the bright")
            self.play(FadeIn(res), run_time=0.6)

    def thin_independent(self):
        self.slide("thin-independent", "Kept and discarded counts are independent",
                   book_section="s-the-poisson-process-one-story-four-families")
        ax = kit.axes([-0.5, 7.5, 1], [-0.5, 13.5, 1], width=5.6, height=4.2, x_numbers=[0, 2, 4, 6],
                      y_numbers=[0, 4, 8, 12], x_label=r"\text{bright in an hour}", y_label=r"\text{faint}")
        dots = kit.scatter(ax, BRIGHT + JX, FAINT + JY, color=self.color, radius=0.035, opacity=0.5)
        side = VGroup(
            kit.prose(r"Five hundred simulated hours.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(rf"Correlation of bright and faint counts: ${THIN_CORR:.2f}$.", size=th.SIZE_SMALL,
                      width=5.2),
            kit.prose(r"The joint pmf factors into Poisson$(1.5)$ times Poisson$(4.5)$.", size=th.SIZE_SMALL,
                      width=5.2),
            kit.prose(r"If every hour had exactly $6$ meteors, faint $= 6 -$ bright: correlation $-1$.",
                      size=th.SIZE_SMALL, width=5.2, color=th.BAD),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, dots), side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Thinning has a second, more surprising consequence. "
            "Plot the bright count against the faint count for five hundred simulated hours, with a little "
            "jitter so the points do not sit on top of each other. "
            "There is no trend. "
            f"The correlation is minus {abs(THIN_CORR):.2f}, and the same calculation shows that the joint pmf factors: the "
            "two counts are independent Poisson variables, with means 1.5 and 4.5. "
            "Compare a night that always has exactly six meteors. "
            "Then every bright meteor is one fewer faint one, and the correlation is minus 1. "
            "The independence comes from the randomness of the total."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d_) for d_ in dots], lag_ratio=0.004), run_time=1.8)
            t.wait_until("The correlation is")
            self.play(FadeIn(side[1]), run_time=0.6)
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("Then every bright")
            self.play(FadeIn(side[3]), run_time=0.7)

    def pp_uniform(self):
        self.slide("pp-uniform", "Given the total, the times are uniform",
                   book_section="s-the-poisson-process-one-story-four-families")
        r = kit.rng(9113)
        rows = VGroup()
        empties = 0
        for i in range(7):
            u = np.sort(r.uniform(0, 60, 6))
            line = Line(LEFT * 3.4, RIGHT * 3.4, color=th.INK_3, stroke_width=th.STROKE_AXIS)
            dots = VGroup(*[Dot(line.point_from_proportion(v / 60), radius=0.07, color=th.INK) for v in u])
            empty = bool(np.all(u > 15))
            empties += empty
            rows.add(VGroup(line, dots))
        rows.arrange(DOWN, buff=0.32)
        shade = Rectangle(width=6.8 / 4, height=rows.height + 0.3, fill_color=th.ORANGE, fill_opacity=0.15,
                          stroke_width=0)
        shade.align_to(rows, LEFT).move_to(rows, coor_mask=[0, 1, 0])
        st = kit.math_label(r"\text{first 15 min}", color=th.ORANGE).next_to(shade, UP, buff=0.1)
        ax_nums = VGroup(*[kit.math_label(f"{v}", size=th.SIZE_LABEL - 2).next_to(
            rows[-1][0].point_from_proportion(v / 60), DOWN, buff=0.18) for v in (0, 15, 30, 45, 60)])
        fig = VGroup(rows, shade, st, ax_nums)
        side = VGroup(
            kit.prose(r"Given $N(1) = 6$, the six times are independent uniforms, sorted.", size=th.SIZE_SMALL,
                      width=5.0),
            kit.prose(r"The count in the first 15 minutes is Binomial$(6, \tfrac14)$.", size=th.SIZE_SMALL,
                      width=5.0),
            kit.formula(r"P(\text{none}) = (\tfrac34)^6 = 0.178", size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(fig, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Next, fix the total. "
            "Suppose exactly six meteors fell in a particular hour. "
            "Given that total, the six times behave like six independent points dropped uniformly on the hour "
            "and then sorted. "
            "Here are seven such hours. "
            "Each meteor lands in the first 15 minutes with chance one quarter, independently, so the count "
            "there is binomial with n equal to 6. "
            "The chance that the first quarter of an hour is empty is three quarters to the sixth, about 0.18. "
            "This is the binomial hiding inside the Poisson process."
        ) as t:
            t.wait_until("Here are seven")
            self.play(LaggedStart(*[FadeIn(rw) for rw in rows], lag_ratio=0.15), FadeIn(ax_nums), FadeIn(side[0]),
                      run_time=1.6)
            t.wait_until("Each meteor lands")
            self.play(FadeIn(shade), FadeIn(st), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The chance that the first")
            self.play(Write(side[2]), run_time=1.0)

    def order_beta(self):
        self.slide("order-beta", "The k-th of n uniforms is a beta",
                   book_section="s-the-poisson-process-one-story-four-families")
        d = kit.Derivation([
            r"P(U_{(k)} \le x) &= P(\text{at least } k \text{ of } n \text{ in } [0, x])",
            r"&= \sum_{j=k}^{n}\binom{n}{j}x^j(1-x)^{n-j}",
            r"f_{U_{(k)}}(x) &= \frac{n!}{(k-1)!\,(n-k)!}\,x^{k-1}(1-x)^{n-k}",
        ])
        res = kit.prose(r"Beta$(k,\ n-k+1)$, mean $k/(n+1)$. Third of six: Beta$(3, 4)$, mean $3/7$ hour, "
                        r"about $26$ minutes.", size=th.SIZE_SMALL, width=6.2)
        left = VGroup(d, res).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 1, 0.25], [0, 2.4, 0.5], width=4.4, height=3.2, show_y_axis=False,
                      x_numbers=[0, 0.5, 1], decimals=1, x_label=r"x \text{ (hours)}")
        hist = kit.RunningHistogram(ax, np.arange(0, 1.001, 0.05), color=self.color, fill_opacity=0.3)
        curve = kit.density(ax, lambda v: stats.beta.pdf(v, 3, 4), color=th.ORANGE, fill_opacity=0)
        tag = kit.math_label(r"\text{Beta}(3, 4)", color=th.ORANGE).move_to(ax.c2p(0.78, 2.0))
        group = VGroup(left, VGroup(ax, hist.bars, curve, tag)).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Sorted uniforms explain where the beta family comes from when no prior is in sight. "
            "The k-th smallest of n uniforms is at most x exactly when at least k of the n points land in the "
            "interval from 0 to x. "
            "That is a binomial tail. "
            "Differentiate it, and it telescopes exactly as the Poisson tail did, leaving one term. "
            "That term is a beta density with shapes k and n minus k plus 1. "
            "For the third of six meteors in an hour, it is a beta with shapes 3 and 4, with mean three "
            "sevenths of an hour, about 26 minutes. "
            "A simulation of twenty thousand hours agrees."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That is a binomial")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Differentiate it")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("For the third")
            self.play(FadeIn(res), run_time=0.7)
            t.wait_until("A simulation")
            self.play(Create(ax), FadeIn(hist.bars), run_time=0.5)
            for chunk in np.array_split(U3, 4):
                hist.add(chunk)
                self.play(hist.update(), run_time=0.4)
            self.play(Create(curve.curve), FadeIn(tag), run_time=0.7)

    def batches(self):
        self.slide("batches", "Events must arrive one at a time",
                   book_section="s-the-poisson-process-one-story-four-families")
        ax = kit.axes([-0.7, 16.7, 1], [0, 0.26, 0.05], width=7.2, height=3.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14, 16], x_label=r"\text{buses in the interval}")
        ks = np.arange(0, 17)
        pair = np.array([stats.poisson.pmf(k // 2, 3) if k % 2 == 0 else 0.0 for k in ks])
        bars = pmf_bars(ax, ks, pair, self.color, opacity=0.4)
        ref = outline_bars(ax, ks, stats.poisson.pmf(ks, 6), th.ORANGE)
        key = kit.legend([(r"2 \times \text{Poisson}(3)", self.color), (r"\text{Poisson}(6)", th.ORANGE)])
        key.move_to(ax.c2p(13, 0.21))
        side = VGroup(
            kit.prose(r"Buses arrive in pairs, pairs at rate $\lambda/2$.", size=th.SIZE_SMALL, width=4.4),
            kit.prose(r"Independent increments, constant rate, yet:", size=th.SIZE_SMALL, width=4.4),
            kit.formula(r"\mathbb{E} = \lambda t, \quad \operatorname{Var} = 2\lambda t", size=th.SIZE_MATH_SMALL),
            kit.prose(r"A \textit{compound Poisson} count, not a Poisson one.", size=th.SIZE_SMALL, width=4.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, bars, ref, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The third condition, one event at a time, is the one people forget. "
            "Suppose buses always arrive in pairs, and the pairs form a Poisson process at half the rate. "
            "Counts in separate intervals are still independent, and the rate is still constant. "
            "But the number of buses is twice a Poisson count, so it is always even. "
            "With λ t equal to 6, its mean is 6 and its variance is 12, twice the mean. "
            "A Poisson count with the same mean looks nothing like it. "
            "Batch arrivals of this kind give a compound Poisson process."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Counts in separate")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("But the number")
            self.play(Create(ax), LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05),
                      run_time=1.4)
            t.wait_until("With λ t")
            self.play(Write(side[2]), run_time=0.9)
            t.wait_until("A Poisson count")
            self.play(FadeIn(ref), FadeIn(key), run_time=0.8)
            t.wait_until("Batch arrivals")
            self.play(FadeIn(side[3]), run_time=0.6)

    def inspection(self):
        self.slide("inspection", "Same frequency, twice the wait",
                   book_section="s-the-poisson-process-one-story-four-families")
        r = kit.rng(9118)
        pois = np.cumsum(r.exponential(10.0, size=40))
        pois = pois[pois < 80]
        sched = np.arange(10, 80, 10)
        riders = np.array([7.0, 23.0, 38.0, 51.0])
        rows = VGroup()
        for buses, name in [(sched, "scheduled every 10 min"), (pois, "Poisson, mean gap 10 min")]:
            ax = timeline(80, 10, 9.4, [0, 20, 40, 60, 80])
            marks = ticks(ax, buses, th.INK)
            waits = VGroup()
            for x in riders:
                nxt = buses[buses > x]
                if len(nxt) == 0:
                    continue
                waits.add(Line(ax.c2p(x, 0) + UP * 0.75, ax.c2p(nxt[0], 0) + UP * 0.75, color=th.ORANGE,
                               stroke_width=5))
                waits.add(Dot(ax.c2p(x, 0) + UP * 0.75, radius=0.07, color=th.ORANGE))
            lab = kit.label(name, size=th.SIZE_LABEL, color=th.INK_2)
            lab.next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
            rows.add(VGroup(ax, marks, waits, lab))
        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        side = VGroup(
            kit.prose(r"Mean wait for a passenger arriving at random:", size=th.SIZE_SMALL, width=3.4),
            kit.prose(rf"scheduled: ${WAIT_SCHED:.1f}$ min", size=th.SIZE_SMALL, width=3.4),
            kit.prose(rf"Poisson: ${WAIT_POIS:.1f}$ min", size=th.SIZE_SMALL, width=3.4, color=th.ORANGE),
            kit.prose(r"(one hundred thousand simulated passengers)", size=th.SIZE_LABEL, width=3.4,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        group = VGroup(rows, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Here is a famous consequence of memorylessness. "
            "Two bus routes each average one bus every 10 minutes. "
            "On the first, buses run exactly to timetable. "
            "On the second, they arrive as a Poisson process. "
            "You turn up at a random moment, and the orange lines are the waits. "
            "On the timetabled route your wait is uniform between 0 and 10 minutes, with mean 5. "
            "On the Poisson route the wait ahead of you is exponential, with mean 10, twice as long, even "
            "though the buses are no less frequent. "
            f"A simulation of one hundred thousand passengers gives {WAIT_SCHED:.1f} and {WAIT_POIS:.1f} minutes."
        ) as t:
            t.wait_until("On the first")
            self.play(Create(rows[0][0]), FadeIn(rows[0][3]), FadeIn(rows[0][1]), run_time=0.9)
            t.wait_until("On the second")
            self.play(Create(rows[1][0]), FadeIn(rows[1][3]), FadeIn(rows[1][1]), run_time=0.9)
            t.wait_until("You turn up")
            self.play(Create(rows[0][2]), Create(rows[1][2]), run_time=1.2)
            t.wait_until("On the timetabled")
            self.play(FadeIn(side[0]), FadeIn(side[1]), run_time=0.7)
            t.wait_until("On the Poisson route")
            self.play(FadeIn(side[2]), run_time=0.6)
            t.wait_until("A simulation of one")
            self.play(FadeIn(side[3]), run_time=0.6)

    def inspection_why(self):
        self.slide("inspection-why", "A random moment lands in a long gap",
                   book_section="s-the-poisson-process-one-story-four-families")
        ax = kit.axes([0, 60, 5], [0, 0.105, 0.02], width=7.2, height=3.8, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40, 50, 60], x_label=r"\text{gap length (minutes)}")
        allg = kit.density(ax, lambda v: 0.1 * np.exp(-0.1 * v), color=th.INK_3, fill_opacity=0.08)
        hit = kit.density(ax, lambda v: v * np.exp(-0.1 * v) / 100, color=self.color, fill_opacity=0.18)
        key = kit.legend([(r"\text{all gaps: mean } 10", th.INK_3),
                          (r"\text{the gap you land in: mean } 20", self.color)])
        key.move_to(ax.c2p(42, 0.085))
        side = VGroup(
            kit.prose(r"A gap is hit with chance proportional to its length.", size=th.SIZE_SMALL, width=4.4),
            kit.formula(r"\frac{x\,f(x)}{\mathbb{E}[\text{gap}]} = \frac{x\,e^{-x/10}}{100}",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Simulated: ${GAP_HIT:.1f}$ minutes. Half of it, on average, is still ahead.",
                      size=th.SIZE_SMALL, width=4.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, allg, hit, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Why does the Poisson route make you wait longer? "
            "The gaps between Poisson buses are exponential, with mean 10 minutes, and many of them are short. "
            "But you do not choose a gap at random. "
            "You choose a moment at random, and a long gap covers more moments than a short one. "
            "So the gap you land in is picked with chance proportional to its length. "
            "Its density is x times the exponential density, divided by the mean gap, and its mean is 20 "
            "minutes. "
            "This is the inspection paradox. "
            "By memorylessness, the part of that gap still ahead of you has the full exponential distribution, "
            "with mean 10."
        ) as t:
            t.wait_until("The gaps between")
            self.play(Create(ax), Create(allg.curve), FadeIn(allg.area), FadeIn(key[0]), run_time=1.0)
            t.wait_until("You choose a moment")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("Its density is")
            self.play(Create(hit.curve), FadeIn(hit.area), FadeIn(key[1]), Write(side[1]), run_time=1.2)
            t.wait_until("By memorylessness")
            self.play(FadeIn(side[2]), run_time=0.6)

    def three_kinds(self):
        self.slide("three-kinds", "Scheduled, scattered, or clustered?",
                   book_section="s-the-poisson-process-one-story-four-families")
        tab = kit.table(
            [
                [r"scheduled", r"buses on a timetable, lectures", r"below $1$", r"too regular for a Poisson"],
                [r"scattered", r"accidents, radioactive decays", r"about $1$", r"a Poisson process"],
                [r"clustered", r"earthquakes and aftershocks", r"above $1$", r"a rate that jumps after events"],
            ],
            header=["events", "examples", r"$\operatorname{Var}/\text{mean}$ of counts", "model"],
            align=["l", "l", "c", "l"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"\textit{Ask this before you assume a Poisson model.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "So before you assume a Poisson model, ask what kind of events you have. "
            "Scheduled events, such as timetabled buses or lectures, are too regular: their counts in fixed "
            "windows hardly vary, so the variance is well below the mean. "
            "Scattered events, such as road accidents or radioactive decays, are what the Poisson process "
            "describes, and their variance is about equal to the mean. "
            "Clustered events, such as earthquakes, which bring aftershocks, have counts that vary more than "
            "their mean, and a model whose rate jumps after each event fits them better. "
            "The ratio of variance to mean is the quickest check, and the next theme is about the case where it "
            "is too large."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["Scheduled events", "Scattered events", "Clustered events"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.7)
            t.wait_until("The ratio of variance")
            self.play(FadeIn(note), run_time=0.6)

    # Overdispersion ----------------------------------------------------------

    def overdisp_symptom(self):
        self.slide("overdisp-symptom", "Counts that vary more than their mean",
                   book_section="s-when-the-rate-is-not-constant-overdispersion")
        ks = np.arange(0, 6)
        props = np.array([np.mean(POLICIES == k) for k in ks])
        ax = kit.axes([-0.7, 5.7, 1], [0, 0.75, 0.25], width=6.2, height=3.8, show_y_axis=False,
                      x_numbers=list(range(6)), x_label=r"\text{claims per policy}")
        bars = pmf_bars(ax, ks, props, self.color, opacity=0.4)
        ref = outline_bars(ax, ks, PO.pmf(ks), th.ORANGE)
        key = kit.legend([(r"\text{10{,}000 policies, simulated}", self.color), (r"\text{Poisson}(0.5)", th.ORANGE)])
        key.move_to(ax.c2p(3.6, 0.62))
        side = VGroup(
            kit.prose(r"Each policy has its own rate $\Lambda$; claims are Poisson$(\Lambda)$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(rf"Mean ${POLICIES.mean():.2f}$, variance ${POLICIES.var(ddof=1):.2f}$.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"A Poisson model forces variance $=$ mean.", size=th.SIZE_SMALL, width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, bars, ref, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Real counts often vary more than their mean, which a Poisson model cannot produce. "
            "The usual cause is that the rate differs from one unit to the next: some drivers take more risks, "
            "some web pages are busier. "
            "Here are ten thousand simulated insurance policies. "
            "Each policy has its own claim rate, and given its rate, its claims are Poisson. "
            f"Across policies, the mean is about {POLICIES.mean():.1f} claims, but the variance is about "
            f"{POLICIES.var(ddof=1):.1f}. "
            "A Poisson with the same mean, in orange, has too few policies with no claims, and too few with "
            "three or more. "
            "This excess variance is called overdispersion."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Here are ten thousand")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.1), FadeIn(key[0]),
                      run_time=1.2)
            t.wait_until("Across policies")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("A Poisson with the same")
            self.play(FadeIn(ref), FadeIn(key[1]), FadeIn(side[2]), run_time=0.8)

    def gamma_mix(self):
        self.slide("gamma-mix", "Let the rate be a gamma",
                   book_section="s-when-the-rate-is-not-constant-overdispersion")
        d = kit.Derivation([
            r"X \mid \Lambda \sim \text{Poisson}(\Lambda), \quad &\Lambda \sim \text{Gamma}(\alpha, \beta)",
            r"P(X = k) &= \int_0^\infty e^{-\lambda}\frac{\lambda^k}{k!}\cdot"
            r"\frac{\beta^\alpha\lambda^{\alpha-1}e^{-\beta\lambda}}{\Gamma(\alpha)}\,d\lambda",
            r"&= \frac{\Gamma(k+\alpha)}{k!\,\Gamma(\alpha)}\left(\frac{\beta}{1+\beta}\right)^{\alpha}"
            r"\left(\frac{1}{1+\beta}\right)^{k}",
        ])
        notes = kit.bullets([
            r"The integral is a gamma integral: $\int_0^\infty \lambda^{k+\alpha-1}e^{-(1+\beta)\lambda}\,d\lambda"
            r" = \Gamma(k+\alpha)/(1+\beta)^{k+\alpha}$.",
            r"For whole-number $\alpha = r$: the negative binomial count of failures before the $r$-th success, "
            r"$p = \beta/(1+\beta)$. Any $\alpha > 0$ is allowed.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "To model this, let the rate itself be random. "
            "Given the rate, the count is Poisson, and the rate has a gamma distribution with shape α and rate "
            "β. "
            "To get the distribution of the count, average the Poisson pmf over the gamma. "
            "The powers of λ and the exponentials combine into one more gamma integral, which you can do in "
            "closed form. "
            "The result is a negative binomial pmf. "
            "When α is a whole number r, it is the number of failures before the r-th success, with success "
            "chance β over one plus β, and the formula extends it to any positive α."
        ) as t:
            t.wait_until("Given the rate")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("To get the distribution")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The powers of λ")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The result is")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("When α is")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def nb_moments(self):
        self.slide("nb-moments", "Poisson noise plus rate variation",
                   book_section="s-when-the-rate-is-not-constant-overdispersion")
        d = kit.Derivation([
            r"\mathbb{E}[X] &= \mathbb{E}\big[\mathbb{E}[X \mid \Lambda]\big] = \mathbb{E}[\Lambda] = "
            r"\frac{\alpha}{\beta}",
            r"\operatorname{Var}(X) &= \mathbb{E}\big[\operatorname{Var}(X \mid \Lambda)\big] + "
            r"\operatorname{Var}\big(\mathbb{E}[X \mid \Lambda]\big)",
            r"&= \mathbb{E}[\Lambda] + \operatorname{Var}(\Lambda) = \frac{\alpha}{\beta} + \frac{\alpha}{\beta^2}",
            r"\frac{\operatorname{Var}(X)}{\mathbb{E}[X]} &= 1 + \frac{1}{\beta} > 1",
        ])
        note = kit.prose(r"The extra $\alpha/\beta^2$ is the variance of the rate, added to the Poisson noise.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The moments come without the pmf. "
            "The mean of the count is the mean of the rate, α over β. "
            "For the variance, use the law of total variance: the average of the conditional variance, plus "
            "the variance of the conditional mean. "
            "Given the rate, a Poisson count has variance equal to the rate, so the first piece is the mean "
            "rate, and the second is the variance of the rate. "
            "So the variance is α over β, plus α over β squared. "
            "The ratio of variance to mean is one plus one over β, always above 1. "
            "The extra term is the variation in the rate, added on top of the Poisson noise."
        ) as t:
            t.wait_until("The mean of the count")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("For the variance")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("So the variance")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The ratio of variance")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("The extra term")
            self.play(FadeIn(note), run_time=0.6)

    def insurance_fit(self):
        self.slide("insurance-fit", "Fit two moments, not one",
                   book_section="s-when-the-rate-is-not-constant-overdispersion")
        d = kit.Derivation([
            r"\frac{\alpha}{\beta} = 0.5, \quad \frac{\alpha}{\beta^2} &= 0.8 - 0.5 = 0.3",
            r"\beta = \frac{0.5}{0.3} = \frac53, \quad \alpha &= 0.5\,\beta = \frac56",
        ])
        tab = kit.table(
            [
                [r"Poisson$(0.5)$", f"${f3(PO.pmf(0))}$", f"${PO.sf(2):.4f}$"],
                [r"negative binomial", f"${f3(NB.pmf(0))}$", f"${NB.sf(2):.4f}$"],
            ],
            header=["model", r"$P(X = 0)$", r"$P(X \ge 3)$"],
            align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(rf"About ${NB.sf(2) / PO.sf(2):.1f}$ times as many policies with three or more claims.",
                         size=th.SIZE_SMALL, color=th.BAD, width=None)
        col = VGroup(d, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Suppose an insurer sees claims per policy with mean 0.5 and variance 0.8. "
            "A Poisson fit uses the mean alone. "
            "The gamma mixture can match both moments: α over β is 0.5, and α over β squared is the excess "
            "variance, 0.3. "
            "Divide, and β is five thirds, so α is five sixths. "
            "Compare the predictions. "
            f"The Poisson puts {PO.sf(2) * 100:.1f} percent of policies at three or more claims. "
            f"The negative binomial puts {NB.sf(2) * 100:.1f} percent there, almost three times as many. "
            f"It also predicts more policies with no claims at all, {NB.pmf(0):.2f} against {PO.pmf(0):.2f}."
        ) as t:
            t.wait_until("The gamma mixture")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Divide, and")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Compare the predictions")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The Poisson puts")
            self.play(FadeIn(tab.cells[1][0]), FadeIn(tab.cells[1][2]), run_time=0.6)
            t.wait_until("The negative binomial puts")
            self.play(FadeIn(tab.cells[2][0]), FadeIn(tab.cells[2][2]), FadeIn(note), run_time=0.7)
            t.wait_until("It also predicts")
            self.play(FadeIn(tab.cells[1][1]), FadeIn(tab.cells[2][1]), run_time=0.6)

    def both_ends(self):
        self.slide("both-ends", "Varying rates push mass to both ends",
                   book_section="s-when-the-rate-is-not-constant-overdispersion")
        ks = np.arange(0, 6)
        ax = kit.axes([-0.7, 5.7, 1], [0, 0.75, 0.25], width=6.6, height=3.8, show_y_axis=False,
                      x_numbers=list(range(6)), x_label=r"k \text{ claims}")
        pb = pmf_bars(ax, ks - 0.19, PO.pmf(ks), th.ORANGE, width=0.36, opacity=0.4)
        nb = pmf_bars(ax, ks + 0.19, NB.pmf(ks), self.color, width=0.36, opacity=0.45)
        key = kit.legend([(r"\text{Poisson}(0.5)", th.ORANGE), (r"\text{negative binomial}", self.color)])
        key.move_to(ax.c2p(3.8, 0.62))
        side = kit.bullets([
            r"More policies with no claims, and more with many.",
            r"Pricing with the Poisson undercharges the heavy claimants.",
            r"The same integral returns as a prior predictive in \textit{The Bayesian account}, and as "
            r"negative binomial regression in \textit{Generalised linear models}.",
        ], size=th.SIZE_SMALL, width=5.0, marker_color=self.color)
        group = VGroup(VGroup(ax, pb, nb, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Put the two pmfs side by side. "
            "The negative binomial has a taller bar at zero, shorter bars at one and two, and longer bars from "
            "three upwards. "
            "Variation in the rate pushes probability to both ends: careful drivers have fewer claims than "
            "the average suggests, and risky ones have many more. "
            "An insurer who prices with the Poisson undercharges exactly the policies that cost the most. "
            "You will meet the same integral twice more. "
            "In the Bayesian chapter, the gamma is the conjugate prior for a Poisson rate, and this negative "
            "binomial is the distribution of the next count. "
            "In generalised linear models, negative binomial regression is the standard repair for "
            "overdispersed counts."
        ) as t:
            self.play(Create(ax), FadeIn(key), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in pb], lag_ratio=0.1),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in nb], lag_ratio=0.1), run_time=1.4)
            t.wait_until("Variation in the rate")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("An insurer who")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("You will meet")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.6)

    # How good is the Poisson approximation? ----------------------------------

    def tv_def(self):
        self.slide("tv-def", "Total variation: one number for an approximation",
                   book_section="s-an-extended-example-with-code")
        ks = np.arange(0, 13)
        b = stats.binom.pmf(ks, 20, 0.2)
        p = stats.poisson.pmf(ks, 4)
        ax = kit.axes([-0.7, 12.7, 1], [0, 0.24, 0.05], width=6.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12], x_label="k")
        bb = pmf_bars(ax, ks - 0.19, b, self.color, width=0.36, opacity=0.45)
        pp = pmf_bars(ax, ks + 0.19, p, th.ORANGE, width=0.36, opacity=0.4)
        key = kit.legend([(r"\text{Bin}(20, 0.2)", self.color), (r"\text{Poisson}(4)", th.ORANGE)])
        key.move_to(ax.c2p(9.8, 0.2))
        tv = 0.5 * np.abs(stats.binom.pmf(np.arange(400), 20, 0.2) - stats.poisson.pmf(np.arange(400), 4)).sum()
        side = VGroup(
            kit.formula(r"d_{TV} = \tfrac12\sum_k \big|P(X = k) - P(Y = k)\big|", size=th.SIZE_MATH_SMALL),
            kit.prose(r"The largest gap between $P(X \in A)$ and $P(Y \in A)$ over all events $A$.",
                      size=th.SIZE_SMALL, width=4.8),
            kit.formula(rf"\text{{here: }} d_{{TV}} = {tv:.3f}", size=th.SIZE_MATH_SMALL, color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, bb, pp, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The last theme asks how good the Poisson approximation to the binomial really is. "
            "You need one number that measures the gap between two distributions. "
            "The total variation distance is half the sum of the absolute differences between the two pmfs. "
            "It has a clean meaning: it is the largest amount by which the two models can disagree about the "
            "chance of any event at all. "
            f"For a binomial with n equal to 20 and p equal to 0.2, against a Poisson with mean 4, it is "
            f"{tv:.3f}. "
            "So no probability you compute from the Poisson is off by more than about 0.06."
        ) as t:
            self.play(Create(ax), FadeIn(key), run_time=0.8)
            self.play(LaggedStart(*[GrowFromEdge(x, DOWN) for x in bb], lag_ratio=0.05),
                      LaggedStart(*[GrowFromEdge(x, DOWN) for x in pp], lag_ratio=0.05), run_time=1.4)
            t.wait_until("The total variation distance")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("It has a clean")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("For a binomial")
            self.play(Write(side[2]), run_time=0.9)

    def tv_rate(self):
        self.slide("tv-rate", "The error shrinks in proportion to p",
                   book_section="s-an-extended-example-with-code")
        k = np.arange(0, 400)
        rows, pts = [], []
        for n, p in [(20, 0.2), (200, 0.02), (2000, 0.002)]:
            tv = 0.5 * np.abs(stats.binom.pmf(k, n, p) - stats.poisson.pmf(k, n * p)).sum()
            bound = (1 - np.exp(-n * p)) * p
            rows.append([f"${n}$", f"${p}$", f"${tv:.4f}$", f"${bound:.4f}$"])
            pts.append((p, tv, bound))
        tab = kit.table(rows, header=["$n$", "$p$", r"$d_{TV}$", r"bound $(1-e^{-np})\,p$"], align="r",
                        size=th.SIZE_SMALL)
        X0, Y0 = 3.2, 3.6  # axes run in log10 units, shifted so both ranges start at 0

        def lp(p_, d_):
            return ax.c2p(np.log10(p_) + X0, np.log10(d_) + Y0)

        ax = kit.axes([0, 2.7, 0.5], [0, 3.1, 0.5], width=4.6, height=3.4, x_label=r"p", y_label=r"d_{TV}")
        labs = VGroup()
        for v in (-3, -2, -1):
            labs.add(kit.math_label(rf"10^{{{v}}}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v + X0, 0), DOWN,
                                                                                   buff=0.16))
            labs.add(kit.math_label(rf"10^{{{v}}}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(0, v + Y0), LEFT,
                                                                                   buff=0.14))
        ax.add(labs)
        dots = VGroup(*[Dot(lp(p, tv), radius=0.08, color=self.color) for p, tv, _ in pts])
        bline = Line(lp(pts[0][0], pts[0][2]), lp(pts[2][0], pts[2][2]), color=th.ORANGE, stroke_width=3)
        blab = kit.math_label(r"\text{bound}", color=th.ORANGE).next_to(bline.get_start(), LEFT, buff=0.15)
        top = VGroup(tab, VGroup(ax, dots, bline, blab)).arrange(RIGHT, buff=0.7)
        note = kit.prose(r"$np = 4$ throughout. Divide $p$ by ten, and the distance falls by ten.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=None)
        col = VGroup(top, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Keep n p equal to 4, and make p smaller. "
            "With p equal to 0.2 the distance is 0.056. "
            "With p equal to 0.02 it is 0.005. "
            "With p equal to 0.002 it is 0.0005. "
            "Each time p falls by a factor of ten, so does the distance: on log scales the points lie on a "
            "straight line of slope 1. "
            "The research pages prove a bound, one minus e to the minus n p, times p, and every distance sits "
            "below it. "
            "So the rule of thumb has a number attached: the Poisson approximation is off by at most about p."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), run_time=0.8)
            for i, frag in enumerate(["With p equal to 0.2 ", "With p equal to 0.02 ", "With p equal to 0.002"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1][:3])), FadeIn(dots[i], scale=0.5), run_time=0.6)
            t.wait_until("Each time p")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("The research pages")
            self.play(*[FadeIn(r[3]) for r in tab.cells[1:]], Create(bline), FadeIn(blab), run_time=1.0)

    # Worked example ----------------------------------------------------------

    def worked_question(self):
        self.slide("worked-question", "Worked example: ambulances at night",
                   book_section="s-an-extended-example-with-code")
        q = kit.callout(
            "example",
            r"Ambulances reach a hospital as a Poisson process at $3$ an hour. One in five carries a trauma "
            r"case, independently of the others.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        parts = kit.bullets([
            r"(a) The chance of at least $5$ ambulances in $2$ hours.",
            r"(b) The chance the $5$th ambulance arrives within $2$ hours, and its expected arrival time.",
            r"(c) No ambulance for $30$ minutes: the expected further wait.",
            r"(d) The chance of no trauma case in a $4$-hour shift.",
            r"(e) Given $4$ ambulances in an hour, the chance all came in its first half.",
        ], size=th.SIZE_SMALL, width=11.2, marker_color=self.color)
        col = VGroup(q, parts).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is a worked example that uses the Poisson process from every side. "
            "Ambulances reach a hospital as a Poisson process at 3 an hour, and one in five carries a trauma "
            "case. "
            "Part a asks for the chance of at least 5 ambulances in 2 hours. "
            "Part b asks for the chance that the fifth ambulance arrives within 2 hours, and when you expect it. "
            "Part c: there has been no ambulance for 30 minutes; how much longer do you expect to wait? "
            "Part d asks for the chance of no trauma case in a 4-hour shift. "
            "And part e: given that 4 ambulances came in an hour, what is the chance they all came in the first "
            "half? "
            "Try them before the next slide."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=0.9)
            for row, frag in zip(parts, ["Part a", "Part b", "Part c", "Part d", "And part e"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_ab(self):
        self.slide("worked-ab", "Parts a and b: one number, two views",
                   book_section="s-an-extended-example-with-code")
        val = stats.poisson.sf(4, 6)
        d = kit.Derivation([
            r"\text{(a)}\ \ N(2) \sim \text{Poisson}(6):\ P(N(2) \ge 5) &= 1 - \sum_{j=0}^{4} e^{-6}\frac{6^j}{j!}"
            rf" = {val:.3f}",
            r"\text{(b)}\ \ T_5 \sim \text{Gamma}(5, 3):\ P(T_5 \le 2) &= P(N(2) \ge 5) = " + f"{val:.3f}",
            r"\mathbb{E}[T_5] &= 5/3 \text{ hours} = 100 \text{ minutes}",
        ])
        ax = kit.axes([-0.7, 14.7, 1], [0, 0.18, 0.05], width=7.4, height=2.6, show_y_axis=False,
                      x_numbers=[0, 2, 4, 6, 8, 10, 12, 14], x_label=r"N(2)")
        ks = np.arange(0, 15)
        pk = stats.poisson.pmf(ks, 6)
        low = pmf_bars(ax, ks[:5], pk[:5], th.INK_4, opacity=0.25)
        high = pmf_bars(ax, ks[5:], pk[5:], self.color, opacity=0.45)
        col = VGroup(d, VGroup(ax, low, high)).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Part a. "
            "Two hours at 3 an hour gives a Poisson count with mean 6. "
            "The chance of at least 5 is one minus the first five Poisson probabilities, about 0.715. "
            "Part b. "
            "The fifth arrival time is a gamma with shape 5 and rate 3. "
            "By the duality, the fifth ambulance has arrived within 2 hours exactly when at least 5 have come, "
            "so the answer is 0.715 again, with no gamma integral. "
            "Its expected arrival time is the shape over the rate, five thirds of an hour, which is 100 minutes."
        ) as t:
            t.wait_until("Two hours at 3")
            self.play(Create(ax), FadeIn(low), FadeIn(high), run_time=1.0)
            t.wait_until("The chance of at least 5")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("By the duality")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Its expected")
            self.play(d.show(2), run_time=0.9)

    def worked_cde(self):
        self.slide("worked-cde", "Parts c, d, and e: memory, thinning, uniform times",
                   book_section="s-an-extended-example-with-code")
        rows = VGroup(
            kit.callout("result", r"Memorylessness: the further wait is still exponential, mean $1/3$ hour "
                                  r"$= 20$ minutes. The quiet half hour changes nothing.",
                        self.tier, title="(c) After 30 quiet minutes", width=11.8, size=th.SIZE_SMALL),
            kit.callout("result", r"Thinning: trauma cases arrive at $3 \times 0.2 = 0.6$ an hour. In $4$ hours, "
                                  r"Poisson$(2.4)$: $P(\text{none}) = e^{-2.4} = 0.091$.",
                        self.tier, title="(d) No trauma in a shift", width=11.8, size=th.SIZE_SMALL),
            kit.callout("result", r"Given the total, each time is uniform: $P(\text{all in first half}) = "
                                  r"(\tfrac12)^4 = 0.0625$.",
                        self.tier, title="(e) Four in an hour", width=11.8, size=th.SIZE_SMALL),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        self.place(rows)
        with self.narrate(
            "Part c. "
            "The gaps are exponential and memoryless, so after 30 quiet minutes the further wait is still "
            "exponential, with mean one third of an hour: 20 minutes. "
            "The quiet half hour tells you nothing about the future. "
            "Part d. "
            "Thinning makes the trauma cases a Poisson process of their own, at 0.6 an hour. "
            "Over 4 hours the count is Poisson with mean 2.4, so the chance of none is e to the minus 2.4, "
            "about 0.09. "
            "Part e. "
            "Given 4 arrivals in the hour, each one falls in the first half with chance one half, "
            "independently. "
            "So the chance that all four did is one sixteenth, about 0.06."
        ) as t:
            for row, frag in zip(rows, ["Part c", "Part d", "Part e"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=UP * 0.1), run_time=0.8)

    def checklist(self):
        self.slide("checklist", "Choosing and checking a family", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Name the experiment first: trials, draws without replacement, scattered events, or a wait.",
            r"For moments, try indicators and tail sums before summing a pmf.",
            r"For counts, compare the variance with the mean: about $1$, Poisson; above $1$, let the rate vary.",
            r"For waits, ask how the risk changes with age: flat hazard, exponential; otherwise Weibull or gamma.",
            r"Check that events arrive one at a time, and are scattered, not scheduled or clustered.",
            r"Judge an approximation by total variation; for the Poisson, the error is about $p$.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.28)
        self.place(rows)
        with self.narrate(
            "Here is the practice in six lines. "
            "Name the experiment first: independent trials, draws without replacement, scattered events, or a "
            "wait. "
            "For moments, reach for indicators and tail sums before you sum a pmf. "
            "For counts, compare the variance with the mean: a ratio near 1 suits a Poisson, and a ratio above "
            "1 says the rate varies, so try a negative binomial. "
            "For waiting times, ask how the risk changes with age: a flat hazard means exponential, and a "
            "changing one needs a Weibull or a gamma. "
            "Check that events come one at a time, and that they are scattered rather than scheduled or "
            "clustered. "
            "And judge an approximation by its total variation distance; for the Poisson, the error is about p."
        ) as t:
            for row, frag in zip(rows, ["Name the experiment", "For moments", "For counts", "For waiting",
                                        "Check that", "And judge"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
