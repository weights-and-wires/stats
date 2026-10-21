"""Chapter 19, advanced undergraduate tier: optimal tests in practice.

A longer lecture that follows the undergraduate pages and their deep file. It
teaches what neither the undergraduate lecture (lemma, proof, GLRT, Wilks
stated, MLR, UMP) nor the postgraduate lecture (randomised tests, Karlin-Rubin,
UMPU, the trio on a binomial, boundary, Cauchy, Hauck-Donner) covers: reading
the ratio in two families, the t test as a likelihood ratio test, how good the
chi-square approximation is, power and sample size, a moving support, and the
duality of tests and intervals.

Numbers (checked with numpy and scipy):

- Page-load example: mu_0 = 2.0 s, sigma = 0.6, n = 25, SE = 0.12. Cut-off
  2.0 - 1.645 x 0.12 = 1.8026; power at 1.7 = 0.804; d = 0.3/0.12 = 2.5. Power
  at d = 1, 2, 3: 0.26, 0.64, 0.91.
- Normal ratio ln Lambda = -20.83 xbar + 38.54; at c = 1.8026, ln k = 0.987,
  k = 2.68.
- Exponential lifetimes, n = 12, H0 rate 1 against 2: ln Lambda = 12 ln 2 - S
  = 8.32 - S. Lower 5% point of chi2_24 = 13.85, so S < 6.92; power
  P(chi2_24 < 27.7) = 0.727. Rate 0.5: reject S > 18.21, power 0.793.
- Envelope at alpha = 0.05 (d = 2.5): Neyman-Pearson 0.804, two-sided 0.705,
  first 12 of 25 loads 0.535.
- t test, 10 loads (data in LOADS): xbar = 1.80, s = 0.2515, t = -2.515,
  sigma-hat^2 under null 0.09692, free 0.05692, ratio 1.703, lambda = 0.0699,
  -2 ln lambda = 5.32; Wilks p = 0.0211; exact t_9 two-sided p = 0.0330;
  t_{9,0.025} = 2.262, lambda at that cut-off 0.105. Wilks cut-offs |t| =
  2.053 (n = 10), 1.990 (n = 30); exact 2.262 and 2.045.
- Poisson incidents, 60 in 15 months, lambda_0 = 3: lambda-hat = 4. LR 4.52
  (p 0.033), Wald 3.75 (0.053), score 5.00 (0.025); exact doubled 0.037. Drops
  at lambda_0: true 2.26, parabola 1.88. Intervals: LR 3.07 to 5.10, Wald
  2.99 to 5.01, score 3.11 to 5.15.
- Size simulation (seed 1951, 100,000 each, nominal 5%): t-test LR 9.8, 7.1,
  5.7, 5.3% at n = 5, 10, 30, 100; exponential LR 5.3, 5.1, 5.1, 5.0%; Wald
  mean scale 13.3, 9.7, 6.6, 5.5%; Wald rate scale 4.4, 4.4, 4.8, 4.9%.
- Parametric bootstrap (seed 1953, 20,000): p = 0.032 against exact 0.033.
- Power: n = 5, 10, 25 give 0.30, 0.47, 0.804. n = ((1.645 + 0.842) x 0.6 /
  delta)^2: 24.7 for 0.3 (n = 24 gives 0.789); delta 0.6, 0.15, 0.1 need 7,
  99, 223. Two-sided at n = 25 is 0.705; n = 31.4, so 32 (0.807). t test power
  at n = 25 is 0.783; n = 27 gives 0.812. sigma 20% larger needs 36; power 90%
  needs 35.
- Planning check (seed 1961, 100,000): size 5.0%, power 80.3%.
- Underpowered (seed 1962, 200,000), true gain 0.1 s: power 0.209 (simulated
  0.208); mean estimated gain among rejections 0.266 s, 2.7 times the truth.
- Uniform(0, theta), n = 8, data in UNI, maximum 7.9: lambda = 0.79^8 = 0.152;
  -2 ln lambda = 3.77; Wilks p 0.052; exact p = lambda = 0.152. Simulation
  (seed 1971, 100,000): chi2_1 cut-off 3.84 rejects 14.7% (theory 14.65%);
  chi2_{2,0.05} = 5.99.
- Worked study: xbar = 1.79: z = -1.75, one-sided p = 0.040, two-sided 0.080;
  upper bound 1.987; two-sided 95% interval 1.555 to 2.025.
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

NORM = stats.norm
CHI2 = stats.chi2

# Page-load example (lower-tail, one-sided) ------------------------------------

MU0, MU1, SIG, N = 2.0, 1.7, 0.6, 25
SE = SIG / np.sqrt(N)  # 0.12
Z95 = NORM.ppf(0.95)
Z975 = NORM.ppf(0.975)
Z80 = NORM.ppf(0.80)
CUT = MU0 - Z95 * SE  # 1.8026
POWER = float(NORM.cdf((CUT - MU1) / SE))  # 0.804
D_SHIFT = (MU0 - MU1) / SE  # 2.5


def power_d(d: float, alpha: float = 0.05) -> float:
    return float(NORM.cdf(d - NORM.ppf(1 - alpha)))


def power_n(n: float, delta: float = 0.3, alpha: float = 0.05) -> float:
    """One-sided power at sample size n for an improvement of `delta` seconds."""
    return float(NORM.cdf(delta * np.sqrt(n) / SIG - NORM.ppf(1 - alpha)))


def power_n_two(n: float, delta: float = 0.3, alpha: float = 0.05) -> float:
    d = delta * np.sqrt(n) / SIG
    z = NORM.ppf(1 - alpha / 2)
    return float(NORM.cdf(d - z) + NORM.cdf(-d - z))


def power_n_t(n: int, delta: float = 0.3, alpha: float = 0.05) -> float:
    """Exact one-sided t-test power from the non-central t distribution."""
    df = n - 1
    return float(stats.nct.sf(stats.t.ppf(1 - alpha, df), df, delta * np.sqrt(n) / SIG))


def n_needed(delta: float, alpha_z: float = Z95) -> float:
    return float(((alpha_z + Z80) * SIG / delta) ** 2)


# Normal ratio: ln(Lambda) = SLOPE * xbar + ICPT
SLOPE = N * (MU1 - MU0) / SIG**2  # -20.83
ICPT = -N * (MU1**2 - MU0**2) / (2 * SIG**2)  # 38.54
LNK = SLOPE * CUT + ICPT  # 0.987

# Exponential lifetimes: H0 rate 1, H1 rate 2, 12 components --------------------

NE = 12
S_CUT = float(CHI2.ppf(0.05, 2 * NE) / 2)  # 6.924
POW_E = float(CHI2.cdf(4 * S_CUT, 2 * NE))  # 0.727
S_HI = float(CHI2.ppf(0.95, 2 * NE) / 2)  # 18.21
POW_F = float(CHI2.sf(S_HI, 2 * NE))  # 0.793
LN2N = NE * np.log(2)  # 8.318

# Power envelope ----------------------------------------------------------------

N_HALF = 12
D_HALF = (MU0 - MU1) * np.sqrt(N_HALF) / SIG


def env_np(a):
    return NORM.cdf(D_SHIFT - NORM.ppf(1 - a))


def env_two(a):
    z = NORM.ppf(1 - a / 2)
    return NORM.cdf(D_SHIFT - z) + NORM.cdf(-D_SHIFT - z)


def env_half(a):
    return NORM.cdf(D_HALF - NORM.ppf(1 - a))


# The t test as a likelihood ratio test ----------------------------------------

LOADS = np.array([1.52, 2.12, 1.65, 1.90, 1.45, 2.05, 1.78, 1.60, 2.16, 1.77])
NT = len(LOADS)
XBAR = float(LOADS.mean())
S_T = float(LOADS.std(ddof=1))
T_OBS = (XBAR - MU0) * np.sqrt(NT) / S_T
SIG2_NULL = float(np.mean((LOADS - MU0) ** 2))
SIG2_FULL = float(np.mean((LOADS - XBAR) ** 2))
LAM_T = (SIG2_FULL / SIG2_NULL) ** (NT / 2)
STAT_T = -2 * np.log(LAM_T)
P_WILKS_T = float(CHI2.sf(STAT_T, 1))
P_EXACT_T = float(2 * stats.t.sf(abs(T_OBS), NT - 1))
TCRIT9 = float(stats.t.ppf(0.975, NT - 1))
CRIT1 = float(CHI2.ppf(0.95, 1))


def lr_t(t, n):
    return n * np.log(1 + t**2 / (n - 1))


def t_wilks_cut(n):
    """|t| at which the Wilks p-value equals 0.05."""
    return float(np.sqrt((np.exp(CRIT1 / n) - 1) * (n - 1)))


# Poisson incidents -------------------------------------------------------------

NP_, LAM0, SP = 15, 3.0, 60
LAM_HAT = SP / NP_  # 4
LR_P = 2 * (SP * np.log(LAM_HAT / LAM0) - NP_ * (LAM_HAT - LAM0))
W_P = NP_ * (LAM_HAT - LAM0) ** 2 / LAM_HAT
SC_P = NP_ * (LAM_HAT - LAM0) ** 2 / LAM0
PV_P = [float(CHI2.sf(v, 1)) for v in (LR_P, W_P, SC_P)]
P_EXACT_P = float(2 * stats.poisson.sf(SP - 1, NP_ * LAM0))


def pois_drop(lam):
    return SP * np.log(lam / LAM_HAT) - NP_ * (lam - LAM_HAT)


def pois_para(lam):
    return -NP_ * (lam - LAM_HAT) ** 2 / (2 * LAM_HAT)


_CUT_LL = CRIT1 / 2
LR_LO = optimize.brentq(lambda l: pois_drop(l) + _CUT_LL, 1.0, LAM_HAT)
LR_HI = optimize.brentq(lambda l: pois_drop(l) + _CUT_LL, LAM_HAT, 12.0)
SE_P = float(np.sqrt(LAM_HAT / NP_))
W_LO, W_HI = LAM_HAT - 1.96 * SE_P, LAM_HAT + 1.96 * SE_P
_q = np.roots([NP_, -(2 * NP_ * LAM_HAT + CRIT1), NP_ * LAM_HAT**2])
SC_LO, SC_HI = sorted(_q)

# Simulation: size of the chi-square test against n -----------------------------

SIZE_NS = [5, 10, 30, 100]
SIM_R = 100_000


def _size_simulation():
    g = kit.rng(1951)
    rows, keep = {}, None
    for n in SIZE_NS:
        y = g.standard_normal((SIM_R, n))
        tt = y.mean(1) / (y.std(1, ddof=1) / np.sqrt(n))
        s_t = n * np.log1p(tt**2 / (n - 1))
        xb = g.exponential(1.0, (SIM_R, n)).mean(1)
        s_e = 2 * n * (xb - 1 - np.log(xb))
        w_m = n * (xb - 1) ** 2 / xb**2
        w_r = n * (xb - 1) ** 2
        rows[n] = [float((s > CRIT1).mean()) for s in (s_t, s_e, w_m, w_r)]
        if n == 5:
            keep = (s_e, w_m)
    return rows, keep


SIZES, (LR_E5, WALD_M5) = _size_simulation()

# Simulation: parametric bootstrap of the page-load t statistic ----------------

_g = kit.rng(1953)
_y = _g.normal(MU0, np.sqrt(SIG2_NULL), (20_000, NT))
_tt = (_y.mean(1) - MU0) * np.sqrt(NT) / _y.std(1, ddof=1)
SIM_B = NT * np.log1p(_tt**2 / (NT - 1))
P_BOOT = float((SIM_B >= STAT_T).mean())

# Simulation: planning check (n = 25) -------------------------------------------

_g = kit.rng(1961)
SIM_ALT = _g.normal(MU1, SE, 100_000)
SIM_NULL = _g.normal(MU0, SE, 100_000)
SIM_POWER = float((SIM_ALT < CUT).mean())
SIM_SIZE = float((SIM_NULL < CUT).mean())

# Simulation: an underpowered study ---------------------------------------------

MU_SMALL = 1.9
POW_SMALL = power_n(N, delta=0.1)
_g = kit.rng(1962)
SIM_SMALL = _g.normal(MU_SMALL, SE, 200_000)
SIG_SMALL = SIM_SMALL < CUT
POW_SMALL_SIM = float(SIG_SMALL.mean())
MEAN_IMPROVE_SIG = float((MU0 - SIM_SMALL[SIG_SMALL]).mean())

# Uniform support ---------------------------------------------------------------

NU, THETA0 = 8, 10.0
UNI = np.array([1.2, 3.4, 4.8, 5.6, 6.3, 2.9, 7.9, 4.1])
U_MAX = float(UNI.max())
LAM_U = (U_MAX / THETA0) ** NU
STAT_U = -2 * np.log(LAM_U)
_g = kit.rng(1971)
SIM_U = -2 * NU * np.log(_g.uniform(0, THETA0, (100_000, NU)).max(1) / THETA0)
U_REJ_WRONG = float((SIM_U > CRIT1).mean())
U_REJ_RIGHT = float(CHI2.sf(CRIT1, 2))  # exact 0.1466 for the chi-square 1 cut-off
U_CUT2 = float(CHI2.ppf(0.95, 2))

# Worked example ----------------------------------------------------------------

XBAR_W = 1.79
Z_W = (XBAR_W - MU0) / SE
P_W1 = float(NORM.cdf(Z_W))
P_W2 = 2 * P_W1
UP_W = XBAR_W + Z95 * SE
CI_W = (XBAR_W - Z975 * SE, XBAR_W + Z975 * SE)

W_CUT10, W_CUT30 = t_wilks_cut(10), t_wilks_cut(30)
SZ = {n: [100 * v for v in SIZES[n]] for n in SIZE_NS}  # percent: t LR, exp LR, Wald mean, Wald rate
N_SIDED_TWO = float(((Z975 + Z80) * SIG / 0.3) ** 2)
N_SIGMA_UP = int(np.ceil(n_needed(0.3) * 1.44))
N_POWER90 = int(np.ceil(n_needed(0.3) * ((Z95 + NORM.ppf(0.9)) / (Z95 + Z80)) ** 2))

# Voice -------------------------------------------------------------------------

_FIX = [("H₀", "H nought"), ("H₁", "H one"), ("μ₀", "mew nought"), ("μ₁", "mew one"),
        ("λ₀", "lambda nought"), ("λ₁", "lambda one"), ("θ₀", "theta nought"), ("θ₁", "theta one"),
        ("x̄", "x bar"), ("−2 log λ", "minus 2 log lambda")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the lecture's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


# Helpers -----------------------------------------------------------------------


def edge_axes(ax):
    """Moves an axis line that would cross the plot's interior to the plot's edge."""
    (x0, x1), (y0, y1) = ax.x_range[:2], ax.y_range[:2]
    if y0 < 0 < y1:
        ax.x_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    if x0 < 0 < x1 and ax.y_axis.get_stroke_opacity() > 0:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


def curve(ax, f, x_range, color, stroke=th.STROKE_CURVE, step=None):
    lo, hi = x_range
    return ax.plot(lambda v: float(f(v)), x_range=[lo, hi, step or (hi - lo) / 400], color=color,
                   stroke_width=stroke)


def note(text, width=5.0, color=th.INK_2, size=th.SIZE_SMALL):
    return kit.prose(text, size=size, color=color, width=width)


def hist(ax, values, edges, color, fill_opacity=0.3):
    counts, _ = np.histogram(values, bins=edges)
    return kit.bars(ax, edges, counts / (len(values) * np.diff(edges)), color=color, fill_opacity=fill_opacity)


def appear(table, row):
    return FadeIn(VGroup(*table.cells[row]))


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Optimal tests, in practice. Among all tests with the same error rate, which one is the most "
                "powerful, and how do you use that when you plan, run, and report a real test?"
            )
        )
        self.recap()
        self.found_areas()
        self.found_d()
        self.plan()
        # A. Reading the likelihood ratio.
        self.ratio_normal()
        self.ratio_line()
        self.recipe()
        self.ratio_exp()
        self.exp_densities()
        self.flip()
        self.envelope()
        # B. The t test as a likelihood-ratio test.
        self.t_intro()
        self.t_fits()
        self.t_split()
        self.t_monotone()
        self.t_wilks_exact()
        self.t_pcurves()
        # C. How good is the chi-square approximation.
        self.wilks_expand()
        self.wilks_facts()
        self.wilks_picture()
        self.poisson_trio()
        self.sim_lr()
        self.sim_wald()
        self.sim_table()
        self.sim_own()
        # D. Power and sample size.
        self.power_n()
        self.n_formula()
        self.n_effect()
        self.n_sided()
        self.n_t()
        self.power_sim()
        self.winner()
        self.planning_list()
        # E. A support that depends on the parameter.
        self.uniform_likelihood()
        self.uniform_law()
        self.uniform_sim()
        self.sufficiency()
        # F. Tests and intervals.
        self.dual_normal()
        self.dual_poisson()
        self.sits()
        # Worked example.
        self.worked_plan()
        self.worked_test()
        self.worked_report()
        self.checklist()
        self.closing_slide(
            [
                r"The lemma fixes the shape of the region; the null law fixes its edge.",
                r"The $t$ test is a likelihood-ratio test with $\sigma$ maximised out.",
                r"Check the $\chi^2$ approximation by simulation; prefer the likelihood ratio to Wald.",
                r"Plan $n$ from the smallest effect that matters.",
                r"A test and an interval are one object.",
            ],
            narration=(
                "Here is what to keep. "
                "The Neyman-Pearson lemma tells you the shape of the best rejection region, and the null "
                "distribution tells you where its edge goes. "
                "When a nuisance parameter appears, maximise it out, and the t test falls out of the likelihood "
                "ratio. "
                "Wilks' theorem is an approximation, so check it by simulation, and when the statistics "
                "disagree, trust the likelihood ratio before Wald. "
                "Plan the sample size from the smallest effect that matters, because the cost grows with the "
                "square of how small that is. "
                "Look for the places where a model breaks the theory, as a moving support does. "
                "And remember that every test comes with an interval, and every interval with a test. "
                "The next chapter turns to data that arrive as counts in categories."
            ),
            stepping_up=(
                r"The research tier asks what optimality means when the parameter cannot be ordered, when "
                r"compute is limited, or when you peek at data as it arrives."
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
                  r"The Neyman-Pearson lemma and its one-inequality proof; the generalised likelihood ratio; "
                  r"$Z^2$ for a normal mean; Wilks' theorem stated; monotone likelihood ratio and UMP tests; "
                  r"no best two-sided test.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"Randomised tests for discrete data; Karlin-Rubin; unbiased tests; the likelihood ratio, Wald, "
                  r"and score trio on a binomial; the boundary, Cauchy, and Hauck-Donner traps.")
        me = card("In this lecture", self.color,
                  r"Reading the ratio in two families; the $t$ test as a likelihood-ratio test; how good "
                  r"$\chi^2$ is; power and sample size; a moving support; tests and intervals. If the "
                  r"basics are unfamiliar, watch the undergraduate slides on the lemma and on Wilks first.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture proves the Neyman-Pearson lemma, introduces the generalised likelihood "
            "ratio and Wilks' theorem, and shows how a monotone likelihood ratio gives a uniformly most powerful "
            "one-sided test. "
            "The postgraduate lecture makes the lemma exact for discrete data, proves Karlin-Rubin, repairs the "
            "two-sided case, and compares the likelihood ratio, Wald, and score statistics on a binomial. "
            "This lecture adds material that neither video covers. "
            "It reads the likelihood ratio in two families, derives the t test from it, tests how good the "
            "chi-square approximation really is, and then turns to power, sample size, a model where the "
            "theory breaks, and the link between tests and intervals. "
            "If the basics are unfamiliar, first watch the undergraduate slides called The Neyman-Pearson lemma, "
            "The generalised likelihood ratio, and When the exact law runs out: Wilks' theorem, then come back. "
            "The next two slides rebuild the minimum you need, with a fresh example."
        ) as t:
            t.wait_until("The undergraduate lecture proves")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture makes")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture adds")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def found_areas(self):
        self.slide("size-and-power", "Size and power are two areas", book_section="s-what-you-already-know")
        ax = kit.axes([1.3, 2.4, 0.1], [0, 3.7, 1], width=7.4, height=3.5, show_y_axis=False,
                      x_numbers=[1.4, 1.6, 1.8, 2.0, 2.2, 2.4], decimals=1, x_label=r"\bar x \text{ (seconds)}")
        null = kit.density(ax, lambda v: NORM.pdf(v, MU0, SE), x_range=[1.3, 2.4], color=th.INK_4, fill_opacity=0.0)
        alt = kit.density(ax, lambda v: NORM.pdf(v, MU1, SE), x_range=[1.3, 2.4], color=self.color,
                          fill_opacity=0.0)
        size_area = kit.tail(ax, null.curve, 1.3, CUT, color=th.BAD, opacity=0.5)
        power_area = kit.tail(ax, alt.curve, 1.3, CUT, color=th.GOOD, opacity=0.28)
        cut = kit.vline(ax, CUT, 3.55, color=th.INK_2)
        ctag = kit.math_label(r"1.803", color=th.INK_2).next_to(cut, UP, buff=0.08)
        l_old = kit.label("old code", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(2.27, 1.6))
        l_new = kit.label("candidate code, 1.7 s", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(1.43, 3.55))
        plot = VGroup(ax, null, alt, size_area, power_area, cut, ctag, l_old, l_new)
        side = VGroup(
            note(r"$\sigma = 0.6$ s, $n = 25$, so $\operatorname{SE} = 0.12$ s.", width=4.6),
            kit.formula(r"c = 2.0 - 1.645 \times 0.12 = 1.803", size=th.SIZE_MATH_SMALL - 2),
            note(r"Size $= 0.05$: the red area, under the old code.", width=4.6, color=th.BAD),
            note(r"Power $= 0.80$: the green area, if the true mean is $1.7$ s.", width=4.6, color=th.GOOD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.55)
        self.place(group)
        with self.narrate(
            "Start with a fresh example. "
            "A streaming service has timed its page loads for years: the mean is 2 seconds, with a standard "
            "deviation of 0.6. "
            "A candidate release claims to be faster, so you time 25 loads. "
            "The standard error is 0.12 seconds. "
            "The one-sided test rejects when the average falls below 2 minus 1.645 times 0.12, which is 1.803. "
            "Under the old code that happens 5 percent of the time. This red area is the size. "
            "If the candidate code really averages 1.7 seconds, the average falls below the cut-off 80 percent of the "
            "time. This green area is the power."
        ) as t:
            self.play(Create(ax), Create(null.curve), FadeIn(l_old), run_time=1.0)
            t.wait_until("A candidate release")
            self.play(Create(alt.curve), FadeIn(l_new), run_time=1.0)
            t.wait_until("The standard error")
            self.play(FadeIn(side[0]), run_time=0.6)
            t.wait_until("The one-sided test")
            self.play(Create(cut), FadeIn(ctag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Under the old code")
            self.play(FadeIn(size_area), FadeIn(side[2]), run_time=0.8)
            t.wait_until("If the candidate code")
            self.play(FadeIn(power_area), FadeIn(side[3]), run_time=0.8)

    def found_d(self):
        self.slide("one-number", "One number sets the power", book_section="s-what-you-already-know")
        ax = kit.axes([0, 5, 1], [0, 1.05, 0.25], width=6.0, height=3.7, x_numbers=[0, 1, 2, 3, 4, 5],
                      y_numbers=[0, 0.5, 1], decimals=0, x_label=r"d", y_label=r"\text{power}")
        pc = curve(ax, lambda d: power_d(d), [0, 5], self.color)
        pts = [(1, power_d(1)), (2, power_d(2)), (3, power_d(3))]
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.07, color=th.INK_3) for x, y in pts])
        tags = VGroup(*[kit.math_label(f"{y:.2f}", color=th.INK_3).next_to(ax.c2p(x, y), DOWN + RIGHT, buff=0.1)
                        for x, y in pts])
        ours = Dot(ax.c2p(D_SHIFT, POWER), radius=0.1, color=th.ORANGE)
        otag = kit.math_label(r"d = 2.5,\ 0.80", color=th.ORANGE).next_to(ours, LEFT, buff=0.15).shift(UP * 0.35)
        plot = VGroup(ax, pc, dots, tags, ours, otag)
        d = kit.Derivation(
            [
                r"d &= \frac{\mu_0 - \mu_1}{\operatorname{SE}} = \frac{0.3}{0.12} = 2.5",
                r"\text{power} &= P(Z > z_{0.05} - d)",
                r"&= P(Z > 1.645 - 2.5) = 0.80",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        group = VGroup(d, plot).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Power depends on the effect through one number: the shift, measured in standard errors. "
            "Here the shift is 0.3 seconds and the standard error is 0.12, so d is 2.5. "
            "Power is the chance that a standard normal exceeds 1.645 minus d, which is minus 0.855. "
            "That chance is 0.8. "
            "Plot power against d and you get this curve. "
            "At d equal to 1, power is 0.26. At 2 it is 0.64. At 3 it is 0.91. "
            "Keep d in mind. It returns when we plan a sample size."
        ) as t:
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Power is the chance")
            self.play(d.show(1), run_time=0.9)
            self.play(d.show(2), run_time=0.9)
            t.wait_until("That chance is")
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Plot power")
            self.play(Create(pc), run_time=1.4)
            self.play(FadeIn(ours), FadeIn(otag), run_time=0.6)
            t.wait_until("At d equal to 1")
            self.play(FadeIn(dots), FadeIn(tags), run_time=1.2)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What does the lemma really hand you, and what do you supply?",
                r"Where does the $t$ test come from when $\sigma$ is unknown?",
                r"How good is the $\chi^2$ approximation, and which statistic is safest?",
                r"How many observations do you need, and what goes wrong with too few?",
                r"What happens when the support depends on the parameter?",
                r"How are a test and a confidence interval the same object?",
            ],
            size=th.SIZE_BODY, width=11.8, marker_color=self.color, buff=0.3,
        )
        foot = kit.prose(r"\textit{A worked page-load study at the end ties them together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, what does the lemma really hand you, and what do you have to supply yourself? "
            "Second, where does the t test come from when the standard deviation is unknown? "
            "Third, how good is the chi-square approximation, and which of the three statistics is safest? "
            "Fourth, how many observations do you need, and what goes wrong with too few? "
            "Fifth, what happens when the support of the data depends on the parameter? "
            "Sixth, how are a test and a confidence interval the same object? "
            "A worked page-load study at the end ties them together."
        ) as t:
            for row, frag in zip(rows, ["First, what", "Second, where", "Third, how", "Fourth, how", "Fifth, what",
                                        "Sixth, how"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked page-load")
            self.play(FadeIn(foot), run_time=0.6)

    # A. Reading the likelihood ratio -------------------------------------------

    def ratio_normal(self):
        self.slide("ratio-normal", "The ratio for a normal mean, written out",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")
        d = kit.Derivation(
            [
                r"\ln\Lambda(x) &= -\frac{1}{2\sigma^2}\sum_{i=1}^{n}\left[(x_i-\mu_1)^2 - (x_i-\mu_0)^2\right]",
                r"&= \frac{n(\mu_1-\mu_0)}{\sigma^2}\,\bar x - \frac{n(\mu_1^2-\mu_0^2)}{2\sigma^2}",
                r"&= -20.83\,\bar x + 38.54",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        notes = kit.bullets(
            [
                r"The $x_i^2$ cancel, so the data enter only through $\bar x$.",
                r"Here $\mu_1 = 1.7 < \mu_0 = 2.0$, so the slope is negative: a small $\bar x$ favours the candidate code.",
            ],
            size=th.SIZE_SMALL, width=11.0, marker_color=self.color,
        )
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Read the likelihood ratio for the page-load example. "
            "The log of the ratio is a sum over the 25 loads of the difference between two squared distances. "
            "Expand the squares, and every term in x squared cancels. "
            "What is left is linear in x bar: a slope of n times the gap between the means over sigma squared, "
            "and a constant. "
            "With our numbers, it is minus 20.83 times x bar plus 38.54. "
            "The data enter only through the sample mean. "
            "And because the candidate mean is smaller than the old, the slope is negative, so a small sample mean "
            "is evidence for the candidate code."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Expand the squares")
            self.play(d.show(1), run_time=1.3)
            t.wait_until("With our numbers")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The data enter")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("And because")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)

    def ratio_line(self):
        self.slide("ratio-line", "The ratio is a straight line in x̄, and k never needs computing",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")
        ax = kit.axes([1.4, 2.4, 0.2], [-2, 10, 2], width=7.2, height=3.9, x_numbers=[1.4, 1.6, 1.8, 2.0, 2.2, 2.4],
                      y_numbers=[0, 4, 8], decimals=1, x_label=r"\bar x", y_label=r"\ln\Lambda")
        edge_axes(ax)
        line = curve(ax, lambda v: SLOPE * v + ICPT, [1.4, (-2 - ICPT) / SLOPE], self.color)
        khl = DashedLine(ax.c2p(1.4, LNK), ax.c2p(2.4, LNK), color=th.INK_3, stroke_width=2.5)
        kt = kit.math_label(r"\ln k = 0.99", color=th.INK_3).next_to(ax.c2p(2.4, LNK), UP, buff=0.1).shift(LEFT * 0.7)
        cl = kit.vline(ax, CUT, LNK, color=th.INK_2)
        ctag = kit.math_label(r"c = 1.803", color=th.INK_2).next_to(ax.c2p(CUT, -2), DOWN, buff=0.5)
        rej = Line(ax.c2p(1.4, -1.5), ax.c2p(CUT, -1.5), color=th.BAD, stroke_width=8)
        rtag = kit.math_label(r"\text{reject}", color=th.BAD).next_to(rej, UP, buff=0.12)
        plot = VGroup(ax, line, khl, kt, cl, ctag, rej, rtag)
        side = VGroup(
            kit.prose(r"$\Lambda > k$ is the same event as $\bar x < c$.", size=th.SIZE_SMALL, width=4.7),
            kit.prose(r"Fix $c$ from the null law. Then $k = e^{0.99} = 2.68$ is whatever it has to be.",
                      size=th.SIZE_SMALL, width=4.7),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Plot that line. "
            "The lemma says to reject when the ratio exceeds some threshold k. "
            "Because the line slopes downwards, the ratio exceeds k exactly when x bar falls below some "
            "cut-off c. "
            "You never choose k directly. "
            "You choose c, from the null distribution, so that the false-alarm rate is 5 percent. "
            "That gives 1.803, as before. "
            "Then k is whatever value makes the two events agree, here e to the 0.99, about 2.68. "
            "The lemma tells you the shape of the region. The null distribution tells you where its edge goes."
        ) as t:
            self.play(Create(ax), Create(line), run_time=1.2)
            t.wait_until("The lemma says")
            self.play(Create(khl), FadeIn(kt), FadeIn(side[0]), run_time=1.0)
            t.wait_until("You never choose")
            self.play(Create(cl), FadeIn(ctag), run_time=0.8)
            t.wait_until("You choose c")
            self.play(Create(rej), FadeIn(rtag), run_time=0.8)
            t.wait_until("Then k is")
            self.play(FadeIn(side[1]), run_time=0.8)

    def recipe(self):
        self.slide("recipe", "Shape from the lemma, edge from the null",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")

        def step(num, head, body):
            n = kit.label(str(num), size=th.SIZE_HEADING, color=self.color, weight=SEMIBOLD)
            h = kit.label(head, size=th.SIZE_BODY, color=th.INK, weight=SEMIBOLD)
            b = kit.prose(body, size=th.SIZE_SMALL, color=th.INK_2, width=9.6)
            txt = VGroup(h, b).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            row = VGroup(n, txt).arrange(RIGHT, buff=0.45, aligned_edge=UP)
            return row

        rows = VGroup(
            step(1, "Write the ratio", r"Keep only the part that depends on the data. For a normal mean that is $\bar x$."),
            step(2, "Read its direction", r"Increasing in the statistic means reject for large values; decreasing, for small."),
            step(3, "Find the edge", r"Use the distribution of the statistic under $H_0$ to set the cut-off for size $\alpha$."),
            step(4, "Then compute power", r"Use the distribution under $H_1$. The same region is provably best."),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(rows)
        with self.narrate(
            "This is a recipe you can reuse. "
            "First, write the likelihood ratio, and keep only the part that depends on the data. "
            "Second, read its direction. "
            "If the ratio increases with the statistic, reject for large values. If it decreases, reject for small "
            "values. "
            "Third, find the edge, using the distribution of that statistic under the null hypothesis, so that "
            "the size is exactly what you chose. "
            "Fourth, compute the power from the distribution under the alternative. "
            "The lemma guarantees that no other test of that size can beat it. "
            "Next, run the recipe on a different family."
        ) as t:
            for row, frag in zip(rows, ["First, write", "Second, read", "Third, find", "Fourth, compute"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    def ratio_exp(self):
        self.slide("ratio-exp", "Component lifetimes: reject for small sums",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")
        given = kit.prose(r"12 component lifetimes, exponential with rate $\lambda$ per month. "
                          r"$H_0: \lambda = 1$ against $H_1: \lambda = 2$. Let $S = \sum x_i$.", size=th.SIZE_SMALL,
                          width=11.5, color=th.INK_2)
        d = kit.Derivation(
            [
                r"\Lambda(x) &= \frac{\prod 2e^{-2x_i}}{\prod e^{-x_i}} = 2^{12}\,e^{-S}",
                r"\ln\Lambda &= 8.32 - S",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        verdict = kit.callout(
            "result",
            r"$\ln\Lambda$ \textit{decreases} in $S$, so the most powerful test rejects for \textbf{small} $S$: "
            r"short lifetimes mean a higher failure rate.",
            self.tier, title="Direction", width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(given, d, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Take a different family. "
            "Twelve components are tested, and their lifetimes are exponential with a failure rate of lambda per "
            "month. "
            "You test a rate of 1 against a rate of 2. "
            "Call the total lifetime S. "
            "The ratio of the two likelihoods is 2 to the 12 times e to the minus S. "
            "Its log is 8.32 minus S. "
            "That decreases as S grows. "
            "So the most powerful test rejects for small totals, which makes sense: shorter lifetimes point to a "
            "higher failure rate."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("The ratio of the two")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Its log is")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("So the most powerful")
            self.play(FadeIn(verdict, shift=UP * 0.1), run_time=0.8)

    def exp_densities(self):
        self.slide("exp-densities", "The null law sets the edge, and the power follows",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")
        ax = kit.axes([0, 30, 5], [0, 0.4, 0.1], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=[0, 5, 10, 15, 20, 25, 30], x_label="S")
        g0 = lambda v: stats.gamma.pdf(v, NE, scale=1.0)
        g1 = lambda v: stats.gamma.pdf(v, NE, scale=0.5)
        null = kit.density(ax, g0, x_range=[0, 30], color=th.INK_4, fill_opacity=0.0)
        alt = kit.density(ax, g1, x_range=[0, 30], color=self.color, fill_opacity=0.0)
        size_area = kit.tail(ax, null.curve, 0, S_CUT, color=th.BAD, opacity=0.55)
        power_area = kit.tail(ax, alt.curve, 0, S_CUT, color=th.GOOD, opacity=0.28)
        cut = kit.vline(ax, S_CUT, 0.37, color=th.INK_2)
        ctag = kit.math_label(r"6.92", color=th.INK_2).next_to(cut, UP, buff=0.08)
        l0 = kit.math_label(r"\lambda = 1", color=th.INK_3).move_to(ax.c2p(17, 0.1))
        l1 = kit.math_label(r"\lambda = 2", color=self.color).move_to(ax.c2p(2.0, 0.37))
        plot = VGroup(ax, null, alt, size_area, power_area, cut, ctag, l0, l1)
        side = VGroup(
            kit.prose(r"Under $H_0$, $2S \sim \chi^2_{24}$.", size=th.SIZE_SMALL, width=4.7),
            kit.prose(r"Lower $5\%$ point of $\chi^2_{24}$ is $13.85$, so $c = 13.85/2 = 6.92$.", size=th.SIZE_SMALL,
                      width=4.7),
            kit.prose(r"Under $\lambda = 2$, $4S \sim \chi^2_{24}$: power $= P(\chi^2_{24} < 27.7) = 0.73$.",
                      size=th.SIZE_SMALL, width=4.7, color=th.GOOD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Next, find the edge. "
            "A sum of 12 exponentials is a gamma variable, and 2 lambda times S is chi-square with 24 degrees "
            "of freedom. "
            "Under the null rate of 1, twice S is chi-square 24. "
            "The lower 5 percent point of that distribution is 13.85, so the cut-off for S is 6.92. "
            "That fixes the red area at 0.05. "
            "If the true rate is 2, four times S is chi-square 24, and the cut-off for that is 27.7. "
            "The chance of landing below it is 0.73. "
            "That is the power, and no other test of size 0.05 beats it."
        ) as t:
            self.play(Create(ax), Create(null.curve), FadeIn(l0), run_time=1.0)
            t.wait_until("A sum of 12")
            self.play(Create(alt.curve), FadeIn(l1), FadeIn(side[0]), run_time=1.0)
            t.wait_until("The lower 5 percent")
            self.play(Create(cut), FadeIn(ctag), FadeIn(side[1]), run_time=1.0)
            t.wait_until("That fixes")
            self.play(FadeIn(size_area), run_time=0.7)
            t.wait_until("If the true rate")
            self.play(FadeIn(power_area), FadeIn(side[2]), run_time=1.0)

    def flip(self):
        self.slide("flip", "Flip the alternative and the region flips",
                   book_section="s-the-lemma-in-three-families-worked-from-the-likelihood")
        xr = [0, 48]

        def panel(rate, cut_x, side_lo, color_alt, title):
            ax = kit.axes([0, 48, 12], [0, 0.4, 0.1], width=5.7, height=3.0, show_y_axis=False,
                          x_numbers=[0, 12, 24, 36, 48], x_label="S")
            null = kit.density(ax, lambda v: stats.gamma.pdf(v, NE, scale=1.0), x_range=xr, color=th.INK_4,
                               fill_opacity=0.0)
            alt = kit.density(ax, lambda v: stats.gamma.pdf(v, NE, scale=1 / rate), x_range=xr, color=color_alt,
                              fill_opacity=0.0)
            if side_lo:
                a_area = kit.tail(ax, null.curve, 0, cut_x, color=th.BAD, opacity=0.55)
                p_area = kit.tail(ax, alt.curve, 0, cut_x, color=th.GOOD, opacity=0.28)
            else:
                a_area = kit.tail(ax, null.curve, cut_x, 48, color=th.BAD, opacity=0.55)
                p_area = kit.tail(ax, alt.curve, cut_x, 48, color=th.GOOD, opacity=0.28)
            cl = kit.vline(ax, cut_x, 0.36, color=th.INK_2)
            head = kit.prose(title, size=th.SIZE_SMALL, color=th.INK_2, width=None).next_to(ax, UP, buff=0.2)
            return VGroup(ax, null, alt, a_area, p_area, cl, head), (ax, null, alt, a_area, p_area, cl, head)

        left, lp = panel(2.0, S_CUT, True, self.color, r"$H_1: \lambda = 2$: reject if $S < 6.92$")
        right, rp = panel(0.5, S_HI, False, th.ORANGE, r"$H_1: \lambda = 0.5$: reject if $S > 18.21$")
        nl = note(r"Power $0.73$.", width=5.0, color=th.GOOD)
        nr = note(r"Power $0.79$.", width=5.0, color=th.GOOD)
        nl.next_to(left, DOWN, buff=0.3)
        nr.next_to(right, DOWN, buff=0.3)
        row = VGroup(VGroup(left, nl), VGroup(right, nr)).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Change the alternative and the best region changes with it. "
            "On the left, the alternative is a faster failure rate of 2. The best test rejects when the total "
            "lifetime is small, below 6.92, and has power 0.73. "
            "On the right, the alternative is a slower failure rate of 0.5. "
            "Here long lifetimes are the evidence, so the best test rejects when S is large, above 18.21. "
            "Its power is 0.79. "
            "Each is optimal for its own direction. "
            "That is the same story as the one-sided and two-sided tests from the undergraduate lecture, "
            "seen in a second family."
        ) as t:
            self.play(FadeIn(lp[0]), FadeIn(lp[6]), Create(lp[1]), Create(lp[2]), run_time=1.0)
            self.play(Create(lp[5]), FadeIn(lp[3]), FadeIn(lp[4]), FadeIn(nl), run_time=1.2)
            t.wait_until("On the right")
            self.play(FadeIn(rp[0]), FadeIn(rp[6]), Create(rp[1]), Create(rp[2]), run_time=1.0)
            t.wait_until("Here long lifetimes")
            self.play(Create(rp[5]), FadeIn(rp[3]), FadeIn(rp[4]), FadeIn(nr), run_time=1.2)

    def envelope(self):
        self.slide("envelope", "The lemma draws an upper boundary for power",
                   book_section="s-the-neyman-pearson-lemma")
        ax = kit.axes([0, 1, 0.25], [0, 1.02, 0.25], width=5.8, height=4.2, x_numbers=[0, 0.25, 0.5, 0.75, 1],
                      y_numbers=[0, 0.5, 1], decimals=2, x_label=r"\alpha", y_label=r"\text{power}")
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(1, 1), color=th.INK_4, stroke_width=2)
        c_np = curve(ax, env_np, [0.0005, 1], self.color)
        c_two = curve(ax, env_two, [0.0005, 1], th.ORANGE)
        c_half = curve(ax, env_half, [0.0005, 1], th.PURPLE)
        dots = VGroup(*[Dot(ax.c2p(0.05, f(0.05)), radius=0.07, color=c) for f, c in
                        ((env_np, self.color), (env_two, th.ORANGE), (env_half, th.PURPLE))])
        key = kit.legend([(r"\text{Neyman-Pearson (one-sided)}", self.color),
                          (r"\text{two-sided}", th.ORANGE),
                          (r"\text{first 12 of 25 loads}", th.PURPLE),
                          (r"\text{coin flip}", th.INK_4)], size=th.SIZE_LABEL - 2)
        vals = note(rf"At $\alpha = 0.05$: ${env_np(.05):.2f}$, ${env_two(.05):.2f}$, ${env_half(.05):.2f}$.",
                    width=5.0, size=th.SIZE_SMALL)
        side = VGroup(key, vals).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(VGroup(ax, diag, c_np, c_two, c_half, dots), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Here is what optimality looks like. "
            "Each curve shows the power of a test against the same alternative, d equal to 2.5, as you allow a "
            "larger false-alarm rate alpha. "
            "The dashed line is a coin flip: power equal to alpha. "
            "The teal curve is the Neyman-Pearson test. "
            "The lemma says that no test, of any shape, can lie above it at any alpha. "
            "The orange curve is the two-sided test. At 5 percent it has power 0.71, against 0.80. "
            "The purple curve uses only the first 12 of the 25 loads and throws away the other 13. At 5 percent its power is 0.53. "
            "Every competitor sits below the boundary, and the gap is the price of a worse choice."
        ) as t:
            self.play(Create(ax), Create(diag), run_time=0.9)
            t.wait_until("The teal curve")
            self.play(Create(c_np), run_time=1.3)
            t.wait_until("The lemma says")
            self.play(FadeIn(key[0]), run_time=0.5)
            t.wait_until("The orange curve")
            self.play(Create(c_two), FadeIn(key[1]), run_time=1.2)
            t.wait_until("The purple curve")
            self.play(Create(c_half), FadeIn(key[2]), FadeIn(key[3]), run_time=1.2)
            t.wait_until("Every competitor")
            self.play(FadeIn(dots), FadeIn(vals), run_time=0.9)

    # B. The t test as a likelihood-ratio test ------------------------------------

    def t_intro(self):
        self.slide("t-intro", "When σ is unknown, it is a nuisance",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        given = kit.prose(r"Ten page loads of the candidate code: $\bar x = 1.80$ s, $s = 0.25$ s. "
                          r"$H_0: \mu = 2.0$, with $\sigma$ \textit{unknown}.", size=th.SIZE_SMALL, width=11.5,
                          color=th.INK_2)
        ax = kit.axes([1.2, 2.4, 0.2], [0, 1, 1], width=10.0, height=1.3, show_y_axis=False,
                      x_numbers=[1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.4], decimals=1, x_label=r"\text{seconds}")
        dots = kit.dots_on_axis(ax, LOADS, color=self.color, radius=0.1, y=0.25)
        mean = kit.vline(ax, XBAR, 0.9, color=self.color)
        mtag = kit.math_label(r"\bar x = 1.80", color=self.color).next_to(mean, UP, buff=0.08)
        null = kit.vline(ax, MU0, 0.9, color=th.INK_2)
        ntag = kit.math_label(r"\mu_0 = 2.0", color=th.INK_2).next_to(null, UP, buff=0.08)
        plot = VGroup(ax, dots, mean, mtag, null, ntag)
        box = kit.callout(
            "note",
            r"The likelihood has two unknowns, $\mu$ and $\sigma^2$. The null fixes $\mu$ but leaves "
            r"$\sigma^2$ free, so $H_0$ is a \textit{composite} hypothesis and the lemma does not apply directly.",
            self.tier, title="A nuisance parameter", width=11.5, size=th.SIZE_SMALL,
        )
        col = VGroup(given, plot, box).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Change the problem. "
            "You time ten loads of the candidate code. The average is 1.80 seconds, and the sample standard deviation "
            "is 0.25. "
            "You test whether the true mean is still 2.0, but this time you do not know sigma. "
            "Here are the ten loads, with the sample mean in teal and the null value in black. "
            "The likelihood has two unknowns, the mean and the variance. "
            "The null fixes the mean and leaves the variance free, so the null hypothesis is composite, and the "
            "lemma does not apply directly. "
            "The variance is a nuisance parameter. "
            "The generalised likelihood ratio handles it by fitting it twice."
        ) as t:
            self.play(FadeIn(given), run_time=0.7)
            t.wait_until("Here are the ten")
            self.play(Create(ax), FadeIn(dots, lag_ratio=0.1), run_time=1.2)
            self.play(Create(mean), FadeIn(mtag), Create(null), FadeIn(ntag), run_time=1.0)
            t.wait_until("The likelihood has")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)

    def t_fits(self):
        self.slide("t-fits", "Fit the variance twice: under the null, and freely",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        ax = kit.axes([1.0, 2.8, 0.2], [0, 1.9, 0.5], width=6.8, height=3.4, show_y_axis=False,
                      x_numbers=[1.0, 1.4, 1.8, 2.2, 2.6], decimals=1, x_label=r"\text{seconds}")
        s_null, s_full = np.sqrt(SIG2_NULL), np.sqrt(SIG2_FULL)
        c0 = curve(ax, lambda v: NORM.pdf(v, MU0, s_null), [1.0, 2.8], th.INK_3)
        c1 = curve(ax, lambda v: NORM.pdf(v, XBAR, s_full), [1.0, 2.8], self.color)
        dots = kit.dots_on_axis(ax, LOADS, color=th.ORANGE, radius=0.08, y=0.0)
        l0 = kit.math_label(r"\text{null fit}", color=th.INK_3).move_to(ax.c2p(2.55, 1.2))
        l1 = kit.math_label(r"\text{free fit}", color=self.color).move_to(ax.c2p(1.45, 1.55))
        plot = VGroup(ax, c0, c1, dots, l0, l1)
        tab = kit.table(
            [
                [r"null: $\mu = 2.0$", r"$\hat\sigma^2(\mu_0) = \tfrac{1}{n}\sum(x_i - 2)^2$", f"${SIG2_NULL:.4f}$"],
                [r"free: $\hat\mu = \bar x$", r"$\hat\sigma^2(\bar x) = \tfrac{1}{n}\sum(x_i - \bar x)^2$",
                 f"${SIG2_FULL:.4f}$"],
            ],
            align=["l", "l", "r"], size=th.SIZE_SMALL - 2,
        )
        ratio = kit.formula(rf"\frac{{\hat\sigma^2(\mu_0)}}{{\hat\sigma^2(\bar x)}} = {SIG2_NULL / SIG2_FULL:.2f}",
                            size=th.SIZE_MATH_SMALL)
        right = VGroup(tab, ratio).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        col = VGroup(plot, right).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Fit the variance twice. "
            f"Under the null, the mean is pinned at 2.0, and the best variance is the average squared distance of "
            f"the loads from 2.0. That is {SIG2_NULL:.3f}. "
            f"In the full model the mean is free too, so it moves to x bar, and the best variance is the average "
            f"squared distance from x bar, which is {SIG2_FULL:.3f}. "
            "The picture shows the two fitted normal curves. "
            "The free curve is narrower and sits over the data, so it explains the loads better. "
            f"The ratio of the two fitted variances is {SIG2_NULL / SIG2_FULL:.2f}. "
            "That ratio is all the generalised likelihood ratio needs."
        ) as t:
            self.play(Create(ax), FadeIn(dots), run_time=1.0)
            t.wait_until("Under the null")
            self.play(Create(c0), FadeIn(l0), FadeIn(tab.rules), appear(tab, 0), run_time=1.2)
            t.wait_until("In the full model")
            self.play(Create(c1), FadeIn(l1), appear(tab, 1), run_time=1.2)
            t.wait_until("The ratio of the two")
            self.play(FadeIn(ratio), run_time=0.8)

    def t_split(self):
        self.slide("t-split", "One identity turns the ratio into t",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        d = kit.Derivation(
            [
                r"\sum_{i=1}^{n}(x_i-\mu_0)^2 &= \sum_{i=1}^{n}(x_i-\bar x)^2 + n(\bar x-\mu_0)^2",
                r"\frac{\hat\sigma^2(\mu_0)}{\hat\sigma^2(\bar x)} &= 1 + \frac{n(\bar x-\mu_0)^2}{(n-1)S^2} = 1 + \frac{t^2}{n-1}",
                r"\lambda &= \left(\frac{\hat\sigma^2(\bar x)}{\hat\sigma^2(\mu_0)}\right)^{n/2} = \left(1+\frac{t^2}{n-1}\right)^{-n/2}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        note_ = kit.prose(r"Here $t = \sqrt n\,(\bar x - \mu_0)/S$. The factor $e^{-n/2}$ cancelled in the ratio.",
                          size=th.SIZE_SMALL, width=11.0, color=th.INK_3)
        col = VGroup(d, note_).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "One identity does all the work. "
            "The sum of squares about the null value splits into the sum of squares about x bar, plus n times "
            "the squared gap between x bar and the null. "
            "Divide through by the first piece, which is n minus 1 times the sample variance. "
            "The ratio of the two fitted variances becomes 1 plus t squared over n minus 1, "
            "where t is the usual t statistic. "
            "Raise it to the power n over 2 and invert, and the generalised likelihood ratio is 1 plus t squared "
            "over n minus 1, to the power of minus n over 2. "
            "The unknown sigma has vanished."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Divide through")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("Raise it")
            self.play(d.show(2), run_time=1.4)
            t.wait_until("The unknown sigma")
            self.play(FadeIn(note_), run_time=0.7)

    def t_monotone(self):
        self.slide("t-monotone", "The ratio falls as |t| grows, so the test is the t test",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        n = NT
        lam = lambda t_: (1 + t_**2 / (n - 1)) ** (-n / 2)
        lam_c = lam(TCRIT9)
        ax = kit.axes([-5, 5, 1], [0, 1.05, 0.25], width=7.6, height=3.7, x_numbers=[-4, -2, 0, 2, 4],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"t", y_label=r"\lambda")
        edge_axes(ax)
        c = curve(ax, lam, [-5, 5], self.color)
        cut = DashedLine(ax.c2p(-5, lam_c), ax.c2p(5, lam_c), color=th.INK_3, stroke_width=2.5)
        ctag = kit.math_label(rf"\lambda_c = {lam_c:.3f}", color=th.INK_3).next_to(ax.c2p(5, lam_c), UP, buff=0.1)
        ctag.shift(LEFT * 0.7)
        rej = VGroup(Line(ax.c2p(-5, 0), ax.c2p(-TCRIT9, 0), color=th.BAD, stroke_width=8),
                     Line(ax.c2p(TCRIT9, 0), ax.c2p(5, 0), color=th.BAD, stroke_width=8))
        edges_ = VGroup(kit.vline(ax, -TCRIT9, lam_c, color=th.BAD), kit.vline(ax, TCRIT9, lam_c, color=th.BAD))
        obs = Dot(ax.c2p(T_OBS, lam(T_OBS)), radius=0.1, color=th.ORANGE)
        otag = kit.math_label(rf"t = {T_OBS:.2f}", color=th.ORANGE).next_to(obs, LEFT, buff=0.15).shift(UP * 0.4)
        plot = VGroup(ax, c, cut, ctag, rej, edges_, obs, otag)
        side = VGroup(
            kit.prose(r"Small $\lambda$ means large $|t|$.", size=th.SIZE_SMALL, width=4.3),
            kit.prose(r"Under $H_0$, $t \sim t_{9}$ exactly, so the cut-off is $t_{9,0.025} = 2.262$.",
                      size=th.SIZE_SMALL, width=4.3),
            kit.prose(r"Our $t = -2.51$ is beyond it.", size=th.SIZE_SMALL, width=4.3, color=th.ORANGE),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Plot the ratio against t for ten observations. "
            "It is highest at t equal to zero, where the data agree perfectly with the null, and it falls "
            "steadily as the absolute value of t grows. "
            "So rejecting for a small ratio is the same as rejecting for a large absolute t. "
            "Under the null, t has an exact t distribution with 9 degrees of freedom, so the cut-off is 2.262. "
            "The likelihood ratio test is the two-sided t test, with an exact cut-off and no approximation. "
            "Our sample has t equal to minus 2.51, past the cut-off, so the null is rejected."
        ) as t:
            self.play(Create(ax), Create(c), run_time=1.4)
            t.wait_until("So rejecting")
            self.play(Create(cut), FadeIn(ctag), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Under the null")
            self.play(Create(edges_), Create(rej), FadeIn(side[1]), run_time=1.0)
            t.wait_until("Our sample")
            self.play(FadeIn(obs), FadeIn(otag), FadeIn(side[2]), run_time=0.8)

    def t_wilks_exact(self):
        self.slide("t-wilks-exact", "Wilks' theorem gives a smaller p-value than the exact test",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        tab = kit.table(
            [
                [r"$-2\ln\lambda = 10\ln(1 + t^2/9)$", f"${STAT_T:.2f}$", f"${P_WILKS_T:.3f}$",
                 r"$\chi^2_1$ (Wilks)"],
                [r"$t = -2.51$", "", f"${P_EXACT_T:.3f}$", r"$t_9$ (exact)"],
            ],
            header=["quantity", "value", r"$p$-value", "referred to"],
            align=["l", "r", "r", "l"], size=th.SIZE_SMALL,
        )
        notes = kit.bullets(
            [
                rf"Both reject at $5\%$, but Wilks reports ${P_WILKS_T:.3f}$ where the truth is ${P_EXACT_T:.3f}$.",
                rf"Wilks' cut-off is $|t| > {W_CUT10:.2f}$; the exact cut-off is ${TCRIT9:.2f}$. At $n = 10$ the $t$ tails are "
                r"heavier than the normal tails Wilks assumes.",
            ],
            size=th.SIZE_SMALL, width=11.5, marker_color=self.color,
        )
        col = VGroup(tab, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Because the t test is exact here, we can measure how much Wilks' theorem would have misled us. "
            f"The likelihood ratio statistic for our sample is {STAT_T:.2f}. "
            f"Referred to chi-square with one degree of freedom, that gives a p-value of {P_WILKS_T:.3f}. "
            f"The exact p-value, from the t distribution, is {P_EXACT_T:.3f}. "
            "Both reject at 5 percent, but Wilks' theorem overstates the evidence. "
            f"In effect it uses a cut-off of {W_CUT10:.2f} for the absolute value of t, where the exact one is {TCRIT9:.2f}. "
            "At ten observations, the t tails are heavier than the normal tails that the approximation assumes."
        ) as t:
            self.play(FadeIn(tab.rules), appear(tab, 0), run_time=0.7)
            t.wait_until("The likelihood ratio statistic")
            self.play(appear(tab, 1), run_time=0.7)
            t.wait_until("The exact p-value")
            self.play(appear(tab, 2), run_time=0.7)
            t.wait_until("Both reject")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("In effect")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.8)

    def t_pcurves(self):
        self.slide("t-pcurves", "The gap closes as n grows",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")

        def panel(n, title):
            ax = kit.axes([1.8, 3.0, 0.4], [0, 0.12, 0.05], width=5.5, height=3.3, x_numbers=[1.8, 2.2, 2.6, 3.0],
                          y_numbers=[0, 0.05, 0.1], decimals=2, x_label=r"|t|", y_label=r"p")
            wil = curve(ax, lambda v: CHI2.sf(lr_t(v, n), 1), [1.8, 3.0], th.ORANGE)
            ex = curve(ax, lambda v: 2 * stats.t.sf(v, n - 1), [1.8, 3.0], self.color)
            line = DashedLine(ax.c2p(1.8, 0.05), ax.c2p(3.0, 0.05), color=th.INK_3, stroke_width=2.5)
            w_cut, e_cut = t_wilks_cut(n), float(stats.t.ppf(0.975, n - 1))
            dw = Dot(ax.c2p(w_cut, 0.05), radius=0.08, color=th.ORANGE)
            de = Dot(ax.c2p(e_cut, 0.05), radius=0.08, color=self.color)
            head = kit.prose(title, size=th.SIZE_SMALL, color=th.INK_2, width=None).next_to(ax, UP, buff=0.2)
            cap = kit.prose(rf"cut-offs ${w_cut:.2f}$ and ${e_cut:.2f}$", size=th.SIZE_LABEL, color=th.INK_3,
                            width=None).next_to(ax, DOWN, buff=0.55)
            return ax, wil, ex, line, dw, de, head, cap

        a10, a30 = panel(10, r"$n = 10$"), panel(30, r"$n = 30$")
        key = kit.legend([(r"\text{Wilks, } \chi^2_1", th.ORANGE), (r"\text{exact, } t_{n-1}", self.color)])
        left = VGroup(*a10)
        right = VGroup(*a30)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        col = VGroup(row, key).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is the p-value from each method as the absolute t grows, for 10 observations on the left and "
            "30 on the right. "
            "The orange curve is Wilks, and the teal curve is exact. "
            "The dashed line is 0.05, and each dot shows where a curve crosses it. "
            f"With 10 observations the two cut-offs are {W_CUT10:.2f} and {TCRIT9:.2f}, a clear gap. "
            f"With 30 observations they are {W_CUT30:.2f} and {stats.t.ppf(0.975, 29):.2f}, nearly the same. "
            "Wilks' theorem is a large-sample promise, and the sample size at which it becomes safe depends on "
            "the model."
        ) as t:
            self.play(*[Create(m) for m in (a10[0], a30[0])], FadeIn(key), run_time=1.0)
            t.wait_until("The orange curve")
            self.play(Create(a10[1]), Create(a30[1]), Create(a10[2]), Create(a30[2]), run_time=1.5)
            t.wait_until("The dashed line")
            self.play(Create(a10[3]), Create(a30[3]), FadeIn(a10[4]), FadeIn(a10[5]), FadeIn(a30[4]),
                      FadeIn(a30[5]), FadeIn(a10[6]), FadeIn(a30[6]), run_time=1.0)
            t.wait_until("With 10 observations")
            self.play(FadeIn(a10[7]), run_time=0.7)
            t.wait_until("With 30 observations")
            self.play(FadeIn(a30[7]), run_time=0.7)

    # C. How good is the chi-square approximation ---------------------------------

    def wilks_expand(self):
        self.slide("wilks-expand", "Why Wilks works: expand about the peak",
                   book_section="s-wilks-theorem-for-one-parameter-derived")
        d = kit.Derivation(
            [
                r"\ell(\theta_0) &= \ell(\hat\theta) + \ell'(\hat\theta)(\theta_0-\hat\theta) + \tfrac12\,\ell''(\tilde\theta)\,(\theta_0-\hat\theta)^2",
                r"-2\ln\lambda &= 2\left[\ell(\hat\theta) - \ell(\theta_0)\right]",
                r"&= \left[-\frac{\ell''(\tilde\theta)}{n}\right]\cdot\left[\sqrt n\,(\hat\theta-\theta_0)\right]^2",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        notes = kit.bullets(
            [
                r"At the peak $\ell'(\hat\theta) = 0$, so the middle term vanishes.",
                r"$\tilde\theta$ lies between $\hat\theta$ and $\theta_0$; $\ell$ is the log-likelihood.",
            ],
            size=th.SIZE_SMALL, width=11.0, marker_color=self.color,
        )
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Why does the chi-square approximation work at all? "
            "For one parameter, the proof is a Taylor expansion. "
            "Expand the log-likelihood at the null value about the estimate. "
            "The first-order term is zero, because the slope is zero at the peak. "
            "What remains is a second-order term, with the curvature evaluated at some point between the "
            "estimate and the null. "
            "Rearrange. "
            "Minus 2 log lambda equals the curvature per observation, times the squared distance from the "
            "estimate to the null, scaled by root n. "
            "Two pieces, and each has a known limit."
        ) as t:
            self.play(d.show(0), run_time=1.6)
            t.wait_until("The first-order")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("What remains")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Rearrange")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Minus 2 log lambda equals")
            self.play(d.show(2), run_time=1.3)

    def wilks_facts(self):
        self.slide("wilks-facts", "Two limits multiply to a chi-square",
                   book_section="s-wilks-theorem-for-one-parameter-derived")
        f1 = kit.callout(
            "result",
            kit.formula(r"-\frac{\ell''(\tilde\theta)}{n} \xrightarrow{p} I_1(\theta_0)", size=th.SIZE_MATH_SMALL - 2),
            self.tier, title="Curvature settles down", width=6.1,
        )
        f2 = kit.callout(
            "result",
            kit.formula(r"\sqrt n(\hat\theta - \theta_0) \xrightarrow{d} N\!\left(0, \tfrac{1}{I_1(\theta_0)}\right)",
                        size=th.SIZE_MATH_SMALL - 2),
            self.tier, title="The error is normal", width=6.7,
        )
        top = VGroup(f1, f2).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        res = kit.formula(r"-2\ln\lambda \xrightarrow{d} I_1 \cdot \frac{Z^2}{I_1} = Z^2 \sim \chi^2_1",
                          size=th.SIZE_MATH_SMALL, color=self.color)
        why = kit.prose(r"$I_1$ is the Fisher information of one observation. Slutsky's theorem lets the two limits be multiplied.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        col = VGroup(top, res, why).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Two limits finish the job. "
            "First, the curvature per observation, evaluated anywhere between the estimate and the null, "
            "settles down to the Fisher information of one observation. "
            "That is the law of large numbers at work. "
            "Second, the estimation error, scaled by root n, becomes normal with variance one over the "
            "information. "
            "That is the asymptotic normality from the likelihood chapter. "
            "Multiply the two. "
            "The information cancels against the variance, and what is left is a standard normal squared. "
            "That is chi-square with one degree of freedom. "
            "The limit is a statement about large n, which is why we must ask how large is large enough."
        ) as t:
            self.play(FadeIn(f1, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Second, the estimation")
            self.play(FadeIn(f2, shift=UP * 0.1), run_time=0.8)
            t.wait_until("Multiply the two")
            self.play(Write(res), run_time=1.5)
            t.wait_until("The limit is")
            self.play(FadeIn(why), run_time=0.6)

    def wilks_picture(self):
        self.slide("wilks-picture", "Near its peak, the log-likelihood is a parabola",
                   book_section="s-wilks-theorem-for-one-parameter-derived")
        ylo = -4.0
        ax = kit.axes([1.5, 7, 0.5], [ylo, 0.3, 1], width=7.2, height=3.9, x_numbers=[2, 3, 4, 5, 6, 7],
                      y_numbers=[-4, -3, -2, -1, 0], decimals=0, x_label=r"\lambda", y_label=r"\ell(\lambda) - \ell(\hat\lambda)")
        edge_axes(ax)
        lo = optimize.brentq(lambda v: pois_drop(v) - ylo, 1.0, LAM_HAT)
        hi = optimize.brentq(lambda v: pois_drop(v) - ylo, LAM_HAT, 12)
        true_c = curve(ax, pois_drop, [lo, hi], self.color)
        pl = np.sqrt(-ylo * 2 * LAM_HAT / NP_)
        para = curve(ax, pois_para, [LAM_HAT - pl, LAM_HAT + pl], th.ORANGE, stroke=3)
        null_l = DashedLine(ax.c2p(LAM0, ylo), ax.c2p(LAM0, 0), color=th.INK_3, stroke_width=2.5)
        ntag = kit.math_label(r"\lambda_0 = 3", color=th.INK_3).next_to(ax.c2p(LAM0, ylo), DOWN, buff=0.5)
        d_true = Dot(ax.c2p(LAM0, pois_drop(LAM0)), radius=0.08, color=self.color)
        d_para = Dot(ax.c2p(LAM0, pois_para(LAM0)), radius=0.08, color=th.ORANGE)
        t_true = kit.math_label(rf"{-pois_drop(LAM0):.2f}", color=self.color).next_to(d_true, LEFT, buff=0.15)
        t_para = kit.math_label(rf"{-pois_para(LAM0):.2f}", color=th.ORANGE).next_to(d_para, RIGHT, buff=0.15)
        t_true.shift(DOWN * 0.15)
        peak = Dot(ax.c2p(LAM_HAT, 0), radius=0.08, color=self.color)
        plot = VGroup(ax, true_c, para, null_l, ntag, d_true, d_para, t_true, t_para, peak)
        side = VGroup(
            note(r"15 months, 60 incidents, $H_0: \lambda = 3$. $\hat\lambda = 4$.", width=4.9, size=th.SIZE_SMALL),
            note(r"Twice the true drop: $\mathrm{LR} = 4.52$.", width=4.9, color=self.color),
            note(r"Twice the parabola's drop: $\mathrm{Wald} = 3.75$.", width=4.9, color=th.ORANGE),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Here is the expansion as a picture. "
            "A junction recorded 60 incidents in 15 months, and the historical rate is 3 a month. "
            "The teal curve is the Poisson log-likelihood, measured as a drop from its peak at 4. "
            "The orange curve is the parabola that the Taylor expansion uses. "
            "They agree near the top, and they part company further out. "
            "At the null value of 3, the true curve has dropped 2.26, and twice that is the likelihood ratio "
            "statistic, 4.52. "
            "The parabola has dropped 1.88, and twice that is the Wald statistic, 3.75. "
            "The further the null from the peak, the more the two statistics can disagree."
        ) as t:
            self.play(Create(ax), Create(true_c), FadeIn(peak), run_time=1.3)
            t.wait_until("The orange curve")
            self.play(Create(para), run_time=1.0)
            t.wait_until("At the null value")
            self.play(Create(null_l), FadeIn(ntag), FadeIn(d_true), FadeIn(t_true), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The parabola has")
            self.play(FadeIn(d_para), FadeIn(t_para), FadeIn(side[2]), FadeIn(side[0]), run_time=1.0)

    def poisson_trio(self):
        self.slide("poisson-trio", "Same data, four answers at the 5% line",
                   book_section="s-wilks-theorem-for-one-parameter-derived")
        tab = kit.table(
            [
                ["Likelihood ratio", f"${LR_P:.2f}$", f"${PV_P[0]:.3f}$", "reject"],
                ["Wald", f"${W_P:.2f}$", f"${PV_P[1]:.3f}$", "do not reject"],
                ["Score", f"${SC_P:.2f}$", f"${PV_P[2]:.3f}$", "reject"],
                [r"Exact, doubled tail, $\mathrm{Poisson}(45)$", "", f"${P_EXACT_P:.3f}$", "reject"],
            ],
            header=["method", "statistic", r"$p$-value", r"at $5\%$"],
            align=["l", "r", "r", "l"], size=th.SIZE_SMALL,
        )
        tab.cells[2][3].set_color(th.GOOD)
        for r in (1, 3, 4):
            tab.cells[r][3].set_color(th.BAD)
        cap = kit.prose(r"60 incidents in 15 months against a rate of 3 a month; $\chi^2_{1,0.05} = 3.84$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=None)
        forms = kit.prose(r"$\mathrm{LR} = 2[60\ln\frac43 - 15]$, $\mathrm{Wald} = \frac{15 (4-3)^2}{4}$, "
                          r"$\mathrm{Score} = \frac{15 (4-3)^2}{3}$", size=th.SIZE_LABEL, color=th.INK_3, width=None)
        col = VGroup(cap, tab, forms).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Compute all the methods for the incident data. "
            f"The likelihood ratio statistic is {LR_P:.2f}, with p-value {PV_P[0]:.3f}, so it rejects. "
            "The Wald statistic divides by the information at the estimate, 4, rather than at the null, and "
            f"it comes out at {W_P:.2f}, with p-value {PV_P[1]:.3f}. "
            "It does not reject. "
            f"The score statistic divides by the information at the null, 3, and gives {SC_P:.0f}, with p-value {PV_P[2]:.3f}. "
            f"An exact Poisson calculation, with mean 45 under the null, gives an upper-tail probability of {P_EXACT_P / 2:.3f}. Doubling it, by the usual two-sided convention, gives {P_EXACT_P:.3f}. "
            "Three of the four reject, and the Wald test, the one most often reported by software, is the "
            "odd one out."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), appear(tab, 0), run_time=0.8)
            t.wait_until("The likelihood ratio statistic")
            self.play(appear(tab, 1), FadeIn(forms), run_time=0.8)
            t.wait_until("The Wald statistic")
            self.play(appear(tab, 2), run_time=0.8)
            t.wait_until("The score statistic")
            self.play(appear(tab, 3), run_time=0.8)
            t.wait_until("An exact Poisson")
            self.play(appear(tab, 4), run_time=0.8)

    def _sim_hist(self, values, color, tail_color, ymax=0.8):
        ax = kit.axes([0, 8, 1], [0, ymax, 0.2], width=7.0, height=3.7, x_numbers=[0, 2, 4, 6, 8],
                      y_numbers=[0, 0.2, 0.4, 0.6, 0.8], decimals=1, x_label=r"\text{statistic}")
        edges = np.arange(0, 8.01, 0.25)
        counts, _ = np.histogram(values, bins=edges)
        dens = np.minimum(counts / (len(values) * 0.25), ymax)
        body = np.where(edges[:-1] >= CRIT1, 0.0, dens)
        tailh = np.where(edges[:-1] >= CRIT1 - 1e-9, dens, 0.0)
        bars_ = kit.bars(ax, edges, body, color=color, fill_opacity=0.35)
        tail_ = kit.bars(ax, edges, tailh, color=tail_color, fill_opacity=0.55)
        ref = curve(ax, lambda v: min(stats.chi2.pdf(v, 1), ymax), [0.15, 8], th.INK, stroke=3, step=0.01)
        cutl = kit.vline(ax, CRIT1, ymax * 0.95, color=th.INK_2)
        ctag = kit.math_label(r"3.84", color=th.INK_2).next_to(cutl, UP, buff=0.08)
        return ax, bars_, tail_, ref, cutl, ctag

    def sim_lr(self):
        self.slide("sim-lr", "The likelihood ratio is close to χ² even at n = 5",
                   book_section="s-how-good-is-the-chi-square-approximation")
        ax, bars_, tail_, ref, cutl, ctag = self._sim_hist(LR_E5, self.color, th.BAD)
        key = kit.legend([(r"\chi^2_1 \text{ density}", th.INK)])
        frac = float((LR_E5 > CRIT1).mean())
        side = VGroup(
            note(r"Exponential data, mean 1, $H_0$ true. $n = 5$.", width=4.6),
            note(r"$100{,}000$ samples; the statistic is $2n(\bar x - 1 - \ln\bar x)$.", width=4.6),
            note(rf"Beyond $3.84$: ${100 * frac:.1f}\%$, against the promised $5\%$.", width=4.6, color=th.BAD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        plot = VGroup(ax, bars_, tail_, ref, cutl, ctag)
        key.next_to(ax, UP, buff=0.2).align_to(ax, RIGHT)
        group = VGroup(VGroup(plot, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Let us test the approximation by simulation. "
            "Draw 100 thousand samples of five exponential observations, with the null hypothesis true, and "
            "compute the likelihood ratio statistic each time. "
            "The bars are the histogram of those statistics. "
            "The black curve is the chi-square density that Wilks' theorem promises. "
            "They are close, even at five observations. "
            f"The fraction beyond 3.84 is {SZ[5][1]:.1f} percent, against the 5 percent we asked for. "
            "For the exponential, the likelihood ratio statistic is well behaved."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("The bars are")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in tail_], lag_ratio=0.02),
                      FadeIn(side[0]), FadeIn(side[1]), run_time=2.0)
            t.wait_until("The black curve")
            self.play(Create(ref), FadeIn(key), run_time=1.0)
            t.wait_until("The fraction beyond")
            self.play(Create(cutl), FadeIn(ctag), FadeIn(side[2]), run_time=0.9)

    def sim_wald(self):
        self.slide("sim-wald", "The Wald statistic, same data, misses badly",
                   book_section="s-how-good-is-the-chi-square-approximation")
        ax, bars_, tail_, ref, cutl, ctag = self._sim_hist(WALD_M5, th.ORANGE, th.BAD)
        frac = float((WALD_M5 > CRIT1).mean())
        key = kit.legend([(r"\chi^2_1 \text{ density}", th.INK)])
        key.next_to(ax, UP, buff=0.2).align_to(ax, RIGHT)
        side = VGroup(
            note(r"The same $100{,}000$ samples. Wald in the mean scale: $n(\bar x - 1)^2/\bar x^2$.", width=4.6),
            note(rf"Beyond $3.84$: ${100 * frac:.1f}\%$. It rejects a true null more than twice as often as "
                 r"it should.", width=4.6, color=th.BAD),
            note(r"When $\bar x$ is small, the variance estimate $\bar x^2/n$ shrinks and the statistic explodes.",
                 width=4.6, color=th.INK_3, size=th.SIZE_LABEL),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        plot = VGroup(ax, bars_, tail_, ref, cutl, ctag)
        group = VGroup(VGroup(plot, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Take the same 100 thousand samples and compute the Wald statistic for the mean. "
            "The histogram has a much longer right tail. "
            f"Beyond 3.84 sits {SZ[5][2]:.1f} percent of the mass, so a nominal 5 percent test rejects a true null more "
            "than twice as often as promised. "
            "The reason is that Wald estimates its variance at the estimate. "
            "When the sample mean happens to be small, the variance estimate shrinks with it, and the "
            "statistic explodes. "
            "The likelihood ratio uses the likelihood itself, and does not make that mistake."
        ) as t:
            self.play(Create(ax), FadeIn(key), Create(ref), run_time=0.9)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in tail_], lag_ratio=0.02),
                      FadeIn(side[0]), run_time=2.0)
            t.wait_until("Beyond 3.84")
            self.play(Create(cutl), FadeIn(ctag), FadeIn(side[1]), run_time=0.9)
            t.wait_until("The reason is")
            self.play(FadeIn(side[2]), run_time=0.8)

    def sim_table(self):
        self.slide("sim-table", "Which statistic to trust depends on how you write the parameter",
                   book_section="s-how-good-is-the-chi-square-approximation")
        rows = []
        for n in SIZE_NS:
            r = SIZES[n]
            rows.append([f"${n}$"] + [f"${100 * v:.1f}\\%$" for v in r])
        tab = kit.table(
            rows,
            header=[r"$n$", r"LR, $t$ test", "LR, exponential", "Wald, mean scale", "Wald, rate scale"],
            align=["r", "r", "r", "r", "r"], size=th.SIZE_SMALL, col_gap=0.5,
        )
        for r in range(1, len(SIZE_NS) + 1):
            tab.cells[r][3].set_color(th.BAD)
        notes = kit.bullets(
            [
                r"Nominal size is $5\%$. Each entry comes from $100{,}000$ samples under $H_0$.",
                rf"``Mean lifetime is 1'' and ``failure rate is 1'' are the same hypothesis, yet Wald rejects "
                rf"${SZ[5][2]:.1f}\%$ of the time in one scale and ${SZ[5][3]:.1f}\%$ in the other at $n = 5$.",
                r"The likelihood ratio does not care what you call the parameter.",
            ],
            size=th.SIZE_SMALL, width=12.2, marker_color=self.color, buff=0.28,
        )
        col = VGroup(tab, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Repeat that simulation for several sample sizes. "
            "Each entry is the rejection rate of a nominal 5 percent test when the null is true. "
            f"The likelihood ratio for the t test starts at {SZ[5][0]:.1f} percent for five observations, and settles "
            "towards 5 as n grows. "
            "The likelihood ratio for the exponential is close to 5 throughout. "
            f"Wald in the mean scale is the worst, at {SZ[5][2]:.1f} percent for five observations, and it is still "
            f"at {SZ[30][2]:.1f} percent at 30. "
            "Write the same hypothesis as a failure rate of 1 instead of a mean of 1, and Wald rejects "
            f"{SZ[5][3]:.1f} percent of the time at five observations. "
            "The statistic changed because the ruler changed. "
            "The likelihood ratio does not depend on the ruler, which is the practical case for preferring it."
        ) as t:
            self.play(FadeIn(tab.rules), appear(tab, 0), run_time=0.7)
            t.wait_until("The likelihood ratio for the t test")
            self.play(*[FadeIn(tab.cells[r][0]) for r in range(1, 5)], *[FadeIn(tab.cells[r][1]) for r in range(1, 5)],
                      FadeIn(notes[0], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("The likelihood ratio for the exponential")
            self.play(*[FadeIn(tab.cells[r][2]) for r in range(1, 5)], run_time=0.8)
            t.wait_until("Wald in the mean scale")
            self.play(*[FadeIn(tab.cells[r][3]) for r in range(1, 5)], run_time=0.8)
            t.wait_until("Write the same")
            self.play(*[FadeIn(tab.cells[r][4]) for r in range(1, 5)], FadeIn(notes[1], shift=RIGHT * 0.15),
                      run_time=0.9)
            t.wait_until("The likelihood ratio does not depend")
            self.play(FadeIn(notes[2], shift=RIGHT * 0.15), run_time=0.7)

    def sim_own(self):
        self.slide("sim-own", "When in doubt, simulate the null",
                   book_section="s-how-good-is-the-chi-square-approximation")
        steps = kit.bullets(
            [
                r"Fit the null model to your data.",
                r"Simulate many data sets from the fitted null.",
                r"Compute your statistic on each one.",
                r"The $p$-value is the fraction at least as large as the one you observed.",
            ],
            size=th.SIZE_SMALL, width=5.6, marker_color=self.color, buff=0.3,
        )
        ax = kit.axes([0, 10, 2], [0, 0.55, 0.1], width=6.4, height=3.4, x_numbers=[0, 2, 4, 6, 8, 10],
                      y_numbers=[0, 0.2, 0.4], decimals=1, x_label=r"\text{statistic}")
        edges = np.arange(0, 10.01, 0.4)
        counts, _ = np.histogram(SIM_B, bins=edges)
        dens = np.minimum(counts / (len(SIM_B) * 0.4), 0.55)
        body = np.where(edges[:-1] >= STAT_T - 0.4, 0.0, dens)
        tailh = np.where(edges[:-1] >= STAT_T - 0.4, dens, 0.0)
        # Keep the observed value inside the shaded bin: split at the bin edge below it.
        b1 = kit.bars(ax, edges, body, color=self.color, fill_opacity=0.35)
        b2 = kit.bars(ax, edges, tailh, color=th.BAD, fill_opacity=0.55)
        obs = kit.vline(ax, STAT_T, 0.5, color=th.ORANGE)
        otag = kit.math_label(rf"{STAT_T:.2f}", color=th.ORANGE).next_to(obs, UP, buff=0.08)
        res = note(rf"Page-load data: simulated $p = {P_BOOT:.3f}$; exact $p = {P_EXACT_T:.3f}$.", width=6.4,
                   size=th.SIZE_SMALL, color=th.INK_2)
        right = VGroup(VGroup(ax, b1, b2, obs, otag), res).arrange(DOWN, buff=0.4)
        group = VGroup(steps, right).arrange(RIGHT, buff=0.6)
        self.place(group)
        with self.narrate(
            "When you are unsure whether the approximation is safe, simulate the null. "
            "This is called a parametric bootstrap. "
            "First, fit the null model to your data. "
            "Second, simulate many data sets from that fitted model. "
            "Third, compute your statistic on every one. "
            "The histogram shows 20 thousand such statistics for the page-load data, simulated with the "
            "variance fitted under the null. "
            f"The observed statistic of {STAT_T:.2f} is the orange line. "
            f"The p-value is the share of simulated statistics at least that large, the red bars: {P_BOOT:.3f}. "
            f"That agrees with the exact answer of {P_EXACT_T:.3f}, and needs no chi-square table at all."
        ) as t:
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, simulate")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Third, compute")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), Create(ax), run_time=0.8)
            t.wait_until("The histogram shows")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b1], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in b2], lag_ratio=0.02), run_time=2.0)
            t.wait_until("The observed statistic")
            self.play(Create(obs), FadeIn(otag), run_time=0.7)
            t.wait_until("The p-value is")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("That agrees")
            self.play(FadeIn(res), run_time=0.8)

    # D. Power and sample size ----------------------------------------------------

    def power_n(self):
        self.slide("power-n", "Power is a curve in n", book_section="s-a-worked-example")
        ax = kit.axes([0, 60, 10], [0, 1.05, 0.25], width=7.4, height=3.9, x_numbers=[0, 10, 20, 30, 40, 50, 60],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"n", y_label=r"\text{power}")
        pc = curve(ax, lambda v: power_n(v), [1, 60], self.color)
        target = DashedLine(ax.c2p(0, 0.8), ax.c2p(60, 0.8), color=th.INK_3, stroke_width=2.5)
        ttag = kit.math_label(r"0.80", color=th.INK_3).next_to(ax.c2p(60, 0.8), UP, buff=0.1).shift(LEFT * 0.4)
        pts = [(5, power_n(5)), (10, power_n(10)), (25, power_n(25))]
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.08, color=th.ORANGE if x == 25 else th.INK_3) for x, y in pts])
        tags = VGroup(*[kit.math_label(f"{y:.2f}", color=th.ORANGE if x == 25 else th.INK_3).next_to(
            ax.c2p(x, y), DOWN + RIGHT, buff=0.1) for x, y in pts])
        plot = VGroup(ax, pc, target, ttag, dots, tags)
        side = VGroup(
            note(r"A $0.3$ s improvement, $\sigma = 0.6$ s, one-sided $\alpha = 0.05$.", width=4.6),
            note(r"The curve rises steeply, then flattens: the first observations buy the most power.", width=4.6,
                 color=th.INK_3),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Turn to planning. "
            "Power is not a fixed property of a test. It grows with the sample size. "
            "Here is the power of the one-sided test for a 0.3 second improvement, as n increases. "
            "With 5 loads, the power is 0.30, so you would miss a real improvement seven times in ten. "
            "With 10 loads it is 0.47. "
            "With 25 loads it reaches 0.80. "
            "Beyond that the curve flattens: each extra load buys less than the one before. "
            "The conventional target is 80 percent."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            t.wait_until("Here is the power")
            self.play(Create(pc), run_time=1.4)
            t.wait_until("With 5 loads")
            self.play(FadeIn(dots[0]), FadeIn(tags[0]), run_time=0.5)
            t.wait_until("With 10 loads")
            self.play(FadeIn(dots[1]), FadeIn(tags[1]), run_time=0.5)
            t.wait_until("With 25 loads")
            self.play(FadeIn(dots[2]), FadeIn(tags[2]), run_time=0.5)
            t.wait_until("Beyond that")
            self.play(FadeIn(side[1]), run_time=0.6)
            t.wait_until("The conventional")
            self.play(Create(target), FadeIn(ttag), run_time=0.7)

    def n_formula(self):
        self.slide("n-formula", "Solve for n", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"\delta &= (z_{0.05} + z_{0.20})\,\frac{\sigma}{\sqrt n} = 2.487\,\frac{\sigma}{\sqrt n}",
                r"n &= \left[\frac{2.487 \times 0.6}{0.3}\right]^2 = 24.7",
                r"n &= 25 \quad(\text{power } 0.804; \text{ at } n = 24, 0.789)",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        notes = kit.bullets(
            [
                r"The cut-off sits $1.645$ standard errors below $\mu_0$, and $0.842$ below $\mu_1$.",
                r"So the gap $\delta = \mu_0 - \mu_1$ must span $1.645 + 0.842$ standard errors. Round $n$ up.",
            ],
            size=th.SIZE_SMALL, width=11.5, marker_color=self.color,
        )
        col = VGroup(d, notes).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "You can solve for n directly. "
            "For 80 percent power, the cut-off must sit 1.645 standard errors below the null mean, and 0.842 "
            "standard errors below the true mean. "
            "Together, the gap between the two means must span 1.645 plus 0.842 standard errors, which is "
            "2.487. "
            "Write the standard error as sigma over root n, and solve. "
            "n equals 2.487 times 0.6 over 0.3, all squared, which is 24.7. "
            "Always round up. "
            "With 25 loads the power is 0.804. With 24 it is 0.789, a hair short of the target."
        ) as t:
            t.wait_until("For 80 percent")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Together, the gap")
            self.play(d.show(0), FadeIn(notes[1], shift=RIGHT * 0.15), run_time=1.4)
            t.wait_until("n equals")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("Always round up")
            self.play(d.show(2), run_time=1.2)

    def n_effect(self):
        self.slide("n-effect", "Halve the effect and you need four times the data",
                   book_section="s-a-worked-example")
        ax = kit.axes([0, 0.7, 0.1], [0, 260, 50], width=7.0, height=3.9, x_numbers=[0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
                      y_numbers=[0, 100, 200], decimals=1, x_label=r"\delta \text{ (seconds)}", y_label=r"n")
        nc = curve(ax, lambda v: n_needed(v), [0.1, 0.7], self.color)
        pts = [(0.6, 7), (0.3, 25), (0.15, 99), (0.1, 223)]
        dots = VGroup(*[Dot(ax.c2p(x, y), radius=0.08, color=th.ORANGE) for x, y in pts])
        tags = VGroup(*[kit.math_label(str(y), color=th.ORANGE).next_to(ax.c2p(x, y), UR, buff=0.08)
                        for x, y in pts])
        plot = VGroup(ax, nc, dots, tags)
        tab = kit.table(
            [[f"${x}$", f"${y}$"] for x, y in pts],
            header=[r"$\delta$ (s)", r"$n$ for $80\%$"], align=["r", "r"], size=th.SIZE_SMALL,
        )
        side = VGroup(tab, note(r"$n \propto 1/\delta^2$: the cost of precision is quadratic.", width=4.2,
                                color=th.INK_3)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The formula has a hard consequence. "
            "The required sample size is proportional to one over the effect, squared. "
            "To detect an improvement of 0.6 seconds, 7 loads are enough. "
            "For 0.3 seconds you need 25. "
            "For 0.15 seconds you need 99. "
            "For 0.1 seconds, 223. "
            "Halve the effect and you need four times the data. "
            "So the most important input to a power calculation is not the sample size or the level. "
            "It is the smallest effect that would matter."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("The required sample")
            self.play(Create(nc), run_time=1.4)
            t.wait_until("To detect")
            self.play(FadeIn(dots[0]), FadeIn(tags[0]), FadeIn(tab.rules), appear(tab, 0), appear(tab, 1),
                      run_time=0.8)
            t.wait_until("For 0.3")
            self.play(FadeIn(dots[1]), FadeIn(tags[1]), appear(tab, 2), run_time=0.7)
            t.wait_until("For 0.15")
            self.play(FadeIn(dots[2]), FadeIn(tags[2]), appear(tab, 3), run_time=0.7)
            t.wait_until("For 0.1 seconds")
            self.play(FadeIn(dots[3]), FadeIn(tags[3]), appear(tab, 4), run_time=0.7)
            t.wait_until("So the most important")
            self.play(FadeIn(side[1]), run_time=0.7)

    def n_sided(self):
        self.slide("n-sided", "A two-sided test costs seven more loads",
                   book_section="s-a-worked-example")
        ax = kit.axes([10, 40, 5], [0.4, 1.0, 0.2], width=6.6, height=3.7, x_numbers=[10, 20, 30, 40],
                      y_numbers=[0.4, 0.6, 0.8, 1.0], decimals=1, x_label=r"n", y_label=r"\text{power}")
        c1 = curve(ax, lambda v: power_n(v), [10, 40], self.color)
        c2 = curve(ax, lambda v: power_n_two(v), [13, 40], th.ORANGE)
        tg = DashedLine(ax.c2p(10, 0.8), ax.c2p(40, 0.8), color=th.INK_3, stroke_width=2.5)
        d1 = Dot(ax.c2p(25, power_n(25)), radius=0.08, color=self.color)
        d2 = Dot(ax.c2p(25, power_n_two(25)), radius=0.08, color=th.ORANGE)
        d3 = Dot(ax.c2p(32, power_n_two(32)), radius=0.08, color=th.ORANGE)
        key = kit.legend([(r"\text{one-sided}", self.color), (r"\text{two-sided}", th.ORANGE)], size=th.SIZE_LABEL - 2)
        key.move_to(ax.c2p(32, 0.55))
        plot = VGroup(ax, c1, c2, tg, d1, d2, d3, key)
        tab = kit.table(
            [
                ["one-sided", "$25$", f"${power_n(25):.2f}$"],
                ["two-sided", "$25$", f"${power_n_two(25):.2f}$"],
                ["two-sided", "$32$", f"${power_n_two(32):.2f}$"],
            ],
            header=["test", "$n$", "power"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        side = VGroup(tab, note(r"The extra $7$ loads are $28\%$ more data, for the same power.", width=4.6,
                                color=th.INK_3)).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The direction of the test enters the plan too. "
            "The teal curve is the one-sided power, and the orange curve is the two-sided power, at the same "
            "false-alarm rate. "
            f"At 25 loads, the one-sided test has power {power_n(25):.2f}. The two-sided test has {power_n_two(25):.2f}. "
            "To lift the two-sided test to 80 percent, replace 1.645 by 1.96 in the formula. "
            f"That gives {N_SIDED_TWO:.1f}, so you need {int(np.ceil(N_SIDED_TWO))} loads, with power {power_n_two(32):.2f}. "
            "Seven more loads is 28 percent more data. "
            "That is the price of leaving the door open in both directions. "
            "If science settles the direction before the data arrive, the one-sided test is the cheaper "
            "experiment. If it does not, pay the price."
        ) as t:
            self.play(Create(ax), Create(tg), run_time=0.8)
            t.wait_until("The teal curve")
            self.play(Create(c1), Create(c2), FadeIn(key), run_time=1.4)
            t.wait_until("At 25 loads")
            self.play(FadeIn(d1), FadeIn(d2), FadeIn(tab.rules), appear(tab, 0), appear(tab, 1), appear(tab, 2),
                      run_time=0.9)
            t.wait_until("To lift")
            self.play(FadeIn(d3), appear(tab, 3), run_time=0.8)
            t.wait_until("Seven more")
            self.play(FadeIn(side[1]), run_time=0.7)

    def n_t(self):
        self.slide("n-t", "When σ is estimated, add a few more",
                   book_section="s-the-t-test-is-a-likelihood-ratio-test")
        ax = kit.axes([15, 35, 5], [0.5, 1.0, 0.1], width=6.8, height=3.7, x_numbers=[15, 20, 25, 30, 35],
                      y_numbers=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], decimals=1, x_label=r"n", y_label=r"\text{power}")
        cz = curve(ax, lambda v: power_n(v), [15, 35], self.color)
        ct = curve(ax, lambda v: power_n_t(v), [15, 35], th.ORANGE)
        tg = DashedLine(ax.c2p(15, 0.8), ax.c2p(35, 0.8), color=th.INK_3, stroke_width=2.5)
        dz = Dot(ax.c2p(25, power_n(25)), radius=0.08, color=self.color)
        dt = Dot(ax.c2p(25, power_n_t(25)), radius=0.08, color=th.ORANGE)
        d27 = Dot(ax.c2p(27, power_n_t(27)), radius=0.08, color=th.ORANGE)
        key = kit.legend([(r"\sigma \text{ known: } z \text{ test}", self.color),
                          (r"\sigma \text{ estimated: } t \text{ test}", th.ORANGE)], size=th.SIZE_LABEL - 2)
        key.move_to(ax.c2p(29.5, 0.58))
        plot = VGroup(ax, cz, ct, tg, dz, dt, d27, key)
        side = VGroup(
            note(rf"At $n = 25$: $z$ test ${power_n(25):.3f}$, $t$ test ${power_n_t(25):.3f}$.", width=4.6),
            note(rf"The $t$ test reaches $0.80$ at $n = 27$: ${power_n_t(27):.3f}$.", width=4.6, color=th.ORANGE),
            note(r"Power for a $t$ test comes from the non-central $t$ distribution.", width=4.6, color=th.INK_3,
                 size=th.SIZE_LABEL),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "The formula assumed that sigma is known. "
            "If you will estimate it from the same data, the test statistic is a t, which has heavier tails, "
            "and the power is a little lower. "
            "The exact power comes from the non-central t distribution. "
            f"At 25 loads, the t test has power {power_n_t(25):.2f}, against {power_n(25):.2f} for the z test. "
            f"You need 27 loads for the t test to reach {power_n_t(27):.2f}. "
            "A common rule of thumb is to add two or three observations to the z formula's answer. "
            "The gap shrinks as n grows, because the t distribution approaches the normal."
        ) as t:
            self.play(Create(ax), Create(tg), run_time=0.8)
            t.wait_until("If you will estimate")
            self.play(Create(cz), Create(ct), FadeIn(key), run_time=1.4)
            t.wait_until("At 25 loads")
            self.play(FadeIn(dz), FadeIn(dt), FadeIn(side[0]), run_time=0.9)
            t.wait_until("You need 27")
            self.play(FadeIn(d27), FadeIn(side[1]), run_time=0.8)
            t.wait_until("A common rule")
            self.play(FadeIn(side[2]), run_time=0.6)

    def power_sim(self):
        self.slide("power-sim", "Check the plan by simulation", book_section="s-a-worked-example")
        ax = kit.axes([1.4, 2.4, 0.2], [0, 3.7, 1], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[1.4, 1.6, 1.8, 2.0, 2.2, 2.4], decimals=1, x_label=r"\bar x \text{ (seconds)}")
        edges = np.arange(1.4, 2.4001, 0.025)
        h0 = hist(ax, SIM_NULL, edges, th.INK_4, 0.25)
        h1 = hist(ax, SIM_ALT, edges, self.color, 0.3)
        cut = kit.vline(ax, CUT, 3.5, color=th.INK_2)
        ctag = kit.math_label(r"1.803", color=th.INK_2).next_to(cut, UP, buff=0.08)
        l0 = kit.label("old code", size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(2.2, 1.9))
        l1 = kit.label("candidate code, 1.7 s", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(1.45, 3.0))
        plot = VGroup(ax, h0, h1, cut, ctag, l0, l1)
        r0 = note(rf"Old code: ${100 * SIM_SIZE:.1f}\%$ below the cut-off.", width=8.0, color=th.INK_3)
        r1 = note(rf"Candidate code: ${100 * SIM_POWER:.1f}\%$ below it.", width=8.0, color=self.color)
        res = VGroup(r0, r1).arrange(RIGHT, buff=0.8)
        col = VGroup(plot, res).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "A power calculation is only as good as its assumptions, so check the arithmetic by simulation. "
            "Simulate 100 thousand studies of 25 loads each, first with the old mean of 2.0. "
            "The grey histogram shows the sample means. "
            f"Only {100 * SIM_SIZE:.1f} percent fall below the cut-off of 1.803, as designed. "
            "Next, simulate 100 thousand studies with a true mean of 1.7. "
            "The teal histogram sits to the left. "
            f"Of these, {100 * SIM_POWER:.1f} percent fall below the cut-off. "
            f"The simulated power matches the formula, {POWER:.3f}."
        ) as t:
            self.play(Create(ax), FadeIn(l0), run_time=0.7)
            t.wait_until("The grey histogram")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in h0], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Only 5.0")
            self.play(Create(cut), FadeIn(ctag), FadeIn(r0), run_time=0.9)
            t.wait_until("Next, simulate")
            self.play(FadeIn(l1), LaggedStart(*[GrowFromEdge(b, DOWN) for b in h1], lag_ratio=0.02), run_time=1.6)
            t.wait_until("Of these")
            self.play(FadeIn(r1), run_time=0.8)

    def winner(self):
        self.slide("winner", "Underpowered studies exaggerate what they find",
                   book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([1.4, 2.4, 0.2], [0, 3.7, 1], width=7.6, height=3.4, show_y_axis=False,
                      x_numbers=[1.4, 1.6, 1.8, 2.0, 2.2, 2.4], decimals=1, x_label=r"\bar x \text{ (seconds)}")
        edges = np.arange(1.4, 2.4001, 0.025)
        counts, _ = np.histogram(SIM_SMALL, bins=edges)
        dens = counts / (len(SIM_SMALL) * 0.025)
        sig = np.where(edges[:-1] < CUT - 1e-9, dens, 0.0)
        non = np.where(edges[:-1] < CUT - 1e-9, 0.0, dens)
        b_non = kit.bars(ax, edges, non, color=th.INK_4, fill_opacity=0.3)
        b_sig = kit.bars(ax, edges, sig, color=th.BAD, fill_opacity=0.5)
        cut = kit.vline(ax, CUT, 3.4, color=th.INK_2)
        true_l = kit.vline(ax, MU_SMALL, 3.4, color=th.INK)
        est_l = kit.vline(ax, MU0 - MEAN_IMPROVE_SIG, 3.4, color=th.ORANGE)
        t_true = kit.math_label(r"\text{truth } 1.9", color=th.INK).next_to(true_l, UP, buff=0.08).shift(RIGHT * 0.6)
        t_est = kit.math_label(rf"\text{{significant: }}{MU0 - MEAN_IMPROVE_SIG:.2f}", color=th.ORANGE).next_to(
            est_l, UP, buff=0.08).shift(LEFT * 0.9)
        plot = VGroup(ax, b_non, b_sig, cut, true_l, est_l, t_true, t_est)
        side = VGroup(
            note(rf"True improvement $0.1$ s; $n = 25$. Power only ${POW_SMALL:.2f}$.", width=4.7),
            note(rf"Red: the {100 * POW_SMALL_SIM:.0f}\% of studies that reject.", width=4.7, color=th.BAD),
            note(rf"Their average improvement: ${MEAN_IMPROVE_SIG:.2f}$ s, about "
                 rf"${MEAN_IMPROVE_SIG / 0.1:.1f}$ times the truth.", width=4.7, color=th.ORANGE),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.4)
        self.place(group)
        with self.narrate(
            "Low power does more than miss real effects. It distorts the ones it finds. "
            "Suppose the candidate code is faster by only 0.1 seconds, and you still test with 25 loads. "
            f"The power is {POW_SMALL:.2f}. "
            "Simulate 200 thousand such studies. "
            f"The red bars are the {100 * POW_SMALL_SIM:.0f} percent that reject. "
            "To reject, a study needs a sample mean below 1.803, which means an unusually lucky sample. "
            f"Among those studies the average estimated improvement is {MEAN_IMPROVE_SIG:.2f} seconds, about {MEAN_IMPROVE_SIG / 0.1:.1f} times the truth. "
            "The studies that reach significance are a biased sample of all studies. "
            "That is one more reason to plan the sample size before you collect the data."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Simulate 200 thousand")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b_non], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in b_sig], lag_ratio=0.02),
                      Create(true_l), FadeIn(t_true), run_time=2.0)
            t.wait_until("The red bars")
            self.play(Create(cut), FadeIn(side[1]), run_time=0.8)
            t.wait_until("Among those")
            self.play(Create(est_l), FadeIn(t_est), FadeIn(side[2]), run_time=1.0)

    def planning_list(self):
        self.slide("planning-list", "Inputs to a sample-size calculation",
                   book_section="s-a-worked-example")
        rows = kit.bullets(
            [
                r"The \textbf{smallest effect worth detecting}, not the effect you hope for.",
                rf"The \textbf{{spread}}, from a pilot or history. If $\sigma$ is $20\%$ larger, $n$ rises from $25$ "
                rf"to ${int(np.ceil(n_needed(0.3) * 1.44))}$.",
                rf"The \textbf{{power}} you want. Asking for $90\%$ instead of $80\%$ raises $n$ from $25$ to "
                rf"${int(np.ceil(n_needed(0.3, Z95) * ((Z95 + NORM.ppf(0.9)) / (Z95 + Z80)) ** 2))}$.",
                r"A \textbf{margin}: dropouts, and a few extra observations when $\sigma$ is estimated.",
            ],
            size=th.SIZE_SMALL, width=12.2, marker_color=self.color, buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "Here is the checklist for a sample-size calculation. "
            "First, name the smallest effect worth detecting. "
            "Not the effect you hope for, but the smallest one that would change a decision. "
            "Second, get a spread from a pilot or from history, and test how sensitive the answer is. "
            f"If sigma is 20 percent larger than you assumed, the sample size rises from 25 to {N_SIGMA_UP}. "
            "Third, choose the power. "
            f"Asking for 90 percent instead of 80 raises 25 to {N_POWER90}. "
            "Fourth, add a margin for dropouts, and for the t test if sigma is estimated."
        ) as t:
            for row, frag in zip(rows, ["First, name", "Second, get", "Third, choose", "Fourth, add"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    # E. A support that depends on the parameter ----------------------------------

    def uniform_likelihood(self):
        self.slide("uniform-likelihood", "A likelihood that jumps",
                   book_section="s-four-counterexamples-to-the-optimality-story")
        ax = kit.axes([0, 14, 2], [0, 1.1, 0.25], width=7.6, height=3.6, x_numbers=[0, 2, 4, 6, 8, 10, 12, 14],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\theta", y_label=r"L(\theta)/L(\hat\theta)")
        rel = lambda v: (U_MAX / v) ** NU
        rise = Line(ax.c2p(U_MAX, 0), ax.c2p(U_MAX, 1), color=self.color, stroke_width=th.STROKE_CURVE)
        decay = curve(ax, rel, [U_MAX, 14], self.color)
        flat = Line(ax.c2p(0, 0), ax.c2p(U_MAX, 0), color=self.color, stroke_width=th.STROKE_CURVE)
        dots = kit.dots_on_axis(ax, UNI, color=th.ORANGE, radius=0.08, y=0.0)
        ntag = kit.math_label(rf"\hat\theta = {U_MAX:.1f}", color=self.color).next_to(ax.c2p(U_MAX, 1), LEFT, buff=0.15)
        n0 = kit.vline(ax, THETA0, 1.0, color=th.INK_2)
        d0 = Dot(ax.c2p(THETA0, rel(THETA0)), radius=0.09, color=th.BAD)
        t0 = kit.math_label(rf"\lambda = {LAM_U:.2f}", color=th.BAD).next_to(d0, RIGHT, buff=0.15).shift(UP * 0.25)
        th0 = kit.math_label(r"\theta_0 = 10", color=th.INK_2).next_to(ax.c2p(THETA0, 1.0), UP, buff=0.08)
        plot = VGroup(ax, flat, rise, decay, dots, ntag, n0, d0, t0, th0)
        side = VGroup(
            note(r"$X_1,\dots,X_8$ uniform on $(0,\theta)$. Test $\theta_0 = 10$.", width=4.5),
            kit.formula(r"L(\theta) = \theta^{-8},\ \theta \ge 7.9", size=th.SIZE_MATH_SMALL - 4),
            note(r"Zero for $\theta < 7.9$: the maximum $7.9$ would be impossible.", width=4.5, color=th.INK_3),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.4)
        self.place(group)
        with self.narrate(
            "Next, a model where the theory breaks. "
            "A random number generator claims to be uniform on 0 to theta, and you test whether theta is 10. "
            "Here are eight draws, with a maximum of 7.9. "
            "The likelihood of theta is theta to the minus 8, as long as theta is at least the sample "
            "maximum. "
            "For any smaller theta, the data are impossible, so the likelihood is exactly zero. "
            "It jumps up at 7.9, then decays. "
            "The peak is not smooth. It is a corner at the edge of the allowed region. "
            f"Divide by the peak height and you get the ratio lambda. At theta 10, it is {LAM_U:.2f}."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.8)
            t.wait_until("Here are eight")
            self.play(FadeIn(dots, lag_ratio=0.1), run_time=1.0)
            t.wait_until("The likelihood of theta")
            self.play(Create(decay), FadeIn(side[1]), run_time=1.0)
            t.wait_until("For any smaller")
            self.play(Create(flat), Create(rise), FadeIn(ntag), FadeIn(side[2]), run_time=1.0)
            t.wait_until("Divide by")
            self.play(Create(n0), FadeIn(th0), FadeIn(d0), FadeIn(t0), run_time=1.0)

    def uniform_law(self):
        self.slide("uniform-law", "Here λ is exactly uniform, and −2 log λ is χ² with two degrees of freedom",
                   book_section="s-four-counterexamples-to-the-optimality-story")
        d = kit.Derivation(
            [
                r"P(\lambda \le u) &= P\!\left(X_{(n)} \le \theta_0\,u^{1/n}\right)",
                r"&= \left(u^{1/n}\right)^{n} = u",
                r"\lambda \sim U(0,1) &\implies -2\ln\lambda \sim \text{exponential, mean } 2 = \chi^2_2",
            ],
            size=th.SIZE_MATH_SMALL - 4,
        )
        warn = kit.callout(
            "warning",
            rf"One parameter, but two degrees of freedom, for every $n$. Our sample: $-2\ln\lambda = {STAT_U:.2f}$. "
            rf"Wilks would give $p = {CHI2.sf(STAT_U, 1):.3f}$; the exact answer is $p = {LAM_U:.3f}$.",
            self.tier, title="Not χ² with one degree of freedom", width=11.8, size=th.SIZE_SMALL,
        )
        col = VGroup(d, warn).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "The exact law is easy to find. "
            "The ratio lambda is at most u exactly when the sample maximum is at most theta nought times the "
            "n-th root of u. "
            "Each of the n observations falls below that point with probability the n-th root of u, so the "
            "probability is u itself. "
            "That makes lambda uniform on 0 to 1, for every n. "
            "Then minus 2 log lambda is exponential with mean 2, which is chi-square with two degrees of "
            "freedom. "
            "There is one parameter, but the limit has two degrees of freedom. "
            f"For our sample, the statistic is {STAT_U:.2f}. "
            f"Wilks' theorem would say p equals {CHI2.sf(STAT_U, 1):.3f}. The exact p-value is {LAM_U:.3f}, which equals lambda."
        ) as t:
            self.play(d.show(0), run_time=1.4)
            t.wait_until("Each of the n")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("That makes lambda")
            self.play(d.show(2), run_time=1.4)
            t.wait_until("There is one parameter")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.9)

    def uniform_sim(self):
        self.slide("uniform-sim", "Using the χ² cut-off here is badly wrong",
                   book_section="s-four-counterexamples-to-the-optimality-story")
        ymax = 0.8
        ax = kit.axes([0, 8, 1], [0, ymax, 0.2], width=7.0, height=3.7, x_numbers=[0, 2, 4, 6, 8],
                      y_numbers=[0, 0.2, 0.4, 0.6, 0.8], decimals=1, x_label=r"-2\ln\lambda")
        edges = np.arange(0, 8.01, 0.25)
        counts, _ = np.histogram(SIM_U, bins=edges)
        dens = np.minimum(counts / (len(SIM_U) * 0.25), ymax)
        body = np.where(edges[:-1] >= CRIT1 - 1e-9, 0.0, dens)
        tailh = np.where(edges[:-1] >= CRIT1 - 1e-9, dens, 0.0)
        b1 = kit.bars(ax, edges, body, color=self.colors[1], fill_opacity=0.3)
        b2 = kit.bars(ax, edges, tailh, color=th.BAD, fill_opacity=0.55)
        c2 = curve(ax, lambda v: CHI2.pdf(v, 2), [0, 8], self.color, step=0.02)
        c1 = curve(ax, lambda v: min(CHI2.pdf(v, 1), ymax), [0.15, 8], th.INK_3, stroke=3, step=0.01)
        cutl = kit.vline(ax, CRIT1, ymax * 0.95, color=th.INK_2)
        ctag = kit.math_label(r"3.84", color=th.INK_2).next_to(cutl, UP, buff=0.08)
        key = kit.legend([(r"\chi^2_2", self.color), (r"\chi^2_1", th.INK_3)])
        key.next_to(ax, UP, buff=0.2).align_to(ax, RIGHT)
        side = VGroup(
            note(r"$100{,}000$ samples of $8$ uniform draws, $\theta = \theta_0$.", width=4.6),
            note(rf"Beyond $3.84$: ${100 * U_REJ_WRONG:.1f}\%$. Theory says ${100 * U_REJ_RIGHT:.1f}\%$.",
                 width=4.6, color=th.BAD),
            note(rf"A correct $5\%$ cut-off is $\chi^2_{{2,0.05}} = {U_CUT2:.2f}$.", width=4.6, color=th.GOOD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        plot = VGroup(ax, b1, b2, c2, c1, cutl, ctag)
        group = VGroup(VGroup(plot, key), side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Check it by simulation. "
            "Draw 100 thousand samples of 8 uniform observations, with the null true, and compute minus 2 log "
            "lambda for each. "
            "The histogram follows the teal chi-square 2 curve, an exponential, and not the grey chi-square 1 "
            "curve. "
            f"If you used the usual cut-off of 3.84, you would reject a true null {100 * U_REJ_WRONG:.1f} percent of the time, "
            "not 5. "
            f"The right cut-off is {U_CUT2:.2f}. "
            "The lesson is not about the uniform distribution. "
            "It is that Wilks' conditions are real: they include a likelihood that is smooth at its peak."
        ) as t:
            self.play(Create(ax), FadeIn(key), run_time=0.7)
            t.wait_until("The histogram follows")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in b1], lag_ratio=0.02),
                      LaggedStart(*[GrowFromEdge(b, DOWN) for b in b2], lag_ratio=0.02),
                      FadeIn(side[0]), run_time=1.8)
            self.play(Create(c2), Create(c1), run_time=1.0)
            t.wait_until("If you used")
            self.play(Create(cutl), FadeIn(ctag), FadeIn(side[1]), run_time=0.9)
            t.wait_until("The right cut-off")
            self.play(FadeIn(side[2]), run_time=0.7)

    def sufficiency(self):
        self.slide("sufficiency", "The best test only ever looks at a summary",
                   book_section="s-where-this-sits-in-the-book")
        tab = kit.table(
            [
                [r"normal mean, $\sigma$ known", r"$\bar x$", r"small $\bar x$ (our test)"],
                [r"exponential rate", r"$S = \sum x_i$", r"small $S$ for a higher rate"],
                [r"uniform on $(0,\theta)$", r"$X_{(n)}$, the maximum", r"the maximum alone"],
            ],
            header=["family", "summary the ratio uses", "the test rejects for"],
            align=["l", "l", "l"], size=th.SIZE_SMALL,
        )
        box = kit.callout(
            "note",
            r"If $L(\theta; x) = g(T(x); \theta)\,h(x)$, the ratio $L(\theta_1)/L(\theta_0)$ depends on $x$ only "
            r"through $T(x)$. The most powerful test therefore uses nothing else. See Sufficiency and data "
            r"reduction.",
            self.tier, title="Why", width=11.8, size=th.SIZE_SMALL,
        )
        col = VGroup(tab, box).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Look back at the three families. "
            "In each, the likelihood ratio depended on the data through one summary only. "
            "For the normal mean, it was the sample mean. "
            "For the exponential rate, it was the total lifetime. "
            "For the uniform, it was the maximum. "
            "That is not luck. "
            "When the likelihood factors into a part that depends on the parameter through a summary, and a part "
            "that does not depend on the parameter at all, the ratio loses the second part. "
            "So the best test looks only at the summary, and the rest of the data are noise as far as this "
            "question goes. "
            "The sufficiency chapter explains why."
        ) as t:
            self.play(FadeIn(tab.rules), appear(tab, 0), run_time=0.7)
            t.wait_until("For the normal mean")
            self.play(appear(tab, 1), run_time=0.7)
            t.wait_until("For the exponential")
            self.play(appear(tab, 2), run_time=0.7)
            t.wait_until("For the uniform")
            self.play(appear(tab, 3), run_time=0.7)
            t.wait_until("When the likelihood")
            self.play(FadeIn(box, shift=UP * 0.1), run_time=0.9)

    # F. Tests and intervals --------------------------------------------------------

    def _numline(self, lo, hi, width, ticks, decimals=1):
        ax = kit.axes([lo, hi, (hi - lo) / 10], [0, 1, 1], width=width, height=0.6, show_y_axis=False,
                      x_numbers=ticks, decimals=decimals)
        return ax

    def dual_normal(self):
        self.slide("dual-normal", "A confidence interval is every null you would not reject",
                   book_section="s-where-this-sits-in-the-book")
        lo, hi = 1.3, 2.5
        left_c, right_c = XBAR_W - Z975 * SE, XBAR_W + Z975 * SE

        def band(ax, a, b, color):
            return Line(ax.c2p(a, 0.5), ax.c2p(b, 0.5), color=color, stroke_width=14)

        ax1 = self._numline(lo, hi, 10.5, [1.4, 1.6, 1.8, 2.0, 2.2, 2.4])
        ax2 = self._numline(lo, hi, 10.5, [1.4, 1.6, 1.8, 2.0, 2.2, 2.4])
        t1 = kit.prose(r"Two-sided tests of $H_0: \mu = \mu_0$ at $5\%$", size=th.SIZE_SMALL, color=th.INK_2,
                       width=None)
        t2 = kit.prose(r"One-sided tests of $H_0: \mu = \mu_0$ against $\mu < \mu_0$", size=th.SIZE_SMALL,
                       color=th.INK_2, width=None)
        mk1 = kit.vline(ax1, XBAR_W, 0.95, color=th.ORANGE)
        mk2 = kit.vline(ax2, XBAR_W, 0.95, color=th.ORANGE)
        m1 = kit.math_label(rf"\bar x = {XBAR_W:.2f}", color=th.ORANGE).next_to(mk1, UP, buff=0.06)
        m2 = kit.math_label(rf"\bar x = {XBAR_W:.2f}", color=th.ORANGE).next_to(mk2, UP, buff=0.06)
        r1a, g1, r1b = band(ax1, lo, left_c, th.BAD), band(ax1, left_c, right_c, th.GOOD), band(ax1, right_c, hi, th.BAD)
        g2, r2 = band(ax2, lo, UP_W, th.GOOD), band(ax2, UP_W, hi, th.BAD)
        e1 = kit.math_label(rf"{left_c:.2f} \text{{ to }} {right_c:.2f}", color=th.GOOD).next_to(ax1, DOWN, buff=0.45)
        e2 = kit.math_label(rf"\mu_0 \le {UP_W:.2f}", color=th.GOOD).next_to(ax2, DOWN, buff=0.45)
        leg = kit.legend([(r"\text{not rejected}", th.GOOD), (r"\text{rejected}", th.BAD)], size=th.SIZE_LABEL - 2)
        block1 = VGroup(t1, VGroup(ax1, r1a, g1, r1b, mk1, m1), e1).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        block2 = VGroup(t2, VGroup(ax2, g2, r2, mk2, m2), e2).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        col = VGroup(block1, block2, leg).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Tests and intervals are two views of one object. "
            "Suppose the page-load study gave a sample mean of 1.79 seconds with a standard error of 0.12. "
            "Take every possible null value in turn, and run the two-sided test at 5 percent. "
            "Null values far from 1.79 are rejected, shown in red. "
            "The ones close to it are not rejected, shown in green. "
            "The green stretch runs from 1.55 to 2.03. "
            "That is exactly the 95 percent confidence interval. "
            "Do the same with the one-sided test. "
            "It rejects every null value above 1.99, and keeps everything below. "
            "That gives a one-sided confidence bound: the mean is at most 1.99."
        ) as t:
            self.play(FadeIn(t1), Create(ax1), Create(mk1), FadeIn(m1), run_time=1.0)
            t.wait_until("Null values far")
            self.play(Create(r1a), Create(r1b), run_time=1.0)
            t.wait_until("The ones close")
            self.play(Create(g1), run_time=0.8)
            t.wait_until("The green stretch")
            self.play(FadeIn(e1), FadeIn(leg), run_time=0.8)
            t.wait_until("Do the same")
            self.play(FadeIn(t2), Create(ax2), Create(mk2), FadeIn(m2), run_time=0.9)
            t.wait_until("It rejects every")
            self.play(Create(r2), Create(g2), run_time=1.0)
            t.wait_until("That gives")
            self.play(FadeIn(e2), run_time=0.7)

    def dual_poisson(self):
        self.slide("dual-poisson", "Invert each statistic and you get its own interval",
                   book_section="s-where-this-sits-in-the-book")
        lo, hi = 2.6, 5.6
        ax = kit.axes([lo, hi, 0.5], [0, 3.4, 1], width=8.4, height=3.2, show_y_axis=False,
                      x_numbers=[3, 4, 5], decimals=0, x_label=r"\lambda")
        rows = [("Likelihood ratio", LR_LO, LR_HI, self.color, 2.6),
                ("Wald", W_LO, W_HI, th.ORANGE, 1.8),
                ("Score", SC_LO, SC_HI, th.TEAL, 1.0)]
        bars_ = VGroup()
        tags = VGroup()
        for name, a, b, c, y in rows:
            bars_.add(Line(ax.c2p(a, y), ax.c2p(b, y), color=c, stroke_width=12))
            tags.add(kit.prose(rf"{name}: ${a:.2f}$ to ${b:.2f}$", size=th.SIZE_LABEL, color=c, width=None)
                     .next_to(ax.c2p(b, y), RIGHT, buff=0.2))
        null = DashedLine(ax.c2p(LAM0, 0), ax.c2p(LAM0, 3.2), color=th.INK_2, stroke_width=2.5)
        ntag = kit.math_label(r"\lambda_0 = 3", color=th.INK_2).next_to(null, UP, buff=0.08)
        plot = VGroup(ax, bars_, tags, null, ntag)
        note_ = kit.prose(r"Same $60$ incidents. Wald's interval contains $3$; the likelihood-ratio and score "
                          r"intervals do not. This matches the $p$-values: $0.053$, $0.033$, $0.025$.",
                          size=th.SIZE_SMALL, color=th.INK_2, width=11.5)
        col = VGroup(plot, note_).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Return to the incident data, where the three statistics disagreed. "
            "Each statistic gives its own confidence interval: collect every null rate that it fails to reject "
            "at 5 percent. "
            "The likelihood ratio interval runs from 3.07 to 5.10. "
            "The Wald interval is symmetric around 4, from 2.99 to 5.01. "
            "The score interval runs from 3.11 to 5.15. "
            "Look at the null value of 3. "
            "It sits slightly inside the Wald interval, and slightly outside the other two. "
            "That is the same disagreement as the p-values, seen from the other side."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("The likelihood ratio interval")
            self.play(Create(bars_[0]), FadeIn(tags[0]), run_time=0.9)
            t.wait_until("The Wald interval")
            self.play(Create(bars_[1]), FadeIn(tags[1]), run_time=0.9)
            t.wait_until("The score interval")
            self.play(Create(bars_[2]), FadeIn(tags[2]), run_time=0.9)
            t.wait_until("Look at")
            self.play(Create(null), FadeIn(ntag), run_time=0.8)
            t.wait_until("That is the same")
            self.play(FadeIn(note_), run_time=0.7)

    def sits(self):
        self.slide("sits", "Where this connects", book_section="s-where-this-sits-in-the-book")
        rows = kit.bullets(
            [
                r"\textbf{Sufficiency and data reduction.} The best test depends on the data only through a summary.",
                r"\textbf{Confidence intervals.} Inverting a test gives an interval; inverting the likelihood "
                r"ratio gives a likelihood interval.",
                r"\textbf{Counts and categories.} Pearson's $\chi^2$ is the score statistic, and $G^2$ its "
                r"likelihood-ratio twin.",
                r"\textbf{Generalised linear models.} Deviance differences are likelihood-ratio tests; the $z$ values "
                r"beside each coefficient are Wald tests.",
            ],
            size=th.SIZE_SMALL, width=12.2, marker_color=self.color, buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "Here is where this chapter connects to its neighbours. "
            "The sufficiency chapter explains why every best test depended on a summary of the data. "
            "The confidence interval chapter builds on the duality you saw. "
            "The chapter on counts and categories will show that Pearson's chi-square statistic is the score "
            "statistic for the multinomial, and that its likelihood ratio twin is called G squared. "
            "And in generalised linear models, comparing nested models is a likelihood ratio test, while the "
            "z values printed beside each coefficient are Wald tests, with the ruler problem you met earlier."
        ) as t:
            for row, frag in zip(rows, ["The sufficiency chapter", "The confidence interval", "The chapter on counts",
                                        "And in generalised"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)

    # Worked example ---------------------------------------------------------------

    def worked_plan(self):
        self.slide("worked-plan", "Worked study, step 1: plan before you collect",
                   book_section="s-a-worked-example")
        tab = kit.table(
            [
                ["Smallest improvement worth shipping", r"$\delta = 0.3$ s"],
                ["Spread, from past releases", r"$\sigma = 0.6$ s, treated as known"],
                ["Direction, fixed before the data", r"one-sided: ship only if faster"],
                ["Level and power", r"$\alpha = 0.05$, power $0.80$"],
                ["Sample size", r"$n = 25$ loads"],
                ["Rejection rule", r"reject if $\bar x < 1.803$ s"],
            ],
            align=["l", "l"], size=th.SIZE_SMALL, col_gap=0.8,
        )
        self.place(tab)
        with self.narrate(
            "Let us put the pieces together in one study. "
            "The engineers decide that an improvement of 0.3 seconds is the smallest one worth shipping. "
            "Past releases give a spread of 0.6 seconds, which they treat as known. "
            "They will ship only if the candidate code is faster, so they fix the direction before seeing any data, "
            "and use a one-sided test. "
            "They want a level of 5 percent and a power of 80 percent. "
            "The formula gives 25 loads. "
            "And the rejection rule follows from the lemma: reject if the average falls below 1.803 seconds."
        ) as t:
            self.play(FadeIn(tab.rules), run_time=0.4)
            for i, frag in enumerate(["The engineers decide", "Past releases", "They will ship", "They want a level",
                                      "The formula gives", "And the rejection"]):
                t.wait_until(frag)
                self.play(appear(tab, i), run_time=0.7)

    def worked_test(self):
        self.slide("worked-test", "Worked study, step 2: run the test", book_section="s-a-worked-example")
        ax = kit.axes([1.5, 2.5, 0.1], [0, 3.7, 1], width=7.4, height=3.4, show_y_axis=False,
                      x_numbers=[1.6, 1.8, 2.0, 2.2, 2.4], decimals=1, x_label=r"\bar x \text{ (seconds)}")
        null = kit.density(ax, lambda v: NORM.pdf(v, MU0, SE), x_range=[1.5, 2.5], color=th.INK_4, fill_opacity=0.0)
        pv = kit.tail(ax, null.curve, 1.5, XBAR_W, color=th.BAD, opacity=0.6)
        cut = kit.vline(ax, CUT, 3.5, color=th.INK_2)
        ctag = kit.math_label(r"1.803", color=th.INK_2).next_to(cut, UP, buff=0.08).shift(RIGHT * 0.45)
        obs = kit.vline(ax, XBAR_W, 3.5, color=th.ORANGE)
        otag = kit.math_label(rf"\bar x = {XBAR_W:.2f}", color=th.ORANGE).next_to(obs, UP, buff=0.08).shift(LEFT * 0.55)
        plot = VGroup(ax, null, pv, cut, ctag, obs, otag)
        d = kit.Derivation(
            [
                rf"z &= \frac{{{XBAR_W:.2f} - 2.0}}{{0.12}} = {Z_W:.2f}",
                rf"p &= P(Z < {Z_W:.2f}) = {P_W1:.3f}",
            ],
            size=th.SIZE_MATH_SMALL - 2,
        )
        verdict = note(r"$1.79 < 1.803$, so reject at $5\%$.", width=4.6, color=th.BAD)
        side = VGroup(d, verdict).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        group = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(group)
        with self.narrate(
            "Run the study. "
            "The average load time of 25 loads is 1.79 seconds. "
            "Under the old code, the sample mean is centred on 2.0 with standard error 0.12, drawn here in grey. "
            "The observed mean is the orange line. "
            "It sits narrowly beyond the cut-off at 1.803. "
            "The z statistic is minus 1.75. "
            "The one-sided p-value is the red area, 0.040. "
            "So the test rejects at 5 percent. "
            "The decision is that the candidate code is faster."
        ) as t:
            self.play(Create(ax), Create(null.curve), run_time=1.0)
            t.wait_until("The observed mean")
            self.play(Create(obs), FadeIn(otag), run_time=0.8)
            t.wait_until("It sits narrowly")
            self.play(Create(cut), FadeIn(ctag), run_time=0.8)
            t.wait_until("The z statistic")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The one-sided p-value")
            self.play(FadeIn(pv), d.show(1), run_time=1.0)
            t.wait_until("So the test rejects")
            self.play(FadeIn(verdict), run_time=0.7)

    def worked_report(self):
        self.slide("worked-report", "Worked study, step 3: report more than a verdict",
                   book_section="s-a-worked-example")
        tab = kit.table(
            [
                ["Estimate", rf"${MU0 - XBAR_W:.2f}$ s faster than the old mean"],
                ["Test", rf"$z = {Z_W:.2f}$, one-sided $p = {P_W1:.3f}$"],
                ["One-sided bound", rf"the candidate mean is at most ${UP_W:.2f}$ s"],
                ["Two-sided $95\\%$ interval", rf"${CI_W[0]:.2f}$ to ${CI_W[1]:.2f}$ s"],
                ["Two-sided $p$-value", rf"${P_W2:.3f}$: not significant at $5\%$"],
            ],
            header=["what to report", "value"], align=["l", "l"], size=th.SIZE_SMALL, col_gap=0.8,
        )
        warn = kit.callout(
            "warning",
            rf"The gain could be as small as {MU0 - UP_W:.2f} s. The study was powered for $0.3$ s; for a true gain "
            rf"of $0.1$ s its power was only ${POW_SMALL:.2f}$. Report the interval, and say that the direction "
            r"was fixed in advance.",
            self.tier, title="Read it honestly", width=11.8, size=th.SIZE_SMALL,
        )
        col = VGroup(tab, warn).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Finally, report the result. "
            "The estimate is that the candidate code is 0.21 seconds faster. "
            "The one-sided test has z equal to minus 1.75 and p equal to 0.040. "
            "Inverting that test gives a one-sided bound: the candidate mean is at most 1.99 seconds. "
            "A two-sided 95 percent interval runs from 1.55 to 2.03 seconds, and the two-sided p-value is "
            "0.080. "
            "Read this honestly. "
            "The gain could be as small as 0.01 seconds. "
            "The study was powered for 0.3 seconds, and had only 21 percent power for a gain of 0.1. "
            "So report the interval, and say that the direction was fixed before the data arrived."
        ) as t:
            self.play(FadeIn(tab.rules), appear(tab, 0), run_time=0.6)
            t.wait_until("The estimate is")
            self.play(appear(tab, 1), run_time=0.7)
            t.wait_until("The one-sided test has")
            self.play(appear(tab, 2), run_time=0.7)
            t.wait_until("Inverting that test")
            self.play(appear(tab, 3), run_time=0.7)
            t.wait_until("A two-sided 95")
            self.play(appear(tab, 4), run_time=0.7)
            t.wait_until("Read this honestly")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.9)

    def checklist(self):
        self.slide("checklist", "A checklist for choosing and checking a test",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"State the hypotheses and the direction \textit{before} the data.",
                r"Build the test from the likelihood ratio, and let the lemma set its shape.",
                r"Know the null law: exact, simulated, or $\chi^2$ with large $n$.",
                r"Plan $n$ from the smallest effect that matters, and report an interval.",
                r"Ask what the model could break: a boundary, a moving support, no monotone ratio.",
            ],
            size=th.SIZE_SMALL, width=12.2, marker_color=self.color, buff=0.38,
        )
        self.place(rows)
        with self.narrate(
            "Here is a checklist you can take away. "
            "State the hypotheses, and the direction, before you see the data. "
            "Build the test from the likelihood ratio, and let the lemma tell you the shape of the region. "
            "Know the null distribution of your statistic: is it exact, can you simulate it, or are you "
            "leaning on a chi-square with a large sample? "
            "Plan the sample size from the smallest effect that matters, and report an interval alongside the "
            "p-value. "
            "And ask what in your model could break the theory: a boundary, a support that moves with the "
            "parameter, or a likelihood ratio that is not monotone."
        ) as t:
            for row, frag in zip(rows, ["State the hypotheses", "Build the test", "Know the null", "Plan the sample",
                                        "And ask"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.7)
