"""Chapter 1, advanced undergraduate tier: planning a sample.

A longer lecture that follows the undergraduate pages and their deep file.
It teaches what neither the undergraduate lecture (the sampling model, the two
moments of x-bar, bias and variance, the four designs, a stratified worked
example) nor the postgraduate lecture (models as families of measures,
identifiability, exchangeability, design-based against model-based views)
covers: the exact variance without replacement, sample size for a
proportion, optimal stratified allocation, clusters and systematic samples,
and bias that no sample size removes.

Numbers (checked with numpy and scipy):

- Foundations: six houses received 3, 5, 6, 8, 9, 11 parcels. Mean 7,
  sigma^2 = 42/6 = 7 (divisor N), S_y^2 = 42/5 = 8.4. Samples of n = 3
  without replacement: 20 subsets, means from 4.67 to 9.33, centred on 7,
  variance 1.4 (SE 1.18). With replacement: 216 ordered samples, variance
  7/3 = 2.33. Ratio 0.6 = (N - n)/(N - 1) = 3/5.
- Indicators: P(I_j = 1) = 10/20 = 0.5; P(I_j = 1, I_k = 1) = 6/30 = 0.2;
  P(1, 0) = P(0, 1) = 0.3, P(0, 0) = 0.2; Var(I) = 0.25; Cov = -0.05.
  The 20 values of s^2 run from 2.33 to 17.33 and average 8.4 = S_y^2.
  (1 - n/N) S_y^2/n = 0.5 x 8.4/3 = 1.4.
- Standard-error shrink 1 - sqrt(1 - f): 2.5% at f = 5%, 5.1% at 10%,
  29.3% at 50%.
- Proportions: z = 1.95996. e = 0.03, p = 0.5: n0 = 1067.07, so 1068 rounded
  up (the deep file writes n0 ~ 1067 and rounds each required n up; the
  slide says why a sample size rounds up); p = 0.1: 384.1, so 385; e = 0.015: 4268.3,
  so 4269; e = 0.05: 384.1, so 385. With the correction n = n0 N/(N - 1 + n0):
  N = 2,000 gives 697, 20,000 gives 1,014, 200,000 gives 1,062,
  1.4 billion gives 1,068.
- Commute strata (fresh example): weights 0.4, 0.3, 0.2, 0.1; means 20, 30,
  45, 70 minutes; SDs 6, 10, 15, 30. mu = 33, within 179.4, between 236.0,
  sigma^2 = 415.4 (sigma 20.4). Sum W_h S_h = 11.4. n = 190: proportional
  76, 57, 38, 19; Neyman 40, 50, 50, 50. Variances 2.186, 0.944, 0.684;
  SEs 1.48, 0.97, 0.83. Gaps x n: 236.0 and sum W (S_h - 11.4)^2 = 49.44.
  A simple random sample needs 607 to match Neyman, 440 to match
  proportional. Guessed SDs 10, 10, 15, 20 give 63, 48, 47, 32 (rounded),
  variance 0.752 (SE 0.87), 10% above Neyman, against 38% for proportional.
- Clinics: k = 24 clinics x m = 25 patients = 600, rho = 0.05, sigma = 15
  mmHg. Design effect 1 + 24 x 0.05 = 2.2; effective size 272.7, so 273;
  naive SE 15/sqrt(600) = 0.612; true SE 0.908; ratio sqrt(2.2) = 1.48.
  Simulation (seed 1012), 4,000 cluster samples: SD of the mean about 0.89;
  average naive SE about 0.61; naive 95% intervals cover 81.5%. Split 600 as 120 x 5: deff 1.2, effective
  500; 60 x 10: 1.45, 414; 24 x 25: 2.2, 273.
- Shop: weekly pattern 20, 22, 21, 23, 30, 45, 50 (thousand rupees) over 52
  weeks, 364 days. Mean 30.14; SD of one day 11.46. k = 7: estimates are the
  seven weekday values, SE 11.46. k = 5: estimates 30.11, 30.30, 30.08,
  30.21, 30.01, SE 0.10. Simple random sample of 73 days: SE 1.20 with the
  correction.
- Bad frame (seed 1013 for the population, 1014 for the draws): 15,000
  gamma(4, scale 4) values of monthly mobile data (GB), mu = 16.06,
  sigma = 8.06; the frame drops the top 10%, leaving 13,500 with mean 14.20
  and SD 5.84. Census bias -1.86 (this seed; the deep file's seed gives
  -1.85 on its own 12,000-value population, which the lecture does not
  quote). 2,000 draws per n: bias -1.88, -1.88, -1.86, -1.86 at n = 40, 100,
  400, 1,600; SE (random) 1.27, 0.82, 0.39, 0.19; formula 1.27, 0.80, 0.40,
  0.19; SE (bad frame) 0.90, 0.58, 0.29, 0.14. RMSE random 40: 1.27; bad
  400: 1.88; bad 1,600: 1.87; bad frame census: 1.86. Bad-frame nominal 95%
  intervals (frame SE with correction) containing mu: 10% at n = 100, 0% at
  400 and 1,600. Random size matching the census: (sigma/bias)^2 = 18.7,
  about 19.
- Worked survey: N = 50,000 households, e = 0.03, p = 0.5, rho = 0.05.
  25 per village: deff 2.2, 2.2 x 1067.07 = 2347.6, corrected 2242.3, so
  2,243 households, 90 villages (2,250 households). 10 per village: deff
  1.45, 1547.3, corrected 1500.8, so 1,501, 151 villages (1,510). Costs at
  400 per village and 20 per interview: 81,000 against 90,600. Order: the
  design-based variance is deff x (N - n)/(N - 1) x p(1 - p)/n, so solving
  for n applies the correction to deff x n0 (correcting first and then
  inflating would overstate n: 2,299 instead of 2,243).
- Systematic: one random start gives one cluster; the k = 7 sample of 52
  Mondays has within-sample spread 0 although its SE is 11.46, which shows
  why one systematic sample cannot estimate its own variance.
"""

import math
from itertools import combinations, product

from manim import *
from scipy import stats

import kit
from kit import theme as th

# Foundations: six houses -----------------------------------------------------

HOUSES = np.array([3, 5, 6, 8, 9, 11], dtype=float)
N_H, N_S = len(HOUSES), 3
SUBSETS = list(combinations(range(N_H), N_S))
WOR_MEANS = np.array([HOUSES[list(s)].mean() for s in SUBSETS])
WR_MEANS = np.array([HOUSES[list(s)].mean() for s in product(range(N_H), repeat=N_S)])
S2_VALUES = np.array([HOUSES[list(s)].var(ddof=1) for s in SUBSETS])
SIG2_H = HOUSES.var()  # 7, divisor N
SY2_H = HOUSES.var(ddof=1)  # 8.4
VAR_WOR = WOR_MEANS.var()  # 1.4
VAR_WR = WR_MEANS.var()  # 7/3

# Proportions -----------------------------------------------------------------

Z = stats.norm.ppf(0.975)


def n0_for(e: float, p: float = 0.5) -> float:
    return Z**2 * p * (1 - p) / e**2


N0 = n0_for(0.03)


def corrected(n0: float, pop: float) -> float:
    return n0 * pop / (pop - 1 + n0)


POPS = [2_000, 20_000, 200_000, 1.4e9]
POP_N = [math.ceil(corrected(N0, p)) for p in POPS]

# Commute strata --------------------------------------------------------------

ZONES = ["central", "inner", "outer", "rural"]
W = np.array([0.4, 0.3, 0.2, 0.1])
MU_Z = np.array([20, 30, 45, 70], dtype=float)
SD_Z = np.array([6, 10, 15, 30], dtype=float)
N_ST = 190
MU_C = float((W * MU_Z).sum())
WITHIN = float((W * SD_Z**2).sum())
BETWEEN = float((W * (MU_Z - MU_C) ** 2).sum())
SIG2_C = WITHIN + BETWEEN
SBAR = float((W * SD_Z).sum())
PROP_N = N_ST * W
NEY_N = N_ST * W * SD_Z / SBAR
V_SRS, V_PROP, V_NEY = SIG2_C / N_ST, WITHIN / N_ST, SBAR**2 / N_ST
GAP2 = float((W * (SD_Z - SBAR) ** 2).sum())


def round_to_total(x, total):
    base = np.floor(x).astype(int)
    order = np.argsort(-(x - base))
    base[order[: total - base.sum()]] += 1
    return base


GUESS = np.array([10, 10, 15, 20], dtype=float)
GUESS_N = round_to_total(N_ST * W * GUESS / (W * GUESS).sum(), N_ST)
V_GUESS = float((W**2 * SD_Z**2 / GUESS_N).sum())

# Clinics ---------------------------------------------------------------------

K_CL, M_CL, RHO, SIG_BP = 24, 25, 0.05, 15.0
DEFF = 1 + (M_CL - 1) * RHO
N_CL = K_CL * M_CL
SE_NAIVE = SIG_BP / math.sqrt(N_CL)
SE_TRUE = SE_NAIVE * math.sqrt(DEFF)


def _clinic_sim():
    g = kit.rng(1012)
    reps = 4000
    b = g.normal(0, SIG_BP * math.sqrt(RHO), (reps, K_CL, 1))
    e = g.normal(0, SIG_BP * math.sqrt(1 - RHO), (reps, K_CL, M_CL))
    x = 120 + b + e
    means = x.mean(axis=(1, 2))
    naive = x.reshape(reps, -1).std(axis=1, ddof=1) / math.sqrt(N_CL)
    return x[0], means, naive


CL_FIRST, CL_MEANS, CL_NAIVE = _clinic_sim()
CL_SD = float(CL_MEANS.std())

# Shop ------------------------------------------------------------------------

WEEK = np.array([20, 22, 21, 23, 30, 45, 50], dtype=float)
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SALES = np.tile(WEEK, 52)
SHOP_MU = float(SALES.mean())
SHOP_SD = float(SALES.std())
EST7 = np.array([SALES[s::7].mean() for s in range(7)])
EST5 = np.array([SALES[s::5].mean() for s in range(5)])
SE7, SE5 = float(EST7.std()), float(EST5.std())
SE_SRS73 = SHOP_SD / math.sqrt(73) * math.sqrt((364 - 73) / 363)

# Bad frame -------------------------------------------------------------------


def _frame_sim():
    pop = kit.rng(1013).gamma(4, 4, 15_000)
    frame = pop[pop < np.quantile(pop, 0.9)]
    g = kit.rng(1014)
    out = {}
    for n in (40, 100, 400, 1600):
        srs = np.array([g.choice(pop, n, replace=False).mean() for _ in range(2000)])
        bad = np.array([g.choice(frame, n, replace=False).mean() for _ in range(2000)])
        out[n] = (srs, bad)
    return pop, frame, out


POP, FRAME, DRAWS = _frame_sim()
MU_P, SIG_P = float(POP.mean()), float(POP.std())
BIAS = float(FRAME.mean() - MU_P)


def fpc_se(sd, n, size):
    return sd / math.sqrt(n) * math.sqrt((size - n) / (size - 1))


def rmse(x):
    return float(np.sqrt(np.mean((x - MU_P) ** 2)))


N_MATCH = SIG_P**2 / BIAS**2
# Share of the bad frame's nominal 95% intervals that contain mu.
COVER = {n: float(np.mean(np.abs(DRAWS[n][1] - MU_P) <= Z * fpc_se(float(FRAME.std()), n, len(FRAME))))
         for n in (100, 400, 1600)}

# Worked survey ---------------------------------------------------------------

N_HH = 50_000


def survey(m):
    d = 1 + (m - 1) * RHO
    n = math.ceil(corrected(d * N0, N_HH))
    v = math.ceil(n / m)
    return d, d * N0, n, v, v * m, v * 400 + v * m * 20


SV25, SV10 = survey(25), survey(10)


# Helpers ---------------------------------------------------------------------


def stack_at(ax, values, radius=0.08, color=th.ACCENT, gap=0.02):
    """Dots stacked upwards at their exact values."""
    counts: dict[float, int] = {}
    group = VGroup()
    for v in values:
        key = round(float(v), 6)
        c = counts.get(key, 0)
        counts[key] = c + 1
        base = ax.c2p(v, ax.y_range[0])
        group.add(Dot(base + UP * (radius + c * (2 * radius + gap)), radius=radius, color=color, stroke_width=0))
    return group


def boxes(values, size=0.8, num_size=th.SIZE_BODY):
    row = VGroup()
    for v in values:
        sq = RoundedRectangle(width=size, height=size, corner_radius=0.1, stroke_color=th.INK_3, stroke_width=2,
                              fill_color=th.RAISE, fill_opacity=1)
        num = kit.label(f"{v:g}", size=num_size, color=th.INK)
        num.move_to(sq)
        num.set_z_index(2)
        row.add(VGroup(sq, num))
    row.arrange(RIGHT, buff=0.25)
    return row


def lit(row, idx, color):
    """Animations that light the boxes in `idx` and dim the rest."""
    anims = []
    for j, b in enumerate(row):
        on = j in idx
        anims.append(b[0].animate.set_fill(th.tint(color, 0.3) if on else th.RAISE).set_stroke(
            color if on else th.INK_3, width=3 if on else 2))
    return anims


def hist_heights(values, edges):
    counts, _ = np.histogram(values, bins=edges)
    return counts / (len(values) * np.diff(edges))


def num(v, d=2):
    return f"{v:,.{d}f}"


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "What statistics answers, in practice. "
                "What can you learn about a whole population from a handful of it?"
            )
        )
        self.recap()
        self.every_sample()
        self.two_numbers()
        self.plan()
        # Sampling without replacement.
        self.without_replacement()
        self.indicators()
        self.negative_covariance()
        self.fpc_derivation()
        self.fpc_checks()
        self.when_it_matters()
        self.estimating_sy2()
        # Sample size for a proportion.
        self.proportion_is_mean()
        self.margin_to_n()
        self.correction_back()
        self.population_barely_matters()
        self.square_root_law()
        # Stratified allocation.
        self.commute_strata()
        self.allocation_problem()
        self.cauchy_schwarz()
        self.neyman_rule()
        self.variance_split()
        self.three_designs()
        self.guessing_sds()
        # Clusters and systematic samples.
        self.clinic_clusters()
        self.design_effect()
        self.effective_n()
        self.cluster_sim()
        self.fewer_per_cluster()
        self.shop_sales()
        self.every_seventh()
        self.every_fifth()
        self.one_random_start()
        # Bias.
        self.bad_frame()
        self.bias_stays()
        self.bias_table()
        self.forty_beats()
        self.worth_eighteen()
        # Worked example.
        self.survey_question()
        self.survey_size()
        self.survey_tradeoff()
        self.survey_report()
        self.connections()
        self.checklist()
        self.closing_slide(
            [
                r"Without replacement, multiply $\sigma^2/n$ by $(N-n)/(N-1)$.",
                r"For a proportion, $n_0 = z^2 p(1-p)/e^2$; the population size barely matters.",
                r"Neyman allocation: $n_h \propto W_h S_h$.",
                r"Clusters multiply the variance by $1 + (m-1)\rho$.",
                r"Bias does not shrink with $n$: a random 40 can beat a biased 400.",
            ],
            narration=(
                "Here is what to keep. "
                "Without replacement, the variance of the mean is σ² over n, times the finite population "
                "correction, and it only matters when you sample a sizeable fraction. "
                "For a proportion, the sample size comes from the margin you want, and the population size "
                "barely matters. "
                "In a stratified sample, give each stratum interviews in proportion to its size times its "
                "standard deviation. "
                "Clusters multiply the variance by the design effect, so count effective observations, not "
                "people. "
                "And bias does not shrink with n: forty random answers can beat four hundred from the wrong "
                "frame. "
                "The next chapter asks which few numbers are worth keeping from a sample."
            ),
            stepping_up=(
                r"The postgraduate lecture makes the sampling model formal: identifiability, exchangeability, "
                r"and the design-based view of a finite population."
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
                  r"A sample as $n$ random variables; $\mathbb{E}[\bar X] = \mu$ and "
                  r"$\operatorname{Var}(\bar X) = \sigma^2/n$; bias, variance, and mean squared error; four "
                  r"sampling designs; a stratified worked example.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"A model as a family of measures; identifiability; exchangeability and de Finetti's theorem; "
                  r"design-based against model-based views; misspecification.")
        me = card("In this lecture", self.color,
                  r"Planning a real sample: the exact variance without replacement; sample size for a proportion; "
                  r"the best stratified allocation; clusters and systematic samples; bias no sample size removes.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture treats a sample as n random variables, derives the mean and variance of x̄, "
            "splits mean squared error into variance and bias, and lists four ways to draw a sample. "
            "The postgraduate lecture makes the model formal: families of measures, identifiability, "
            "exchangeability, and two views of a finite population. "
            "This lecture is new material. "
            "It is about planning a real sample: how precise it will be, how big it must be, how to split it, "
            "and when it misleads you. "
            "If the variance of x̄ or mean squared error is unfamiliar, watch the undergraduate slides called "
            "the variance of x̄, and mean squared error splits in two, then come back. "
            "The next two slides rebuild the minimum you need."
        ) as t:
            t.wait_until("The undergraduate lecture treats")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture makes")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def every_sample(self):
        self.slide("every-sample", "Every sample you could draw", book_section="s-the-sampling-model")
        row = boxes(HOUSES)
        cap = kit.label("parcels last month, six houses", size=th.SIZE_LABEL, color=th.INK_3)
        top = VGroup(row, cap).arrange(DOWN, buff=0.2)
        ax = kit.axes([4, 10, 1], [0, 1, 1], width=9.0, height=1.6, show_y_axis=False,
                      x_numbers=[4, 5, 6, 7, 8, 9, 10], x_label=r"\bar y")
        group = VGroup(top, ax).arrange(DOWN, buff=0.7)
        self.place(group)
        examples = [(0, 1, 5), (2, 3, 4), (0, 3, 4)]
        order = examples + [s for s in SUBSETS if s not in examples]
        dots = stack_at(ax, [HOUSES[list(s)].mean() for s in order], radius=0.085, color=self.color)
        mean_l = kit.vline(ax, 7, 0.95, color=th.INK)
        mean_t = kit.math_label(r"\mu = 7", color=th.INK).next_to(ax.c2p(7, 0.95), UP, buff=0.08)
        with self.narrate(
            "Start with a population small enough to see whole. "
            "Six houses on a street received 3, 5, 6, 8, 9, and 11 parcels last month. "
            "The population mean is 7. "
            "Draw three houses at random, without replacement. "
            "Here is one sample: 3, 5, and 11, with mean 6.33. "
            "Here is another: 6, 8, and 9, with mean 7.67. "
            "A third: 3, 8, and 9, with mean 6.67. "
            "There are 20 possible samples, each equally likely, and here are all 20 sample means. "
            "They centre exactly on 7. "
            "This is the sampling distribution, laid out in full rather than simulated. "
            "Every later slide about this street is a statement about these 20 dots."
        ) as t:
            self.play(FadeIn(top), Create(ax), run_time=1.0)
            for i, frag in enumerate(["Here is one", "Here is another", "A third"]):
                t.wait_until(frag)
                self.play(*lit(row, examples[i], self.color), run_time=0.6)
                self.play(FadeIn(dots[i], shift=DOWN * 0.3), run_time=0.5)
            t.wait_until("There are 20")
            self.play(*lit(row, (), self.color),
                      LaggedStart(*[FadeIn(d, shift=DOWN * 0.3) for d in dots[3:]], lag_ratio=0.12), run_time=2.4)
            t.wait_until("They centre")
            self.play(Create(mean_l), FadeIn(mean_t), run_time=0.7)

    def two_numbers(self):
        self.slide("two-numbers", "Two numbers say how an estimate misses",
                   book_section="s-bias-and-variance-are-different-failures")
        d = kit.Derivation([
            r"\operatorname{Bias}(\hat\theta) &= \mathbb{E}[\hat\theta] - \theta",
            r"\operatorname{SE}(\hat\theta) &= \sqrt{\operatorname{Var}(\hat\theta)}",
            r"\operatorname{MSE}(\hat\theta) &= \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2",
        ], dim=False)
        ex = kit.prose(r"Six houses, $n = 3$: bias $0$, variance $1.4$, standard error $1.18$.",
                       size=th.SIZE_SMALL, color=th.INK_2, width=None)
        col = VGroup(d, ex).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Two numbers describe how an estimate misses. "
            "The bias is the gap between the average of the sampling distribution and the truth. "
            "The standard error is the spread of the sampling distribution. "
            "Mean squared error adds the variance to the squared bias. "
            "For the six houses, the 20 sample means average exactly 7, so the bias is zero. "
            "Their variance is 1.4, so the standard error is about 1.18 parcels. "
            "The rest of the lecture is about controlling these two numbers when you plan a sample."
        ) as t:
            self.play(d.show(0), run_time=0.8)
            t.wait_until("The standard error is")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Mean squared error")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("For the six houses")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=0.8)

    def plan(self):
        self.slide("plan", "Five questions for planning a sample", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"How precise is a sample drawn without replacement?",
                r"How many people does a poll need, and does the population size matter?",
                r"How should a stratified sample be split across strata?",
                r"When does a large sample carry less information than its size suggests?",
                r"Why can a small random sample beat a large biased one?",
            ],
            size=th.SIZE_BODY, width=11.5, marker_color=self.color,
        )
        foot = kit.prose(r"\textit{A worked survey at the end uses all five.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Five questions organise the rest of the lecture. "
            "First, how precise is a sample drawn without replacement, which is how real samples are drawn? "
            "Second, how many people does a poll need, and does it matter how many people the population holds? "
            "Third, how should a stratified sample be split across its strata? "
            "Fourth, when does a large sample carry far less information than its size suggests? "
            "Fifth, why can a small random sample beat a large biased one? "
            "A worked survey at the end uses all five."
        ) as t:
            for row, frag in zip(rows, ["First, how", "Second, how", "Third, how", "Fourth, when", "Fifth, why"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked survey")
            self.play(FadeIn(foot), run_time=0.6)

    # Without replacement -----------------------------------------------------

    def without_replacement(self):
        self.slide("without-replacement", "Without replacement, the spread is smaller",
                   book_section="s-deriving-the-finite-population-correction")
        edges = np.arange(3 - 1 / 6, 11 + 1 / 3, 1 / 3)
        h_wr, h_wor = hist_heights(WR_MEANS, edges), hist_heights(WOR_MEANS, edges)
        top = float(max(h_wr.max(), h_wor.max())) * 1.1

        def panel(text):
            ax = kit.axes([3, 11, 1], [0, top, 0.1], width=7.4, height=1.7, show_y_axis=False,
                          x_numbers=[3, 5, 7, 9, 11])
            lab = kit.prose(text, size=th.SIZE_SMALL, width=4.4)
            return VGroup(ax, lab).arrange(RIGHT, buff=0.5)

        p1 = panel(r"With replacement: $216$ ordered samples, variance $7/3 = 2.33$.")
        p2 = panel(r"Without replacement: $20$ samples, variance $1.40$.")
        ratio = kit.formula(r"\frac{1.40}{2.33} = 0.6 = \frac{N-n}{N-1} = \frac{3}{5}", size=th.SIZE_MATH_SMALL)
        col = VGroup(p1, p2, ratio).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        b1 = kit.bars(p1[0], edges, h_wr, color=th.ORANGE)
        b2 = kit.bars(p2[0], edges, h_wor, color=self.color)
        with self.narrate(
            "Compare two ways of drawing three houses. "
            "With replacement, a house can be drawn twice, and there are 216 equally likely ordered samples. "
            "Their means have variance 7 over 3, about 2.33, which is σ² over n, as the undergraduate formula says. "
            "Without replacement, the 20 samples have variance 1.4. "
            "That is 40 percent less. "
            "The ratio, 0.6, is N minus n over N minus 1: three fifths. "
            "Drawing without replacement can never pick the same extreme house twice, so the means bunch together. "
            "Real surveys almost always sample without replacement, because nobody interviews the same person twice. "
            "The next three slides show where that factor comes from."
        ) as t:
            self.play(Create(p1[0]), Create(p2[0]), run_time=0.8)
            t.wait_until("With replacement, a house")
            self.play(FadeIn(b1), FadeIn(p1[1]), run_time=1.0)
            t.wait_until("Without replacement, the 20")
            self.play(FadeIn(b2), FadeIn(p2[1]), run_time=1.0)
            t.wait_until("The ratio")
            self.play(Write(ratio), run_time=1.0)

    def indicators(self):
        self.slide("indicators", "Put the randomness in indicators",
                   book_section="s-deriving-the-finite-population-correction")
        row = boxes(HOUSES)
        inds = [VGroup(*[kit.math_label(f"I_{j + 1} = {1 if j in s else 0}", size=th.SIZE_LABEL,
                                        color=self.color if j in s else th.INK_3) for j in range(N_H)])
                for s in [(0, 1, 5), (2, 3, 4)]]
        for g in inds:
            for lab, b in zip(g, row):
                lab.next_to(b, DOWN, buff=0.2)
        side = VGroup(
            kit.formula(r"\bar y = \frac{1}{n}\sum_{j=1}^{N} I_j\, y_j", size=th.SIZE_MATH_SMALL),
            kit.formula(r"P(I_j = 1) = \frac{\binom{N-1}{n-1}}{\binom{N}{n}} = \frac{n}{N} = \frac12",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[\bar y] = \frac{1}{n}\sum_{j} \frac{n}{N}\, y_j = \bar Y",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4)
        group = VGroup(VGroup(row, inds[0], inds[1]), side).arrange(DOWN, buff=0.6)
        self.place(group)
        with self.narrate(
            "The postgraduate lecture used inclusion indicators to show the Horvitz-Thompson estimator is "
            "unbiased. "
            "Here the same device gives the exact variance. "
            "Treat the six values as fixed constants. "
            "Give each house an indicator: 1 if it is in the sample, 0 if not. "
            "Then the sample mean is one over n times the sum of indicator times value, over the whole population. "
            "Draw a different sample, and only the indicators change. "
            "All the randomness lives in them. "
            "Each house is in half of the 20 samples, so each indicator is 1 with probability n over N. "
            "Linearity then gives the expectation: the population mean, Ȳ, with no assumption about the values."
        ) as t:
            self.play(FadeIn(row), run_time=0.6)
            t.wait_until("Give each house")
            self.play(*lit(row, (0, 1, 5), self.color), FadeIn(inds[0]), run_time=0.8)
            t.wait_until("Then the sample mean")
            self.play(Write(side[0]), run_time=1.0)
            t.wait_until("Draw a different")
            self.play(*lit(row, (2, 3, 4), self.color), ReplacementTransform(inds[0], inds[1]), run_time=0.9)
            t.wait_until("Each house is in half")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("Linearity then")
            self.play(FadeIn(side[2]), run_time=0.8)

    def negative_covariance(self):
        self.slide("negative-covariance", "Including one house crowds out another",
                   book_section="s-deriving-the-finite-population-correction")
        tab = kit.table(
            [[r"$I_1 = 1$", "0.20", "0.30"], [r"$I_1 = 0$", "0.30", "0.20"]],
            header=["", r"$I_2 = 1$", r"$I_2 = 0$"], align=["l", "c", "c"], size=th.SIZE_BODY, col_gap=0.8,
        )
        indep = kit.prose(r"If they were independent: $0.25$ in every cell.", size=th.SIZE_SMALL,
                          color=th.INK_3, width=None)
        left = VGroup(tab, indep).arrange(DOWN, buff=0.45)
        d = kit.Derivation([
            r"P(I_j = 1, I_k = 1) &= \frac{n(n-1)}{N(N-1)} = 0.2",
            r"\operatorname{Cov}(I_j, I_k) &= 0.2 - 0.5^2 = -0.05",
            r"&= -\frac{n(N-n)}{N^2(N-1)}",
        ])
        group = VGroup(left, d).arrange(RIGHT, buff=0.9)
        self.place(group)
        cell = kit.mark(tab.cells[1][1])
        with self.narrate(
            "The variance needs one more probability: that two particular houses are both in the sample. "
            "A pair of houses appears in 4 of the 20 samples, so the probability is 0.2. "
            "Here is the full joint table for houses 1 and 2. "
            "If the indicators were independent, every cell would be 0.25. "
            "Both in the sample is less likely than that, so the covariance is 0.2 minus 0.25: minus 0.05. "
            "In general it is minus n times N minus n, over N squared times N minus 1. "
            "The sign is the point. "
            "Including one house uses up a slot, which makes including another slightly less likely."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Here is the full")
            self.play(FadeIn(tab), run_time=0.9)
            t.wait_until("If the indicators")
            self.play(FadeIn(indep), run_time=0.6)
            t.wait_until("Both in the sample")
            self.play(FadeIn(cell), d.show(1), run_time=0.9)
            t.wait_until("In general")
            self.play(d.show(2), run_time=0.9)

    def fpc_derivation(self):
        self.slide("fpc-derivation", "The finite population correction, derived",
                   book_section="s-deriving-the-finite-population-correction")
        note = kit.prose(r"Centre first: $d_j = y_j - \bar Y$, so $\sum_j d_j = 0$ and "
                         r"$\sum_{j \ne k} d_j d_k = -\sum_j d_j^2$.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        d = kit.Derivation([
            r"\operatorname{Var}(\bar y) &= \frac{1}{n^2}\Big[\operatorname{Var}(I_1)\sum_j d_j^2 + "
            r"\operatorname{Cov}(I_1, I_2)\sum_{j \ne k} d_j d_k\Big]",
            r"&= \frac{1}{n^2}\big[\operatorname{Var}(I_1) - \operatorname{Cov}(I_1, I_2)\big]\sum_j d_j^2",
            r"&= \frac{1}{n^2}\cdot\frac{n(N-n)}{N(N-1)}\cdot N\sigma^2",
            r"&= \frac{\sigma^2}{n}\cdot\frac{N-n}{N-1}",
        ], buff=0.2)
        col = VGroup(note, d).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col.scale(0.94)
        self.place(col)
        box = SurroundingRectangle(d.lines[3], color=self.color, buff=0.07, corner_radius=0.08, stroke_width=2.5)
        with self.narrate(
            "Subtracting the population mean from every value moves the sample mean by a constant, so the variance "
            "does not change. "
            "The centred values sum to zero, and that makes the sum over distinct pairs equal minus the sum of squares. "
            "Expand the variance of the indicator sum: one variance term for each house, one covariance term for "
            "each pair. "
            "The pair sum collapses, leaving the variance minus the covariance, times the sum of squares. "
            "That bracket simplifies to n times N minus n, over N times N minus 1. "
            "The sum of squares is N σ². "
            "Cancel, and you get σ² over n, times N minus n over N minus 1. "
            "For the six houses that is 7 over 3, times 3 fifths: 1.4, as the 20 samples showed."
        ) as t:
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("Expand the variance")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The pair sum")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That bracket")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Cancel")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("For the six")
            self.play(Create(box), run_time=0.7)

    def fpc_checks(self):
        self.slide("fpc-checks", "Two checks, and a second form",
                   book_section="s-deriving-the-finite-population-correction")
        ax = kit.axes([0, 6, 1], [0, 1.1, 0.2], width=5.6, height=3.4, x_numbers=[1, 2, 3, 4, 5, 6],
                      y_numbers=[0, 1], x_label="n", y_label=r"\tfrac{N-n}{N-1}")
        side = VGroup(
            kit.formula(r"\frac{\sigma^2}{n}\cdot\frac{N-n}{N-1} = \Big(1 - \frac{n}{N}\Big)\frac{S_y^2}{n}",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"S_y^2 = \frac{1}{N-1}\sum_j d_j^2", size=th.SIZE_MATH_SMALL),
            kit.prose(r"Six houses: $\tfrac12 \times 8.4/3 = 1.4$.", size=th.SIZE_SMALL, width=None),
        ).arrange(DOWN, buff=0.45)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.9)
        self.place(group)
        pts = VGroup(*[Dot(ax.c2p(k, (6 - k) / 5), radius=0.08, color=self.color) for k in range(1, 7)])
        line = Line(ax.c2p(1, 1), ax.c2p(6, 0), color=self.color, stroke_width=2).set_opacity(0.5)
        one = kit.math_label(r"n = 1:\ \sigma^2", color=th.INK_2).next_to(pts[0], UR, buff=0.1)
        cen = kit.math_label(r"n = N:\ 0", color=th.INK_2).next_to(pts[5], UP, buff=0.6)
        with self.narrate(
            "Two checks confirm the formula. "
            "At n equal to 1 the factor is 1, and a single draw has variance σ². "
            "At n equal to N the factor is zero, because a census has no sampling error. "
            "In between, for the six houses, the factor falls in a straight line. "
            "Survey books often write the same result another way: one minus n over N, times S y squared over n. "
            "Here S y squared divides the sum of squares by N minus 1, not N. "
            "The two forms are equal, and both factors are called the finite population correction. "
            "For the six houses, a half times 8.4 over 3 gives 1.4 again."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("At n equal to 1")
            self.play(FadeIn(pts[0], scale=0.5), FadeIn(one), run_time=0.7)
            t.wait_until("At n equal to N")
            self.play(FadeIn(pts[5], scale=0.5), FadeIn(cen), run_time=0.7)
            t.wait_until("In between")
            self.play(Create(line), LaggedStart(*[FadeIn(p, scale=0.5) for p in pts[1:5]], lag_ratio=0.2),
                      run_time=1.2)
            t.wait_until("Survey books")
            self.play(FadeIn(side[0]), run_time=0.9)
            t.wait_until("Here S y squared")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("For the six houses, a half")
            self.play(FadeIn(side[2]), run_time=0.7)

    def when_it_matters(self):
        self.slide("when-it-matters", "The correction matters only for big fractions",
                   book_section="s-deriving-the-finite-population-correction")
        ax = kit.axes([0, 50, 10], [0, 32, 10], width=8.4, height=3.8, x_numbers=[0, 10, 20, 30, 40, 50],
                      y_numbers=[0, 10, 20, 30], x_label=r"\text{sampling fraction } n/N\ (\%)",
                      y_label=r"\text{SE shrinks by } (\%)")
        self.place(ax)

        def shrink(f):
            return 100 * (1 - math.sqrt(1 - f / 100))

        curve = ax.plot(shrink, x_range=[0, 50, 0.25], color=self.color, stroke_width=th.STROKE_CURVE)
        marks = VGroup()
        for f, txt, dirn in [(5, r"5\%:\ 2.5\%", UR), (10, r"10\%:\ 5.1\%", UL), (50, r"50\%:\ 29\%", LEFT)]:
            dot = Dot(ax.c2p(f, shrink(f)), radius=0.08, color=th.ORANGE)
            lab = kit.math_label(txt, color=th.ORANGE)
            if f == 50:
                lab.next_to(dot, LEFT, buff=0.2)
                marks.add(VGroup(dot, lab))
                continue
            lab.move_to(ax.c2p(9, 14.5 if f == 5 else 21)).align_to(ax.c2p(3 if f == 5 else 15, 0), LEFT)
            foot = ax.c2p(5, 0)[0] if f == 5 else ax.c2p(16, 0)[0]
            lead = Line([foot, lab.get_bottom()[1] - 0.08, 0], dot.get_center(),
                        color=th.ORANGE, stroke_width=1.5, buff=0.1)
            marks.add(VGroup(dot, lead, lab))
        with self.narrate(
            "How much does the correction matter? "
            "The standard error is multiplied by the square root of the factor, which is close to one minus the "
            "sampling fraction. "
            "Here is how much the standard error shrinks as the fraction grows. "
            "At 5 percent, it shrinks by 2.5 percent, which is why the undergraduate lecture lets you drop it there. "
            "At 10 percent, 5 percent. "
            "Only when you sample half the population does it shrink by nearly 30 percent. "
            "A national survey samples a tiny fraction, so it never matters. "
            "A survey of one small college might sample a third of it, and there it matters a lot."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is how much")
            self.play(Create(curve), run_time=1.4)
            for m, frag in zip(marks, ["At 5 percent", "At 10 percent", "Only when"]):
                t.wait_until(frag)
                self.play(FadeIn(m, scale=0.8), run_time=0.6)

    def estimating_sy2(self):
        self.slide("estimating-sy2", "The sample variance estimates S²",
                   book_section="s-deriving-the-finite-population-correction")
        ax = kit.axes([0, 20, 2], [0, 1, 1], width=6.0, height=1.5, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20], x_label="s^2")
        cap = kit.label("s² from each of the 20 samples", size=th.SIZE_LABEL, color=th.INK_3)
        left = VGroup(ax, cap).arrange(DOWN, buff=0.3)
        side = VGroup(
            kit.formula(r"s^2 = \frac{1}{\binom{n}{2}}\sum_{i<j}\frac{(y_i - y_j)^2}{2}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[s^2] = S_y^2", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\widehat{\operatorname{Var}}(\bar y) = \Big(1 - \frac{n}{N}\Big)\frac{s^2}{n}",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.4)
        group = VGroup(side, left).arrange(RIGHT, buff=0.8)
        self.place(group)
        dots = stack_at(ax, S2_VALUES, radius=0.075, color=self.color)
        ml = kit.vline(ax, SY2_H, 0.95, color=th.INK)
        mt = kit.math_label(r"\text{average } 8.4 = S_y^2", color=th.INK).next_to(ax.c2p(SY2_H, 0.95), UP, buff=0.08)
        with self.narrate(
            "The formula needs S y squared, which you never know. "
            "The sample variance, dividing by n minus 1, estimates it without bias, and a pairing argument shows why. "
            "For any list of numbers, the variance with divisor one less than the count is the average of half "
            "the squared difference over all pairs. "
            "Chapter 2 proves that identity. "
            "Under simple random sampling, every pair of houses is equally likely to be a pair in the sample. "
            "So the average over sample pairs has expectation equal to the average over population pairs. "
            "Check it with the six houses: the 20 sample variances average exactly 8.4. "
            "So one minus n over N, times s² over n, is an unbiased estimate of the variance of the mean."
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.9)
            t.wait_until("Under simple random")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Check it")
            self.play(Create(ax), FadeIn(cap), LaggedStart(*[FadeIn(d, shift=DOWN * 0.2) for d in dots],
                                                           lag_ratio=0.08), run_time=1.8)
            self.play(Create(ml), FadeIn(mt), run_time=0.6)
            t.wait_until("So one minus")
            self.play(FadeIn(side[2]), run_time=0.8)

    # Proportions -------------------------------------------------------------

    def proportion_is_mean(self):
        self.slide("proportion-is-mean", "A proportion is a mean of zeros and ones",
                   book_section="s-sample-size-for-a-proportion-and-why-the-population-barely-matters")
        ax = kit.axes([0, 1, 0.1], [0, 0.3, 0.05], width=6.6, height=3.6, x_numbers=[0, 0.5, 1],
                      y_numbers=[0, 0.25], decimals=2, x_label="p", y_label="p(1-p)")
        side = VGroup(
            kit.prose(r"Code each person $1$ or $0$. Then $\hat p = \bar y$.", size=th.SIZE_SMALL, width=4.6),
            kit.formula(r"\sigma^2 = p(1-p)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Var}(\hat p) = \frac{p(1-p)}{n}\cdot\frac{N-n}{N-1}",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.8)
        self.place(group)
        curve = ax.plot(lambda p: p * (1 - p), x_range=[0, 1, 0.005], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        peak = VGroup(Dot(ax.c2p(0.5, 0.25), radius=0.08, color=th.ORANGE),
                      kit.math_label(r"0.25 \text{ at } p = 0.5", color=th.ORANGE))
        peak[1].next_to(peak[0], UP, buff=0.12)
        low = VGroup(Dot(ax.c2p(0.1, 0.09), radius=0.08, color=th.TEAL),
                     kit.math_label(r"0.09 \text{ at } 0.1", color=th.TEAL))
        low[1].next_to(low[0], RIGHT, buff=0.15)
        with self.narrate(
            "Most surveys ask yes-or-no questions. "
            "Code each answer as 1 for yes and 0 for no. "
            "Then the sample proportion is a sample mean, and everything so far applies. "
            "The population variance of zeros and ones is p times one minus p. "
            "So the variance of the sample proportion is p times one minus p over n, times the correction. "
            "That variance is largest at p equal to a half, where it is 0.25. "
            "If you know the proportion is near 0.1, the variance is only 0.09. "
            "When you do not know, plan for the worst case, a half."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("The population variance")
            self.play(Create(curve), FadeIn(side[1]), run_time=1.2)
            t.wait_until("So the variance")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("That variance is largest")
            self.play(FadeIn(peak), run_time=0.6)
            t.wait_until("If you know")
            self.play(FadeIn(low), run_time=0.6)

    def margin_to_n(self):
        self.slide("margin-to-n", "From a margin of error to a sample size",
                   book_section="s-sample-size-for-a-proportion-and-why-the-population-barely-matters")
        d = kit.Derivation([
            r"z_{0.025}\sqrt{\frac{p(1-p)}{n_0}} &= e",
            r"n_0 &= \frac{z_{0.025}^2\, p(1-p)}{e^2}",
            r"&= \frac{1.96^2 \times 0.25}{0.03^2} = 1067.1",
        ])
        notes = kit.bullets([
            r"Round up to $1{,}068$: $1{,}067$ people would miss $\pm 3$ points, narrowly.",
            r"If $p$ is near $0.1$: $n_0 = 384.1$, so $385$.",
        ], size=th.SIZE_SMALL, width=8.0, marker_color=self.color)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "A survey designer usually states a margin of error: within 3 percentage points, with about 95 percent "
            "confidence. "
            "By the normal approximation, that margin is 1.96 standard errors. "
            "Chapter 12 supplies that approximation; here you only need the number 1.96. "
            "Ignore the correction for a moment, and solve for the sample size, n nought. "
            "It is 1.96 squared times p times one minus p, over the margin squared. "
            "With the worst case p of a half and a margin of 0.03, that is about 1067. "
            "A sample size is always rounded up, because 1067 people would give a margin a hair wider than 3 points. "
            "So you need one thousand and sixty-eight. "
            "If you knew p was near 0.1, you would need only 385. "
            "Guessing p wrongly in that direction is risky, so the worst case is the safe default."
        ) as t:
            t.wait_until("By the normal")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Ignore the correction")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("With the worst")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("A sample size is always")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("If you knew")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def correction_back(self):
        self.slide("correction-back", "Putting the correction back",
                   book_section="s-sample-size-for-a-proportion-and-why-the-population-barely-matters")
        d = kit.Derivation([
            r"\frac{p(1-p)}{n}\cdot\frac{N-n}{N-1} &= \frac{p(1-p)}{n_0}",
            r"\frac{N}{n} - 1 &= \frac{N-1}{n_0}",
            r"n &= \frac{n_0\, N}{N - 1 + n_0}",
        ])
        ex = kit.prose(r"A college of $N = 2{,}000$: $n = 1067.1 \times 2000 / 3066.1 = 696.1$, so $697$.",
                       size=th.SIZE_SMALL, width=None)
        col = VGroup(d, ex).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Put the correction back in. "
            "You want the corrected variance to equal the variance that n nought would give without it. "
            "Cancel p times one minus p, and rearrange. "
            "The sample size you need is n nought times N, over N minus 1 plus n nought. "
            "For a college of two thousand students, that is 697, about two thirds of n nought. "
            "The correction pays off here, because 697 is a third of the whole college."
        ) as t:
            t.wait_until("You want")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Cancel")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The sample size you need")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("For a college")
            self.play(FadeIn(ex, shift=UP * 0.1), run_time=0.8)

    def population_barely_matters(self):
        self.slide("population-barely-matters", "The population size barely matters",
                   book_section="s-sample-size-for-a-proportion-and-why-the-population-barely-matters")
        ax = kit.axes([3, 9.5, 1], [0, 1250, 250], width=9.4, height=3.8, y_numbers=[0, 250, 500, 750, 1000],
                      x_label=r"N")
        self.place(ax)
        xl = VGroup(*[kit.math_label(f"10^{{{v}}}", size=th.SIZE_LABEL - 2).next_to(ax.c2p(v, 0), DOWN, buff=0.16)
                      for v in range(3, 10)])
        curve = ax.plot(lambda v: corrected(N0, 10**v), x_range=[3, 9.5, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        cap = DashedLine(ax.c2p(3, N0), ax.c2p(9.5, N0), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        cap_l = kit.math_label(r"n_0 = 1067", color=th.INK_3).next_to(ax.c2p(3.05, N0), UP, buff=0.08)
        cap_l.align_to(ax.c2p(3.05, 0), LEFT)
        labels = ["2000", "20000", "200000", r"1.4\text{ billion}"]
        pts = VGroup()
        for p, n, lab in zip(POPS, POP_N, labels):
            dot = Dot(ax.c2p(math.log10(p), n), radius=0.08, color=th.ORANGE)
            name = lab if "billion" in lab else f"{int(lab):,}"
            t = kit.math_label(rf"{name}:\ {n:,}".replace(",", "{,}"), color=th.ORANGE)
            t.next_to(dot, {2_000: DR, 20_000: DR, 200_000: UP}.get(p, DOWN), buff=0.12)
            pts.add(VGroup(dot, t))
        with self.narrate(
            "Here is the required sample size against the population size, on a logarithmic scale. "
            "For a population of two thousand, you need 697. "
            "For twenty thousand, one thousand and fourteen. "
            "For two hundred thousand, one thousand and sixty-two. "
            "For India's 1.4 billion, one thousand and sixty-eight. "
            "Past a few hundred thousand, the curve is flat against n nought. "
            "A poll of a whole country and a poll of one city need the same sample for the same precision, "
            "provided both samples are random. "
            "Precision depends on how many people you ask, not on what fraction of the population they are."
        ) as t:
            self.play(Create(ax), FadeIn(xl), Create(cap), FadeIn(cap_l), run_time=0.9)
            self.play(Create(curve), run_time=1.2)
            for p, frag in zip(pts, ["For a population", "For twenty", "For two hundred", "For India"]):
                t.wait_until(frag)
                self.play(FadeIn(p, scale=0.8), run_time=0.5)

    def square_root_law(self):
        self.slide("square-root-law", "Halving the margin costs four times the sample",
                   book_section="s-sample-size-for-a-proportion-and-why-the-population-barely-matters")
        ax = kit.axes([0, 5000, 1000], [0, 7, 1], width=9.0, height=3.8,
                      x_numbers=[0, 1000, 2000, 3000, 4000, 5000], y_numbers=[0, 2, 4, 6], x_label="n",
                      y_label=r"\text{margin } e \text{ (points)}")
        self.place(ax)
        curve = ax.plot(lambda n: 100 * Z * 0.5 / math.sqrt(n), x_range=[200, 5000, 10], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        pts = VGroup()
        for n, e, d in [(385, 5.0, RIGHT), (1068, 3.0, UR), (4269, 1.5, UP)]:
            dot = Dot(ax.c2p(n, e), radius=0.08, color=th.ORANGE)
            lab = kit.math_label(rf"n = {n:,}:\ \pm{e:g}".replace(",", "{,}"), color=th.ORANGE)
            lab.next_to(dot, d, buff=0.15)
            pts.add(VGroup(dot, lab))
        with self.narrate(
            "The margin falls with the square root of the sample size, so precision gets expensive. "
            "Here is the worst-case margin against n. "
            "For 5 points you need 385 people. "
            "For 3 points, one thousand and sixty-eight. "
            "For one and a half points, half of 3, you need four thousand two hundred and sixty-nine: four times as many. "
            "The early interviews buy a lot of precision; the later ones buy very little. "
            "That is why so many national polls stop at about a thousand."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Here is the worst")
            self.play(Create(curve), run_time=1.2)
            for p, frag in zip(pts, ["For 5 points", "For 3 points", "For one and a half"]):
                t.wait_until(frag)
                self.play(FadeIn(p, scale=0.8), run_time=0.5)

    # Stratified allocation ---------------------------------------------------

    def commute_strata(self):
        self.slide("commute-strata", "A city in four zones", book_section="s-neyman-allocation-derived")
        rows = [[z.capitalize(), f"{w:.1f}", f"{m:g}", f"{s:g}"] for z, w, m, s in zip(ZONES, W, MU_Z, SD_Z)]
        tab = kit.table(rows, header=["Zone", r"Share $W_h$", r"Mean $\mu_h$", r"SD $S_h$"], align=["l", "c", "c", "c"])
        ax = kit.axes([0, 140, 20], [0, 0.03, 0.01], width=6.0, height=3.0, show_y_axis=False,
                      x_numbers=[0, 40, 80, 120], x_label=r"\text{minutes}")
        group = VGroup(tab, ax).arrange(RIGHT, buff=0.7)
        self.place(group)
        cols = [self.color, th.ORANGE, th.PURPLE, th.BAD]

        def comp(h):
            a = (MU_Z[h] / SD_Z[h]) ** 2
            sc = SD_Z[h] ** 2 / MU_Z[h]
            return lambda x: W[h] * stats.gamma.pdf(x, a, scale=sc)

        parts = VGroup(*[ax.plot(comp(h), x_range=[0.5, 140, 0.5], color=cols[h], stroke_width=3)
                         for h in range(4)])
        total = ax.plot(lambda x: sum(comp(h)(x) for h in range(4)), x_range=[0.5, 140, 0.5], color=th.INK,
                        stroke_width=2).set_stroke(opacity=0.6)
        leg = kit.legend([(rf"\text{{{z}}}", c) for z, c in zip(ZONES, cols)] + [(r"\text{city}", th.INK_3)])
        leg.next_to(ax.c2p(60, 0.028), RIGHT, buff=0)
        with self.narrate(
            "Here is a fresh example for stratification. "
            "A transport office wants the mean commute time in a city with four zones. "
            "The central zone holds 40 percent of workers, with short commutes, about 20 minutes, and little spread. "
            "The rural zone holds only 10 percent, but its commutes average 70 minutes, with a standard deviation of 30. "
            "The office knows the shares from a census, and guesses the means and spreads from last year's survey. "
            "Overall the mean is 33 minutes and the standard deviation about 20. "
            "The budget pays for 190 interviews."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), Create(ax), run_time=0.8)
            t.wait_until("The central zone")
            self.play(FadeIn(VGroup(*tab.cells[1])), Create(parts[0]), run_time=0.8)
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), Create(parts[1]),
                      Create(parts[2]), run_time=0.9)
            t.wait_until("The rural zone")
            self.play(FadeIn(VGroup(*tab.cells[4])), Create(parts[3]), run_time=0.8)
            t.wait_until("Overall the mean")
            self.play(Create(total), FadeIn(leg), run_time=1.0)

    def _alloc_axes(self):
        ax = kit.axes([0, 4, 1], [0, 90, 20], width=6.4, height=3.4, y_numbers=[0, 20, 40, 60, 80])
        return ax

    def _alloc_bars(self, ax, values, color, offset, width=0.36, opacity=0.55):
        g = VGroup()
        for h, v in enumerate(values):
            x0 = h + 0.5 + offset - width / 2
            p0, p1 = ax.c2p(x0, 0), ax.c2p(x0 + width, v)
            r = Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color,
                          fill_opacity=opacity, stroke_color=color, stroke_width=1.5)
            r.move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0])
            g.add(r)
        return g

    def _zone_labels(self, ax):
        return VGroup(*[kit.label(z, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(h + 0.5, 0), DOWN,
                                                                                    buff=0.18)
                        for h, z in enumerate(ZONES)])

    def allocation_problem(self):
        self.slide("allocation-problem", "How should 190 interviews be split?",
                   book_section="s-neyman-allocation-derived")
        side = VGroup(
            kit.formula(r"\bar y_{\text{st}} = \sum_h W_h\, \bar y_h", size=th.SIZE_MATH_SMALL),
            kit.formula(r"V = \sum_{h=1}^{H} \frac{W_h^2 S_h^2}{n_h}", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\text{minimise } V \text{ subject to } \sum_h n_h = n", size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = self._alloc_axes()
        group = VGroup(side, ax).arrange(RIGHT, buff=0.8)
        self.place(group)
        zl = self._zone_labels(ax)
        bars = self._alloc_bars(ax, PROP_N, th.INK_4, 0, width=0.5)
        vals = VGroup(*[kit.math_label(f"{v:g}", color=th.INK_3).next_to(b, UP, buff=0.08)
                        for v, b in zip(PROP_N, bars)])
        with self.narrate(
            "The stratified estimate weights each zone's sample mean by the zone's share. "
            "For large strata its variance is the sum of W h squared times S h squared, over n h. "
            "The question is how to choose the n h, given that they must add up to 190. "
            "The undergraduate lecture split its sample equally across equal strata. "
            "The natural first answer here is proportional allocation: give each zone its share of the interviews. "
            "That means 76, 57, 38, and 19. "
            "Is that the best you can do?"
        ) as t:
            self.play(FadeIn(side[0]), run_time=0.8)
            t.wait_until("For large strata")
            self.play(FadeIn(side[1]), run_time=0.8)
            t.wait_until("The question is")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("The natural first")
            self.play(Create(ax), FadeIn(zl), run_time=0.7)
            t.wait_until("That means")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.2), FadeIn(vals),
                      run_time=1.2)

    def cauchy_schwarz(self):
        self.slide("cauchy-schwarz", "One inequality finds the best split", book_section="s-neyman-allocation-derived")
        d = kit.Derivation([
            r"\Big(\sum_h W_h S_h\Big)^2 &= \Big(\sum_h \frac{W_h S_h}{\sqrt{n_h}}\cdot\sqrt{n_h}\Big)^2",
            r"&\le \Big(\sum_h \frac{W_h^2 S_h^2}{n_h}\Big)\Big(\sum_h n_h\Big) = V\cdot n",
            r"V &\ge \frac{(\sum_h W_h S_h)^2}{n}",
        ])
        note = kit.prose(r"Equality when $W_h S_h/\sqrt{n_h} \propto \sqrt{n_h}$, that is $n_h \propto W_h S_h$.",
                         size=th.SIZE_SMALL, width=None)
        col = VGroup(d, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The Cauchy-Schwarz inequality settles the question in one line. "
            "Write each W h S h as a product: W h S h over root n h, times root n h. "
            "Cauchy-Schwarz says the square of a sum of products is at most the product of the sums of squares. "
            "One sum of squares is V, and the other is the total sample size. "
            "So V can never fall below the sum of W h S h, squared, over n, whatever allocation you choose. "
            "Equality holds when the two vectors are proportional, which happens when each n h is proportional "
            "to W h times S h."
        ) as t:
            t.wait_until("Write each")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Cauchy-Schwarz says")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So V can never")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Equality holds")
            self.play(FadeIn(note, shift=UP * 0.1), run_time=0.8)

    def neyman_rule(self):
        self.slide("neyman-rule", "Sample where strata are big and variable",
                   book_section="s-neyman-allocation-derived")
        rule = kit.formula(r"n_h = n\,\frac{W_h S_h}{\sum_k W_k S_k}", size=th.SIZE_MATH)
        sub = kit.prose(r"$\sum_k W_k S_k = 11.4$", size=th.SIZE_SMALL, width=None)
        side = VGroup(rule, sub).arrange(DOWN, buff=0.4)
        ax = self._alloc_axes()
        group = VGroup(side, ax).arrange(RIGHT, buff=0.8)
        self.place(group)
        zl = self._zone_labels(ax)
        prop = self._alloc_bars(ax, PROP_N, th.INK_4, -0.2)
        ney = self._alloc_bars(ax, NEY_N, self.color, 0.2)
        nv = VGroup(*[kit.math_label(f"{v:.0f}", color=self.color).next_to(b, UP, buff=0.08)
                      for v, b in zip(NEY_N, ney)])
        pv = VGroup(*[kit.math_label(f"{v:.0f}", color=th.INK_3).next_to(b, UP, buff=0.08)
                      for v, b in zip(PROP_N, prop)])
        leg = kit.legend([(r"\text{proportional}", th.INK_4), (r"\text{Neyman}", self.color)])
        leg.next_to(ax.c2p(2.3, 88), RIGHT, buff=0)
        with self.narrate(
            "That is Neyman allocation. "
            "Give each stratum interviews in proportion to its share times its standard deviation. "
            "For the city, the shares times the spreads sum to 11.4. "
            "Proportional allocation gave 76, 57, 38, and 19. "
            "Neyman allocation gives 40, 50, 50, and 50. "
            "It takes interviews from the large, calm central zone and hands them to the small, variable rural zone. "
            "A stratum that is big, or variable, needs more interviews. "
            "Notice that Neyman allocation over-samples the rural zone, so its sample is not self-weighting. "
            "You must still weight each zone's mean by its share, never pool the 190 answers."
        ) as t:
            self.play(Write(rule), run_time=1.0)
            t.wait_until("For the city")
            self.play(FadeIn(sub), run_time=0.6)
            t.wait_until("Proportional allocation gave")
            self.play(Create(ax), FadeIn(zl), FadeIn(prop), FadeIn(pv), run_time=0.9)
            t.wait_until("Neyman allocation gives")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in ney], lag_ratio=0.2), FadeIn(nv), FadeIn(leg),
                      run_time=1.2)

    def variance_split(self):
        self.slide("variance-split", "The variance splits into within and between",
                   book_section="s-neyman-allocation-derived")
        f = kit.formula(r"\sigma^2", "=", r"\sum_h W_h S_h^2", "+", r"\sum_h W_h(\mu_h - \mu)^2",
                        size=th.SIZE_MATH)
        nums = kit.formula(r"415.4 = 179.4 + 236.0", size=th.SIZE_MATH)
        nums.next_to(f, DOWN, buff=0.35)
        total_w = 10.0
        wa = total_w * WITHIN / SIG2_C
        bar_w = Rectangle(width=wa, height=0.55, fill_color=th.TEAL, fill_opacity=0.6, stroke_width=0)
        bar_b = Rectangle(width=total_w - wa, height=0.55, fill_color=th.ORANGE, fill_opacity=0.6, stroke_width=0)
        bar = VGroup(bar_w, bar_b).arrange(RIGHT, buff=0)
        lw = kit.label("within strata", size=th.SIZE_LABEL, color=th.TEAL).next_to(bar_w, DOWN, buff=0.15)
        lb = kit.label("between strata", size=th.SIZE_LABEL, color=th.ORANGE).next_to(bar_b, DOWN, buff=0.15)
        gaps = VGroup(
            kit.formula(r"n V_{\text{SRS}} - n V_{\text{prop}} = 236.0", size=th.SIZE_MATH_SMALL),
            kit.formula(r"n V_{\text{prop}} - n V_{\text{Ney}} = \sum_h W_h (S_h - \bar S)^2 = 49.4",
                        size=th.SIZE_MATH_SMALL),
        ).arrange(DOWN, buff=0.3)
        col = VGroup(VGroup(f, nums), VGroup(bar, lw, lb), gaps).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Why does stratifying help, and why does Neyman help more? "
            "The population variance splits into two parts. "
            "The within part is the average variance inside the zones. "
            "The between part is how far the zone means sit from the overall mean. "
            "For the city, 415.4 is 179.4 within plus 236.0 between. "
            "Any stratification, even proportional, removes the between part entirely. "
            "Neyman then removes a further piece: the spread of the zone standard deviations around their average, "
            "here 49.4. "
            "If every zone were equally variable, that piece would be zero, and proportional allocation would "
            "already be best."
        ) as t:
            self.play(FadeIn(f), run_time=0.9)
            t.wait_until("The within part")
            self.play(GrowFromEdge(bar_w, LEFT), FadeIn(lw), run_time=0.8)
            t.wait_until("The between part")
            self.play(GrowFromEdge(bar_b, LEFT), FadeIn(lb), run_time=0.8)
            t.wait_until("For the city")
            self.play(FadeIn(nums), run_time=0.8)
            t.wait_until("Any stratification")
            self.play(FadeIn(gaps[0]), run_time=0.8)
            t.wait_until("Neyman then")
            self.play(FadeIn(gaps[1]), run_time=0.8)

    def three_designs(self):
        self.slide("three-designs", "Three designs, 190 interviews each", book_section="s-neyman-allocation-derived")
        rows = [
            ["Simple random sample", rf"${SIG2_C:.1f}/190 = {V_SRS:.3f}$", f"{math.sqrt(V_SRS):.2f}"],
            ["Proportional, 76, 57, 38, 19", rf"${WITHIN:.1f}/190 = {V_PROP:.3f}$", f"{math.sqrt(V_PROP):.2f}"],
            ["Neyman, 40, 50, 50, 50", rf"${SBAR:.1f}^2/190 = {V_NEY:.3f}$", f"{math.sqrt(V_NEY):.2f}"],
        ]
        tab = kit.table(rows, header=["Design", "Variance", "SE (minutes)"], align=["l", "l", "c"],
                        size=th.SIZE_SMALL, highlight_rows=[2])
        note = kit.prose(rf"A simple random sample would need ${SIG2_C / V_NEY:.0f}$ interviews to match Neyman.",
                         size=th.SIZE_SMALL, width=None)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here are the three designs side by side, each with 190 interviews. "
            "A simple random sample has a standard error of 1.48 minutes. "
            "Proportional allocation cuts it to 0.97, by removing the between-zone variance. "
            "Neyman allocation cuts it further, to 0.83. "
            "To match Neyman's precision, a simple random sample would need 607 interviews, more than three "
            "times as many. "
            "Knowing the zones before you sample, and roughly how variable each one is, is worth a great deal."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            for r, frag in zip([1, 2, 3], ["A simple random", "Proportional allocation", "Neyman allocation"]):
                t.wait_until(frag)
                anims = [FadeIn(VGroup(*tab.cells[r]))]
                if r == 3:
                    anims.append(FadeIn(tab.bands))
                self.play(*anims, run_time=0.7)
            t.wait_until("To match")
            self.play(FadeIn(note), run_time=0.7)

    def guessing_sds(self):
        self.slide("guessing-sds", "A rough guess at the spreads is enough", book_section="s-neyman-allocation-derived")
        rows = [
            ["True SDs 6, 10, 15, 30", "40, 50, 50, 50", f"{math.sqrt(V_NEY):.2f}"],
            ["Guessed SDs 10, 10, 15, 20", ", ".join(str(v) for v in GUESS_N), f"{math.sqrt(V_GUESS):.2f}"],
            ["All SDs equal (proportional)", "76, 57, 38, 19", f"{math.sqrt(V_PROP):.2f}"],
        ]
        tab = kit.table(rows, header=["Allocation from", "Interviews", "SE"], align=["l", "l", "c"],
                        size=th.SIZE_SMALL)
        notes = kit.bullets([
            rf"The guess costs ${100 * (V_GUESS / V_NEY - 1):.0f}\%$ in variance; ignoring spreads costs "
            rf"${100 * (V_PROP / V_NEY - 1):.0f}\%$.",
            r"Variance is flat near its minimum, so allocation errors cost little.",
        ], size=th.SIZE_SMALL, width=10.5, marker_color=self.color)
        col = VGroup(tab, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Neyman allocation needs the standard deviations, which you only guess. "
            "How much does a poor guess cost? "
            "Suppose the office guessed 10, 10, 15, and 20, badly underestimating the rural spread. "
            "The allocation becomes 63, 48, 47, and 32, and the standard error is 0.87, against 0.83 for the "
            "true values. "
            "That is 10 percent more variance. "
            "Ignoring the spreads altogether, which is proportional allocation, costs 38 percent. "
            "The variance is flat near its minimum, so a rough guess captures most of the gain."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("Suppose the office")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("That is 10 percent")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Ignoring the spreads")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("The variance is flat")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    # Clusters ----------------------------------------------------------------

    def clinic_clusters(self):
        self.slide("clinic-clusters", "Patients come in clinics", book_section="s-clustering-and-the-design-effect")
        ax = kit.axes([0, 25, 1], [80, 165, 20], width=11.0, height=3.9, y_numbers=[80, 100, 120, 140, 160],
                      x_label=r"\text{clinic}", y_label=r"\text{mmHg}")
        self.place(ax)
        g = kit.rng(1015)
        dots = VGroup()
        means = VGroup()
        for c in range(K_CL):
            vals = CL_FIRST[c]
            xs = c + 1 + g.uniform(-0.28, 0.28, M_CL)
            dots.add(VGroup(*[Dot(ax.c2p(x, min(max(v, 81), 164)), radius=0.035, color=self.color, fill_opacity=0.6,
                                  stroke_width=0) for x, v in zip(xs, vals)]))
            means.add(Line(ax.c2p(c + 0.6, vals.mean()), ax.c2p(c + 1.4, vals.mean()), color=th.ORANGE,
                           stroke_width=4))
        overall = DashedLine(ax.c2p(0, 120), ax.c2p(25, 120), color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        with self.narrate(
            "Clustering is the design most likely to fool you. "
            "A health team measures blood pressure in 24 clinics, 25 patients each: 600 patients in all. "
            "Patients at one clinic share a neighbourhood, a doctor, and a measuring device, so their readings "
            "are a little alike. "
            "The orange bars are the clinic means. "
            "They wander from clinic to clinic more than 25 independent readings would allow. "
            "The correlation between two patients in the same clinic is the intraclass correlation, rho. "
            "Here it is 0.05, which looks negligible. "
            "It is not."
        ) as t:
            self.play(Create(ax), Create(overall), run_time=0.8)
            t.wait_until("A health team")
            self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.05), run_time=2.0)
            t.wait_until("The orange bars")
            self.play(LaggedStart(*[Create(m) for m in means], lag_ratio=0.04), run_time=1.2)

    def design_effect(self):
        self.slide("design-effect", "The design effect, derived", book_section="s-clustering-and-the-design-effect")
        d = kit.Derivation([
            r"\operatorname{Var}(\text{one clinic's mean}) &= \frac{1}{m^2}\big[m\sigma^2 + m(m-1)\rho\sigma^2\big]",
            r"&= \frac{\sigma^2}{m}\big[1 + (m-1)\rho\big]",
            r"\operatorname{Var}(\bar y) &= \frac{\sigma^2}{km}\big[1 + (m-1)\rho\big] = "
            r"\frac{\sigma^2}{n}\big[1 + (m-1)\rho\big]",
        ])
        tags = VGroup(
            kit.label("design effect:  1 + (m − 1)ρ", size=th.SIZE_BODY, color=self.color),
            kit.label("effective sample size:  n / design effect", size=th.SIZE_BODY, color=self.color),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col = VGroup(d, tags).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is what that correlation costs. "
            "A clinic's mean of m patients has m variance terms, and m times m minus 1 covariance terms, each "
            "equal to rho σ². "
            "Divide by m squared, and the variance is σ² over m, times one plus m minus 1 times rho. "
            "Clinics are independent, so averaging k of them divides by k. "
            "The variance of the overall mean is σ² over n, the textbook formula, times one plus m minus 1 times rho. "
            "That factor is the design effect. "
            "Divide the sample size by it, and you get the effective sample size: the number of independent "
            "readings your clustered sample is worth."
        ) as t:
            t.wait_until("A clinic's mean")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Divide by m squared")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Clinics are independent")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("That factor")
            self.play(FadeIn(tags[0]), run_time=0.6)
            t.wait_until("Divide the sample")
            self.play(FadeIn(tags[1]), run_time=0.6)

    def effective_n(self):
        self.slide("effective-n", "Six hundred patients, worth 273", book_section="s-clustering-and-the-design-effect")
        d = kit.Derivation([
            r"1 + (m-1)\rho &= 1 + 24 \times 0.05 = 2.2",
            r"n_{\text{eff}} &= 600 / 2.2 \approx 273",
            r"\sigma/\sqrt{600} &= 0.61 \text{ mmHg, the naive SE}",
            r"0.61 \times \sqrt{2.2} &= 0.91 \text{ mmHg, the true SE}",
        ])
        warn = kit.callout("warning", r"A small $\rho$ does large damage, because it is multiplied by $m - 1$.",
                           self.tier, width=10.5, size=th.SIZE_SMALL)
        col = VGroup(d, warn).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Put in the clinic numbers. "
            "With 25 patients per clinic and rho of 0.05, the design effect is one plus 24 times 0.05: 2.2. "
            "So the 600 patients are worth about 273 independent ones. "
            "Take the standard deviation of blood pressure as 15. "
            "An analysis that treats the 600 as independent reports a standard error of 0.61. "
            "The true standard error is 0.61 times root 2.2: about 0.91, half as large again. "
            "A correlation of 0.05 does this much damage because it is multiplied by 24."
        ) as t:
            t.wait_until("With 25 patients")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("So the 600")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("An analysis")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("The true standard")
            self.play(d.show(3), run_time=0.9)
            t.wait_until("A correlation of 0.05")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    def cluster_sim(self):
        self.slide("cluster-sim", "Simulated: the naive standard error is too small",
                   book_section="s-clustering-and-the-design-effect")
        ax = kit.axes([116, 124, 1], [0, 0.55, 0.1], width=8.6, height=3.8, show_y_axis=False,
                      x_numbers=[116, 118, 120, 122, 124], x_label=r"\bar y")
        self.place(ax)
        edges = np.linspace(116, 124, 41)
        hist = kit.RunningHistogram(ax, edges, color=self.color, fill_opacity=0.3)
        self.add(hist.bars)
        naive = ax.plot(lambda x: stats.norm.pdf(x, 120, SE_NAIVE), x_range=[116, 124, 0.02], color=th.BAD,
                        stroke_width=3)
        true = ax.plot(lambda x: stats.norm.pdf(x, 120, SE_TRUE), x_range=[116, 124, 0.02], color=th.INK,
                       stroke_width=3)
        leg = kit.legend([(r"\text{naive, SE } 0.61", th.BAD), (r"\text{design effect, SE } 0.91", th.INK),
                          (rf"\text{{simulated, SD }} {CL_SD:.2f}", self.color)])
        leg.next_to(ax.c2p(121.6, 0.52), RIGHT, buff=0)
        batches = [CL_MEANS[:200], CL_MEANS[200:1000], CL_MEANS[1000:]]
        with self.narrate(
            "The undergraduate lecture sketched this failure; the design effect now predicts its size. "
            "Check it by simulation. "
            "Draw four thousand clustered samples, with rho of 0.05, and record each overall mean. "
            "Here is the histogram building up. "
            "The red curve is what the naive standard error promises. "
            "It is far too narrow. "
            "The black curve uses the design effect, and it fits. "
            "The simulated standard deviation is 0.89, while the naive standard error computed inside each sample "
            "averages 0.61. "
            "Every one of those samples would have reported more precision than it had. "
            "Their nominal 95 percent intervals cover the true mean only about 82 percent of the time."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Here is the histogram")
            for b in batches:
                hist.add(b)
                self.play(hist.update(), run_time=0.8)
            t.wait_until("The red curve")
            self.play(Create(naive), run_time=1.0)
            t.wait_until("The black curve")
            self.play(Create(true), run_time=1.0)
            t.wait_until("The simulated standard")
            self.play(FadeIn(leg), run_time=0.7)

    def fewer_per_cluster(self):
        self.slide("fewer-per-cluster", "Many small clusters beat a few big ones",
                   book_section="s-clustering-and-the-design-effect")
        ax = kit.axes([0, 50, 10], [0, 11, 2], width=6.0, height=3.6, x_numbers=[0, 10, 20, 30, 40, 50],
                      y_numbers=[0, 2, 4, 6, 8, 10], x_label="m", y_label=r"\text{design effect}")
        rows = []
        for m in (5, 10, 25):
            dd = 1 + (m - 1) * RHO
            rows.append([rf"${600 // m} \times {m}$", f"{dd:.2f}", f"{600 / dd:.0f}"])
        tab = kit.table(rows, header=[r"Clinics $\times$ patients", "Effect", r"$n_{\text{eff}}$"], align=["l", "c", "c"],
                        size=th.SIZE_SMALL)
        group = VGroup(ax, tab).arrange(RIGHT, buff=1.0)
        self.place(group)
        cols = [th.TEAL, self.color, th.BAD]
        lines = VGroup()
        labs = VGroup()
        for r, c in zip((0.01, 0.05, 0.2), cols):
            top = min(50, 1 + 10 / r)
            ln = ax.plot(lambda m, r=r: 1 + (m - 1) * r, x_range=[1, top, 0.5], color=c, stroke_width=3)
            lines.add(ln)
            end = ln.get_end()
            lab = kit.math_label(rf"\rho = {r:g}", color=c).next_to(end, UP, buff=0.12)
            lab.align_to(end, RIGHT)
            if r == 0.2:
                lab.next_to(end, LEFT, buff=0.15)
            labs.add(lab)
        with self.narrate(
            "The design effect grows in a straight line with the cluster size. "
            "Here it is for three intraclass correlations. "
            "With rho of 0.2, clusters of 50 give a design effect of nearly 11. "
            "So for a fixed total, spread the sample over more clusters. "
            "Six hundred patients as 120 clinics of 5 are worth 500 independent readings. "
            "As 60 clinics of 10, 414. "
            "As 24 clinics of 25, only 273. "
            "The catch is cost: each extra clinic means another visit, and the worked example at the end weighs "
            "that trade."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Here it is")
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.3), FadeIn(labs), run_time=1.6)
            t.wait_until("Six hundred patients")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("As 60")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.5)
            t.wait_until("As 24")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.5)

    def shop_sales(self):
        self.slide("shop-sales", "A shop whose week repeats", book_section="s-clustering-and-the-design-effect")
        ax = kit.axes([0, 7, 1], [0, 55, 10], width=7.6, height=3.6, y_numbers=[0, 10, 20, 30, 40, 50],
                      y_label=r"\text{sales (thousand rupees)}")
        side = kit.prose(r"$364$ days, $52$ identical weeks. Mean $30.14$; one day's SD $11.5$.",
                         size=th.SIZE_SMALL, width=3.8)
        group = VGroup(ax, side).arrange(RIGHT, buff=0.7)
        self.place(group)
        bars = kit.bars(ax, np.arange(8) - 0.0, WEEK, color=self.color, fill_opacity=0.5)
        for b in bars:
            b.stretch(0.75, 0)
        dl = VGroup(*[kit.label(d, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(i + 0.5, 0), DOWN,
                                                                                  buff=0.16)
                      for i, d in enumerate(DAYS)])
        vals = VGroup(*[kit.math_label(f"{v:g}", color=th.INK_3).next_to(b, UP, buff=0.08)
                        for v, b in zip(WEEK, bars)])
        mean = DashedLine(ax.c2p(0, SHOP_MU), ax.c2p(7, SHOP_MU), color=th.ORANGE, stroke_width=2.5)
        with self.narrate(
            "Systematic sampling, taking every k-th unit after a random start, can be very good or very bad. "
            "Here is a shop whose daily sales repeat every week: 20, 22, 21, and 23 thousand rupees from Monday "
            "to Thursday, then 30, 45, and 50 at the weekend. "
            "The year has 52 such weeks, 364 days. "
            "The true daily mean is 30.14. "
            "An auditor wants to estimate it from a sample of days, taking every k-th day from the ledger."
        ) as t:
            self.play(Create(ax), FadeIn(dl), run_time=0.8)
            t.wait_until("Here is a shop")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(vals),
                      run_time=1.6)
            t.wait_until("The year has")
            self.play(FadeIn(side), run_time=0.6)
            t.wait_until("The true daily")
            self.play(Create(mean), run_time=0.7)

    def _ledger(self, k, start):
        cells = VGroup()
        for i in range(35):
            r, c = divmod(i, 7)
            sq = Square(side_length=0.6, stroke_color=th.RULE_STRONG, stroke_width=1.5,
                        fill_color=th.RAISE, fill_opacity=1)
            sq.move_to([c * 0.68, -r * 0.68, 0])
            v = kit.label(f"{WEEK[c]:g}", size=th.SIZE_LABEL - 4, color=th.INK_3).move_to(sq)
            v.set_z_index(2)
            cells.add(VGroup(sq, v))
        heads = VGroup(*[kit.label(d, size=th.SIZE_LABEL - 4, color=th.INK_3).next_to(cells[i], UP, buff=0.12)
                         for i, d in enumerate(DAYS)])
        chosen = [i for i in range(35) if (i - start) % k == 0 and i >= start]
        return VGroup(heads, cells), chosen

    def _mark_cell(self, cell):
        return Square(side_length=cell[0].width, fill_color=self.color, fill_opacity=0.25,
                      stroke_color=self.color, stroke_width=2.5).move_to(cell[0])

    def every_seventh(self):
        self.slide("every-seventh", "Every seventh day: 52 copies of one day",
                   book_section="s-clustering-and-the-design-effect")
        ledger, chosen = self._ledger(7, 0)
        ax = kit.axes([15, 55, 5], [0, 1, 1], width=5.6, height=0.9, show_y_axis=False,
                      x_numbers=[20, 30, 40, 50], x_label=r"\text{estimate}")
        cap = kit.prose(rf"Seven possible estimates; SE ${SE7:.1f}$.", size=th.SIZE_SMALL, width=None)
        right = VGroup(ax, cap).arrange(DOWN, buff=0.5)
        group = VGroup(ledger, right).arrange(RIGHT, buff=0.9)
        self.place(group)
        cells = ledger[1]
        dots = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.09, color=self.color) for v in EST7])
        true = kit.vline(ax, SHOP_MU, 0.9, color=th.ORANGE)
        with self.narrate(
            "Take every seventh day, starting from a random day in the first week. "
            "Start on a Monday, and every sampled day is a Monday. "
            "Your 52 observations are 52 copies of one number, and the estimate is 20. "
            "Start on a Sunday, and it is 50. "
            "The seven possible starts give the seven weekday values, each with probability one seventh. "
            "The standard error is 11.5, the standard deviation of a single day. "
            "Fifty-two observations are worth one."
        ) as t:
            self.play(FadeIn(ledger), Create(ax), Create(true), run_time=0.8)
            t.wait_until("Start on a Monday")
            self.play(*[FadeIn(self._mark_cell(cells[i])) for i in chosen], run_time=0.8)
            t.wait_until("Your 52")
            self.play(FadeIn(dots[0], scale=0.5), run_time=0.5)
            t.wait_until("Start on a Sunday")
            self.play(FadeIn(dots[6], scale=0.5), run_time=0.5)
            t.wait_until("The seven possible")
            self.play(LaggedStart(*[FadeIn(dots[i], scale=0.5) for i in range(1, 6)], lag_ratio=0.2), run_time=1.0)
            t.wait_until("The standard error is")
            self.play(FadeIn(cap), run_time=0.6)

    def every_fifth(self):
        self.slide("every-fifth", "Every fifth day cycles through the week",
                   book_section="s-clustering-and-the-design-effect")
        ledger, chosen = self._ledger(5, 0)
        ax = kit.axes([15, 55, 5], [0, 1, 1], width=5.6, height=0.9, show_y_axis=False,
                      x_numbers=[20, 30, 40, 50], x_label=r"\text{estimate}")
        cap = kit.prose(rf"Five estimates, $30.01$ to $30.30$; SE ${SE5:.2f}$. "
                        rf"A random sample of $73$ days: SE ${SE_SRS73:.1f}$.", size=th.SIZE_SMALL, width=5.6)
        right = VGroup(ax, cap).arrange(DOWN, buff=0.5)
        group = VGroup(ledger, right).arrange(RIGHT, buff=0.9)
        self.place(group)
        cells = ledger[1]
        dots = VGroup(*[Dot(ax.c2p(v, 0.35), radius=0.09, color=self.color) for v in EST5])
        true = kit.vline(ax, SHOP_MU, 0.9, color=th.ORANGE)
        with self.narrate(
            "Take every fifth day instead. "
            "Five does not divide seven, so the sampled days step through the week: Monday, Saturday, Thursday, "
            "Tuesday, and so on. "
            "Each sample has 72 or 73 days and visits every weekday almost equally often. "
            "The five possible estimates run from 30.01 to 30.30, all within a third of the truth. "
            "The standard error is about 0.10. "
            "A simple random sample of 73 days would have a standard error of about 1.2. "
            "The same design is twelve times better than random sampling, or ten times worse, depending on whether "
            "k shares a period with the list."
        ) as t:
            self.play(FadeIn(ledger), Create(ax), Create(true), run_time=0.8)
            t.wait_until("Five does not")
            self.play(LaggedStart(*[FadeIn(self._mark_cell(cells[i])) for i in chosen], lag_ratio=0.15),
                      run_time=1.6)
            t.wait_until("The five possible")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.15), run_time=0.9)
            t.wait_until("The standard error is")
            self.play(FadeIn(cap), run_time=0.6)

    def one_random_start(self):
        self.slide("one-random-start", "One random start is one cluster",
                   book_section="s-clustering-and-the-design-effect")
        rows = kit.bullets([
            r"A systematic sample is a cluster sample with a single cluster: one random number picks every unit.",
            r"Its variance depends entirely on how the list is ordered.",
            r"It is one draw of one cluster, so it cannot estimate its own variance: $52$ Mondays all read $20$, "
            r"yet the SE is $11.5$.",
            r"Before using it, look for a period in the list: days of the week, house numbers, shifts.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color, buff=0.4)
        self.place(rows)
        with self.narrate(
            "Why does systematic sampling behave like this? "
            "One random number, the start, chooses the whole sample, so it is a cluster sample with a single "
            "cluster. "
            "Its variance depends entirely on how the list is ordered: a list sorted in a way that tracks the "
            "outcome helps, and a list with a period matching k ruins it. "
            "Worse, one sample cannot estimate its own variance. "
            "It is a single draw of a single cluster, and one draw says nothing about spread. "
            "Your 52 Mondays all read 20, so their spread is zero, yet the true standard error is 11.5. "
            "In practice, systematic sampling is cheap and usually adequate. "
            "Before you use it, look for a period in the list."
        ) as t:
            for row, frag in zip(rows, ["One random number", "Its variance", "Worse", "Before you use"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Bias --------------------------------------------------------------------

    def bad_frame(self):
        self.slide("bad-frame", "A frame that misses the top tenth",
                   book_section="s-simulating-bias-against-sampling-error")
        ax = kit.axes([0, 60, 10], [0, 0.065, 0.02], width=9.6, height=3.6, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40, 50, 60], x_label=r"\text{mobile data per month (GB)}")
        self.place(ax)
        edges = np.linspace(0, 60, 61)
        cut = float(np.quantile(POP, 0.9))
        h = hist_heights(POP, edges)
        keep = kit.bars(ax, edges, np.where(edges[:-1] < cut, h, 0), color=self.color, fill_opacity=0.35)
        lost = kit.bars(ax, edges, np.where(edges[:-1] >= cut, h, 0), color=th.BAD, fill_opacity=0.35)
        mu_l = kit.vline(ax, MU_P, 0.06, color=th.INK)
        mu_t = kit.math_label(rf"\mu = {MU_P:.1f}", color=th.INK).next_to(ax.c2p(MU_P, 0.06), UR, buff=0.05)
        fr_l = kit.vline(ax, FRAME.mean(), 0.06, color=th.BAD)
        fr_t = kit.math_label(rf"\text{{frame mean }} {FRAME.mean():.1f}", color=th.BAD).next_to(
            ax.c2p(FRAME.mean(), 0.06), UL, buff=0.05)
        miss = kit.label("missing from the frame", size=th.SIZE_LABEL, color=th.BAD).next_to(
            ax.c2p(cut + 2, 0.013), UR, buff=0.05)
        with self.narrate(
            "The last question is about bias. "
            "Here is a skewed population: the monthly mobile data use of fifteen thousand subscribers. "
            "Its mean is 16.1 gigabytes, and its standard deviation is 8.1. "
            "Suppose the frame misses the heaviest users, the top 10 percent, perhaps because they hold business "
            "contracts kept on a separate list. "
            "The frame still holds thirteen thousand five hundred subscribers. "
            "But its mean is 14.2, nearly two gigabytes too low. "
            "Nothing inside the frame warns you: every subscriber in it is real, and every record is accurate. "
            "Sampling from this frame, how does the error behave as n grows?"
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Here is a skewed")
            self.play(FadeIn(keep), FadeIn(lost), run_time=1.0)
            t.wait_until("Its mean is")
            self.play(Create(mu_l), FadeIn(mu_t), run_time=0.6)
            t.wait_until("Suppose the frame")
            self.play(lost.animate.set_fill(opacity=0.12), FadeIn(miss), run_time=0.8)
            t.wait_until("But its mean")
            self.play(Create(fr_l), FadeIn(fr_t), run_time=0.6)

    def bias_stays(self):
        self.slide("bias-stays", "The spread shrinks; the bias stays",
                   book_section="s-simulating-bias-against-sampling-error")
        panels = VGroup()
        axes = []
        tops = {}
        for n in (100, 400, 1600):
            srs, bad = DRAWS[n]
            e = np.linspace(12, 19, 71)
            tops[n] = 1.1 * float(max(hist_heights(srs, e).max(), hist_heights(bad, e).max()))
            ax = kit.axes([12, 19, 1], [0, tops[n], tops[n] / 2], width=8.4, height=1.15, show_y_axis=False,
                          x_numbers=[12, 13, 14, 15, 16, 17, 18, 19] if n == 1600 else None)
            lab = kit.math_label(f"n = {n:,}".replace(",", "{,}"), size=th.SIZE_LABEL, color=th.INK_2)
            panels.add(VGroup(lab, ax).arrange(RIGHT, buff=0.4))
            axes.append(ax)
        panels.arrange(DOWN, buff=0.3)
        for pnl, ax in zip(panels, axes):
            pnl.shift(RIGHT * (axes[2].c2p(12, 0)[0] - ax.c2p(12, 0)[0]))
        leg = kit.legend([(r"\text{random sample}", self.color), (r"\text{bad frame}", th.BAD)])
        cover = kit.prose(rf"Bad-frame $95\%$ intervals that contain $\mu$: ${100 * COVER[100]:.0f}\%$ at "
                          rf"$n = 100$, ${100 * COVER[400]:.0f}\%$ at $400$, ${100 * COVER[1600]:.0f}\%$ at "
                          r"$1{,}600$.", size=th.SIZE_SMALL, width=3.4)
        side = VGroup(leg, cover).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        group = VGroup(panels, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        edges = np.linspace(12, 19, 71)
        srs_b, bad_b = VGroup(), VGroup()
        for ax, n in zip(axes, (100, 400, 1600)):
            srs, bad = DRAWS[n]
            srs_b.add(kit.bars(ax, edges, hist_heights(srs, edges), color=self.color,
                               fill_opacity=0.35, stroke=0.8))
            bad_b.add(kit.bars(ax, edges, hist_heights(bad, edges), color=th.BAD,
                               fill_opacity=0.35, stroke=0.8))
        mus = VGroup(*[DashedLine(ax.c2p(MU_P, 0), ax.c2p(MU_P, ax.y_range[1]), color=th.INK, stroke_width=2)
                       for ax in axes])
        with self.narrate(
            "The undergraduate slide on bias and variance sketched this picture; here it is with real numbers. "
            "Draw two thousand samples at each of three sizes, from the whole population and from the bad frame. "
            "The random samples, in blue, centre on the true mean, the dashed line, and their spread halves each "
            "time n grows fourfold. "
            "The bad frame's samples, in red, narrow at the same rate, but around 14.2, not 16.1. "
            "Next, ask how often the bad frame's 95 percent interval contains the truth. "
            "At a sample of 100, about 10 percent of the time. "
            "At 400 and beyond, never. "
            "More data makes the biased estimate more confident, and no more correct."
        ) as t:
            self.play(*[Create(ax) for ax in axes], FadeIn(VGroup(*[p[0] for p in panels])), Create(mus),
                      run_time=0.9)
            t.wait_until("The random samples")
            self.play(FadeIn(srs_b[0]), FadeIn(leg[0]), run_time=0.7)
            self.play(FadeIn(srs_b[1]), run_time=0.6)
            self.play(FadeIn(srs_b[2]), run_time=0.6)
            t.wait_until("The bad frame's")
            self.play(LaggedStart(*[FadeIn(b) for b in bad_b], lag_ratio=0.4), FadeIn(leg[1]), run_time=1.4)
            t.wait_until("Next, ask how often")
            self.play(FadeIn(cover), run_time=0.7)

    def bias_table(self):
        self.slide("bias-table", "A biased design can look more precise",
                   book_section="s-simulating-bias-against-sampling-error")
        rows = []
        for n in (100, 400, 1600):
            srs, bad = DRAWS[n]
            rows.append([f"{n:,}", f"{srs.std():.2f}", f"{fpc_se(SIG_P, n, len(POP)):.2f}",
                         rf"${bad.mean() - MU_P:.2f}$", f"{bad.std():.2f}"])
        tab = kit.table(rows, header=["$n$", "SE, random", "SE, formula", "Bias, bad frame", "SE, bad frame"],
                        align=["r", "c", "c", "c", "c"], size=th.SIZE_SMALL, col_gap=0.7)
        note = kit.callout("warning", r"The bad frame reports the \textit{smaller} standard error: cutting the top "
                                      r"tail cut the variance too.", self.tier, width=10.8, size=th.SIZE_SMALL)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "Here are the numbers. "
            "For random samples, the simulated standard error matches the finite population formula to within "
            "simulation noise. "
            "For the bad frame, the bias sits at about minus 1.9 gigabytes at every sample size. "
            "Look at the last column. "
            "The bad frame's standard error is smaller than the random sample's, at every n. "
            "Cutting off the top tail also cut the variance. "
            "So the biased survey reports a tighter interval around a wrong answer. "
            "That is how a large convenience sample persuades people."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.6)
            t.wait_until("For random samples")
            self.play(*[FadeIn(VGroup(*tab.cells[r][:3])) for r in (1, 2, 3)], run_time=0.8)
            t.wait_until("For the bad frame")
            self.play(*[FadeIn(tab.cells[r][3]) for r in (1, 2, 3)], run_time=0.7)
            t.wait_until("Look at the last")
            self.play(*[FadeIn(tab.cells[r][4]) for r in (1, 2, 3)], run_time=0.7)
            t.wait_until("Cutting off")
            self.play(FadeIn(note, shift=UP * 0.1), run_time=0.8)

    def forty_beats(self):
        self.slide("forty-beats", "Forty random answers beat four hundred biased ones",
                   book_section="s-simulating-bias-against-sampling-error")
        items = [
            ("random, n = 40", rmse(DRAWS[40][0]), self.color),
            ("bad frame, n = 400", rmse(DRAWS[400][1]), th.BAD),
            ("bad frame, n = 1,600", rmse(DRAWS[1600][1]), th.BAD),
            ("bad frame, all 13,500", abs(BIAS), th.BAD),
        ]
        ax = kit.axes([0, 2.5, 0.5], [0, 4, 1], width=7.0, height=3.4, x_numbers=[0, 0.5, 1, 1.5, 2, 2.5],
                      decimals=1, x_label=r"\text{RMSE (GB)}")
        ax.y_axis.set_opacity(0)
        names = VGroup()
        bars = VGroup()
        vals = VGroup()
        for i, (name, v, c) in enumerate(items):
            y = 3.5 - i
            p0, p1 = ax.c2p(0, y - 0.32), ax.c2p(v, y + 0.32)
            r = Rectangle(width=p1[0] - p0[0], height=p1[1] - p0[1], fill_color=c, fill_opacity=0.5, stroke_color=c,
                          stroke_width=1.5).move_to((p0 + p1) / 2)
            bars.add(r)
            names.add(kit.label(name, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(0, y), LEFT, buff=0.25))
            vals.add(kit.math_label(f"{v:.2f}", color=c).next_to(r, RIGHT, buff=0.12))
        group = VGroup(names, ax, bars, vals)
        self.place(group)
        with self.narrate(
            "Put bias and spread together with the root mean squared error: the typical distance from the truth. "
            "A random sample of only 40 subscribers misses by about 1.27 gigabytes. "
            "Four hundred from the bad frame miss by about 1.88. "
            "One thousand six hundred from the bad frame miss by 1.87. "
            "Even a census of the whole frame, all thirteen thousand five hundred, misses by 1.86, because the bias "
            "is all that is left. "
            "A guess from 40 well-chosen people beats a guess from four hundred, or from thirteen thousand, badly chosen."
        ) as t:
            self.play(Create(ax), FadeIn(names), run_time=0.8)
            for i, frag in enumerate(["A random sample of only", "Four hundred from", "One thousand six hundred",
                                      "Even a census"]):
                t.wait_until(frag)
                self.play(GrowFromEdge(bars[i], LEFT), FadeIn(vals[i]), run_time=0.7)

    def worth_eighteen(self):
        self.slide("biased-census-worth", "A biased census is worth about 19 random answers",
                   book_section="s-simulating-bias-against-sampling-error")
        ax = kit.axes([1, 4, 1], [0, 3, 1], width=7.0, height=3.6, y_numbers=[0, 1, 2, 3],
                      y_label=r"\text{RMSE}")
        xl = VGroup(*[kit.math_label(f"{v:,}".replace(",", "{,}"), size=th.SIZE_LABEL - 2).next_to(
            ax.c2p(math.log10(v), 0), DOWN, buff=0.16) for v in (10, 100, 1000, 10000)])
        xl.add(kit.math_label("n", color=th.INK_3).next_to(xl[-1], DOWN, buff=0.15).align_to(xl[-1], RIGHT))
        d = kit.Derivation([
            r"\frac{\sigma^2}{n} &= \operatorname{Bias}^2",
            r"n &= \Big(\frac{\sigma}{|\operatorname{Bias}|}\Big)^2 = \Big(\frac{8.1}{1.86}\Big)^2 \approx 19",
        ])
        group = VGroup(VGroup(ax, xl), d).arrange(RIGHT, buff=0.7)
        self.place(group)
        fs = float(FRAME.std())
        rand = ax.plot(lambda v: fpc_se(SIG_P, 10**v, len(POP)), x_range=[1, 4, 0.01], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        bad = ax.plot(lambda v: math.sqrt(BIAS**2 + fpc_se(fs, 10**v, len(FRAME)) ** 2), x_range=[1, 4, 0.01],
                      color=th.BAD, stroke_width=th.STROKE_CURVE)
        floor = DashedLine(ax.c2p(1, abs(BIAS)), ax.c2p(4, abs(BIAS)), color=th.BAD, stroke_width=1.5)
        cross = Dot(ax.c2p(math.log10(N_MATCH), abs(BIAS)), radius=0.09, color=th.INK)
        lr = kit.label("random", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(3.2, 0.25), UP, buff=0.1)
        lb = kit.label("bad frame", size=th.SIZE_LABEL, color=th.BAD).next_to(ax.c2p(3.2, abs(BIAS)), UP, buff=0.1)
        with self.narrate(
            "Here are both errors against the sample size, on a logarithmic scale. "
            "The random sample's error falls towards zero. "
            "The bad frame's error falls to a floor at the bias, and stays there. "
            "Where does a random sample match the floor? "
            "Set σ² over n equal to the bias squared. "
            "Then n is σ over the bias, squared: 8.1 over 1.86, squared, about 19. "
            "So the entire biased frame, thirteen thousand five hundred subscribers, is worth about 19 random ones."
        ) as t:
            self.play(Create(ax), FadeIn(xl), run_time=0.8)
            t.wait_until("The random sample's")
            self.play(Create(rand), FadeIn(lr), run_time=1.0)
            t.wait_until("The bad frame's error")
            self.play(Create(bad), Create(floor), FadeIn(lb), run_time=1.0)
            t.wait_until("Set σ²")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("Then n is")
            self.play(d.show(1), FadeIn(cross, scale=0.5), run_time=0.9)

    # Worked example ----------------------------------------------------------

    def survey_question(self):
        self.slide("survey-question", "Worked example: a household survey", book_section="s-a-worked-example")
        q = kit.callout(
            "example",
            r"A district has $50{,}000$ households. The health department wants the proportion with a water filter, "
            r"within $\pm 3$ points at about $95\%$. Interviewers visit villages, and households in a village are "
            r"alike: $\rho \approx 0.05$.",
            self.tier, width=11.5, size=th.SIZE_SMALL,
        )
        steps = kit.bullets([
            r"Find $n_0$ for the margin.",
            r"Inflate it by the design effect.",
            r"Correct for the finite district.",
            r"Compare cluster sizes, on cost as well as precision.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(q, steps).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is a worked example that uses the whole lecture. "
            "A district has fifty thousand households. "
            "The health department wants the proportion that own a water filter, within 3 points, at about 95 "
            "percent. "
            "Interviewers travel to villages and interview several households in each, and households in one "
            "village are a little alike, with rho of about 0.05. "
            "There are four steps. "
            "Find the simple random sample size. "
            "Inflate it for clustering. "
            "Correct for the finite district. "
            "Then compare cluster sizes."
        ) as t:
            self.play(FadeIn(q, shift=UP * 0.1), run_time=1.0)
            for row, frag in zip(steps, ["Find the simple", "Inflate it", "Correct for", "Then compare"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def survey_size(self):
        self.slide("survey-size", "Twenty-five households per village", book_section="s-a-worked-example")
        d25, n0p, n, v, hh, _ = SV25
        d = kit.Derivation([
            r"n_0 &= 1.96^2 \times 0.25 / 0.03^2 = 1067.1",
            rf"\text{{design effect}} &= 1 + 24 \times 0.05 = {d25:.1f}, \quad {d25:.1f} \times 1067.1 = {n0p:.1f}",
            rf"n &= \frac{{{n0p:.1f} \times 50{{,}}000}}{{50{{,}}000 - 1 + {n0p:.1f}}} = "
            rf"{corrected(d25 * N0, N_HH):.1f}",
            rf"\text{{villages}} &= \lceil {n:,} / 25 \rceil = {v}".replace(",", "{,}", 1),
        ])
        foot = kit.prose(r"Inflate first, then correct. So $90$ villages and $2{,}250$ households.",
                         size=th.SIZE_SMALL, width=None)
        col = VGroup(d, foot).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Step one: with the worst case p of a half, n nought is about 1067, as before. "
            "Step two: with 25 households per village, the design effect is one plus 24 times 0.05, which is 2.2. "
            "So the survey needs 2.2 times as many households: about two thousand three hundred and forty-eight. "
            "Step three: the district is finite, so put the correction back. "
            "Apply it after inflating, because the correction scales the whole clustered variance. "
            "That brings it down to two thousand two hundred and forty-three households. "
            "The correction shaves off about a hundred, because the sample is nearly 5 percent of the district. "
            "At 25 per village, that means 90 villages, and two thousand two hundred and fifty interviews."
        ) as t:
            self.play(d.show(0), run_time=0.9)
            t.wait_until("Step two")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("Step three")
            self.play(d.show(2), run_time=0.9)
            t.wait_until("At 25 per village")
            self.play(d.show(3), FadeIn(foot), run_time=0.9)

    def survey_tradeoff(self):
        self.slide("survey-tradeoff", "Fewer households per village, more villages", book_section="s-a-worked-example")
        rows = []
        for m, sv in ((25, SV25), (10, SV10)):
            dd, _, n, v, hh, cost = sv
            rows.append([f"{m}", f"{dd:.2f}", f"{n:,}", f"{v}", f"{hh:,}", f"{cost:,}"])
        tab = kit.table(rows, header=["Per village", "Effect", "Needed", "Villages", "Interviews", "Cost"],
                        align=["c", "c", "c", "c", "c", "c"], size=th.SIZE_SMALL, col_gap=0.7)
        note = kit.prose(r"Costs: $400$ per village visit and $20$ per interview.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        concl = kit.callout("result", r"Here the bigger clusters are cheaper, although they need more interviews. "
                                      r"Change the costs and the answer can flip.", self.tier, width=10.5,
                            size=th.SIZE_SMALL)
        col = VGroup(tab, note, concl).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Step four: try 10 households per village. "
            "The design effect falls to 1.45, so the survey needs only one thousand five hundred and one households. "
            "But at 10 per village, that is 151 villages, against 90. "
            "Suppose a village visit costs 400, in travel and permissions, and each interview costs 20. "
            "The 25-per-village plan costs eighty-one thousand. "
            "The 10-per-village plan costs ninety thousand six hundred. "
            "So here the bigger clusters win, although they need more interviews. "
            "If travel were cheaper, the answer could flip, which is why survey designers work out both."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:5])),
                      run_time=0.8)
            t.wait_until("The design effect falls")
            self.play(FadeIn(VGroup(*tab.cells[2][:3])), run_time=0.6)
            t.wait_until("But at 10")
            self.play(FadeIn(VGroup(*tab.cells[2][3:5])), run_time=0.6)
            t.wait_until("Suppose a village")
            self.play(FadeIn(note), run_time=0.6)
            t.wait_until("The 25-per-village")
            self.play(FadeIn(tab.cells[1][5]), run_time=0.5)
            t.wait_until("The 10-per-village")
            self.play(FadeIn(tab.cells[2][5]), run_time=0.5)
            t.wait_until("So here")
            self.play(FadeIn(concl, shift=UP * 0.1), run_time=0.8)

    def survey_report(self):
        self.slide("survey-report", "What the margin does not cover", book_section="s-assumptions-and-when-they-fail")
        box = kit.callout(
            "result",
            r"$90$ villages chosen at random, $25$ households in each. Report the estimate with a margin computed "
            r"from the design effect, never from $\sqrt{p(1-p)/n}$ alone.",
            self.tier, title="Plan", width=11.5, size=th.SIZE_SMALL,
        )
        notes = kit.bullets([
            r"The $\pm 3$ points covers sampling error only.",
            r"Villages missing from the list, and households that refuse, enter as bias, which no $n$ removes.",
            r"Plan follow-up visits for non-response; a smaller sample with fewer refusals can be the better one.",
        ], size=th.SIZE_SMALL, width=11.0, marker_color=self.color)
        col = VGroup(box, notes).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "So the plan is 90 villages chosen at random, with 25 households in each. "
            "When the results come in, compute the margin with the design effect, not from the simple formula. "
            "And say what the margin covers. "
            "It covers sampling error only. "
            "Villages missing from the district's list, and households that refuse, enter as bias, and the last "
            "section showed that no sample size removes it. "
            "Money spent on going back to the households who were out is often better spent than money on a "
            "bigger sample."
        ) as t:
            self.play(FadeIn(box, shift=UP * 0.1), run_time=1.0)
            for row, frag in zip(notes, ["It covers sampling", "Villages missing", "Money spent"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # Wrap-up -----------------------------------------------------------------

    def connections(self):
        self.slide("connections", "Where these ideas return",
                   book_section="s-how-this-chapter-feeds-the-rest-of-the-book")
        rows = kit.bullets([
            r"\textbf{Chapter 2} proves the pairs identity behind $s^2$ and its divisor $n - 1$.",
            r"\textbf{Chapter 11} finds the whole distribution of $\bar X$, not only its mean and variance.",
            r"\textbf{Chapter 12} supplies the normal approximation behind the $1.96$.",
            r"\textbf{Chapter 13} shows when accepting a little bias lowers the mean squared error.",
            r"\textbf{Chapter 26} uses randomisation to assign treatments; the indicator argument proves the "
            r"difference in means unbiased.",
        ], size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.36)
        self.place(rows)
        with self.narrate(
            "These ideas return throughout the book. "
            "Chapter 2 proves the pairs identity behind the sample variance. "
            "Chapter 11 finds the whole sampling distribution of the mean, not only its two moments. "
            "Chapter 12 supplies the normal approximation that turned a standard error into a margin. "
            "Chapter 13 shows cases where accepting a little bias lowers the mean squared error. "
            "And chapter 26 uses randomisation to assign treatments instead of selecting units, where the "
            "indicator argument from this lecture proves the difference in means unbiased."
        ) as t:
            for row, frag in zip(rows, ["Chapter 2", "Chapter 11", "Chapter 12", "Chapter 13", "And chapter 26"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "A checklist for planning a sample", book_section="s-where-sampling-designs-come-from")
        rows = kit.bullets([
            r"Check the frame against the population first; bias there survives every $n$.",
            r"Size the sample from the margin you need: $n_0 = z^2 p(1-p)/e^2$.",
            r"Correct for a finite population once you sample more than a few percent.",
            r"Stratify on what you know; allocate in proportion to $W_h S_h$, using rough guesses.",
            r"For clusters, multiply by $1 + (m-1)\rho$, and compare costs.",
            r"For a systematic sample, look for a period in the list.",
        ], size=th.SIZE_SMALL, width=11.6, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is the lecture as a checklist. "
            "Check the frame against the population first, because bias there survives every sample size. "
            "Size the sample from the margin you need. "
            "Correct for a finite population once you sample more than a few percent of it. "
            "Stratify on what you know, and allocate in proportion to share times spread, even from rough guesses. "
            "For clusters, multiply by the design effect, and compare the costs of fewer, larger clusters. "
            "For a systematic sample, look for a period in the list."
        ) as t:
            for row, frag in zip(rows, ["Check the frame", "Size the sample", "Correct for", "Stratify on",
                                        "For clusters", "For a systematic"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
