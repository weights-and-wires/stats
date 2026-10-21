"""Chapter 11, advanced undergraduate tier: sampling distributions in use.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the MGF derivation of the
four results, the lost degree of freedom, t and F, the exponential variance
test) nor the postgraduate lecture (Cochran's theorem, the t and F densities,
noncentral power, order statistics, the skewed t statistic) covers: pivots
and exact intervals, what estimating sigma costs, what survives without
normality, dependent observations and unequal variances, and a two-sample
problem worked from summaries to a report.

Numbers (checked with numpy and scipy):

- Foundations: three samples of n = 10 from N(8, 0.6^2) (seed 1100); their
  means and standard deviations are computed in the scene.
- Lake readings 7.8, 8.4, 7.1, 8.9, 7.6, 8.2, 7.4, 8.8, 7.9, 8.1 (n = 10):
  x-bar = 8.02, s = 0.5808, s^2 = 0.3373, s/sqrt(n) = 0.1837,
  t_{9,0.025} = 2.262, t-interval 7.605 to 8.435. (n-1)s^2 = 3.036;
  chi2_{9,0.975} = 2.700, chi2_{9,0.025} = 19.023; interval for sigma^2
  0.160 to 1.124, for sigma 0.400 to 1.060.
- Coverage: 40 samples of n = 10 from N(8, 0.6^2) (seed 1103): 2 of 40
  t-intervals miss mu = 8.
- Interval for sigma as a multiple of s: n = 10, 0.688 to 1.826; n = 30,
  0.796 to 1.344; n = 100, 0.878 to 1.162; n = 1000, 0.958 to 1.046. Upper
  end first within 1.10 at n = 240 (0.918 to 1.098).
- t_{n-1,0.025}: n = 2, 12.706; 3, 4.303; 5, 2.776; 10, 2.262; 30, 2.045.
  Coverage of x-bar +- 1.96 s/sqrt(n): 0.700, 0.811, 0.878, 0.918, 0.940.
- Var(T) = nu/(nu - 2): 3, 1.667, 1.25, 1.071 for nu = 3, 5, 10, 30.
- Running mean of 2000 draws of Z/|Z'| (seed 1169): wanders between -1.8
  and 0.5, jumps to about 4.4 near draw 1600, 3.15 at the end; normal running
  mean within 0.3 after 20 draws.
- E[S]/sigma = c4: n = 2, 0.798; 3, 0.886; 5, 0.940; 10, 0.973; 30, 0.991.
  Expected width of the t-interval over the known-sigma width
  (t c4 / 1.96): 5.17, 1.95, 1.33, 1.12, 1.03.
- S^2 for n = 10, 20,000 samples (seed 1104 normal, 1105 exponential, both
  variance 1): means 0.997 and 1.007; variances 0.22 and 0.84 (theory 2/9
  = 0.222 and 2/9 + 6/10 = 0.822); 1.6% of exponential S^2 beyond 4.
  corr(x-bar, S^2): 0.01 normal, 0.70 exponential (theory 0.2/sqrt(0.1 x
  0.822) = 0.697). Scatter uses the first 300 of each. t statistics for
  the histogram: 40,000 exponential samples of n = 10 (seed 1115).
- Uniform n = 2: P(x-bar < 1/4) = 1/8, P(S^2 > 1/8) = 1/4, joint 0,
  product 1/32.
- t-test sizes, nominal 5% two-sided, 200,000 samples: uniform n = 10
  (seed 1111) 2.7% + 2.7% = 5.4%. Exponential (seeds 1112-1114): n = 10
  lower 9.6%, upper 0.4%; n = 30 lower 6.6%, upper 0.7%; n = 100 lower 4.5%,
  upper 1.3%.
- Chi-square variance test, exponential, nominal 5% two-sided (seeds
  1120-1123; 50,000 samples, 20,000 at n = 1000): 23.7%, 28.3%, 31.2%,
  32.4% at n = 10, 30, 100, 1000. Limit 2(1 - Phi(1.96 sqrt(2/(2 +
  kappa)))) = 0.327 for kappa = 6, 0.0019 for kappa = -1.2, 0.05 for 0.
- Equicorrelated, n = 20: factor sqrt((1 + 19 rho)/(1 - rho)); rho = 0.1
  gives 1.795 and size P(|t_19| > 2.093/1.795) = 0.258; rho = 0.02 gives
  0.094; rho = 0.05, 0.160; rho = 0.2, 0.403. Variance inflation
  1 + 19 x 0.1 = 2.9, effective n = 6.9.
- Behrens-Fisher, 200,000 samples: n1 = 5, sigma1 = 3, n2 = 20, sigma2 = 1
  (seed 1140) pooled 26.8%, Welch 5.4%; swapped (seed 1141) pooled 0.19%,
  Welch 4.9%; equal sigma = 1 (seed 1142) pooled 5.1%, Welch 5.7%.
- Production lines: A n = 12, mean 50.8, s 1.9; B n = 10, mean 49.1, s 2.4.
  F = 3.61/5.76 = 0.627, central 95% of F_{11,9} 0.279 to 3.912, p 0.459.
  s_p^2 = (39.71 + 51.84)/20 = 4.5775, s_p = 2.140, sqrt(1/12 + 1/10) =
  0.4282, SE 0.916, T = 1.856 on 20 df, p 0.078, t_{20,0.025} = 2.086,
  interval -0.21 to 3.61. Welch SE 0.936, T 1.815, df 17.05, p 0.087,
  interval -0.28 to 3.68. Line A sigma^2: chi2_{11,0.025} = 21.920,
  chi2_{11,0.975} = 3.816, interval 1.81 to 10.41, sigma 1.35 to 3.23.
  Line A mean interval 49.59 to 52.01.
"""

from manim import *
from scipy import stats
from scipy.special import gammaln

import kit
from kit import theme as th

# Data and checked values -------------------------------------------------------

LAKE = np.array([7.8, 8.4, 7.1, 8.9, 7.6, 8.2, 7.4, 8.8, 7.9, 8.1])
N_L = len(LAKE)
XB_L = LAKE.mean()
S_L = LAKE.std(ddof=1)
SE_L = S_L / np.sqrt(N_L)
T9 = stats.t.ppf(0.975, N_L - 1)
CI_L = (XB_L - T9 * SE_L, XB_L + T9 * SE_L)
CHI9_LO, CHI9_HI = stats.chi2.ppf([0.025, 0.975], N_L - 1)  # 2.700, 19.023
SS_L = (N_L - 1) * S_L**2
VAR_CI = (SS_L / CHI9_HI, SS_L / CHI9_LO)


def sigma_ratio(n: int) -> tuple[float, float]:
    lo, hi = stats.chi2.ppf([0.025, 0.975], n - 1)
    return float(np.sqrt((n - 1) / hi)), float(np.sqrt((n - 1) / lo))


def c4(n: int) -> float:
    return float(np.sqrt(2 / (n - 1)) * np.exp(gammaln(n / 2) - gammaln((n - 1) / 2)))


SMALL_N = [2, 3, 5, 10, 30]
TCRIT = {n: float(stats.t.ppf(0.975, n - 1)) for n in SMALL_N}
Z_COVER = {n: float(2 * stats.t.cdf(1.96, n - 1) - 1) for n in SMALL_N}
WIDTH = {n: TCRIT[n] * c4(n) / 1.96 for n in SMALL_N}

# Two production lines.
N1, M1, S1 = 12, 50.8, 1.9
N2, M2, S2 = 10, 49.1, 2.4
F_OBS = S1**2 / S2**2
F_LO, F_HI = stats.f.ppf([0.025, 0.975], N1 - 1, N2 - 1)
F_P = 2 * min(stats.f.cdf(F_OBS, N1 - 1, N2 - 1), stats.f.sf(F_OBS, N1 - 1, N2 - 1))
SP2 = ((N1 - 1) * S1**2 + (N2 - 1) * S2**2) / (N1 + N2 - 2)
SE_P = np.sqrt(SP2 * (1 / N1 + 1 / N2))
T_P = (M1 - M2) / SE_P
P_P = 2 * stats.t.sf(T_P, N1 + N2 - 2)
T20 = stats.t.ppf(0.975, N1 + N2 - 2)
CI_P = (M1 - M2 - T20 * SE_P, M1 - M2 + T20 * SE_P)
_A, _B = S1**2 / N1, S2**2 / N2
SE_W = np.sqrt(_A + _B)
DF_W = (_A + _B) ** 2 / (_A**2 / (N1 - 1) + _B**2 / (N2 - 1))
T_W = (M1 - M2) / SE_W
P_W = 2 * stats.t.sf(T_W, DF_W)
CI_W = (M1 - M2 - stats.t.ppf(0.975, DF_W) * SE_W, M1 - M2 + stats.t.ppf(0.975, DF_W) * SE_W)
CHI11_LO, CHI11_HI = stats.chi2.ppf([0.025, 0.975], N1 - 1)
VAR_A = ((N1 - 1) * S1**2 / CHI11_HI, (N1 - 1) * S1**2 / CHI11_LO)
T11 = stats.t.ppf(0.975, N1 - 1)
MEAN_A = (M1 - T11 * S1 / np.sqrt(N1), M1 + T11 * S1 / np.sqrt(N1))

# Equicorrelated samples.
N_EQ = 20
T19 = stats.t.ppf(0.975, N_EQ - 1)


def eq_factor(rho: float) -> float:
    return float(np.sqrt((1 + (N_EQ - 1) * rho) / (1 - rho)))


def eq_size(rho: float) -> float:
    return float(2 * stats.t.sf(T19 / eq_factor(rho), N_EQ - 1))


def chi_limit(kappa: float) -> float:
    return float(2 * (1 - stats.norm.cdf(1.96 * np.sqrt(2 / (2 + kappa)))))


# Simulations -------------------------------------------------------------------


def _s2_sims():
    norm = kit.rng(1104).normal(1.0, 1.0, size=(20000, 10))
    expo = kit.rng(1105).standard_exponential(size=(20000, 10))
    return norm, expo


S2_NORM, S2_EXP = _s2_sims()
V_NORM = S2_NORM.var(axis=1, ddof=1)
V_EXP = S2_EXP.var(axis=1, ddof=1)
CORR_NORM = float(np.corrcoef(S2_NORM.mean(axis=1), V_NORM)[0, 1])
CORR_EXP = float(np.corrcoef(S2_EXP.mean(axis=1), V_EXP)[0, 1])


def t_sizes(draw, n: int, seed: int, mu: float, reps: int = 200000) -> tuple[float, float]:
    x = draw(kit.rng(seed), (reps, n))
    t = (x.mean(axis=1) - mu) / (x.std(axis=1, ddof=1) / np.sqrt(n))
    c = stats.t.ppf(0.975, n - 1)
    return float(np.mean(t < -c)), float(np.mean(t > c))


UNIF_SIZE = t_sizes(lambda r, s: r.uniform(size=s), 10, 1111, 0.5)
EXP_SIZES = {n: t_sizes(lambda r, s: r.standard_exponential(size=s), n, seed, 1.0)
             for n, seed in [(10, 1112), (30, 1113), (100, 1114)]}


def chi_size(n: int, seed: int) -> float:
    reps = 20000 if n >= 1000 else 50000
    x = kit.rng(seed).standard_exponential(size=(reps, n))
    stat = (n - 1) * x.var(axis=1, ddof=1)
    lo, hi = stats.chi2.ppf([0.025, 0.975], n - 1)
    return float(np.mean((stat < lo) | (stat > hi)))


CHI_SIZES = {n: chi_size(n, seed) for n, seed in [(10, 1120), (30, 1121), (100, 1122), (1000, 1123)]}


def behrens(n1, s1, n2, s2, seed, reps=200000) -> tuple[float, float]:
    r = kit.rng(seed)
    a = r.normal(0, s1, (reps, n1))
    b = r.normal(0, s2, (reps, n2))
    va, vb = a.var(axis=1, ddof=1), b.var(axis=1, ddof=1)
    d = a.mean(axis=1) - b.mean(axis=1)
    sp2 = ((n1 - 1) * va + (n2 - 1) * vb) / (n1 + n2 - 2)
    pooled = np.mean(np.abs(d / np.sqrt(sp2 * (1 / n1 + 1 / n2))) > stats.t.ppf(0.975, n1 + n2 - 2))
    se = np.sqrt(va / n1 + vb / n2)
    df = se**4 / ((va / n1) ** 2 / (n1 - 1) + (vb / n2) ** 2 / (n2 - 1))
    welch = np.mean(np.abs(d / se) > stats.t.ppf(0.975, df))
    return float(pooled), float(welch)


BF = [behrens(5, 3, 20, 1, 1140), behrens(5, 1, 20, 3, 1141), behrens(5, 1, 20, 1, 1142)]


# Helpers -----------------------------------------------------------------------


def pct(v: float, d: int = 1) -> str:
    return f"{100 * v:.{d}f}"


def bar(ax, x: float, w: float, h: float, color, opacity: float = 0.45):
    return kit.bars(ax, [x - w / 2, x + w / 2], [h], color=color, fill_opacity=opacity)[0]


def cat_labels(ax, xs, texts, y=0.0, size=th.SIZE_LABEL):
    return VGroup(*[kit.math_label(t, size=size, color=th.INK_3).next_to(ax.c2p(x, y), DOWN, buff=0.16)
                    for x, t in zip(xs, texts)])


def y_ticks(ax, values, fmt="{:.0f}", x=None, size=th.SIZE_LABEL - 2):
    x = ax.x_range[0] if x is None else x
    return VGroup(*[kit.math_label(fmt.format(v), size=size, color=th.INK_3).next_to(ax.c2p(x, v), LEFT, buff=0.14)
                    for v in values])


def hline(ax, y: float, color=th.INK_4, x_range=None):
    lo, hi = (ax.x_range[0], ax.x_range[1]) if x_range is None else x_range
    return DashedLine(ax.c2p(lo, y), ax.c2p(hi, y), color=color, stroke_width=th.STROKE_AXIS)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sampling distributions, in use. If a statistic is computed from random data, what is the "
                "statistic's own distribution, and what can you do with it?"
            )
        )
        self.recap()
        self.statistic_varies()
        self.four_results()
        self.plan()
        # Pivots and exact intervals.
        self.pivot_idea()
        self.t_interval()
        self.coverage_sim()
        self.chi_density()
        self.variance_interval()
        self.lopsided()
        self.spread_needs_data()
        # What estimating sigma costs.
        self.t_critical()
        self.plug_in_z()
        self.t_variance()
        self.t_one_cauchy()
        self.expected_width()
        # Without normality.
        self.what_survives()
        self.unbiased_any()
        self.var_s2()
        self.mean_var_correlated()
        self.zero_not_independent()
        self.t_lopsided()
        self.t_recovers()
        self.chi_worse()
        self.kurtosis_limit()
        # Dependence and unequal variances.
        self.batch_effect()
        self.t_inflated()
        self.size_vs_rho()
        self.pooled_test()
        self.behrens_fisher()
        self.welch()
        # Worked example.
        self.lines_data()
        self.lines_spread()
        self.lines_pooled()
        self.lines_interval()
        self.lines_welch()
        self.lines_sigma()
        self.lines_report()
        self.lines_caveats()
        self.reappear()
        self.checklist()
        self.closing_slide(
            [
                r"A pivot turns a sampling distribution into an exact interval.",
                r"Estimating $\sigma$ costs most when $n$ is small; the $t$ tables price it.",
                r"$\mathbb{E}[S^2] = \sigma^2$ always; its spread and the $\chi^2$ test need normal tails.",
                r"The $t$-test recovers with $n$; the variance test never does.",
                r"Correlated data and unequal variances break the size; Welch repairs the second.",
            ],
            narration=(
                "Here is what to keep. "
                "A pivot turns a sampling distribution into an exact interval, for a mean or for a variance. "
                "Estimating σ costs you most when the sample is small, and the t tables put a price on it. "
                "The sample variance is unbiased for any population, but its spread, and every chi-square "
                "statement about it, depend on the tails being normal. "
                "The t-test for a mean recovers as the sample grows; the chi-square test for a variance never "
                "does. "
                "And correlated observations or unequal variances change the size of a test, with Welch's "
                "approximation repairing the second. "
                "The next chapter explains why so much survives in large samples, when nothing is normal."
            ),
            stepping_up=(
                r"The postgraduate lecture proves the exact results through Cochran's theorem, derives the "
                r"$t$ and $F$ densities, and computes power from noncentral distributions."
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
                  r"Derives the four results for a normal sample: $\bar X$ by moment generating functions, "
                  r"the chi-square by splitting a sum of squares, then $t$ and $F$, and shows the variance "
                  r"test failing for exponential data.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Cochran's theorem, the $t$ and $F$ densities by a change of variables, noncentral "
                  r"distributions and power, order statistics, and the skewed $t$ statistic for exponential data.")
        me = card("New in this lecture", self.color,
                  r"Using the results: exact intervals from pivots; what estimating $\sigma$ costs; what survives "
                  r"without normality; dependent data and unequal variances; a two-sample example.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture derives four results for a sample from a normal population: the sample "
            "mean by moment generating functions, the chi-square by splitting a sum of squares, then the t and F "
            "distributions. "
            "It ends by showing the chi-square variance test failing on exponential data. "
            "The postgraduate lecture proves the same results through Cochran's theorem, derives the t and F "
            "densities, and computes power from noncentral distributions. "
            "This lecture is new material. "
            "It is about using the results, and knowing when to distrust them. "
            "If chi-square, t, or F are unfamiliar, watch three slides of the undergraduate lecture first: "
            "Squared normals make a chi-square, Building the t-distribution, and The F-distribution and t "
            "squared. "
            "The next two slides rebuild the bare minimum."
        ) as t:
            t.wait_until("The undergraduate lecture derives")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture proves")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def statistic_varies(self):
        self.slide("statistic-varies", "Every sample gives its own x̄ and s",
                   book_section="s-the-exact-distribution-of-the-sample-mean")
        ax = kit.axes([6.4, 9.6, 0.4], [0, 4, 1], width=7.6, height=3.6, show_y_axis=False,
                      x_numbers=[6.4, 7.2, 8.0, 8.8, 9.6], decimals=1, x_label=r"\text{mg/L}")
        samples = kit.rng(1100).normal(8.0, 0.6, size=(3, 10))
        rows_y = [3.3, 2.2, 1.1]
        dots, ticks, tags = VGroup(), VGroup(), VGroup()
        for smp, y, c in zip(samples, rows_y, self.colors[:3]):
            dots.add(VGroup(*[Dot(ax.c2p(v, y), radius=0.07, color=c, fill_opacity=0.85) for v in smp]))
            m = smp.mean()
            ticks.add(Line(ax.c2p(m, y - 0.35), ax.c2p(m, y + 0.35), color=th.INK, stroke_width=4))
            tags.add(kit.math_label(rf"\bar x = {m:.2f},\ s = {smp.std(ddof=1):.2f}", color=c))
        truth = kit.vline(ax, 8.0, 3.85, color=th.INK_4)
        mu_t = kit.math_label(r"\mu = 8", color=th.INK_3).next_to(ax.c2p(8.0, 3.85), UP, buff=0.08)
        plot = VGroup(ax, dots, ticks, truth, mu_t)
        for tag, y in zip(tags, rows_y):
            tag.next_to(ax.c2p(9.6, y), RIGHT, buff=0.4)
        note = kit.prose(r"The sampling distribution: where $\bar X$ and $S$ land across all samples.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        group = VGroup(VGroup(plot, tags), note).arrange(DOWN, buff=0.45)
        self.place(group)
        with self.narrate(
            "Start with a fresh example. "
            "Dissolved oxygen in a lake, measured in milligrams per litre, varies from reading to reading. "
            "Suppose the readings are normal, with mean 8 and standard deviation 0.6. "
            "Take ten readings and you get one sample, with its own mean and its own standard deviation. "
            "Take ten more and both numbers change. "
            "And a third time, they change again. "
            "The sample mean and the sample standard deviation are random variables. "
            "Their distributions across all possible samples are the sampling distributions, and every result "
            "in this chapter describes one of them."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(mu_t), run_time=0.8)
            for i, frag in enumerate(["Take ten readings", "Take ten more", "And a third"]):
                t.wait_until(frag)
                self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots[i]], lag_ratio=0.08), run_time=0.9)
                self.play(Create(ticks[i]), FadeIn(tags[i]), run_time=0.5)
            t.wait_until("Their distributions")
            self.play(FadeIn(note), run_time=0.7)

    def four_results(self):
        self.slide("four-results", "What the earlier lectures proved", book_section="s-what-you-already-know")
        tab = kit.table(
            [
                [r"$\bar X$", r"$N(\mu,\ \sigma^2/n)$"],
                [r"$(n-1)S^2/\sigma^2$", r"$\chi^2_{n-1}$, independent of $\bar X$"],
                [r"$(\bar X - \mu)/(S/\sqrt n)$", r"$t_{n-1}$"],
                [r"$(S_1^2/\sigma_1^2)\,/\,(S_2^2/\sigma_2^2)$", r"$F_{n_1-1,\ n_2-1}$"],
            ],
            header=["statistic", "exact distribution"], size=th.SIZE_BODY, row_gap=0.34,
        )
        box = kit.callout("assumption", r"Independent observations from a normal population.", self.tier,
                          width=7.6, size=th.SIZE_SMALL)
        col = VGroup(tab, box).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Here are the four results the earlier lectures proved. "
            "The sample mean is normal, centred on μ, with variance σ² over n. "
            "The sum of squared deviations, divided by σ², is chi-square with n minus 1 degrees of freedom, and "
            "it is independent of the mean. "
            "Replace σ by S in the standardised mean, and you get t with n minus 1 degrees of freedom. "
            "And the ratio of two scaled sample variances from independent samples is F. "
            "All four are exact, for any sample size, under one assumption: independent observations from a "
            "normal population. "
            "This lecture puts them to work, and then tests that assumption."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["The sample mean is", "The sum of squared", "Replace σ", "And the ratio"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)
            t.wait_until("All four are exact")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    def plan(self):
        self.slide("plan", "Four questions and a worked example", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How do you turn a sampling distribution into an exact interval?",
                r"What does estimating $\sigma$ cost you?",
                r"Which results survive a non-normal population, and which do not?",
                r"What happens when observations are correlated, or variances unequal?",
                r"A worked example: two production lines, from summaries to a report.",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        self.place(rows)
        with self.narrate(
            "Four questions organise the rest of the lecture. "
            "First, how do you turn a sampling distribution into an interval that is exact? "
            "Second, what does it cost you to estimate σ instead of knowing it? "
            "Third, which results survive when the population is not normal, and which fail? "
            "Fourth, what happens when the observations are correlated, or when two groups have different "
            "variances? "
            "A worked example at the end compares two production lines, from summary numbers to a report."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, what", "Third, which", "Fourth, what",
                                        "A worked example"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Pivots ---------------------------------------------------------------

    def pivot_idea(self):
        self.slide("pivot-idea", "A pivot has a distribution free of unknowns",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        box = kit.callout(
            "definition",
            r"A \textbf{pivot} is a function of the data and the parameter whose distribution involves no "
            r"unknown parameter.",
            self.tier, width=6.0, size=th.SIZE_SMALL,
        )
        ex = VGroup(
            kit.formula(r"\frac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45)
        left = VGroup(box, ex).arrange(DOWN, buff=0.5)
        ax = kit.axes([-4, 4, 1], [0, 0.42, 0.1], width=5.2, height=3.0, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        dens = kit.density(ax, lambda v: stats.t.pdf(v, 9), color=self.color, fill_opacity=0.0)
        mid = kit.tail(ax, dens.curve, -T9, T9, color=self.color, opacity=0.25)
        lab = kit.math_label(r"95\%", color=self.color).move_to(ax.c2p(0, 0.15))
        cuts = VGroup(kit.vline(ax, -T9, stats.t.pdf(T9, 9) + 0.08, color=th.INK_3),
                      kit.vline(ax, T9, stats.t.pdf(T9, 9) + 0.08, color=th.INK_3))
        ctag = VGroup(
            kit.math_label(r"-2.262", color=th.INK_3).next_to(ax.c2p(-T9, stats.t.pdf(T9, 9) + 0.08), UP, buff=0.08),
            kit.math_label(r"2.262", color=th.INK_3).next_to(ax.c2p(T9, stats.t.pdf(T9, 9) + 0.08), UP, buff=0.08),
        )
        cap = kit.math_label(r"t_9", color=self.color).next_to(ax.c2p(1.6, 0.3), RIGHT, buff=0)
        right = VGroup(ax, dens, mid, lab, cuts, ctag, cap)
        group = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "The first question is how to use these results. "
            "The key is a pivot: a function of the data and the parameter whose distribution involves nothing "
            "you do not know. "
            "The standardised mean with S in the denominator is one. "
            "Its distribution, t with n minus 1 degrees of freedom, is the same whatever μ and σ are. "
            "The scaled sample variance is another, with a chi-square distribution free of σ. "
            "Because the distribution is known, you can say where the pivot falls 95 percent of the time. "
            "For ten observations, t with 9 degrees of freedom lies between minus 2.262 and 2.262 with that "
            "probability."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The standardised mean")
            self.play(Write(ex[0]), run_time=1.0)
            t.wait_until("The scaled sample variance")
            self.play(Write(ex[1]), run_time=1.0)
            t.wait_until("Because the distribution")
            self.play(Create(ax), Create(dens.curve), FadeIn(cap), run_time=1.0)
            t.wait_until("For ten observations")
            self.play(FadeIn(mid), FadeIn(lab), Create(cuts), FadeIn(ctag), run_time=1.0)

    def t_interval(self):
        self.slide("t-interval", "Solving the pivot for μ gives the t-interval",
                   book_section="s-the-t-distribution")
        d = kit.Derivation([
            r"0.95 &= P\!\left(-t_{n-1,0.025} \le \frac{\bar X - \mu}{S/\sqrt n} \le t_{n-1,0.025}\right)",
            r"&= P\!\left(\bar X - t_{n-1,0.025}\frac{S}{\sqrt n} \le \mu \le \bar X + t_{n-1,0.025}\frac{S}{\sqrt n}\right)",
        ], size=th.SIZE_MATH_SMALL)
        data = kit.prose(r"Lake readings: $7.8,\ 8.4,\ 7.1,\ 8.9,\ 7.6,\ 8.2,\ 7.4,\ 8.8,\ 7.9,\ 8.1$",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        nums = kit.prose(
            rf"$\bar x = {XB_L:.2f}$, $s = {S_L:.3f}$, $s/\sqrt{{10}} = {SE_L:.3f}$, $t_{{9,0.025}} = {T9:.3f}$",
            size=th.SIZE_SMALL, width=None)
        res = kit.formula(rf"{XB_L:.2f} \pm {T9:.3f} \times {SE_L:.3f} = ({CI_L[0]:.2f},\ {CI_L[1]:.2f})",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        col = VGroup(d, data, nums, res).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Write the 95 percent statement for the pivot. "
            "The event inside the probability can be rearranged, one inequality at a time, so that μ sits alone "
            "in the middle. "
            "Nothing about the probability changes, because it is the same event. "
            "The ends are x̄ minus and plus the t critical value times S over root n. "
            "Here are ten actual readings from the lake. "
            "Their mean is 8.02, and their standard deviation is 0.581. "
            "The standard error is 0.184, and the critical value for 9 degrees of freedom is 2.262. "
            "The interval runs from 7.60 to 8.44 milligrams per litre."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("The event inside")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Here are ten")
            self.play(FadeIn(data), run_time=0.7)
            t.wait_until("Their mean")
            self.play(FadeIn(nums), run_time=0.7)
            t.wait_until("The interval runs")
            self.play(Write(res), run_time=1.0)

    def coverage_sim(self):
        self.slide("coverage-sim", "The 95% belongs to the procedure", book_section="s-the-t-distribution")
        x = kit.rng(1103).normal(8.0, 0.6, size=(40, 10))
        m = x.mean(axis=1)
        h = T9 * x.std(axis=1, ddof=1) / np.sqrt(10)
        miss = (m - h > 8) | (m + h < 8)
        ax = kit.axes([7.0, 9.0, 0.25], [0, 41, 10], width=7.0, height=4.4, show_y_axis=False,
                      x_numbers=[7.0, 7.5, 8.0, 8.5, 9.0], decimals=1, x_label=r"\mu")
        segs = VGroup(*[
            Line(ax.c2p(max(7.0, m[i] - h[i]), i + 1), ax.c2p(min(9.0, m[i] + h[i]), i + 1),
                 color=th.BAD if miss[i] else self.color, stroke_width=4 if miss[i] else 3)
            for i in range(40)
        ])
        centres = VGroup(*[Dot(ax.c2p(m[i], i + 1), radius=0.035,
                               color=th.BAD if miss[i] else self.color) for i in range(40)])
        truth = Line(ax.c2p(8.0, 0), ax.c2p(8.0, 41), color=th.INK, stroke_width=2.5)
        plot = VGroup(ax, segs, centres, truth)
        side = VGroup(
            kit.prose(r"$40$ samples of $n = 10$ from $N(8,\ 0.6^2)$.", size=th.SIZE_SMALL, width=4.0),
            kit.prose(rf"${int(miss.sum())}$ of $40$ intervals miss $\mu = 8$.", size=th.SIZE_SMALL, width=4.0,
                      color=th.BAD),
            kit.prose(r"Any one interval either contains $\mu$ or does not.", size=th.SIZE_SMALL, width=4.0,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "What does 95 percent mean here? "
            "Simulate it. "
            "Draw forty samples of ten readings from the lake model, where you know μ is 8, and build the "
            "t-interval from each. "
            "Each interval has its own centre and its own width, because both x̄ and S vary. "
            "Two of the forty miss the true value, close to the one in twenty you would expect. "
            "The 95 percent is a property of the recipe, over repeated samples. "
            "Any one interval, such as 7.60 to 8.44, either contains μ or it does not. "
            "The confidence intervals chapter builds this idea in full."
        ) as t:
            self.play(Create(ax), Create(truth), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Draw forty")
            self.play(LaggedStart(*[AnimationGroup(Create(s), FadeIn(c)) for s, c in zip(segs, centres)],
                                  lag_ratio=0.12), run_time=t.until("Two of the forty") - 0.2)
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Any one interval")
            self.play(FadeIn(side[2]), run_time=0.6)

    def chi_density(self):
        self.slide("chi-density", "The chi-square density from one squared normal",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        d = kit.Derivation([
            r"P(Z^2 \le v) &= P(-\sqrt v \le Z \le \sqrt v) = 2\Phi(\sqrt v) - 1",
            r"f_{Z^2}(v) &= 2\phi(\sqrt v)\cdot\frac{1}{2\sqrt v} = \frac{v^{-1/2}e^{-v/2}}{\sqrt{2\pi}}",
            r"f_{\chi^2_k}(v) &= \frac{v^{k/2-1}e^{-v/2}}{2^{k/2}\,\Gamma(k/2)}",
        ], size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 20, 5], [0, 0.5, 0.1], width=4.8, height=3.2, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20], x_label="v")
        curves = VGroup()
        tags = VGroup()
        for k, c, xy in [(1, self.colors[1], (1.2, 0.42)), (3, self.colors[2], (3.6, 0.27)),
                         (9, self.color, (12.0, 0.12))]:
            lo = 0.35 if k == 1 else 0.0
            dens = kit.density(ax, lambda v, k=k: min(stats.chi2.pdf(v, k), 0.5), x_range=[lo, 20], color=c,
                               fill_opacity=0.0)
            curves.add(dens.curve)
            tags.add(kit.math_label(rf"k = {k}", color=c).next_to(ax.c2p(*xy), RIGHT, buff=0.08))
        right = VGroup(ax, curves, tags)
        group = VGroup(d, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The variance pivot needs chi-square probabilities, so here is where its density comes from. "
            "Start with one squared standard normal. "
            "Z² is at most v exactly when Z lies between minus root v and root v. "
            "Differentiate with the chain rule, and you get the density of one squared normal: a Gamma density "
            "with shape one half. "
            "Moment generating functions then show that a sum of k independent squares is Gamma with shape k "
            "over 2. "
            "Each square has mean 1 and variance 2, because the fourth moment of a standard normal is 3. "
            "So chi-square with k degrees of freedom has mean k and variance 2k, and it is skewed to the right."
        ) as t:
            t.wait_until("Z² is at most")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Differentiate")
            self.play(d.show(1), Create(ax), Create(curves[0]), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Moment generating")
            self.play(d.show(2), Create(curves[1:]), FadeIn(tags[1:]), run_time=1.2)

    def variance_interval(self):
        self.slide("variance-interval", "Solving the chi-square pivot for σ²",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        ax = kit.axes([0, 28, 4], [0, 0.11, 0.02], width=5.6, height=3.0, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20, 24, 28], x_label=r"\chi^2_9")
        dens = kit.density(ax, lambda v: stats.chi2.pdf(v, 9), x_range=[0, 28], color=self.color, fill_opacity=0.08)
        lt = kit.tail(ax, dens.curve, 0, CHI9_LO, color=th.BAD)
        rt = kit.tail(ax, dens.curve, CHI9_HI, 28, color=th.BAD)
        tl = VGroup(
            kit.math_label(rf"{CHI9_LO:.2f}", color=th.BAD).next_to(ax.c2p(CHI9_LO, 0.03), UP, buff=0.08),
            kit.math_label(rf"{CHI9_HI:.2f}", color=th.BAD).next_to(ax.c2p(CHI9_HI, 0.025), UP, buff=0.08),
        )
        cap = kit.math_label(r"2.5\% \text{ in each tail}", color=th.BAD).next_to(ax.c2p(18, 0.09), RIGHT, buff=0)
        plot = VGroup(ax, dens, lt, rt, tl, cap)
        d = kit.Derivation([
            r"\chi^2_{9,0.975} &\le \frac{9S^2}{\sigma^2} \le \chi^2_{9,0.025}",
            r"\frac{9S^2}{\chi^2_{9,0.025}} &\le \sigma^2 \le \frac{9S^2}{\chi^2_{9,0.975}}",
        ], size=th.SIZE_MATH_SMALL)
        res = kit.formula(rf"\frac{{{SS_L:.3f}}}{{{CHI9_HI:.2f}}} = {VAR_CI[0]:.3f}"
                          rf"\quad\text{{to}}\quad \frac{{{SS_L:.3f}}}{{{CHI9_LO:.2f}}} = {VAR_CI[1]:.3f}",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        right = VGroup(d, res).arrange(DOWN, buff=0.5)
        group = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The same recipe works for the variance. "
            "Nine times S² over σ² is chi-square with 9 degrees of freedom. "
            "Cut 2.5 percent from each tail: the lower cut is 2.70 and the upper cut is 19.02. "
            "In this book's notation the subscript names the upper-tail area, so 19.02 is chi-square 9 at 0.025. "
            "Solve the two inequalities for σ². "
            "Dividing by the pivot flips the order, so the large critical value gives the lower end. "
            "For the lake, nine times s² is 3.036. "
            "The interval for σ² runs from 0.160 to 1.124."
        ) as t:
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), run_time=1.0)
            t.wait_until("Cut 2.5")
            self.play(FadeIn(lt), FadeIn(rt), FadeIn(tl), FadeIn(cap), run_time=0.9)
            t.wait_until("In this book")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Solve the two")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("For the lake")
            self.play(Write(res), run_time=1.0)

    def lopsided(self):
        self.slide("lopsided", "The variance interval is lopsided",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        rows = VGroup()
        specs = [
            (r"\sigma^2", "s^2", S_L**2, VAR_CI, [0, 0.25, 0.5, 0.75, 1.0, 1.25]),
            (r"\sigma", "s", S_L, (np.sqrt(VAR_CI[0]), np.sqrt(VAR_CI[1])), [0, 0.25, 0.5, 0.75, 1.0, 1.25]),
        ]
        for name, est_name, est, (lo, hi), ticks in specs:
            ax = kit.axes([0, 1.3, 0.25], [0, 1, 1], width=8.6, height=0.6, show_y_axis=False,
                          x_numbers=ticks, decimals=2)
            seg = Line(ax.c2p(lo, 0.5), ax.c2p(hi, 0.5), color=self.color, stroke_width=7)
            ends = VGroup(kit.math_label(f"{lo:.2f}", color=self.color).next_to(ax.c2p(lo, 0.5), LEFT, buff=0.15),
                          kit.math_label(f"{hi:.2f}", color=self.color).next_to(ax.c2p(hi, 0.5), RIGHT, buff=0.15))
            dot = Dot(ax.c2p(est, 0.5), radius=0.1, color=th.ORANGE)
            et = kit.math_label(rf"{est_name} = {est:.3f}", color=th.ORANGE)
            et.next_to(dot, UP, buff=0.18)
            nm = kit.math_label(name, size=th.SIZE_SMALL, color=th.INK).next_to(ax, LEFT, buff=0.4)
            rows.add(VGroup(nm, ax, seg, ends, dot, et))
        rows.arrange(DOWN, buff=0.9, aligned_edge=RIGHT)
        note = kit.prose(r"The chi-square is skewed right, so the interval reaches much further above the "
                         r"estimate than below it.", size=th.SIZE_SMALL, width=10.0, color=th.INK_3)
        col = VGroup(rows, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Look at where the estimate sits. "
            "The sample variance is 0.337. "
            "The interval reaches about 0.18 below it, and about 0.79 above. "
            "That is not an error. "
            "The chi-square distribution is skewed to the right, so a sample variance well below the truth is "
            "more likely than one far above it, and the interval allows for that. "
            "Take square roots of the ends for σ itself: from 0.40 to 1.06, around an estimate of 0.58. "
            "A symmetric interval of the form estimate plus or minus a margin would be wrong here."
        ) as t:
            r0, r1 = rows
            self.play(FadeIn(r0[0]), Create(r0[1]), run_time=0.7)
            t.wait_until("The sample variance")
            self.play(FadeIn(r0[4], scale=0.5), FadeIn(r0[5]), run_time=0.6)
            t.wait_until("The interval reaches")
            self.play(Create(r0[2]), FadeIn(r0[3]), run_time=0.9)
            t.wait_until("The chi-square distribution")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Take square roots")
            self.play(FadeIn(r1[0]), Create(r1[1]), FadeIn(r1[4], scale=0.5), FadeIn(r1[5]), run_time=0.7)
            self.play(Create(r1[2]), FadeIn(r1[3]), run_time=0.9)

    def spread_needs_data(self):
        self.slide("spread-needs-data", "A spread needs far more data than a mean",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        ns = [10, 30, 100, 1000]
        ax = kit.axes([0.5, 2.0, 0.25], [0, 4.6, 1], width=7.6, height=3.8, show_y_axis=False,
                      x_numbers=[0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0], decimals=2,
                      x_label=r"\sigma / s")
        one = kit.vline(ax, 1.0, 4.5, color=th.INK_4)
        segs, tags, names = VGroup(), VGroup(), VGroup()
        for i, n in enumerate(ns):
            y = 4 - i
            lo, hi = sigma_ratio(n)
            segs.add(Line(ax.c2p(lo, y), ax.c2p(hi, y), color=self.color, stroke_width=7))
            tags.add(kit.math_label(f"{lo:.2f} \\text{{ to }} {hi:.2f}", color=self.color)
                     .next_to(ax.c2p(hi, y), RIGHT, buff=0.15))
            names.add(kit.math_label(rf"n = {n}", color=th.INK_2).next_to(ax.c2p(0.5, y), LEFT, buff=0.3))
        plot = VGroup(ax, one, segs, tags, names)
        side = VGroup(
            kit.prose(r"$95\%$ interval for $\sigma$, as a multiple of $s$.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(r"Within about $10\%$ either side needs $n \approx 240$.", size=th.SIZE_SMALL, width=3.6,
                      color=self.color),
            kit.prose(r"Relative precision of $s$ grows like $\sqrt{2(n-1)}$.", size=th.SIZE_SMALL, width=3.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "How much data does a spread need? "
            "Express the interval for σ as a multiple of the sample value s. "
            "With ten observations it runs from about 0.69 to 1.83 times s. "
            "With thirty, from 0.80 to 1.34. "
            "With a hundred, from 0.88 to 1.16, and even a thousand leaves about 4 percent either side. "
            "To pin σ within about ten percent, you need about 240 observations. "
            "The reason is that the chi-square with n minus 1 degrees of freedom has a standard deviation of "
            "the square root of 2 times n minus 1, so the relative precision of s grows slowly. "
            "A sample that pins down a mean well can say much less about a spread."
        ) as t:
            self.play(Create(ax), Create(one), FadeIn(side[0]), run_time=0.8)
            for i, frag in enumerate(["With ten", "With thirty", "With a hundred"]):
                t.wait_until(frag)
                self.play(FadeIn(names[i]), Create(segs[i]), FadeIn(tags[i]), run_time=0.7)
            self.play(FadeIn(names[3]), Create(segs[3]), FadeIn(tags[3]), run_time=0.7)
            t.wait_until("To pin σ")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The reason is")
            self.play(FadeIn(side[2]), run_time=0.6)

    # What estimating sigma costs ---------------------------------------------

    def t_critical(self):
        self.slide("t-critical", "Small samples pay in the critical value", book_section="s-the-t-distribution")
        ax = kit.axes([0, 31, 5], [0, 13, 2], width=8.0, height=4.0, x_numbers=[0, 5, 10, 15, 20, 25, 30],
                      y_numbers=[0, 2, 4, 6, 8, 10, 12], x_label="n")
        ns = np.arange(2, 31)
        dots = VGroup(*[Dot(ax.c2p(n, stats.t.ppf(0.975, n - 1)), radius=0.06, color=self.color) for n in ns])
        z = hline(ax, 1.96, color=th.ORANGE)
        zt = kit.math_label(r"z_{0.025} = 1.96", color=th.ORANGE).next_to(ax.c2p(31, 1.96), DOWN, buff=0.1)
        zt.align_to(ax.c2p(31, 0), RIGHT)
        tags = VGroup()
        for n, dirn in [(2, RIGHT), (3, RIGHT), (5, UR), (10, UP)]:
            tags.add(kit.math_label(rf"{TCRIT[n]:.2f}", color=self.color)
                     .next_to(ax.c2p(n, TCRIT[n]), dirn, buff=0.12))
        lab = kit.math_label(r"t_{n-1,\,0.025}", color=self.color).next_to(ax.c2p(14, 5.5), RIGHT, buff=0)
        plot = VGroup(ax, dots, z, zt, tags, lab)
        self.place(plot)
        with self.narrate(
            "The second question is what it costs to estimate σ. "
            "The most visible cost is the critical value. "
            "Plot the t critical value for a two-sided 95 percent interval against the sample size. "
            "With two observations it is 12.71. "
            "With three it is 4.30, and with five, 2.78. "
            "By ten it is 2.26, and by thirty it is close to the normal value of 1.96. "
            "The extra width is the price of not knowing σ, and you pay most of it in very small samples."
        ) as t:
            self.play(Create(ax), FadeIn(lab), run_time=0.8)
            t.wait_until("Plot the t")
            self.play(Create(z), FadeIn(zt), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.06), run_time=1.6)
            t.wait_until("With two")
            self.play(FadeIn(tags[0]), run_time=0.5)
            t.wait_until("With three")
            self.play(FadeIn(tags[1]), FadeIn(tags[2]), run_time=0.5)
            t.wait_until("By ten")
            self.play(FadeIn(tags[3]), run_time=0.5)

    def plug_in_z(self):
        self.slide("plug-in-z", "Using 1.96 with s undercovers", book_section="s-the-t-distribution")
        ax = kit.axes([0, 6, 1], [0, 100, 20], width=7.4, height=3.8, y_numbers=[0, 20, 40, 60, 80, 100])
        bars = VGroup(*[bar(ax, i + 1, 0.6, 100 * Z_COVER[n], self.color) for i, n in enumerate(SMALL_N)])
        vals = VGroup(*[kit.math_label(rf"{pct(Z_COVER[n], 0)}\%", color=self.color)
                        .next_to(ax.c2p(i + 1, 100 * Z_COVER[n]), UP, buff=0.08) for i, n in enumerate(SMALL_N)])
        names = cat_labels(ax, range(1, 6), [rf"n = {n}" for n in SMALL_N])
        target = hline(ax, 95, color=th.BAD)
        tt = kit.math_label(r"95\%", color=th.BAD).next_to(ax.c2p(6, 95), RIGHT, buff=0.1)
        ylab = kit.label("actual coverage, %", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.25)
        ylab.align_to(ax, LEFT)
        plot = VGroup(ax, bars, vals, names, target, tt, ylab)
        side = kit.formula(r"\bar x \pm 1.96\,\frac{s}{\sqrt n}", size=th.SIZE_MATH_SMALL)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        with self.narrate(
            "A common shortcut ignores that price: it plugs s into the known-σ interval and keeps 1.96. "
            "How often does that interval catch μ? "
            "The probability is exact, because the pivot is t. "
            "With two observations it catches μ only 70 percent of the time. "
            "With five, 88 percent. "
            "With ten, 92 percent, and with thirty, 94 percent. "
            "So the shortcut is harmless for large samples and badly overconfident for small ones."
        ) as t:
            self.play(Write(side), Create(ax), FadeIn(names), FadeIn(ylab), run_time=1.0)
            t.wait_until("How often")
            self.play(Create(target), FadeIn(tt), run_time=0.6)
            t.wait_until("With two")
            self.play(FadeIn(bars[0]), FadeIn(vals[0]), run_time=0.6)
            t.wait_until("With five")
            self.play(FadeIn(bars[1:3]), FadeIn(vals[1:3]), run_time=0.6)
            t.wait_until("With ten")
            self.play(FadeIn(bars[3:]), FadeIn(vals[3:]), run_time=0.6)

    def t_variance(self):
        self.slide("t-variance", "The variance of t is ν/(ν − 2)",
                   book_section="s-moments-of-the-t-distribution-and-why-one-degree-of-freedom-is-cauchy")
        d = kit.Derivation([
            r"\operatorname{Var}(T) &= \mathbb{E}[Z^2]\;\nu\,\mathbb{E}\!\left[1/V\right]",
            r"\mathbb{E}[1/V] &= \int_0^\infty \frac{v^{\nu/2-2}e^{-v/2}}{2^{\nu/2}\Gamma(\nu/2)}\,dv = \frac{1}{\nu-2}",
            r"\operatorname{Var}(T) &= \frac{\nu}{\nu - 2}, \qquad \nu > 2",
        ], size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [[rf"${nu}$", rf"${nu / (nu - 2):.2f}$"] for nu in (3, 5, 10, 30)],
            header=[r"$\nu$", r"$\operatorname{Var}(T)$"], align="r", size=th.SIZE_SMALL,
        )
        note = kit.prose(r"$\mathbb{E}|T|^r < \infty$ only for $r < \nu$.", size=th.SIZE_SMALL, width=None,
                         color=th.INK_3)
        right = VGroup(tab, note).arrange(DOWN, buff=0.45)
        group = VGroup(d, right).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "The heavier tails can be measured. "
            "Write T as Z over the root of V over its degrees of freedom, with Z and V independent. "
            "Independence splits the second moment into the mean of Z², which is 1, times the degrees of "
            "freedom times the mean of one over V. "
            "That last mean is a Gamma integral, and it comes out as one over the degrees of freedom minus 2. "
            "So the variance of t is its degrees of freedom divided by that number minus 2. "
            "With 5 degrees of freedom it is 1.67, with 10 it is 1.25, and with 30 about 1.07. "
            "The tails decay like a power, so only moments below the degrees of freedom exist."
        ) as t:
            t.wait_until("Independence splits")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("That last mean")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the variance")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("With 5 degrees")
            self.play(FadeIn(tab), run_time=0.8)
            t.wait_until("The tails decay")
            self.play(FadeIn(note), run_time=0.6)

    def t_one_cauchy(self):
        self.slide("t-one-cauchy", "With one degree of freedom, t is Cauchy",
                   book_section="s-moments-of-the-t-distribution-and-why-one-degree-of-freedom-is-cauchy")
        r = kit.rng(1169)
        z, zp, w = r.standard_normal(2000), r.standard_normal(2000), r.standard_normal(2000)
        k = np.arange(1, 2001)
        rm_c = np.cumsum(z / np.abs(zp)) / k
        rm_n = np.cumsum(w) / k
        off = 5.0
        ax = kit.axes([0, 2000, 500], [0, 10, 1], width=7.0, height=3.8, x_numbers=[0, 500, 1000, 1500, 2000],
                      x_label=r"\text{draws}")
        ax.y_axis.set_opacity(0)
        edge = Line(ax.c2p(0, 0), ax.c2p(0, 10), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        ticks = VGroup(*[kit.math_label(f"{v:d}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                         .next_to(ax.c2p(0, v + off), LEFT, buff=0.14) for v in (-4, -2, 0, 2, 4)])
        zero = DashedLine(ax.c2p(0, off), ax.c2p(2000, off), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)

        def path(vals, color):
            pts = [ax.c2p(i + 1, float(np.clip(v, -4.9, 4.9)) + off) for i, v in enumerate(vals) if i % 2 == 0]
            return VMobject(color=color, stroke_width=3).set_points_as_corners(pts)

        pn = path(rm_n, self.colors[1])
        pc = path(rm_c, self.color)
        leg = kit.legend([(r"\text{running mean of } t_1", self.color),
                          (r"\text{running mean of } N(0,1)", self.colors[1])])
        leg.next_to(ax.c2p(80, 9.8), DR, buff=0)
        plot = VGroup(ax, edge, ticks, zero, pn, pc, leg)
        side = VGroup(
            kit.formula(r"T = \frac{Z}{|Z'|} \overset{d}{=} \frac{Z}{Z'}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"A ratio of independent normals: standard Cauchy, with no mean.", size=th.SIZE_SMALL,
                      width=4.6),
            kit.prose(r"Hence $t_{1,0.025} = 12.706$ for a sample of two.", size=th.SIZE_SMALL, width=4.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "At the extreme, with one degree of freedom, V is the square of a second standard normal. "
            "So T is Z divided by the absolute value of an independent normal. "
            "By symmetry that has the same distribution as a ratio of two independent standard normals, which is "
            "the standard Cauchy distribution. "
            "It has no mean at all. "
            "Watch what that does to an average. "
            "The running mean of normal draws settles on zero within a few dozen draws. "
            "The running mean of t with one degree of freedom wanders, and late in the run a single huge draw "
            "throws it above 4. "
            "This is the distribution behind a t-interval from two observations, and why its critical value is "
            "12.7."
        ) as t:
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("By symmetry")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Watch what")
            self.play(Create(ax), Create(edge), FadeIn(ticks), Create(zero), FadeIn(leg), run_time=0.8)
            t.wait_until("The running mean of normal")
            self.play(Create(pn), run_time=1.6)
            t.wait_until("The running mean of t")
            self.play(Create(pc), run_time=t.until("This is the distribution") - 0.2)
            self.play(FadeIn(side[2]), run_time=0.6)

    def expected_width(self):
        self.slide("expected-width", "S underestimates σ, and the interval is still wider",
                   book_section="s-moments-of-the-t-distribution-and-why-one-degree-of-freedom-is-cauchy")
        f = kit.formula(r"\mathbb{E}[S] = c_4(n)\,\sigma < \sigma", size=th.SIZE_MATH_SMALL)
        fnote = kit.prose(r"Unbiased $S^2$ does not give unbiased $S$: the square root is concave.",
                          size=th.SIZE_SMALL, width=None, color=th.INK_3)
        top = VGroup(f, fnote).arrange(DOWN, buff=0.25)
        tab = kit.table(
            [
                [r"$t_{n-1,0.025}$"] + [rf"${TCRIT[n]:.2f}$" for n in SMALL_N],
                [r"$\mathbb{E}[S]/\sigma$"] + [rf"${c4(n):.3f}$" for n in SMALL_N],
                [r"expected width, vs known $\sigma$"] + [rf"${WIDTH[n]:.2f}$" for n in SMALL_N],
            ],
            header=[r"$n$"] + [rf"${n}$" for n in SMALL_N], align=["l", "r", "r", "r", "r", "r"],
            size=th.SIZE_SMALL,
        )
        col = VGroup(top, tab).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "There is a second, quieter cost. "
            "The sample variance is unbiased for σ², but its square root is not unbiased for σ. "
            "The square root is a concave function, so S falls short of σ on average. "
            "With two observations the average of S is 0.80 times σ; with ten, 0.97 times. "
            "Multiply that by the t critical value, and compare with the known-σ interval. "
            "With two observations the t-interval is on average 5.2 times as wide. "
            "With five it is a third wider, and with thirty only 3 percent wider. "
            "So the short answer to what estimating σ costs is: a lot below ten observations, and little above "
            "thirty."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("The square root is")
            self.play(FadeIn(fnote), run_time=0.6)
            t.wait_until("With two observations the average")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Multiply that")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("With two observations the t-interval")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("So the short answer")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[3][1:3]))), run_time=0.6)

    # Without normality -------------------------------------------------------

    def what_survives(self):
        self.slide("what-survives", "What needs normality, and what does not",
                   book_section="s-what-normality-buys-assumption-by-assumption")

        def column(head, color, items):
            h = kit.label(head, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD)
            b = kit.bullets(items, size=th.SIZE_SMALL, width=5.2, marker_color=color, buff=0.3)
            return VGroup(h, b).arrange(DOWN, buff=0.35, aligned_edge=LEFT)

        left = column("Any population with finite variance", th.GOOD, [
            r"$\mathbb{E}[\bar X] = \mu$",
            r"$\operatorname{Var}(\bar X) = \sigma^2/n$",
            r"$\mathbb{E}[S^2] = \sigma^2$",
        ])
        right = column("Normal population only", th.BAD, [
            r"$\bar X$ exactly normal",
            r"$\bar X$ and $S^2$ independent",
            r"$(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$; $\operatorname{Var}(S^2) = 2\sigma^4/(n-1)$",
            r"$T \sim t_{n-1}$ and the $F$ ratio exact",
        ])
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "The third question is what happens without a normal population. "
            "Sort the results into two groups. "
            "Three facts need only independent observations and a finite variance: the mean of x̄ is μ, its "
            "variance is σ² over n, and the mean of S² is σ². "
            "Everything else on the chapter's list needs normality: the exact normal shape of x̄, its "
            "independence from S², the chi-square law and the variance of S², and the exact t and F. "
            "The next slides test each item on the right with a skewed population, and measure how far it fails."
        ) as t:
            t.wait_until("Three facts")
            self.play(FadeIn(left[0]), *kit.build(left[1]), run_time=1.0)
            t.wait_until("Everything else")
            self.play(FadeIn(right[0]), *kit.build(right[1]), run_time=1.0)

    def unbiased_any(self):
        self.slide("unbiased-any", "E[S²] = σ² for any population",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        d = kit.Derivation([
            r"\sum_{i=1}^n (X_i - \bar X)^2 &= \sum_{i=1}^n (X_i - \mu)^2 - n(\bar X - \mu)^2",
            r"\mathbb{E}\Big[\sum_{i=1}^n (X_i - \bar X)^2\Big] &= n\sigma^2 - n\cdot\frac{\sigma^2}{n} = (n-1)\sigma^2",
            r"\mathbb{E}[S^2] &= \sigma^2",
        ], size=th.SIZE_MATH_SMALL)
        ax = kit.axes([0, 4, 1], [0, 1.2, 0.2], width=4.6, height=2.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4], x_label="S^2")
        edges = np.linspace(0, 4, 33)
        hist = kit.RunningHistogram(ax, edges, color=self.colors[1], fill_opacity=0.4)
        mean_l = kit.vline(ax, V_EXP.mean(), 1.1, color=th.INK)
        mean_t = kit.math_label(rf"\text{{average}} = {V_EXP.mean():.2f}", color=th.INK)
        mean_t.next_to(ax.c2p(V_EXP.mean(), 1.1), RIGHT, buff=0.1)
        cap = kit.prose(r"$20{,}000$ exponential samples, $n = 10$, $\sigma^2 = 1$.", size=th.SIZE_LABEL,
                        width=None, color=th.INK_3)
        right = VGroup(VGroup(ax, hist.bars, mean_l, mean_t), cap).arrange(DOWN, buff=0.3)
        group = VGroup(d, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Start on the left, with the fact that survives. "
            "Add and subtract μ inside each squared deviation, and the sum splits into the squared deviations "
            "from μ, minus n times the squared error of the mean. "
            "Take expectations. "
            "The first piece has mean n σ², and the second has mean σ², because x̄ has variance σ² over n. "
            "The difference is n minus 1 times σ², so S² has mean σ². "
            "No step used normality. "
            "Check it on a skewed population: twenty thousand exponential samples of ten, with variance 1. "
            "The histogram of S² is very skewed, but its average is 1.01, within simulation error of 1."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Take expectations")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The difference")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Check it")
            self.play(Create(ax), FadeIn(cap), run_time=0.7)
            for c in np.array_split(V_EXP, 5):
                hist.add(c[c < 4])
                self.play(hist.update(), run_time=0.35)
            t.wait_until("The histogram of S²")
            self.play(Create(mean_l), FadeIn(mean_t), run_time=0.7)

    def var_s2(self):
        self.slide("var-s2", "The spread of S² depends on the tails",
                   book_section="s-the-chi-square-family-from-a-single-squared-normal")
        ax = kit.axes([0, 4, 1], [0, 1.25, 0.25], width=7.0, height=3.8, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4], x_label="S^2")
        edges = np.linspace(0, 4, 41)
        h_exp = kit.bars(ax, edges, np.histogram(V_EXP, bins=edges)[0] / (len(V_EXP) * np.diff(edges)),
                         color=self.colors[1], fill_opacity=0.35)
        h_norm = kit.bars(ax, edges, np.histogram(V_NORM, bins=edges)[0] / (len(V_NORM) * np.diff(edges)),
                          color=self.color, fill_opacity=0.35)
        theory = kit.density(ax, lambda v: 9 * stats.chi2.pdf(9 * v, 9), x_range=[0.01, 4], color=th.INK,
                             fill_opacity=0.0)
        theory.curve.set_stroke(width=2.5)
        leg = kit.legend([(r"\text{normal population}", self.color), (r"\text{exponential population}", self.colors[1]),
                          (r"\sigma^2\chi^2_9/9", th.INK)])
        leg.next_to(ax.c2p(2.1, 1.2), DR, buff=0)
        plot = VGroup(ax, h_norm, h_exp, theory, leg)
        side = VGroup(
            kit.formula(r"\operatorname{Var}(S^2) = \sigma^4\Big(\frac{2}{n-1} + \frac{\kappa}{n}\Big)",
                        size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\kappa$: excess kurtosis; $0$ for the normal, $6$ for the exponential.",
                      size=th.SIZE_SMALL, width=4.2, color=th.INK_3),
            kit.prose(rf"$n = 10$: $0.22$ normal, $0.82$ exponential (simulated ${V_NORM.var():.2f}$ and "
                      rf"${V_EXP.var():.2f}$).", size=th.SIZE_SMALL, width=4.2),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The mean of S² survives, but its spread does not. "
            "Here are twenty thousand sample variances from a normal population with variance 1. "
            "They follow the scaled chi-square curve, as the theory says. "
            "Here are the exponential ones, with the same variance. "
            "They pile up lower and stretch much further right. "
            "The general formula for the variance of S² has a second term, the excess kurtosis divided by n. "
            "Kurtosis measures how heavy the tails are, and it is 6 for an exponential. "
            "With ten observations the variance of S² is 0.22 for the normal and 0.82 for the exponential, "
            "nearly four times as large."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Here are twenty")
            self.play(FadeIn(h_norm), FadeIn(leg[0]), run_time=0.8)
            t.wait_until("They follow")
            self.play(Create(theory.curve), FadeIn(leg[2]), run_time=0.9)
            t.wait_until("Here are the exponential")
            self.play(FadeIn(h_exp), FadeIn(leg[1]), run_time=0.8)
            t.wait_until("The general formula")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Kurtosis measures")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("With ten observations")
            self.play(FadeIn(side[2]), run_time=0.6)

    def mean_var_correlated(self):
        self.slide("mean-var-correlated", "Skewness ties S² to x̄",
                   book_section="s-what-normality-buys-assumption-by-assumption")
        panels = VGroup()
        for data, v, color, name, r in [(S2_NORM, V_NORM, self.color, "normal", CORR_NORM),
                                        (S2_EXP, V_EXP, self.colors[1], "exponential", CORR_EXP)]:
            ax = kit.axes([0, 2, 0.5], [0, 4, 1], width=4.0, height=3.2, x_numbers=[0, 1, 2],
                          y_numbers=[0, 2, 4], x_label=r"\bar x", y_label="s^2")
            m = data.mean(axis=1)[:300]
            vv = np.clip(v[:300], 0, 3.98)
            keep = (m > 0) & (m < 2)
            pts = kit.scatter(ax, m[keep], vv[keep], color=color, radius=0.035, opacity=0.6)
            head = kit.label(name, size=th.SIZE_LABEL, color=color, weight=SEMIBOLD).next_to(ax, UP, buff=0.45)
            rt = kit.math_label(rf"r = {r:.2f}", color=color).next_to(ax.c2p(2, 4), DL, buff=0.1)
            panels.add(VGroup(ax, pts, head, rt))
        panels.arrange(RIGHT, buff=0.9)
        side = VGroup(
            kit.formula(r"\operatorname{Cov}(\bar X, S^2) = \frac{\mu_3}{n}", size=th.SIZE_MATH_SMALL),
            kit.prose(r"$\mu_3 = \mathbb{E}[(X-\mu)^3]$: $0$ if symmetric, $2$ for the exponential.",
                      size=th.SIZE_SMALL, width=3.4, color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(panels, side).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "Next, independence of x̄ and S². "
            "Plot each sample's variance against its mean. "
            "For the normal samples the cloud has no tilt, and the correlation is zero. "
            "For the exponential samples it tilts up sharply: the correlation is about 0.7. "
            "A sample that happens to include a large value gets a large mean and a large spread together. "
            "A short calculation gives the covariance as the third central moment divided by n. "
            "Any skewed population makes x̄ and S² correlated, and so dependent."
        ) as t:
            t.wait_until("Plot each")
            self.play(Create(panels[0][0]), Create(panels[1][0]), FadeIn(panels[0][2]), FadeIn(panels[1][2]),
                      run_time=0.8)
            t.wait_until("For the normal")
            self.play(LaggedStart(*[FadeIn(p) for p in panels[0][1]], lag_ratio=0.005), run_time=1.0)
            self.play(FadeIn(panels[0][3]), run_time=0.4)
            t.wait_until("For the exponential")
            self.play(LaggedStart(*[FadeIn(p) for p in panels[1][1]], lag_ratio=0.005), run_time=1.0)
            self.play(FadeIn(panels[1][3]), run_time=0.4)
            t.wait_until("A short calculation")
            self.play(Write(side[0]), FadeIn(side[1]), run_time=1.0)

    def zero_not_independent(self):
        self.slide("zero-not-independent", "Zero correlation is not independence",
                   book_section="s-counterexamples-at-each-condition")
        ax = kit.axes([0, 1, 0.25], [0, 1, 0.25], width=4.2, height=4.2, x_numbers=[0, 0.5, 1],
                      y_numbers=[0.5, 1], decimals=1, x_label="x_1", y_label="x_2")
        square = Polygon(ax.c2p(0, 0), ax.c2p(1, 0), ax.c2p(1, 1), ax.c2p(0, 1), color=th.RULE_STRONG,
                         stroke_width=1.5)
        low = Polygon(ax.c2p(0, 0), ax.c2p(0.5, 0), ax.c2p(0, 0.5), color=th.ORANGE, fill_color=th.ORANGE,
                      fill_opacity=0.4, stroke_width=2)
        far = VGroup(
            Polygon(ax.c2p(0, 0.5), ax.c2p(0, 1), ax.c2p(0.5, 1), color=th.TEAL, fill_color=th.TEAL,
                    fill_opacity=0.4, stroke_width=2),
            Polygon(ax.c2p(0.5, 0), ax.c2p(1, 0), ax.c2p(1, 0.5), color=th.TEAL, fill_color=th.TEAL,
                    fill_opacity=0.4, stroke_width=2),
        )
        plot = VGroup(ax, square, low, far)
        side = VGroup(
            kit.prose(r"Uniform on $(0,1)$, $n = 2$: symmetric, so $\operatorname{Cov}(\bar X, S^2) = 0$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"$\bar X < 1/4$: probability $1/8$.", size=th.SIZE_SMALL, width=5.4, color=th.ORANGE),
            kit.prose(r"$S^2 > 1/8$, that is $|x_1 - x_2| > 1/2$: probability $1/4$.", size=th.SIZE_SMALL,
                      width=5.4, color=th.TEAL),
            kit.prose(r"Both at once: probability $0$, not $1/32$.", size=th.SIZE_SMALL, width=5.4, color=th.BAD),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        with self.narrate(
            "For a symmetric population the covariance is zero. "
            "Does that make x̄ and S² independent? "
            "No, and two uniform observations show why. "
            "Each pair of readings is a point in the unit square. "
            "The mean is below a quarter only in the orange corner, which has probability one eighth. "
            "The variance is above one eighth when the two readings are more than a half apart: the two teal "
            "corners, with probability one quarter. "
            "The regions never meet. "
            "Independence would need the joint probability to be one thirty-second; it is zero. "
            "Only the normal family makes the mean and the variance independent."
        ) as t:
            t.wait_until("Each pair")
            self.play(Create(ax), Create(square), FadeIn(side[0]), run_time=0.8)
            t.wait_until("The mean is below")
            self.play(FadeIn(low), FadeIn(side[1]), run_time=0.8)
            t.wait_until("The variance is above")
            self.play(FadeIn(far), FadeIn(side[2]), run_time=0.8)
            t.wait_until("Independence would")
            self.play(FadeIn(side[3]), run_time=0.6)

    def t_lopsided(self):
        self.slide("t-lopsided", "Why the t-test fails on one side",
                   book_section="s-what-normality-buys-assumption-by-assumption")
        x = kit.rng(1115).standard_exponential(size=(300, 10))
        err = x.mean(axis=1) - 1.0
        sd = x.std(axis=1, ddof=1)
        out_lo = err < -T9 * sd / np.sqrt(10)
        out_hi = err > T9 * sd / np.sqrt(10)
        ok = ~(out_lo | out_hi)
        ax = kit.axes([0, 2.5, 0.5], [-1, 1.5, 0.5], width=7.0, height=3.9, x_numbers=[0, 0.5, 1, 1.5, 2, 2.5],
                      y_numbers=[-1, -0.5, 0, 0.5, 1, 1.5], decimals=1, x_label="s", y_label=r"\bar x - \mu")
        up = ax.plot(lambda v: T9 * v / np.sqrt(10), x_range=[0, 2.5, 0.05], color=th.INK_3,
                     stroke_width=th.STROKE_CURVE)
        dn = ax.plot(lambda v: -T9 * v / np.sqrt(10), x_range=[0, 2.5, 0.05], color=th.INK_3,
                     stroke_width=th.STROKE_CURVE)
        zero = hline(ax, 0, color=th.INK_4)
        pts_ok = kit.scatter(ax, sd[ok], err[ok], color=self.colors[1], radius=0.04, opacity=0.6)
        pts_bad = kit.scatter(ax, sd[~ok], err[~ok], color=th.BAD, radius=0.05, opacity=0.9)
        lo, hi = EXP_SIZES[10]
        cone = kit.math_label(r"|\bar x - \mu| = t_{9,0.025}\, s/\sqrt{10}", color=th.INK_3)
        cone.next_to(ax.c2p(1.25, -0.4), RIGHT, buff=0.05)
        plot = VGroup(ax, up, dn, zero, pts_ok, pts_bad, cone)
        side = VGroup(
            kit.prose(r"$300$ exponential samples, $n = 10$. Points outside the lines are rejected.",
                      size=th.SIZE_SMALL, width=4.0),
            kit.prose(rf"Below: ${int(out_lo.sum())}$ of $300$. Above: ${int(out_hi.sum())}$.", size=th.SIZE_SMALL,
                      width=4.0, color=th.BAD),
            kit.prose(rf"In $200{{,}}000$ samples: ${pct(lo)}\%$ below, ${pct(hi)}\%$ above, against $2.5\%$ each.",
                      size=th.SIZE_SMALL, width=4.0, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The postgraduate lecture measured how the t-test fails on exponential data. "
            "Here is the mechanism, using the correlation you just saw. "
            "Each dot is one sample of ten, with its standard deviation across and its error in the mean up. "
            "The lines mark where the test rejects: the error is more than the t value times s over root ten. "
            "The lines widen with s. "
            "Samples with a low mean usually contain no large values, so their s is small, and the lines are "
            "narrow there. "
            "Many of those dots fall below the lower line. "
            "A large positive error needs a large value, which also makes s large, so the upper line is rarely "
            "crossed. "
            "Over two hundred thousand samples, 9.6 percent fall below and 0.4 percent above, where t promises "
            "2.5 each."
        ) as t:
            self.play(Create(ax), Create(zero), run_time=0.8)
            t.wait_until("Each dot")
            self.play(LaggedStart(*[FadeIn(p) for p in pts_ok], lag_ratio=0.005),
                      LaggedStart(*[FadeIn(p) for p in pts_bad], lag_ratio=0.02), FadeIn(side[0]), run_time=1.5)
            t.wait_until("The lines mark")
            self.play(Create(up), Create(dn), FadeIn(cone), run_time=0.9)
            t.wait_until("Many of those")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Over two hundred")
            self.play(FadeIn(side[2]), run_time=0.6)

    def t_recovers(self):
        self.slide("t-recovers", "The t-test recovers as n grows",
                   book_section="s-what-normality-buys-assumption-by-assumption")
        ns = [10, 30, 100]
        ax = kit.axes([0, 3.6, 1], [0, 10, 2], width=7.0, height=3.6, y_numbers=[0, 2, 4, 6, 8, 10])
        lows = VGroup(*[bar(ax, i + 0.82, 0.32, 100 * EXP_SIZES[n][0], self.colors[1]) for i, n in enumerate(ns)])
        highs = VGroup(*[bar(ax, i + 1.18, 0.32, 100 * EXP_SIZES[n][1], self.color) for i, n in enumerate(ns)])
        vals = VGroup()
        for i, n in enumerate(ns):
            vals.add(kit.math_label(pct(EXP_SIZES[n][0]), color=self.colors[1])
                     .next_to(ax.c2p(i + 0.82, 100 * EXP_SIZES[n][0]), UP, buff=0.06))
            vals.add(kit.math_label(pct(EXP_SIZES[n][1]), color=self.color)
                     .next_to(ax.c2p(i + 1.18, 100 * EXP_SIZES[n][1]), UP, buff=0.06))
        names = cat_labels(ax, [1, 2, 3], [rf"n = {n}" for n in ns])
        goal = hline(ax, 2.5, color=th.INK_3)
        gt = kit.math_label(r"2.5\%", color=th.INK_3).next_to(ax.c2p(3.6, 2.5), RIGHT, buff=0.1)
        ylab = kit.label("rejections in each tail, %", size=th.SIZE_LABEL, color=th.INK_3)
        ylab.next_to(ax, UP, buff=0.25).align_to(ax, LEFT)
        leg = kit.legend([(r"\text{lower tail}", self.colors[1]), (r"\text{upper tail}", self.color)])
        leg.next_to(ax.c2p(2.4, 10), DR, buff=0)
        plot = VGroup(ax, lows, highs, vals, names, goal, gt, ylab, leg)
        side = VGroup(
            kit.prose(r"Exponential population, nominal $5\%$ two-sided test.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(rf"Uniform, $n = 10$: ${pct(sum(UNIF_SIZE))}\%$ in all, split evenly.", size=th.SIZE_SMALL,
                      width=3.6, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The postgraduate lecture showed this failure at one sample size. "
            "Here is what happens as the sample grows. "
            "At ten observations the lower tail rejects 9.6 percent of the time and the upper tail 0.4 percent. "
            "At thirty, 6.6 and 0.7 percent. "
            "At a hundred, 4.5 and 1.3 percent, both moving towards the target of 2.5. "
            "The t-test for a mean recovers, slowly for a skewed population, because x̄ becomes nearly normal "
            "and S settles near σ. "
            "For a symmetric, light-tailed population it is close from the start: uniform samples of ten "
            "reject 5.4 percent of the time, evenly split."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(ylab), Create(goal), FadeIn(gt), FadeIn(leg),
                      FadeIn(side[0]), run_time=1.0)
            for i, frag in enumerate(["At ten", "At thirty", "At a hundred"]):
                t.wait_until(frag)
                self.play(GrowFromEdge(lows[i], DOWN), GrowFromEdge(highs[i], DOWN), FadeIn(vals[2 * i]),
                          FadeIn(vals[2 * i + 1]), run_time=0.7)
            t.wait_until("For a symmetric")
            self.play(FadeIn(side[1]), run_time=0.6)

    def chi_worse(self):
        self.slide("chi-worse", "The variance test gets worse with more data",
                   book_section="s-what-normality-buys-assumption-by-assumption")
        ns = [10, 30, 100, 1000]
        ax = kit.axes([0, 4.8, 1], [0, 40, 10], width=7.4, height=3.8, y_numbers=[0, 10, 20, 30, 40])
        bars = VGroup(*[bar(ax, i + 1, 0.55, 100 * CHI_SIZES[n], th.BAD, opacity=0.4) for i, n in enumerate(ns)])
        vals = VGroup(*[kit.math_label(rf"{pct(CHI_SIZES[n])}\%", color=th.BAD)
                        .next_to(ax.c2p(i + 1, 100 * CHI_SIZES[n]), UP, buff=0.08) for i, n in enumerate(ns)])
        names = cat_labels(ax, [1, 2, 3, 4], [rf"n = {n}" for n in ns])
        nominal = hline(ax, 5, color=self.color)
        nt = kit.math_label(r"5\%", color=self.color).next_to(ax.c2p(4.8, 5), RIGHT, buff=0.1)
        limit = hline(ax, 100 * chi_limit(6), color=th.INK_3)
        lt = kit.math_label(rf"{pct(chi_limit(6))}\%", color=th.INK_3).next_to(ax.c2p(4.8, 100 * chi_limit(6)),
                                                                              RIGHT, buff=0.1)
        ylab = kit.label("actual size, %", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.25)
        ylab.align_to(ax, LEFT)
        plot = VGroup(ax, bars, vals, names, nominal, nt, limit, lt, ylab)
        side = VGroup(
            kit.prose(r"Exponential data, two-sided $\chi^2$ test of the true $\sigma^2$ at nominal $5\%$.",
                      size=th.SIZE_SMALL, width=3.8),
            kit.prose(r"Normal data, $n = 30$: $5.0\%$.", size=th.SIZE_SMALL, width=3.8, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The chi-square test for a variance behaves in the opposite way. "
            "The undergraduate lecture showed its upper tail misbehaving at ten observations. "
            "Here is the full two-sided test of the true variance, at a nominal 5 percent, for exponential data. "
            "At ten observations it rejects 23.7 percent of the time. "
            "At thirty, 28.3 percent. "
            "At a hundred, 31.2 percent, and at a thousand, 32.4 percent. "
            "More data makes it worse, and the size settles near 32.7 percent, not 5. "
            "With normal data the same test is on target."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(ylab), Create(nominal), FadeIn(nt), FadeIn(side[0]),
                      run_time=1.0)
            for i, frag in enumerate(["At ten", "At thirty", "At a hundred"]):
                t.wait_until(frag)
                self.play(GrowFromEdge(bars[i], DOWN), FadeIn(vals[i]), run_time=0.6)
            self.play(GrowFromEdge(bars[3], DOWN), FadeIn(vals[3]), run_time=0.6)
            t.wait_until("More data")
            self.play(Create(limit), FadeIn(lt), run_time=0.7)
            t.wait_until("With normal data")
            self.play(FadeIn(side[1]), run_time=0.6)

    def kurtosis_limit(self):
        self.slide("kurtosis-limit", "The test keeps using the wrong variance",
                   book_section="s-what-normality-buys-assumption-by-assumption")
        f1 = kit.formula(r"\operatorname{Var}\!\Big(\tfrac{(n-1)S^2}{\sigma^2}\Big) \approx (n-1)(2+\kappa)"
                         r"\quad\text{not}\quad 2(n-1)", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"\text{size} \to 2\Big(1 - \Phi\big(1.96\sqrt{2/(2+\kappa)}\big)\Big)",
                         size=th.SIZE_MATH_SMALL)
        top = VGroup(f1, f2).arrange(DOWN, buff=0.35)
        ax = kit.axes([-2, 10, 2], [0, 50, 10], width=7.0, height=2.9, x_numbers=[-2, 0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 25, 50], x_label=r"\kappa")
        curve = ax.plot(lambda k: 100 * chi_limit(k), x_range=[-1.5, 10, 0.05], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        marks = VGroup()
        for k, name, d, lift in [(-1.2, "uniform", UL, 0.0), (0, "normal", UL, 0.5), (6, "exponential", UL, 0.0)]:
            p = Dot(ax.c2p(k, 100 * chi_limit(k)), radius=0.08, color=th.ORANGE)
            v = chi_limit(k)
            txt = kit.math_label(rf"\text{{{name}}}\ {pct(v)}\%", color=th.ORANGE)
            txt.next_to(p, d, buff=0.1).shift(UP * lift)
            marks.add(VGroup(p, txt))
        plot = VGroup(ax, curve, marks)
        col = VGroup(top, plot).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Why does more data not help? "
            "The scaled sample variance has a true variance close to n minus 1 times two plus kappa, where kappa "
            "is the excess kurtosis. "
            "The chi-square test assumes the variance is two times n minus 1, which is right only when kappa is "
            "zero. "
            "As the sample grows, the statistic becomes nearly normal, but with the wrong spread, and the test "
            "never corrects it. "
            "The limiting size depends only on kappa. "
            "For a normal population it is 5 percent. "
            "For the exponential, with kappa equal to 6, it is about 33 percent. "
            "For a uniform population, with light tails, it is 0.2 percent: the test almost never rejects, so it "
            "has almost no power. "
            "The F-test for two variances leans on normality in the same way."
        ) as t:
            self.play(Write(f1), run_time=1.2)
            t.wait_until("As the sample grows")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("The limiting size")
            self.play(Create(ax), Create(curve), run_time=1.2)
            t.wait_until("For a normal population")
            self.play(FadeIn(marks[1]), run_time=0.5)
            t.wait_until("For the exponential")
            self.play(FadeIn(marks[2]), run_time=0.5)
            t.wait_until("For a uniform")
            self.play(FadeIn(marks[0]), run_time=0.5)

    # Dependence and unequal variances ------------------------------------------

    def batch_effect(self):
        self.slide("batch-effect", "A shared batch effect correlates the sample",
                   book_section="s-counterexamples-at-each-condition")
        k = 8
        cell = 0.42
        grid = VGroup()
        for i in range(k):
            for j in range(k):
                sq = Square(side_length=cell, stroke_color=th.CANVAS, stroke_width=1.5,
                            fill_color=self.color if i == j else th.ORANGE,
                            fill_opacity=0.85 if i == j else 0.3)
                sq.move_to([j * cell, -i * cell, 0])
                grid.add(sq)
        gl = VGroup(kit.math_label(r"\sigma^2 \text{ on the diagonal}", color=self.color),
                    kit.math_label(r"\rho\sigma^2 \text{ everywhere else}", color=th.ORANGE)
                    ).arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        left = VGroup(grid, gl).arrange(DOWN, buff=0.35)
        d = kit.Derivation([
            r"\operatorname{Var}(\bar X) &= \frac{1}{n^2}\Big(n\sigma^2 + n(n-1)\rho\sigma^2\Big) "
            r"= \frac{\sigma^2}{n}\big(1 + (n-1)\rho\big)",
            r"\mathbb{E}[S^2] &= \frac{n\sigma^2 - n\operatorname{Var}(\bar X)}{n-1} = \sigma^2(1-\rho)",
        ], size=th.SIZE_MATH_SMALL)
        ex = kit.prose(r"$n = 20$, $\rho = 0.1$: $\operatorname{Var}(\bar X)$ is $2.9$ times $\sigma^2/n$, "
                       r"as if $n$ were $6.9$.", size=th.SIZE_SMALL, width=7.0, color=self.color)
        right = VGroup(d, ex).arrange(DOWN, buff=0.5)
        group = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "The fourth question is about the other assumption, independence. "
            "Suppose every observation in a sample shares one random batch effect: the same reagent lot, the same "
            "operator, the same day. "
            "Then every pair of observations has the same correlation, rho. "
            "The covariance matrix has σ² on the diagonal and rho σ² everywhere else. "
            "The variance of the mean adds all those terms: n variances, and n times n minus 1 covariances. "
            "It comes out as σ² over n, times one plus n minus 1 times rho. "
            "Meanwhile the sample variance shrinks: its mean is σ² times one minus rho. "
            "With twenty observations and a correlation of 0.1, the mean varies 2.9 times as much as the "
            "formula says, as though you had about 7 independent observations."
        ) as t:
            t.wait_until("The covariance matrix")
            self.play(LaggedStart(*[FadeIn(s) for s in grid], lag_ratio=0.01), FadeIn(gl), run_time=1.2)
            t.wait_until("The variance of the mean")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Meanwhile")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("With twenty")
            self.play(FadeIn(ex), run_time=0.7)

    def t_inflated(self):
        self.slide("t-inflated", "Correlation stretches the t statistic",
                   book_section="s-counterexamples-at-each-condition")
        c = eq_factor(0.1)
        f = kit.formula(r"\frac{\sqrt n(\bar X - \mu)}{S} \sim \sqrt{\frac{1 + (n-1)\rho}{1-\rho}}\; t_{n-1}",
                        size=th.SIZE_MATH_SMALL)
        ax = kit.axes([-7, 7, 1], [0, 0.42, 0.1], width=8.0, height=3.0, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4, 6], x_label="T")
        base = kit.density(ax, lambda v: stats.t.pdf(v, 19), color=self.color, fill_opacity=0.0)
        wide = kit.density(ax, lambda v: stats.t.pdf(v / c, 19) / c, color=th.ORANGE, fill_opacity=0.0)
        lt = kit.tail(ax, wide.curve, -7, -T19, color=th.BAD)
        rt = kit.tail(ax, wide.curve, T19, 7, color=th.BAD)
        cuts = VGroup(kit.vline(ax, -T19, 0.27, color=th.BAD), kit.vline(ax, T19, 0.27, color=th.BAD))
        ct = kit.math_label(r"\pm 2.093", color=th.BAD).next_to(ax.c2p(T19, 0.27), RIGHT, buff=0.1)
        leg = kit.legend([(r"t_{19}", self.color), (rf"{c:.3f}\,t_{{19}}\ (\rho = 0.1)", th.ORANGE)])
        leg.next_to(ax.c2p(-7, 0.42), DR, buff=0)
        size = kit.prose(rf"Actual size of the nominal $5\%$ test: ${pct(eq_size(0.1))}\%$.", size=th.SIZE_SMALL,
                         width=None, color=th.BAD)
        col = VGroup(f, VGroup(ax, base, wide, lt, rt, cuts, ct, leg), size).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Put the two effects together in the t statistic. "
            "The numerator is too variable and the denominator too small. "
            "For a normal sample with this correlation, the t statistic is exactly a t variable stretched by a "
            "fixed factor. "
            "With twenty observations and a correlation of 0.1, the factor is about 1.8. "
            "The test still uses the t cut-offs of plus and minus 2.093. "
            "The stretched curve puts a quarter of its probability beyond them: the actual size is 25.8 percent, "
            "five times the nominal level."
        ) as t:
            t.wait_until("For a normal sample")
            self.play(Write(f), run_time=1.2)
            t.wait_until("With twenty")
            self.play(Create(ax), Create(base.curve), Create(wide.curve), FadeIn(leg), run_time=1.2)
            t.wait_until("The test still")
            self.play(Create(cuts), FadeIn(ct), run_time=0.7)
            t.wait_until("The stretched curve")
            self.play(FadeIn(lt), FadeIn(rt), FadeIn(size), run_time=0.8)

    def size_vs_rho(self):
        self.slide("size-vs-rho", "A correlation too small to see", book_section="s-counterexamples-at-each-condition")
        ax = kit.axes([0, 0.3, 0.05], [0, 55, 10], width=8.0, height=3.9,
                      y_numbers=[0, 10, 20, 30, 40, 50], x_label=r"\rho")
        ax.add(VGroup(*[kit.math_label(f"{v:.1f}", size=th.SIZE_LABEL - 2, color=th.INK_3)
                        .next_to(ax.c2p(v, 0), DOWN, buff=0.16) for v in (0, 0.1, 0.2, 0.3)]))
        ax.x_title.shift(DOWN * 0.4)
        curve = ax.plot(lambda r: 100 * eq_size(r), x_range=[0, 0.3, 0.003], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        nominal = hline(ax, 5, color=th.INK_4)
        marks = VGroup()
        for rho, d in [(0.02, RIGHT), (0.1, RIGHT), (0.2, DR)]:
            p = Dot(ax.c2p(rho, 100 * eq_size(rho)), radius=0.08, color=th.ORANGE)
            t_ = kit.math_label(rf"\rho = {rho:g}:\ {pct(eq_size(rho))}\%", color=th.ORANGE).next_to(p, d, buff=0.12)
            marks.add(VGroup(p, t_))
        ylab = kit.label("actual size, %   (n = 20, nominal 5%)", size=th.SIZE_LABEL, color=th.INK_3)
        ylab.next_to(ax, UP, buff=0.25).align_to(ax, LEFT)
        plot = VGroup(ax, curve, nominal, marks, ylab)
        self.place(plot)
        with self.narrate(
            "Here is the size as a function of the correlation, for twenty observations. "
            "At zero correlation it is 5 percent. "
            "A correlation of 0.02, invisible in any scatter plot, already raises it to 9.4 percent. "
            "At 0.1 it is 25.8 percent, and at 0.2 it is 40 percent. "
            "And unlike the skewness problem, this does not improve with more data. "
            "The variance factor grows with n, so a larger correlated sample is worse. "
            "No check of normality will warn you: the sample can be perfectly normal. "
            "What protects you is the design: randomise, and spread observations across batches."
        ) as t:
            self.play(Create(ax), FadeIn(ylab), Create(nominal), run_time=0.8)
            t.wait_until("At zero")
            self.play(Create(curve), run_time=1.4)
            t.wait_until("A correlation of 0.02")
            self.play(FadeIn(marks[0]), run_time=0.5)
            t.wait_until("At 0.1")
            self.play(FadeIn(marks[1]), FadeIn(marks[2]), run_time=0.6)

    def pooled_test(self):
        self.slide("pooled-test", "The pooled two-sample t", book_section="s-an-extended-example-comparing-two-production-lines")
        d = kit.Derivation([
            r"S_p^2 &= \frac{(n_1-1)S_1^2 + (n_2-1)S_2^2}{n_1+n_2-2}",
            r"\frac{(n_1+n_2-2)S_p^2}{\sigma^2} &\sim \chi^2_{n_1-1} + \chi^2_{n_2-1} = \chi^2_{n_1+n_2-2}",
            r"T &= \frac{\bar X_1 - \bar X_2 - (\mu_1 - \mu_2)}{S_p\sqrt{1/n_1 + 1/n_2}} \sim t_{n_1+n_2-2}",
        ], size=th.SIZE_MATH_SMALL)
        box = kit.callout("assumption", r"Both groups normal, independent, and with the \textbf{same} $\sigma^2$.",
                          self.tier, width=8.0, size=th.SIZE_SMALL)
        col = VGroup(d, box).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Unequal variances are the last failure, and they arise when you compare two groups. "
            "The standard tool is the pooled two-sample t. "
            "If both groups share one variance, the best estimate of it averages the two sample variances, "
            "weighted by their degrees of freedom. "
            "Degrees of freedom add across independent samples, so the scaled pooled variance is chi-square with "
            "n one plus n two minus 2 degrees of freedom. "
            "The difference in means is normal and independent of it, so the statistic is exactly t. "
            "Everything rests on that shared variance."
        ) as t:
            t.wait_until("If both groups")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Degrees of freedom add")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The difference in means")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Everything rests")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.7)

    def behrens_fisher(self):
        self.slide("behrens-fisher", "Unequal variances break the pooled test",
                   book_section="s-counterexamples-at-each-condition")
        ax = kit.axes([0, 3.6, 1], [0, 30, 5], width=7.2, height=3.8, y_numbers=[0, 10, 20, 30])
        pooled = VGroup(*[bar(ax, i + 0.82, 0.32, 100 * BF[i][0], th.BAD, 0.4) for i in range(3)])
        welch = VGroup(*[bar(ax, i + 1.18, 0.32, 100 * BF[i][1], self.color, 0.45) for i in range(3)])
        vals = VGroup()
        for i in range(3):
            vals.add(kit.math_label(pct(BF[i][0]), color=th.BAD).next_to(ax.c2p(i + 0.82, 100 * BF[i][0]), UP,
                                                                         buff=0.06))
            vals.add(kit.math_label(pct(BF[i][1]), color=self.color).next_to(ax.c2p(i + 1.18, 100 * BF[i][1]), UP,
                                                                             buff=0.06))
        names = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=th.INK_3, width=1.7)
                         .next_to(ax.c2p(i + 1, 0), DOWN, buff=0.16) for i, s in enumerate([
                             r"small group noisy", r"large group noisy", r"equal spreads"])])
        nominal = hline(ax, 5, color=th.INK_3)
        nt = kit.math_label(r"5\%", color=th.INK_3).next_to(ax.c2p(3.6, 5), RIGHT, buff=0.1)
        leg = kit.legend([(r"\text{pooled } t", th.BAD), (r"\text{Welch}", self.color)])
        leg.next_to(ax.c2p(2.3, 30), DR, buff=0)
        ylab = kit.label("actual size, %", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax, UP, buff=0.25)
        ylab.align_to(ax, LEFT)
        plot = VGroup(ax, pooled, welch, vals, names, nominal, nt, leg, ylab)
        side = VGroup(
            kit.prose(r"$n_1 = 5$, $n_2 = 20$, normal data, equal means.", size=th.SIZE_SMALL, width=3.6),
            kit.prose(r"Noisy group: $\sigma = 3$; the other: $\sigma = 1$.", size=th.SIZE_SMALL, width=3.6,
                      color=th.INK_3),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Break that assumption and see. "
            "Take five observations in one group and twenty in the other, both normal, with equal means. "
            "Give the small group a standard deviation of 3 and the large group 1. "
            "The pooled test rejects 26.8 percent of the time. "
            "The pooled variance is dominated by the large, quiet group, so it badly underestimates the noise in "
            "the small group's mean. "
            "Swap the spreads, and the pooled test rejects only 0.2 percent of the time: it overestimates the "
            "noise instead. "
            "With equal spreads it is on target. "
            "Welch's test, on the right of each pair, stays near 5 percent in all three cases. "
            "With unequal variances no exact pivot exists; this is the Behrens-Fisher problem."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(ylab), Create(nominal), FadeIn(nt), FadeIn(leg),
                      FadeIn(side), run_time=1.0)
            t.wait_until("The pooled test rejects 26")
            self.play(GrowFromEdge(pooled[0], DOWN), FadeIn(vals[0]), run_time=0.6)
            t.wait_until("Swap the spreads")
            self.play(GrowFromEdge(pooled[1], DOWN), FadeIn(vals[2]), run_time=0.6)
            t.wait_until("With equal spreads")
            self.play(GrowFromEdge(pooled[2], DOWN), FadeIn(vals[4]), run_time=0.6)
            t.wait_until("Welch's test")
            self.play(*[GrowFromEdge(w, DOWN) for w in welch], FadeIn(vals[1]), FadeIn(vals[3]), FadeIn(vals[5]),
                      run_time=0.8)

    def welch(self):
        self.slide("welch", "Welch's approximation", book_section="s-an-extended-example-comparing-two-production-lines")
        d = kit.Derivation([
            r"\operatorname{SE} &= \sqrt{\frac{S_1^2}{n_1} + \frac{S_2^2}{n_2}}",
            r"\nu_W &= \frac{\big(S_1^2/n_1 + S_2^2/n_2\big)^2}{\dfrac{(S_1^2/n_1)^2}{n_1-1} + \dfrac{(S_2^2/n_2)^2}{n_2-1}}",
        ], size=th.SIZE_MATH_SMALL)
        notes = kit.bullets([
            r"Each group's variance estimates its own mean's noise.",
            r"$\nu_W$ matches the spread of the estimated $\operatorname{SE}^2$ to a scaled chi-square.",
            r"An approximation, not an exact result; it costs little when spreads are equal.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Welch's fix has two parts. "
            "First, estimate the standard error of the difference from each group's own variance, with no "
            "pooling. "
            "Then the statistic is no longer exactly t. "
            "The Welch-Satterthwaite formula picks the degrees of freedom so that a scaled chi-square has the "
            "same mean and variance as the estimated squared standard error. "
            "Refer the statistic to t with that many degrees of freedom, usually not a whole number. "
            "It is an approximation, but a good one, and when the spreads are equal it loses very little against "
            "the pooled test."
        ) as t:
            t.wait_until("First, estimate")
            self.play(d.show(0), FadeIn(notes[0], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("The Welch-Satterthwaite")
            self.play(d.show(1), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("It is an approximation")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.6)

    # Worked example ----------------------------------------------------------

    def lines_data(self):
        self.slide("lines-data", "Two production lines", book_section="s-an-extended-example-comparing-two-production-lines")
        tab = kit.table(
            [["A", r"$12$", r"$50.8$", r"$1.9$"], ["B", r"$10$", r"$49.1$", r"$2.4$"]],
            header=["line", "$n$", r"$\bar x$ (mm)", r"$s$ (mm)"], align=["l", "r", "r", "r"], size=th.SIZE_BODY,
        )
        ax = kit.axes([42, 58, 2], [0, 0.23, 0.05], width=6.4, height=2.8, show_y_axis=False,
                      x_numbers=[42, 46, 50, 54, 58], x_label=r"\text{mm}")
        da = kit.density(ax, lambda v: stats.norm.pdf(v, M1, S1), color=self.color, fill_opacity=0.12)
        db = kit.density(ax, lambda v: stats.norm.pdf(v, M2, S2), color=self.colors[1], fill_opacity=0.12)
        nom = kit.vline(ax, 50, 0.22, color=th.INK_4)
        nt = kit.math_label(r"\text{nominal } 50", color=th.INK_3).next_to(ax.c2p(50, 0.22), UP, buff=0.06)
        leg = kit.legend([(r"\text{A}", self.color), (r"\text{B}", self.colors[1])]).next_to(ax.c2p(54, 0.2), RIGHT,
                                                                                            buff=0)
        plot = VGroup(ax, da, db, nom, nt, leg)
        q = kit.prose(r"Do the lines differ in spread? In mean length? How variable is line A?",
                      size=th.SIZE_SMALL, width=None, color=th.INK_3)
        group = VGroup(VGroup(tab, plot).arrange(RIGHT, buff=0.7), q).arrange(DOWN, buff=0.5)
        self.place(group)
        with self.narrate(
            "Here is the worked example, to tie the pieces together. "
            "A factory runs two lines that cut steel rods to a nominal 50 millimetres. "
            "From line A an engineer measures 12 rods, with mean 50.8 and standard deviation 1.9. "
            "From line B, 10 rods, with mean 49.1 and standard deviation 2.4. "
            "Take rod lengths on each line as normal, and the two samples as independent. "
            "Three questions: do the lines differ in spread, do they differ in mean length, and how variable is "
            "line A?"
        ) as t:
            t.wait_until("From line A")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      Create(ax), Create(nom), FadeIn(nt), run_time=0.8)
            self.play(FadeIn(da), FadeIn(leg[0]), run_time=0.6)
            t.wait_until("From line B")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(db), FadeIn(leg[1]), run_time=0.8)
            t.wait_until("Three questions")
            self.play(FadeIn(q), run_time=0.6)

    def lines_spread(self):
        self.slide("lines-spread", "Step 1: compare the spreads",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        ax = kit.axes([0, 5, 1], [0, 0.85, 0.2], width=7.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5], x_label="F")
        dens = kit.density(ax, lambda v: stats.f.pdf(v, 11, 9), x_range=[0.01, 5], color=self.color,
                           fill_opacity=0.08)
        mid = kit.tail(ax, dens.curve, F_LO, F_HI, color=self.color, opacity=0.25)
        obs = kit.vline(ax, F_OBS, 0.78, color=th.ORANGE, dashed=False, stroke=3)
        ot = kit.math_label(rf"F = {F_OBS:.3f}", color=th.ORANGE).next_to(ax.c2p(F_OBS, 0.78), UP, buff=0.08)
        ends = VGroup(kit.math_label(f"{F_LO:.3f}", color=self.color).next_to(ax.c2p(F_LO, 0.4), UL, buff=0.05),
                      kit.math_label(f"{F_HI:.3f}", color=self.color).next_to(ax.c2p(F_HI, 0.02), UP, buff=0.12))
        cap = kit.math_label(r"F_{11,9}\text{: central } 95\%", color=self.color).next_to(ax.c2p(2.4, 0.55), RIGHT,
                                                                                         buff=0)
        plot = VGroup(ax, dens, mid, obs, ot, ends, cap)
        side = VGroup(
            kit.formula(rf"F = \frac{{s_1^2}}{{s_2^2}} = \frac{{3.61}}{{5.76}} = {F_OBS:.3f}", size=th.SIZE_MATH_SMALL),
            kit.prose(rf"Two-sided $p = {F_P:.2f}$.", size=th.SIZE_SMALL, width=None),
            kit.prose(r"As fragile to non-normality as the $\chi^2$ test.", size=th.SIZE_SMALL, width=3.8,
                      color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Step one compares the spreads. "
            "If the two lines share a variance, the ratio of sample variances follows F with 11 and 9 degrees "
            "of freedom. "
            "The observed ratio is 3.61 over 5.76, about 0.627. "
            "The central 95 percent of that F distribution runs from 0.279 to 3.912, and 0.627 sits well inside. "
            "The two-sided p-value is about 0.46, so the data give no reason to doubt equal spreads. "
            "Remember what the variance test showed, though: this F-test leans on normality as heavily as the "
            "chi-square test does."
        ) as t:
            self.play(Create(ax), Create(dens.curve), FadeIn(dens.area), run_time=0.9)
            t.wait_until("The observed ratio")
            self.play(Write(side[0]), Create(obs), FadeIn(ot), run_time=1.0)
            t.wait_until("The central 95")
            self.play(FadeIn(mid), FadeIn(ends), FadeIn(cap), run_time=0.8)
            t.wait_until("The two-sided")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("Remember what")
            self.play(FadeIn(side[2]), run_time=0.6)

    def lines_pooled(self):
        self.slide("lines-pooled", "Step 2: pool, then compare the means",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        d = kit.Derivation([
            rf"s_p^2 &= \frac{{11(3.61) + 9(5.76)}}{{20}} = \frac{{39.71 + 51.84}}{{20}} = {SP2:.4f}",
            rf"\operatorname{{SE}} &= s_p\sqrt{{\tfrac{{1}}{{12}} + \tfrac{{1}}{{10}}}} = {np.sqrt(SP2):.3f} \times "
            rf"{np.sqrt(1 / 12 + 1 / 10):.4f} = {SE_P:.3f}",
            rf"T &= \frac{{50.8 - 49.1}}{{{SE_P:.3f}}} = {T_P:.3f} \quad \text{{on }} 20 \text{{ degrees of freedom}}",
        ], size=th.SIZE_MATH_SMALL)
        p = kit.prose(rf"Two-sided $p = {P_P:.3f}$; $t_{{20,0.025}} = {T20:.3f}$.", size=th.SIZE_SMALL, width=None,
                      color=self.color)
        col = VGroup(d, p).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Step two pools the variances, since equal spreads were not rejected. "
            "Weight each sample variance by its degrees of freedom, 11 and 9, and divide by 20. "
            "The pooled variance is about 4.58, so the pooled standard deviation is about 2.14. "
            "The standard error of the difference multiplies that by the root of one twelfth plus one tenth, "
            "giving 0.916. "
            "The difference in means is 1.7 millimetres, so T is about 1.856, on 20 degrees of freedom. "
            "The two-sided p-value is 0.078."
        ) as t:
            t.wait_until("Weight each")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The standard error")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The difference in means")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The two-sided")
            self.play(FadeIn(p), run_time=0.6)

    def lines_interval(self):
        self.slide("lines-interval", "Step 3: the interval for the difference",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        ax = kit.axes([-1, 4.5, 0.5], [0, 2, 1], width=9.0, height=1.8, show_y_axis=False,
                      x_numbers=[-1, 0, 1, 2, 3, 4], x_label=r"\mu_1 - \mu_2 \ (\text{mm})")
        zero = kit.vline(ax, 0, 1.9, color=th.INK)
        seg = Line(ax.c2p(CI_P[0], 1.3), ax.c2p(CI_P[1], 1.3), color=self.color, stroke_width=7)
        dot = Dot(ax.c2p(1.7, 1.3), radius=0.09, color=self.color)
        ends = VGroup(kit.math_label(f"{CI_P[0]:.2f}", color=self.color).next_to(ax.c2p(CI_P[0], 1.3), UP, buff=0.15),
                      kit.math_label(f"{CI_P[1]:.2f}", color=self.color).next_to(ax.c2p(CI_P[1], 1.3), UP, buff=0.15))
        plot = VGroup(ax, zero, seg, dot, ends)
        f = kit.formula(rf"1.7 \pm {T20:.3f} \times {SE_P:.3f} = ({CI_P[0]:.2f},\ {CI_P[1]:.2f})",
                        size=th.SIZE_MATH_SMALL)
        note = kit.prose(r"It barely contains $0$. It also contains differences above $3$ mm.",
                         size=th.SIZE_SMALL, width=None, color=th.INK_3)
        col = VGroup(f, plot, note).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Step three turns the same pivot into an interval. "
            "The difference is 1.7, plus or minus 2.086 times 0.916. "
            "The 95 percent interval runs from about minus 0.21 to 3.61 millimetres. "
            "It contains zero, so at the 5 percent level the lines are not shown to differ. "
            "But it barely contains zero, and it also contains differences of more than 3 millimetres. "
            "The honest summary is that ten or twelve rods cannot yet separate no difference from a large one."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("The 95 percent")
            self.play(Create(ax), Create(zero), Create(seg), FadeIn(dot), FadeIn(ends), run_time=1.0)
            t.wait_until("But it barely")
            self.play(FadeIn(note), run_time=0.6)

    def lines_welch(self):
        self.slide("lines-welch", "Step 4: check with Welch",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        tab = kit.table(
            [
                [r"standard error", rf"${SE_P:.3f}$", rf"${SE_W:.3f}$"],
                [r"$T$", rf"${T_P:.3f}$", rf"${T_W:.3f}$"],
                [r"degrees of freedom", r"$20$", rf"${DF_W:.2f}$"],
                [r"two-sided $p$", rf"${P_P:.3f}$", rf"${P_W:.3f}$"],
                [r"$95\%$ interval", rf"$({CI_P[0]:.2f},\ {CI_P[1]:.2f})$", rf"$({CI_W[0]:.2f},\ {CI_W[1]:.2f})$"],
            ],
            header=["", "pooled", "Welch"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        note = kit.prose(r"Close sample sizes and similar spreads: the two analyses agree.", size=th.SIZE_SMALL,
                         width=None, color=th.INK_3)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Step four is a check. "
            "Rerun the comparison with Welch's method, which does not assume equal spreads. "
            "The standard error rises slightly, to 0.936, and T falls to 1.815. "
            "The Welch degrees of freedom come to about 17. "
            "The p-value is 0.087, and the interval runs from minus 0.28 to 3.68. "
            "The two analyses agree, which is reassuring: with close sample sizes and similar spreads, pooling "
            "hardly matters. "
            "When they disagree, trust Welch."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("The standard error rises")
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The Welch degrees")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The p-value is")
            self.play(FadeIn(VGroup(*tab.cells[4])), FadeIn(VGroup(*tab.cells[5])), run_time=0.7)
            t.wait_until("The two analyses")
            self.play(FadeIn(note), run_time=0.6)

    def lines_sigma(self):
        self.slide("lines-sigma", "Step 5: how variable is line A?",
                   book_section="s-an-extended-example-comparing-two-production-lines")
        d = kit.Derivation([
            rf"\sigma_1^2 &\in \left[\frac{{39.71}}{{{CHI11_HI:.3f}}},\ \frac{{39.71}}{{{CHI11_LO:.3f}}}\right] "
            rf"= [{VAR_A[0]:.2f},\ {VAR_A[1]:.2f}]\ \text{{mm}}^2",
            rf"\sigma_1 &\in [{np.sqrt(VAR_A[0]):.2f},\ {np.sqrt(VAR_A[1]):.2f}]\ \text{{mm}}",
        ], size=th.SIZE_MATH_SMALL)
        rows = VGroup()
        for name, (lo, hi), est, color in [(r"\mu_1", MEAN_A, M1, self.colors[1]),
                                           (r"\sigma_1", (np.sqrt(VAR_A[0]), np.sqrt(VAR_A[1])), S1, self.color)]:
            scale = 1.0 / est
            ax = kit.axes([0, 2, 0.25], [0, 1, 1], width=7.0, height=0.5, show_y_axis=False,
                          x_numbers=[0, 0.5, 1, 1.5, 2], decimals=1)
            seg = Line(ax.c2p(lo * scale, 0.5), ax.c2p(hi * scale, 0.5), color=color, stroke_width=7)
            dot = VGroup(Dot(ax.c2p(1, 0.5), radius=0.04, color=th.INK),
                         kit.math_label(rf"{lo * scale:.3f} \text{{ to }} {hi * scale:.3f}", color=color)
                         .next_to(ax.c2p(hi * scale, 0.5), RIGHT, buff=0.2))
            nm = kit.math_label(name, size=th.SIZE_SMALL, color=color).next_to(ax, LEFT, buff=0.3)
            rows.add(VGroup(nm, ax, seg, dot))
        rows.arrange(DOWN, buff=0.6, aligned_edge=RIGHT)
        cap = kit.prose(r"Both $95\%$ intervals, divided by the estimate.", size=th.SIZE_LABEL, width=None,
                        color=th.INK_3)
        col = VGroup(d, VGroup(rows, cap).arrange(DOWN, buff=0.3)).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Step five asks how variable line A is, with the chi-square pivot on 11 degrees of freedom. "
            "Eleven times s² is 39.71. "
            "Divide by the two critical values, 21.92 and 3.816. "
            "The interval for the variance is 1.81 to 10.41 square millimetres, so σ lies between about 1.35 and "
            "3.23 millimetres. "
            "Put it beside the interval for line A's mean, each divided by its estimate. "
            "The mean is pinned to within about 2.4 percent. "
            "The spread is uncertain by a factor of more than two. "
            "Twelve observations pin down a mean far better than a spread."
        ) as t:
            t.wait_until("Divide by")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The interval for the variance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Put it beside")
            self.play(FadeIn(rows[0][:2]), FadeIn(rows[1][:2]), FadeIn(cap), run_time=0.7)
            t.wait_until("The mean is pinned")
            self.play(Create(rows[0][2]), FadeIn(rows[0][3]), run_time=0.7)
            t.wait_until("The spread is uncertain")
            self.play(Create(rows[1][2]), FadeIn(rows[1][3]), run_time=0.7)

    def lines_report(self):
        self.slide("lines-report", "What to report", book_section="s-an-extended-example-comparing-two-production-lines")
        box = kit.callout(
            "result",
            rf"Line A runs $1.7$ mm longer on average ($95\%$ interval $-0.2$ to $3.6$ mm; Welch $p = {P_W:.2f}$). "
            r"No evidence the spreads differ. Line A's standard deviation lies between about $1.3$ and $3.2$ mm.",
            self.tier, title="Report", width=11.5, size=th.SIZE_SMALL,
        )
        nxt = kit.prose(r"Next step: measure more rods, spread across shifts and batches.", size=th.SIZE_SMALL,
                        width=None, color=th.INK_3)
        col = VGroup(box, nxt).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is what to report. "
            "Line A runs 1.7 millimetres longer on average, with a 95 percent interval from minus 0.2 to 3.6. "
            "The data show no evidence that the spreads differ. "
            "Line A's standard deviation lies between about 1.3 and 3.2 millimetres. "
            "Report the interval, not only the p-value: it shows that a difference of 3 millimetres is still "
            "plausible. "
            "The natural next step is more rods, sampled across shifts and batches, which the next slide explains."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            t.wait_until("The natural next")
            self.play(FadeIn(nxt), run_time=0.6)

    def lines_caveats(self):
        self.slide("lines-caveats", "What the analysis leaned on",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"\textbf{Normal lengths.} The mean comparison tolerates mild skew; the $F$ test and the interval for "
            r"$\sigma_1$ do not.",
            r"\textbf{Independent rods.} Rods cut in one batch share its settings, and a correlation of $0.1$ "
            r"would inflate the error rate several times.",
            r"\textbf{Spreads.} Pooling was harmless here because Welch agreed.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.4)
        self.place(rows)
        with self.narrate(
            "Each step leaned on an assumption, and the lecture has shown how much each one matters. "
            "Normality first. "
            "The comparison of means tolerates mild skew, but the F-test and the interval for line A's spread "
            "depend on the tails being normal, and more rods would not fix that. "
            "Independence next. "
            "If the twelve rods came from one batch, they share its settings, and even a small correlation "
            "would inflate the error rate several times over. "
            "That is why the next sample should be spread across shifts and batches. "
            "Equal spreads last: pooling was harmless here, because the Welch analysis agreed."
        ) as t:
            for row, frag in zip(rows, ["Normality first", "Independence next", "Equal spreads last"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def reappear(self):
        self.slide("reappear", "Where these distributions reappear",
                   book_section="s-where-these-distributions-reappear")
        tab = kit.table(
            [
                [r"Large samples", r"why the $t$-test recovers and the variance test does not"],
                [r"Sufficiency", r"a second proof that $\bar X$ and $S^2$ are independent"],
                [r"Confidence intervals", r"pivots, in general"],
                [r"The linear model", r"$p$ constraints: residuals give $\sigma^2\chi^2_{n-p}$"],
                [r"Resampling and rank methods", r"what to use when normality fails"],
            ],
            header=["chapter", "what it takes from this one"], size=th.SIZE_SMALL, row_gap=0.3,
        )
        self.place(tab)
        with self.narrate(
            "These results come back throughout the book. "
            "The large-samples chapter explains why the t-test recovers for non-normal data while the variance "
            "test does not; the kurtosis factor comes from there. "
            "The sufficiency chapter proves the independence of x̄ and S² a second way, with no matrices. "
            "The confidence intervals chapter turns the pivot into a general method. "
            "In the linear model, fitting p coefficients imposes p constraints, and the residual sum of squares "
            "becomes chi-square with n minus p degrees of freedom. "
            "And the resampling chapter offers the bootstrap and rank tests for when normality fails in the ways "
            "you have seen."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for i, frag in enumerate(["The large-samples", "The sufficiency", "The confidence", "In the linear",
                                      "And the resampling"]):
                t.wait_until(frag)
                self.play(FadeIn(VGroup(*tab.cells[i + 1]), shift=RIGHT * 0.1), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "A checklist for small-sample inference",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets([
            r"Use $t$ critical values with $s$, never $1.96$, below about $30$ observations.",
            r"Build the interval for $\sigma^2$ from the chi-square pivot; expect it to be lopsided and wide.",
            r"Trust the $t$-test for a mean more than any $\chi^2$ or $F$ test of a spread.",
            r"Ask how the data were collected: shared batches break independence silently.",
            r"Compare two means with Welch unless you have reason to pool.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.32)
        self.place(rows)
        with self.narrate(
            "Here is the practice in five lines. "
            "Below about thirty observations, pair s with a t critical value, never with 1.96. "
            "Build an interval for a variance from the chi-square pivot, and expect it to be lopsided and wide. "
            "Trust a t-test for a mean far more than any chi-square or F test of a spread, because only the "
            "first recovers without normality. "
            "Ask how the data were collected, because a shared batch breaks independence and no check of the "
            "numbers will show it. "
            "And compare two means with Welch's test unless you have a reason to pool."
        ) as t:
            for row, frag in zip(rows, ["Below about", "Build an interval", "Trust a t-test", "Ask how",
                                        "And compare"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
