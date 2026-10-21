"""Chapter 21, advanced undergraduate tier: many tests at once, in practice.

A longer lecture beyond the undergraduate and postgraduate ones. It teaches:
reading adjusted p-values (running maximum for Holm, minimum for BH), why
Holm works (first true null, closed testing), where Bonferroni is exactly
tight and where it overpays (dependence), where the BH line comes from (an
estimated false share), what correction costs in power and sample size, and
forking paths in numbers (extra looks, hidden outcomes, spending rules),
then a worked screen. All numbers are computed at module level below.

Numbers (checked with numpy and scipy; seeds in the code):

- Twelve compounds p = 0.0004, 0.0019, 0.0031, 0.0052, 0.0182, 0.027, 0.035,
  0.11, 0.24, 0.47, 0.68, 0.91 at 0.05: Bonferroni keeps 3, Holm 4, BH 5.
  Bonferroni bar 0.05/12 = 0.00417. Adjusted p of compound 2: 12 x 0.0019 =
  0.0228 (m = 112: 0.2128). Compound 4: Bonferroni 0.062, Holm 0.047, BH
  0.016. BH ratios m p/k: 0.0048, 0.0114, 0.0124, 0.0156, 0.0437, 0.054.
- Five p = 0.010, 0.012, 0.020, 0.30, 0.60: Holm adjusted 0.05, 0.05, 0.06,
  0.6, 0.6; BH adjusted 0.03, 0.03, 0.033, 0.375, 0.6.
- Batch of 1000 (900 null, 100 real, mean 2.5, seed 2171, the first seed
  tried, not picked for its outcome, so V(t) wobbles around its mean m0 t =
  0.9, 4.5, 9, 18): first bin 120 (42 from true nulls, 78 real); R, V at
  t = 0.001, 0.005, 0.01, 0.02: (31, 2), (51, 5), (69, 12), (86, 21). BH at
  0.05 rejects 35 (3 false, share 0.086, above q: one batch); Bonferroni 9.
- Closed testing, p = 0.01, 0.02, 0.30: rejects H1, H2, as Holm.
- Union-bound example m = 4: FWER 4 x 0.0125 = 0.05; Sidak level 0.012741,
  FWER 0.0510 (seed 2151 simulation 0.0498 and 0.0507).
- m = 20 equicorrelated nulls, Bonferroni (seed 2152): 0.048, 0.033, 0.011
  for rho 0, 0.5, 0.9. Five treatments v one control: correlation 0.5, FWER
  0.042 v 0.049 (seed 2153).
- Global null m = 50, alpha 0.05 (seed 2164): uncorrected 0.922, Bonferroni
  0.048, BH 0.049.
- One-sided cut-offs 1.64, 2.58, 3.29, 3.89, 4.42 for m = 1, 10, 100, 1000,
  10000. Power at effect 3: 0.91 (m = 1), 0.19 (m = 1000). Power m = 1000, 100
  real (seed 2154): mu 3: Bonferroni 0.19, Holm 0.19, BH 0.61; mu 4: 0.54,
  0.92. By real count 10, 50, 100, 300 (seed 2155): BH 0.30, 0.50, 0.61, 0.78.
  Sample-size multipliers at 80% power: 1.0, 1.9, 2.8, 3.6.
- Looks: Z20, Z30 correlation 0.82, false positive 0.077 (naive 0.0975).
  Equal looks 1 to 10 (seed 2156): 0.050, 0.083, 0.107, ..., 0.193 (naive
  0.143 at 3, 0.401 at 10). Two outcomes (rho 0.5) 0.091; plus average 0.097
  (seed 2159). Three looks: unadjusted 0.107; Bonferroni 2.39 each, 0.038;
  Pocock 2.29; O'Brien-Fleming 3.47, 2.45, 2.00.
- p-value shapes (seeds 2161, 2162; the text uses exact values): statistic
  with scale 1.5, P(p <= 0.05) = sf(1.645/1.5) = 13.6%; binomial(10, 0.5)
  upper-tail p-values, P(p <= 0.05) = 1.07% (the 1000-draw histogram has 0.6%,
  sampling noise).
- Screen of 200, 15 real, effect 3.5 (seed 2163): uncorrected 21 rejected (8
  false); Bonferroni and Holm 9 (0); BH 12 (2 false, 10 real), false share
  0.17. Average BH false share over 20000 such screens (seed 2166): 0.046,
  against (m0/m) q = 0.046.
"""

from manim import *
from scipy import optimize, stats
from scipy.stats import multivariate_normal as mvn

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken


# ---- computations begin ----
Z1 = stats.norm.isf  # alias
ALPHA = 0.05

# The twelve compounds.
P12 = np.array([0.0004, 0.0019, 0.0031, 0.0052, 0.0182, 0.027, 0.035, 0.11, 0.24, 0.47, 0.68, 0.91])
M12 = len(P12)


def adjust(p):
    """Bonferroni, Holm, and BH adjusted p-values for sorted p."""
    m = len(p)
    i = np.arange(1, m + 1)
    bonf = np.minimum(1, m * p)
    holm = np.minimum(1, np.maximum.accumulate((m - i + 1) * p))
    bh = np.minimum(1, np.minimum.accumulate((m * p / i)[::-1])[::-1])
    return bonf, holm, bh


def holm_count(p, alpha):
    m = len(p)
    ps = np.sort(p)
    fail = ps > alpha / (m - np.arange(1, m + 1) + 1)
    return int(fail.argmax()) if fail.any() else m


def bh_count(p, q):
    m = len(p)
    ok = np.nonzero(np.sort(p) <= np.arange(1, m + 1) / m * q)[0]
    return 0 if len(ok) == 0 else int(ok.max()) + 1


def rejects(p, method, level):
    """Boolean mask of rejections for 'bonf', 'holm', or 'bh'."""
    if method == "bonf":
        return p <= level / len(p)
    ps = np.sort(p)
    k = holm_count(p, level) if method == "holm" else bh_count(p, level)
    return p <= ps[k - 1] if k else np.zeros(len(p), dtype=bool)


A12 = adjust(P12)
N12 = [int((a <= ALPHA).sum()) for a in A12]
assert N12 == [3, 4, 5], N12

P5 = np.array([0.010, 0.012, 0.020, 0.300, 0.600])
A5 = adjust(P5)
H5_RAW = (5 - np.arange(5)) * P5
B5_RAW = 5 * P5 / np.arange(1, 6)

# One batch of 1000 tests: 900 true nulls, 100 real effects of size 2.5.
M_B, M1_B = 1000, 100
_r = kit.rng(2171)  # the first seed tried for this slide; not chosen for its outcome
Z_B = _r.normal(size=M_B)
Z_B[:M1_B] += 2.5
P_B = stats.norm.sf(Z_B)
REAL_B = np.arange(M_B) < M1_B
P_B_SORT = np.sort(P_B)


def r_of(t):
    return int((P_B <= t).sum())


def v_of(t):
    return int(((P_B <= t) & ~REAL_B).sum())


K_BH_B = bh_count(P_B, ALPHA)
N_BONF_B = int((P_B <= ALPHA / M_B).sum())
V_BH_B = int(((P_B <= P_B_SORT[K_BH_B - 1]) & ~REAL_B).sum())

# Union bound exact: p_i = (U + (i-1)/m) mod 1.
M_T = 4
C_BONF = ALPHA / M_T
C_SIDAK = 1 - (1 - ALPHA) ** (1 / M_T)
_r = kit.rng(2151)
_U = _r.random(1_000_000)
_PT = (_U[:, None] + np.arange(M_T) / M_T) % 1
SIM_T_BONF = float((_PT.min(1) <= C_BONF).mean())
SIM_T_SIDAK = float((_PT.min(1) <= C_SIDAK).mean())

# Equicorrelated nulls, m = 20.
RHOS = [0.0, 0.5, 0.9]
_r = kit.rng(2152)
FWER_CORR = []
for _rho in RHOS:
    _z = np.sqrt(_rho) * _r.normal(size=(100_000, 1)) + np.sqrt(1 - _rho) * _r.normal(size=(100_000, 20))
    FWER_CORR.append(float((stats.norm.sf(_z).min(1) <= ALPHA / 20).mean()))

# Five treatments against one control.
_r = kit.rng(2153)
_ctrl = _r.normal(size=(200_000, 1))
_tr = _r.normal(size=(200_000, 5))
_zc = (_tr - _ctrl) / np.sqrt(2)
CTRL_CORR = float(np.corrcoef(_zc.T)[0, 1])
FWER_CTRL = float((2 * stats.norm.sf(np.abs(_zc)).min(1) <= ALPHA / 5).mean())
FWER_CTRL_IND = 1 - (1 - ALPHA / 5) ** 5

# Power, m = 1000, 100 real effects.
MUS = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
_r = kit.rng(2154)
POWER = {"bonf": [], "holm": [], "bh": []}
for _mu in MUS:
    _acc = {k: [] for k in POWER}
    for _ in range(300):
        _z = _r.normal(size=1000)
        _z[:100] += _mu
        _p = stats.norm.sf(_z)
        for _k in _acc:
            _acc[_k].append(rejects(_p, _k, ALPHA)[:100].mean())
    for _k in POWER:
        POWER[_k].append(float(np.mean(_acc[_k])))

M1S = [10, 50, 100, 300]
_r = kit.rng(2155)
POWER_SHARE = {"bonf": [], "bh": []}
for _m1 in M1S:
    _acc = {k: [] for k in POWER_SHARE}
    for _ in range(300):
        _z = _r.normal(size=1000)
        _z[:_m1] += 3.0
        _p = stats.norm.sf(_z)
        for _k in _acc:
            _acc[_k].append(rejects(_p, _k, ALPHA)[:_m1].mean())
    for _k in POWER_SHARE:
        POWER_SHARE[_k].append(float(np.mean(_acc[_k])))

# Global null, m = 50.
_r = kit.rng(2164)
_pg = stats.norm.sf(_r.normal(size=(100_000, 50)))
_ps = np.sort(_pg, axis=1)
_ok = _ps <= np.arange(1, 51) / 50 * ALPHA
GLOBAL = {
    "none": float((_pg.min(1) <= ALPHA).mean()),
    "bonf": float((_pg.min(1) <= ALPHA / 50).mean()),
    "bh": float(_ok.any(1).mean()),
}

# One-sided cut-offs and the sample-size multiplier.
Z_BETA = stats.norm.ppf(0.8)
ZC = {m: float(stats.norm.isf(ALPHA / m)) for m in (1, 10, 100, 1000, 10000)}
N_MULT = {m: ((ZC[m] + Z_BETA) / (ZC[1] + Z_BETA)) ** 2 for m in (1, 10, 100, 1000)}


def power_at(c, delta=3.0):
    return float(stats.norm.sf(c - delta))


# Looks. Z_k at n = 10k observations; corr(Z_i, Z_j) = sqrt(i/j).
Z975 = float(stats.norm.isf(0.025))


def _corr(k, n_obs=None):
    n_obs = np.arange(1, k + 1) if n_obs is None else np.asarray(n_obs)
    return np.sqrt(np.minimum.outer(n_obs, n_obs) / np.maximum.outer(n_obs, n_obs))


def box_prob(bounds, n_obs=None):
    """P(|Z_k| < bounds[k] for all k) for looks at n_obs."""
    b = np.asarray(bounds, dtype=float)
    d = mvn(mean=np.zeros(len(b)), cov=_corr(len(b), n_obs))
    return float(d.cdf(b, lower_limit=-b))


EXTRA_LOOK = 1 - box_prob([Z975, Z975], [20, 30])
_r = kit.rng(2156)
_x = _r.normal(size=(2_000_000, 10))
_sw = np.cumsum(_x, 1) / np.sqrt(np.arange(1, 11))
LOOKS = [float((np.abs(_sw[:, :k]) > Z975).any(1).mean()) for k in range(1, 11)]
LOOKS_NAIVE = [1 - 0.95 ** k for k in range(1, 11)]
THREE_LOOKS = 1 - box_prob([Z975] * 3)

_r = kit.rng(2159)
_z1 = _r.normal(size=4_000_000)
_z2 = 0.5 * _z1 + np.sqrt(0.75) * _r.normal(size=4_000_000)
_za = (_z1 + _z2) / np.sqrt(3)
TWO_OUT = float(((np.abs(_z1) > Z975) | (np.abs(_z2) > Z975)).mean())
TWO_AVG = float(((np.abs(_z1) > Z975) | (np.abs(_z2) > Z975) | (np.abs(_za) > Z975)).mean())

# Spending rules at three looks.
Z_BONF3 = float(stats.norm.isf(ALPHA / 3 / 2))
Z_POCOCK = optimize.brentq(lambda c: box_prob([c] * 3) - 0.95, 1.9, 3.0)
_obf = optimize.brentq(lambda c: box_prob(c * np.sqrt(3 / np.arange(1, 4))) - 0.95, 1.5, 3.0)
Z_OBF = _obf * np.sqrt(3 / np.arange(1, 4))
ERR_BONF3 = 1 - box_prob([Z_BONF3] * 3)

# p-value shapes.
_r = kit.rng(2161)
SH_OK = P_B
SH_SCALE = 1.5
SH_WIDE = stats.norm.sf(SH_SCALE * _r.normal(size=1000))
SH_WIDE_EXACT = float(stats.norm.sf(stats.norm.isf(ALPHA) / SH_SCALE))
_r = kit.rng(2162)
SH_DISC = stats.binom.sf(_r.binomial(10, 0.5, size=1000) - 1, 10, 0.5)
_vals = np.arange(11)
SH_DISC_EXACT = float(stats.binom.pmf(_vals, 10, 0.5)[stats.binom.sf(_vals - 1, 10, 0.5) <= ALPHA].sum())

# A screen of 200 features, 15 real with effect 3.5.
M_S, M1_S, MU_S = 200, 15, 3.5
_r = kit.rng(2163)
_zs = _r.normal(size=M_S)
_zs[:M1_S] += MU_S
P_S = stats.norm.sf(_zs)
REAL_S = np.arange(M_S) < M1_S
SCREEN = {}
for _name, _mask in [
    ("none", P_S <= ALPHA),
    ("bonf", rejects(P_S, "bonf", ALPHA)),
    ("holm", rejects(P_S, "holm", ALPHA)),
    ("bh", rejects(P_S, "bh", ALPHA)),
]:
    SCREEN[_name] = (int(_mask.sum()), int((_mask & ~REAL_S).sum()), int((_mask & REAL_S).sum()))

# Average false share of BH over many screens like the one above.
_r = kit.rng(2166)
_z = _r.normal(size=(20_000, M_S))
_z[:, :M1_S] += MU_S
_ps = np.sort(stats.norm.sf(_z), axis=1)
_ok = _ps <= np.arange(1, M_S + 1) / M_S * ALPHA
_k = np.where(_ok.any(1), M_S - np.argmax(_ok[:, ::-1], 1), 0)
_thr = np.where(_k > 0, _ps[np.arange(len(_ps)), np.maximum(_k - 1, 0)], -1.0)
_rej = stats.norm.sf(_z) <= _thr[:, None]
SCREEN_FDR = float((_rej[:, M1_S:].sum(1) / np.maximum(_rej.sum(1), 1)).mean())
SCREEN_BOUND = (M_S - M1_S) / M_S * ALPHA
# ---- computations end ----


# Layout helpers ----------------------------------------------------------------


def _num(v: float, decimals: int) -> str:
    return f"{v:.{decimals}f}" if decimals else f"{int(round(v))}"


def ticks(ax, xs=(), ys=(), xd=0, yd=0, size=th.SIZE_LABEL - 2):
    """Numbers on the axes, with separate decimals for x and y."""
    out = VGroup()
    for v in xs:
        out.add(kit.math_label(_num(v, xd), size=size, color=th.INK_3).next_to(
            ax.c2p(v, ax.y_range[0]), DOWN, buff=0.16))
    for v in ys:
        out.add(kit.math_label(_num(v, yd), size=size, color=th.INK_3).next_to(
            ax.c2p(ax.x_range[0], v), LEFT, buff=0.14))
    ax.add(out)
    return ax


def poly(ax, xs, ys, color, stroke=th.STROKE_CURVE):
    """A polyline through data points on `ax`."""
    m = VMobject()
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    m.set_stroke(color, stroke)
    return m


def hline(ax, y, color=th.INK_3, x0=None, x1=None, dashed=True, stroke=2.5):
    x0 = ax.x_range[0] if x0 is None else x0
    x1 = ax.x_range[1] if x1 is None else x1
    cls = DashedLine if dashed else Line
    return cls(ax.c2p(x0, y), ax.c2p(x1, y), color=color, stroke_width=stroke)


def readout(fn, anchor, size=th.SIZE_SMALL, color=th.INK_2):
    """A live text line that follows `fn()`, left-aligned at `anchor`."""
    return always_redraw(lambda: kit.label(fn(), size=size, color=color).move_to(anchor, aligned_edge=LEFT))


def spacer(width, height):
    """An invisible box that reserves room for live text."""
    return Rectangle(width=width, height=height, stroke_width=0, fill_opacity=0).set_opacity(0)


def f3(v: float) -> str:
    return f"{v:.3f}"


def f2(v: float) -> str:
    return f"{v:.2f}"


def pct(v: float, d: int = 1) -> str:
    return f"{100 * v:.{d}f}"


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kwargs):
        # The voice has no rule for the Czech name or for two-letter abbreviations. Spell them as they sound.
        if say is None and ("Šidák" in text or "BH" in text):
            say = " ".join(
                spoken(s).replace("Šidák", "sheedock").replace("BH", "B H") for s in split_sentences(text)
            )
        return super().narrate(text, say=say, **kwargs)

    @property
    def c_bonf(self):
        return th.ORANGE

    @property
    def c_holm(self):
        return th.PURPLE

    @property
    def c_bh(self):
        return self.color

    def construct(self):
        self.title_slide(
            narration=(
                "Many tests at once, in practice. "
                "What breaks when you run a thousand tests, and what does it cost to put it right?"
            )
        )
        self.recap()
        self.batch()
        self.sorted_lines()
        self.plan()
        # Reading the output.
        self.adj_flip()
        self.adj_running()
        self.adj_table()
        self.adj_not_probability()
        # Why Holm works.
        self.holm_m0()
        self.holm_first_null()
        self.holm_proof()
        self.closed_testing()
        # Where the union bound is tight.
        self.boole_equality()
        self.sidak_fails()
        self.positive_correlation()
        self.shared_control()
        # Where the BH line comes from.
        self.reject_below_t()
        self.estimate_fdp()
        self.slide_the_cutoff()
        self.bh_large()
        self.step_up_down()
        self.global_null()
        # What correction costs.
        self.cutoffs_rise()
        self.power_one_test()
        self.power_curves()
        self.power_share()
        self.sample_size()
        self.choose_family()
        # Forking paths in numbers.
        self.extra_look()
        self.more_looks()
        self.hidden_outcomes()
        self.spending()
        # Before you correct.
        self.p_shapes()
        self.mistakes()
        # A worked screen.
        self.screen_setup()
        self.screen_methods()
        self.screen_boundary()
        self.screen_report()
        self.checklist()
        self.closing_slide(
            [
                r"Adjusted $p$ is the level where the decision flips, not a probability of the null.",
                r"Holm works because the first true null sees at most $m_0$ tests left.",
                r"Bonferroni is attained by some dependence; BH needs the line $kq/m$.",
                r"Correction costs power; BH recovers it when many effects are real.",
                r"Looks and outcomes are hidden tests: fix them in advance.",
            ],
            narration=(
                "Here is what to keep. "
                "An adjusted p-value is the level at which a procedure's decision flips. "
                "It is not the probability that the null is true, and it depends on every other test in the family. "
                "Holm works because the first true null in the sorted list always has at least as many hypotheses "
                "left as there are true nulls. "
                "Bonferroni is exactly attained by one kind of negative dependence, and wasteful when the tests are "
                "positively dependent. "
                "The Benjamini-Hochberg line is the largest threshold at which an estimate of the false share "
                "stays below q. "
                "Correction costs power and sample size, and Benjamini-Hochberg recovers some of it when many "
                "effects are real. "
                "Extra looks and extra outcomes are hidden tests, so plan them, and spend your error budget on them. "
                "The next chapter turns from a fixed batch of tests to tests that keep arriving, and to models that "
                "describe relationships all at once."
            ),
            stepping_up=(
                r"The postgraduate lecture proves the Benjamini-Hochberg bound, handles dependence, reads the "
                r"false discovery rate as a posterior probability, and tests hypotheses chosen by the data."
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
                  r"The family-wise error rate; Bonferroni, Šidák, and Holm; the false discovery rate and "
                  r"Benjamini-Hochberg; forking paths; a worked example with eight features.")
        pg = card("Postgraduate lecture", th.tier_color("postgrad"),
                  r"The proof of the Benjamini-Hochberg bound; dependence; the false discovery rate as a "
                  r"posterior probability; selective inference and knockoffs.")
        me = card("In this lecture", self.color,
                  r"Adjusted $p$-values; why Holm works; where Bonferroni is tight; where the BH line comes "
                  r"from; the cost in power; forking paths in numbers. If the basics are unfamiliar, watch the "
                  r"undergraduate slides on Bonferroni, Holm, and Benjamini-Hochberg first.",
                  filled=True)
        tallest = max(c[1].height for c in (ug, pg, me)) + 0.6
        for c in (ug, pg, me):
            c[0].stretch_to_fit_height(tallest)
            c[1].align_to(c[0], UP).shift(DOWN * 0.3)
        row = VGroup(ug, pg, me).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Here is where this lecture sits. "
            "The undergraduate lecture covers the family-wise error rate, the Bonferroni, Šidák, and Holm "
            "procedures, the false discovery rate with Benjamini-Hochberg, forking paths, and a worked example "
            "with eight features. "
            "The postgraduate lecture proves the Benjamini-Hochberg bound, handles dependence, reads the false "
            "discovery rate as a posterior probability, and tests hypotheses chosen by the data. "
            "This lecture goes further. "
            "It asks how to read adjusted p-values, why Holm works, where Bonferroni is exactly tight, where the "
            "Benjamini-Hochberg line comes from, what correction costs in power, and how forking paths add up. "
            "If the basics are unfamiliar to you, watch the undergraduate slides on Bonferroni, Holm, and "
            "Benjamini-Hochberg first, and then come back. "
            "The next two slides rebuild what you need."
        ) as t:
            t.wait_until("The undergraduate lecture covers")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture proves")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture goes")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def batch(self):
        self.slide("batch-of-p-values", "A batch of p-values", book_section="s-the-family-wise-error-rate")
        edges = np.linspace(0, 1, 21)
        n_null = np.histogram(P_B[~REAL_B], bins=edges)[0]
        n_all = np.histogram(P_B, bins=edges)[0]
        ax = kit.axes([0, 1, 0.25], [0, 150, 50], width=7.2, height=3.9, x_label="p", x_numbers=[])
        ticks(ax, xs=[0, 0.25, 0.5, 0.75, 1.0], ys=[0, 50, 100, 150], xd=2)
        total = kit.bars(ax, edges, n_all, color=self.color, fill_opacity=0.5)
        nulls = kit.bars(ax, edges, n_null, color=th.INK_4, fill_opacity=0.55)
        total.set_z_index(0)
        nulls.set_z_index(1)
        side = VGroup(
            kit.prose(r"1\,000 tests: 900 true nulls and 100 real effects.", size=th.SIZE_SMALL, width=4.6),
            kit.prose(r"\textbf{True nulls} spread evenly.", size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
            kit.prose(r"\textbf{Real effects} pile up near 0.", size=th.SIZE_SMALL, color=self.color, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, total, nulls), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Start with a fresh example. "
            "A screen runs a thousand tests, and in 900 of them the null hypothesis is true. "
            f"Under a true null a p-value is uniform, so those 900 spread evenly, about 45 in each twentieth of "
            f"the range. "
            "The other 100 tests have real effects, and their p-values pile up near zero. "
            f"The first bin holds {n_all[0]} p-values, and {n_all[0] - n_null[0]} of them come from real effects. "
            "In practice you see only the total, never the colours. "
            "Every multiple-testing procedure is a rule for deciding where the real effects end and the "
            "noise begins."
        ) as t:
            self.play(Create(ax), run_time=0.8)
            t.wait_until("Under a true null")
            self.play(FadeIn(nulls), FadeIn(side[0]), FadeIn(side[1]), run_time=1.2)
            t.wait_until("The other 100")
            self.play(FadeIn(total), FadeIn(side[2]), run_time=1.2)
            t.wait_until("In practice")
            self.play(Indicate(total[0], color=self.color), run_time=0.8)

    def sorted_lines(self):
        self.slide("sorted-lines", "Sort the p-values and compare with a line",
                   book_section="s-the-false-discovery-rate-and-benjamini-hochberg")
        m = M12
        ax = kit.axes([0.5, 8.5, 1], [0, 0.12, 0.04], width=6.6, height=3.9, x_label="rank", x_numbers=[])
        ticks(ax, xs=range(1, 9), ys=[0, 0.04, 0.08, 0.12], yd=2)
        bonf = hline(ax, ALPHA / m, color=self.c_bonf, x0=0.5, x1=8.5, dashed=False, stroke=4)
        line = ax.plot(lambda k: k * ALPHA / m, x_range=[0.5, 8.5, 0.05], color=self.c_bh, stroke_width=4)
        dots = VGroup(*[Dot(ax.c2p(k + 1, P12[k]), radius=0.09, color=th.INK) for k in range(8)])
        tab = kit.table([["Bonferroni", str(N12[0])], ["Holm", str(N12[1])], ["Benjamini-Hochberg", str(N12[2])]],
                        header=["Procedure", "Keeps"], align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.22)
        tab.cells[1][0].set_color(self.c_bonf)
        tab.cells[3][0].set_color(self.c_bh)
        note = kit.prose(r"Ranks 9 to 12 have $p$ from 0.24 to 0.91: off the chart.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=4.6)
        side = VGroup(tab, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, bonf, line, dots), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the picture the rest of the lecture uses. "
            "A lab tests twelve compounds for an effect on enzyme activity, at the 5 percent level. "
            "Sort the p-values, smallest first, and plot each against its rank. "
            f"Bonferroni draws one flat line at 0.05 over 12, which is {ALPHA / m:.4f}, and {N12[0]} p-values "
            f"lie below it. "
            f"Benjamini-Hochberg draws a rising line, k over 12 times 0.05, and keeps {N12[2]}. "
            f"Holm, which you meet properly in a few minutes, keeps {N12[1]}. "
            "The last four p-values are all above 0.2."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.1), run_time=1.6)
            t.wait_until("Bonferroni draws")
            self.play(Create(bonf), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=1.0)
            t.wait_until("Benjamini-Hochberg draws")
            self.play(Create(line), FadeIn(VGroup(*tab.cells[3])), run_time=1.2)
            self.play(*[dots[k].animate.set_color(self.c_bh) for k in range(N12[2])], run_time=0.6)
            t.wait_until("Holm, which")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The last four")
            self.play(FadeIn(note), run_time=0.6)

    def plan(self):
        self.slide("plan", "Six practical questions", book_section="s-what-you-already-know")
        rows = kit.bullets(
            [
                r"What does the adjusted $p$-value in the software output mean?",
                r"Why does Holm's step-down rule work?",
                r"When is Bonferroni exactly tight, and when does it overpay?",
                r"Where does the Benjamini-Hochberg line come from?",
                r"What does correction cost in power and sample size?",
                r"How much damage do extra looks do, and what repairs it?",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=self.color,
            buff=0.28,
        )
        foot = kit.prose(r"\textit{A worked screen of 200 features ties them together.}", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(rows, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Six practical questions organise the rest of the lecture. "
            "First, what does the adjusted p-value in your software output actually mean? "
            "Second, why does Holm's step-down rule work? "
            "Third, when is Bonferroni exactly tight, and when does it overpay? "
            "Fourth, where does the Benjamini-Hochberg line come from? "
            "Fifth, what does correction cost, in power and in sample size? "
            "Sixth, how much damage do extra looks at the data do, and what repairs it? "
            "A worked screen of 200 features at the end ties them together."
        ) as t:
            for row, frag in zip(rows, ["First, what", "Second, why", "Third, when", "Fourth, where", "Fifth, what",
                                        "Sixth, how"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A worked screen")
            self.play(FadeIn(foot), run_time=0.6)

    # Reading the output --------------------------------------------------------

    def adj_flip(self):
        self.slide("adjusted-flip", "An adjusted p-value is where the decision flips",
                   book_section="s-adjusted-p-values-worked-by-hand")
        p2 = P12[1]
        a2 = A12[0][1]
        ax = kit.axes([0, 0.1, 0.05], [0, 1, 1], width=10.4, height=2.0, show_y_axis=False, x_label=r"\alpha",
                      x_numbers=[])
        ticks(ax, xs=[0, 0.05, 0.1], xd=2)
        f = kit.formula(r"\tilde p_i = \min\{1,\ m\,p_i\}", size=th.SIZE_MATH_SMALL)
        note = kit.prose(rf"Compound 2: $p = {p2}$, $m = 12$, so $\tilde p = {a2:.4f}$. "
                         rf"Reject at every level $\alpha \ge {a2:.4f}$.", size=th.SIZE_SMALL, width=11.0)
        col = VGroup(ax, f, note).arrange(DOWN, buff=0.55)
        self.place(col)
        ax_h = ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1]
        keep = Rectangle(width=ax.c2p(a2, 0)[0] - ax.c2p(0, 0)[0], height=ax_h, stroke_width=0,
                         fill_color=th.INK_4, fill_opacity=0.18).move_to(ax.c2p(0, 0), aligned_edge=DL)
        rej = Rectangle(width=ax.c2p(0.1, 0)[0] - ax.c2p(a2, 0)[0], height=ax_h, stroke_width=0,
                        fill_color=self.c_bonf, fill_opacity=0.18).move_to(ax.c2p(a2, 0), aligned_edge=DL)
        keep_l = kit.label("keep", size=th.SIZE_LABEL, color=th.INK_3).move_to(keep).align_to(keep, UP).shift(
            DOWN * 0.1)
        rej_l = kit.label("reject", size=th.SIZE_LABEL, color=self.c_bonf).move_to(rej).align_to(rej, UP).shift(
            DOWN * 0.1)
        zone = VGroup(keep, rej, keep_l, rej_l)
        d_raw = Dot(ax.c2p(p2, 0.4), radius=0.1, color=th.INK)
        l_raw = kit.math_label(rf"p = {p2}", color=th.INK).next_to(d_raw, DOWN, buff=0.15).shift(RIGHT * 0.3)
        d_adj = Dot(ax.c2p(a2, 0.4), radius=0.1, color=self.c_bonf)
        l_adj = kit.math_label(rf"\tilde p = {a2:.4f}", color=self.c_bonf).next_to(d_adj, DOWN, buff=0.15)
        arrow = CurvedArrow(d_raw.get_top() + UP * 0.05, d_adj.get_top() + UP * 0.05, angle=-0.6, color=self.c_bonf,
                            stroke_width=2.5, tip_length=0.15)
        times = kit.math_label(r"\times\, 12", color=self.c_bonf).next_to(arrow, UP, buff=0.05)
        mark = kit.vline(ax, ALPHA, 1.0, color=th.INK_3)
        mark_l = kit.math_label(r"\alpha = 0.05", color=th.INK_3).next_to(ax.c2p(ALPHA, 1.0), UP, buff=0.1)
        with self.narrate(
            "Statistical software rarely prints thresholds. "
            "It prints an adjusted p-value for each hypothesis. "
            "The idea is simple: the adjusted p-value is the smallest level at which the procedure would reject "
            "that hypothesis. "
            f"Take compound 2, with a raw p-value of {p2}. "
            f"Bonferroni multiplies by the number of tests, 12, which gives {a2:.4f}. "
            f"Run the procedure at any level above {a2:.4f}, and compound 2 is rejected. "
            f"Run it at any lower level, and it is kept. "
            "So you compare the adjusted value with your level directly, here 0.05, and the thresholds never "
            "appear."
        ) as t:
            self.play(Create(ax), FadeIn(d_raw), FadeIn(l_raw), run_time=1.0)
            t.wait_until("The idea is")
            self.play(Write(f), run_time=1.0)
            t.wait_until("Take compound 2")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Bonferroni multiplies")
            self.play(Create(arrow), FadeIn(times), run_time=0.8)
            self.play(FadeIn(d_adj, scale=0.5), FadeIn(l_adj), run_time=0.6)
            t.wait_until("Run the procedure")
            self.play(FadeIn(zone), run_time=0.8)
            t.wait_until("So you compare")
            self.play(Create(mark), FadeIn(mark_l), run_time=0.7)

    def adj_running(self):
        self.slide("adjusted-running", "Holm takes a running maximum, BH a running minimum",
                   book_section="s-adjusted-p-values-worked-by-hand")
        hdr = ["$k$", r"$p_{(k)}$", r"$(m{-}k{+}1)\,p_{(k)}$", "Holm", r"$m\,p_{(k)}/k$", "BH"]
        rows = []
        for k in range(5):
            rows.append([str(k + 1), f"{P5[k]:.3f}", f"{H5_RAW[k]:.3f}", f"{A5[1][k]:.3f}", f"{B5_RAW[k]:.3f}",
                         f"{A5[2][k]:.3f}"])
        tab = kit.table(rows, header=hdr, align="r", size=th.SIZE_SMALL, col_gap=0.5, row_gap=0.24)
        note = kit.prose(r"Five tests, $m = 5$. Adjusted values compare directly with $\alpha$ or $q$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        hl_holm = kit.mark(tab.cells[2][3])
        hl_bh = kit.mark(tab.cells[1][5])
        for c in range(6):
            tab.cells[0][c].set_color(th.INK_3)
        with self.narrate(
            "Here are five tests, to see how the adjusted values are built. "
            f"For Holm, multiply the sorted p-values by m minus k plus 1. "
            f"The second product, {H5_RAW[1]:.3f}, is smaller than the first, {H5_RAW[0]:.3f}. "
            "But Holm steps down, so test 2 cannot be rejected unless test 1 is. "
            f"The adjusted value is a running maximum, and test 2 inherits {A5[1][1]:.3f}. "
            "For Benjamini-Hochberg, divide m times p by the rank. "
            f"For BH the first ratio, {B5_RAW[0]:.3f}, is larger than the second, {B5_RAW[1]:.3f}. "
            "BH steps up, so test 1 is rejected whenever a later test is. "
            f"The adjusted value is a running minimum from the bottom, and test 1 drops to {A5[2][0]:.3f}. "
            f"At 0.05, Holm keeps two tests and Benjamini-Hochberg keeps three."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 6)], lag_ratio=0.15),
                      run_time=1.6)
            t.wait_until("The second product")
            self.play(FadeIn(hl_holm), run_time=0.7)
            t.wait_until("For Benjamini-Hochberg")
            self.play(FadeOut(hl_holm), run_time=0.3)
            t.wait_until("For BH the first")
            self.play(FadeIn(hl_bh), run_time=0.7)
            t.wait_until("At 0.05")
            self.play(FadeIn(note), run_time=0.6)

    def adj_table(self):
        self.slide("adjusted-table", "Three adjusted columns, one dataset",
                   book_section="s-adjusted-p-values-worked-by-hand")
        hdr = ["$k$", r"$p_{(k)}$", "Bonferroni", "Holm", "BH"]
        rows = []
        for k in range(8):
            rows.append([str(k + 1), f"{P12[k]:.4f}", f"{A12[0][k]:.3f}", f"{A12[1][k]:.3f}", f"{A12[2][k]:.3f}"])
        rows.append(["9 to 12", "0.24 to 0.91", "1", "0.96 to 1", "0.32 to 0.91"])
        rows.append([r"\textbf{keeps}", "", rf"\textbf{{{N12[0]}}}", rf"\textbf{{{N12[1]}}}", rf"\textbf{{{N12[2]}}}"])
        tab = kit.table(rows, header=hdr, align="r", size=th.SIZE_LABEL, col_gap=0.55, row_gap=0.13)
        cols = [self.c_bonf, self.c_holm, self.c_bh]
        for r in range(1, 9):
            for j in range(3):
                if A12[j][r - 1] <= ALPHA:
                    tab.cells[r][2 + j].set_color(cols[j])
        for j, c in enumerate(cols):
            tab.cells[0][2 + j].set_color(c)
        for j, c in enumerate(cols):
            tab.cells[10][2 + j].set_color(c)
        counts = [VGroup(tab.cells[10][2 + j]) for j in range(3)]
        foot = kit.prose(r"Coloured values are at most 0.05. The last row counts them.", size=th.SIZE_LABEL,
                         color=th.INK_3, width=None)
        row = VGroup(tab, foot).arrange(DOWN, buff=0.35)
        self.place(row)
        with self.narrate(
            "Back to the twelve compounds. "
            "This is what the software hands you. "
            "Each row is one compound, and each coloured number is at most 0.05. "
            f"Compound 4 has a raw p-value of {P12[3]}. "
            f"Bonferroni adjusts it to {A12[0][3]:.3f}, which fails. "
            f"Holm adjusts it to {A12[1][3]:.3f}, which passes. "
            f"Benjamini-Hochberg adjusts it to {A12[2][3]:.3f}, which passes comfortably. "
            "Bonferroni's column is never smaller than the others, because it divides the level by all twelve "
            "tests every time. "
            "Holm never exceeds it, and Benjamini-Hochberg is the most generous. "
            f"The counts are {N12[0]}, {N12[1]}, and {N12[2]}."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("Each row is")
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 10)], lag_ratio=0.1),
                      FadeIn(foot), run_time=1.8)
            t.wait_until("Compound 4")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[4]))), run_time=0.7)
            t.wait_until("Bonferroni's column")
            self.play(FadeIn(VGroup(*tab.cells[10][:2])), FadeIn(counts[0]), run_time=0.5)
            t.wait_until("Holm never")
            self.play(FadeIn(counts[1]), run_time=0.5)
            t.wait_until("The counts are")
            self.play(FadeIn(counts[2]), run_time=0.5)

    def adj_not_probability(self):
        self.slide("adjusted-not-probability", "What an adjusted p-value is not",
                   book_section="s-adjusted-p-values-worked-by-hand")
        p2 = P12[1]
        ax = kit.axes([0, 1, 0.25], [0, 1, 1], width=10.4, height=1.2, show_y_axis=False, x_label=r"\tilde p", x_numbers=[])
        ticks(ax, xs=[0, 0.25, 0.5, 0.75, 1.0], xd=2)
        mt = ValueTracker(12)

        def adj():
            return min(1.0, mt.get_value() * p2)

        dot = always_redraw(lambda: Dot(ax.c2p(adj(), 0.5), radius=0.11, color=self.c_bonf))
        warn = kit.callout("warning", r"Not the probability that the null is true. It depends on the other tests.",
                           "advanced", width=10.4, size=th.SIZE_SMALL)
        sp = spacer(10.4, 0.45)
        col = VGroup(sp, ax, warn).arrange(DOWN, buff=0.55)
        self.place(col)
        anchor = sp.get_left()
        zone = Rectangle(width=ax.c2p(ALPHA, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1],
                         stroke_width=0, fill_color=self.c_bonf, fill_opacity=0.25).move_to(ax.c2p(0, 0),
                                                                                         aligned_edge=DL)
        zone_l = kit.math_label(r"\le 0.05", size=th.SIZE_LABEL, color=self.c_bonf).next_to(zone, UP, buff=0.12)
        ro = readout(lambda: f"m = {int(round(mt.get_value()))}     adjusted p = {adj():.4f}", anchor,
                     size=th.SIZE_SMALL, color=th.INK_2)
        with self.narrate(
            "Be careful what you read into an adjusted p-value. "
            f"It is not the probability that the hypothesis is null. "
            "It also depends on the other tests, not only on its own data. "
            f"Keep compound 2, with its raw value of {p2}, and watch Bonferroni's adjusted value as the family "
            f"grows. "
            f"With 12 tests it is {12 * p2:.4f}. "
            f"Add 100 tests of pure noise, and the same compound has an adjusted value of {112 * p2:.4f}. "
            "Add a thousand, and it is capped at 1. "
            "The data for compound 2 never changed. "
            "Only the size of the family did."
        ) as t:
            self.play(Create(ax), FadeIn(zone), FadeIn(zone_l), FadeIn(dot), FadeIn(ro), run_time=1.0)
            t.wait_until("It is not")
            self.play(FadeIn(warn), run_time=0.8)
            t.wait_until("Keep compound 2")
            self.pause(0.2)
            t.wait_until("Add 100")
            self.play(mt.animate.set_value(112), run_time=2.0, rate_func=smooth)
            t.wait_until("Add a thousand")
            self.play(mt.animate.set_value(1000), run_time=1.6, rate_func=smooth)

    # Why Holm works ----------------------------------------------------------------

    def _cells_row(self, n=12, side=0.62, gap=0.14):
        cells = VGroup()
        for k in range(n):
            sq = RoundedRectangle(width=side, height=side, corner_radius=0.08, fill_color=th.INK_4,
                                  fill_opacity=0.2, stroke_color=th.INK_4, stroke_width=2)
            num = kit.label(str(k + 1), size=th.SIZE_LABEL - 4, color=th.INK_3).move_to(sq)
            cells.add(VGroup(sq, num))
        cells.arrange(RIGHT, buff=gap)
        return cells

    @staticmethod
    def _paint(cell, color, strong=True):
        return cell[0].animate.set_fill(color, opacity=0.55 if strong else 0.2).set_stroke(color, width=2)

    def holm_m0(self):
        self.slide("holm-m0", "Bonferroni pays for tests it could rule out",
                   book_section="s-holm-s-guarantee-proved-and-the-principle-behind-it")
        cells = self._cells_row()
        real = [0, 1, 2, 3]
        legend = VGroup(
            VGroup(Square(0.3, fill_color=self.c_bh, fill_opacity=0.55, stroke_color=self.c_bh),
                   kit.label("real effect (4)", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.2),
            VGroup(Square(0.3, fill_color=th.INK_4, fill_opacity=0.45, stroke_color=th.INK_4),
                   kit.label("true null (8)", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.2),
        ).arrange(RIGHT, buff=0.7)
        f1 = kit.prose(rf"Bonferroni divides by $m = 12$: $\alpha/m = {ALPHA / 12:.5f}$.", size=th.SIZE_BODY,
                       width=11.4)
        f2 = kit.prose(rf"Knowing $m_0 = 8$ would allow $\alpha/m_0 = {ALPHA / 8:.5f}$.", size=th.SIZE_BODY,
                       color=self.c_holm, width=11.4)
        col = VGroup(cells, legend, f1, f2).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Why does Holm's step-down rule work? "
            "Start with what Bonferroni wastes. "
            "Twelve compounds, and suppose, secretly, that 4 have real effects and 8 are true nulls. "
            f"Bonferroni divides the level by 12, giving {ALPHA / 12:.5f}. "
            "The union bound only has to cover the true nulls, because only they can be falsely rejected. "
            f"Cover only the 8, and each test could use {ALPHA / 8:.5f}. "
            "The trouble is that you do not know which compounds are real, or even how many. "
            "Holm's idea is to learn it from the sorted p-values as it goes."
        ) as t:
            self.play(LaggedStart(*[FadeIn(c, scale=0.8) for c in cells], lag_ratio=0.06), run_time=1.4)
            t.wait_until("Start with what")
            self.pause(0.1)
            t.wait_until("Twelve compounds")
            self.play(*[self._paint(cells[k], self.c_bh) for k in real], FadeIn(legend), run_time=1.0)
            t.wait_until("Bonferroni divides")
            self.play(FadeIn(f1), run_time=0.7)
            t.wait_until("The union bound")
            self.pause(0.1)
            t.wait_until("Cover only")
            self.play(FadeIn(f2), run_time=0.7)

    def holm_first_null(self):
        self.slide("holm-first-null", "The first true null sets the bar",
                   book_section="s-holm-s-guarantee-proved-and-the-principle-behind-it")
        m, m0 = 12, 8
        cells = self._cells_row()
        # Sorted by p-value: real effects come first, then the first true null sits at position j*.
        j1 = 3
        j2 = 5
        title = kit.prose(r"Sorted by $p$-value; $m = 12$ and $m_0 = 8$.", size=th.SIZE_SMALL, color=th.INK_3,
                          width=None)
        s1 = kit.prose(rf"$j^* = {j1}$: two real effects before it, and ${m} - {j1} + 1 = {m - j1 + 1}$ "
                       rf"hypotheses left, at least $m_0 = 8$.", size=th.SIZE_SMALL, width=11.4)
        s2 = kit.prose(rf"Worst case, $j^* = {j2}$: all four real effects first, and ${m} - {j2} + 1 = {m - j2 + 1}$ "
                       rf"left, still at least $m_0$.", size=th.SIZE_SMALL, color=self.c_holm, width=11.4)
        rule = kit.formula(r"j^* - 1 \le m - m_0 \quad\Longrightarrow\quad m - j^* + 1 \ge m_0",
                           size=th.SIZE_MATH_SMALL)
        col = VGroup(cells, title, s1, rule).arrange(DOWN, buff=0.5)
        self.place(col)
        s2.move_to(s1, aligned_edge=UL)
        marker = Triangle(color=th.BAD, fill_color=th.BAD, fill_opacity=1).scale(0.14).rotate(PI)
        marker.next_to(cells[j1 - 1], UP, buff=0.12)
        tag = kit.math_label(r"j^*", color=th.BAD).next_to(marker, UP, buff=0.05)
        with self.narrate(
            "Look at the sorted list, smallest p-value first. "
            "Holm walks down it. "
            "A false rejection can only happen at a true null, so look at the first true null in the list. "
            f"Call its position j star. Say it is position {j1}. "
            "Everything before it is a real effect, because it has a smaller p-value and no true null does. "
            f"That leaves {m - j1 + 1} hypotheses from position {j1} onward, and that is at least the 8 true nulls. "
            "In general there are only 4 real effects to put in front. "
            f"So even in the worst case, with all four first, position {j2} still has {m - j2 + 1} hypotheses left. "
            "The count of hypotheses left is always at least m naught."
        ) as t:
            self.play(FadeIn(title), LaggedStart(*[FadeIn(c, scale=0.8) for c in cells], lag_ratio=0.05),
                      run_time=1.2)
            self.play(*[self._paint(cells[k], self.c_bh) for k in range(j1 - 1)],
                      self._paint(cells[j1 - 1], th.BAD),
                      *[self._paint(cells[k], th.INK_4, strong=False) for k in range(j1, m)], run_time=0.8)
            t.wait_until("A false rejection")
            self.play(FadeIn(marker), FadeIn(tag), run_time=0.6)
            t.wait_until("Call its position")
            self.play(FadeIn(s1), run_time=0.7)
            t.wait_until("In general there are")
            self.play(Write(rule), run_time=1.2)
            t.wait_until("So even in the worst case")
            self.play(FadeOut(s1), *[self._paint(cells[k], self.c_bh) for k in range(j2 - 1)],
                      self._paint(cells[j1 - 1], self.c_bh), self._paint(cells[j2 - 1], th.BAD),
                      marker.animate.next_to(cells[j2 - 1], UP, buff=0.12),
                      tag.animate.next_to(cells[j2 - 1], UP, buff=0.12).shift(UP * 0.28 + UP * 0.0),
                      run_time=0.9)
            self.play(FadeIn(s2), run_time=0.7)

    def holm_proof(self):
        self.slide("holm-proof", "Holm's guarantee in four lines",
                   book_section="s-holm-s-guarantee-proved-and-the-principle-behind-it")
        d = kit.Derivation(
            [
                r"p_{i^*} &\le \frac{\alpha}{m - j^* + 1}",
                r"&\le \frac{\alpha}{m_0}",
                r"\text{FWER} &\le P\Big(\min_{i \in I_0} p_i \le \frac{\alpha}{m_0}\Big)",
                r"&\le \sum_{i \in I_0} \frac{\alpha}{m_0} = m_0 \cdot \frac{\alpha}{m_0} = \alpha",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        notes = VGroup(
            kit.prose(r"A false rejection needs the first true null, $i^*$, to pass its bar.", size=th.SIZE_SMALL,
                      width=11.0),
            kit.prose(r"The bar is at least as strict as $\alpha/m_0$, by the last slide.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=11.0),
            kit.prose(r"Boole's inequality. No independence was used.", size=th.SIZE_SMALL, color=self.c_holm,
                      width=11.0),
        ).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        col = VGroup(d, notes).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        self.place(col)
        for n in notes:
            n.set_opacity(0)
        with self.narrate(
            "Here is the proof, in four lines. "
            "Holm rejects at the first true null only if its p-value clears the bar for that position. "
            "That bar is alpha over m minus j star plus 1. "
            "The last slide showed that the denominator is at least m naught, so the bar is at most alpha over "
            "m naught. "
            "So a false rejection forces the smallest p-value among the true nulls to be at most alpha over "
            "m naught. "
            "Boole's inequality bounds that by the sum over the true nulls, which is m naught terms of alpha over "
            "m naught. "
            "The total is alpha. "
            "Nothing in the argument used independence, so Holm holds under any dependence, and it is never "
            "weaker than Bonferroni."
        ) as t:
            t.wait_until("Holm rejects at")
            self.play(d.show(0), notes[0].animate.set_opacity(1), run_time=1.0)
            t.wait_until("The last slide")
            self.play(d.show(1), notes[1].animate.set_opacity(1), run_time=1.0)
            t.wait_until("So a false rejection")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("Boole's inequality")
            self.play(d.show(3), notes[2].animate.set_opacity(1), run_time=1.2)

    def closed_testing(self):
        self.slide("closed-testing", "Closed testing: Holm is one case of a recipe",
                   book_section="s-holm-s-guarantee-proved-and-the-principle-behind-it")
        sets = [(1, 2, 3), (1, 2), (1, 3), (2, 3), (1,), (2,), (3,)]
        pv = {1: 0.010, 2: 0.020, 3: 0.300}
        rej = {J: min(pv[j] for j in J) <= ALPHA / len(J) for J in sets}
        assert [rej[J] for J in sets] == [True, True, True, True, True, True, False]
        pos = {(1, 2, 3): (0, 1.7), (1, 2): (-2.4, 0), (1, 3): (0, 0), (2, 3): (2.4, 0),
               (1,): (-2.4, -1.7), (2,): (0, -1.7), (3,): (2.4, -1.7)}
        nodes = {}
        for J in sets:
            lab = kit.math_label("H_{" + "".join(map(str, J)) + "}", size=th.SIZE_LABEL, color=th.INK)
            box = RoundedRectangle(width=1.4, height=0.64, corner_radius=0.12, fill_color=th.INK_4, fill_opacity=0.15,
                                   stroke_color=th.INK_4, stroke_width=2)
            lab.move_to(box)
            g = VGroup(box, lab)
            g.move_to([pos[J][0], pos[J][1], 0])
            nodes[J] = g
        edges = VGroup()
        for J in sets:
            for K in sets:
                if len(K) == len(J) - 1 and set(K) < set(J):
                    edges.add(Line(nodes[J][0].get_bottom(), nodes[K][0].get_top(), color=th.RULE_STRONG,
                                   stroke_width=2))
        lattice = VGroup(edges, *nodes.values())
        side = VGroup(
            kit.prose(r"$p = 0.010,\ 0.020,\ 0.30$, with $\alpha = 0.05$.", size=th.SIZE_SMALL, width=5.0),
            kit.prose(r"Local test of $H_J$: reject when $\min_{j \in J} p_j \le \alpha/|J|$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.0),
            kit.prose(r"Reject $H_i$ only if every $H_J$ with $i \in J$ is rejected.", size=th.SIZE_SMALL,
                      color=self.c_holm, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(lattice, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        kept = kit.label("kept", size=th.SIZE_LABEL, color=th.INK_3).next_to(nodes[(3,)], DOWN, buff=0.18)
        verdict = VGroup(
            kit.label("rejected: H1, H2", size=th.SIZE_LABEL, color=self.c_bh),
        ).next_to(lattice, DOWN, buff=0.2)

        def paint(J):
            if rej[J]:
                return nodes[J][0].animate.set_fill(self.c_bh, opacity=0.5).set_stroke(self.c_bh, width=2.5)
            return nodes[J][0].animate.set_stroke(th.BAD, width=2.5)

        with self.narrate(
            "Holm is one case of a general recipe, called closed testing. "
            "With three hypotheses there are seven combinations, each a hypothesis that every member of the set "
            "is true. "
            "Test each combination with its own local test. "
            "Here the local test is Bonferroni inside the set. "
            "All the combinations that contain H1 are rejected, and so are all that contain H2. "
            "H3 alone fails, because its p-value is 0.3. "
            "The rule: reject an individual hypothesis only when every combination containing it is rejected. "
            "That rejects H1 and H2, and keeps H3, the same answer as Holm. "
            "The proof is two sentences, because the combination of all the true nulls is true, so it is "
            "rejected with probability at most alpha. "
            "Closed testing needs seven tests, Holm needs three comparisons, and any local test, such as an F "
            "test, gives a valid procedure."
        ) as t:
            self.play(Create(edges), FadeIn(VGroup(*nodes.values())), FadeIn(side[0]), run_time=1.4)
            t.wait_until("Test each combination")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("All the combinations")
            self.play(LaggedStart(*[paint(J) for J in sets], lag_ratio=0.12), FadeIn(kept), run_time=1.6)
            t.wait_until("The rule")
            self.play(FadeIn(side[2]), run_time=0.8)
            t.wait_until("That rejects")
            self.play(FadeIn(verdict), *[Indicate(nodes[J][0], color=self.c_bh) for J in sets if 1 in J],
                      run_time=1.0)

    # Where the union bound is tight ---------------------------------------------------

    def boole_equality(self):
        self.slide("boole-equality", "When the union bound is exact",
                   book_section="s-an-example-on-which-bonferroni-is-exactly-tight")
        c = C_BONF
        ax = kit.axes([0, 1, 0.25], [0, 1, 1], width=10.4, height=1.5, show_y_axis=False, x_label="p", x_numbers=[])
        ticks(ax, xs=[0, 0.25, 0.5, 0.75, 1.0], xd=2)
        f1 = kit.formula(r"p_i = \Big(U + \frac{i-1}{4}\Big) \bmod 1, \qquad i = 1, \dots, 4",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(rf"\text{{FWER}} = P(\text{{some }} p_i \le {c}) = 4 \times {c} = 0.05",
                         size=th.SIZE_MATH_SMALL)
        col = VGroup(ax, f1, f2).arrange(DOWN, buff=0.55)
        self.place(col)
        zone = Rectangle(width=ax.c2p(c, 0)[0] - ax.c2p(0, 0)[0], height=1.5, stroke_width=0,
                         fill_color=th.BAD, fill_opacity=0.22).move_to(ax.c2p(0, 0), aligned_edge=DL)
        zone_l = kit.label("reject zone", size=th.SIZE_LABEL, color=th.BAD).next_to(zone, RIGHT, buff=0.12)
        zone_l.align_to(ax.c2p(0, 1.0), UP)
        u = ValueTracker(0.30)
        cols = list(self.colors)
        dots = always_redraw(lambda: VGroup(*[
            Dot(ax.c2p((u.get_value() + k / 4) % 1, 0.3), radius=0.1, color=cols[k]) for k in range(4)]))
        with self.narrate(
            "Where is Bonferroni exactly tight? "
            "Boole's inequality says the chance of a union is at most the sum of the chances. "
            "It is an equality when the events cannot happen together. "
            "Here is a joint distribution that does that. "
            "Draw one uniform number U, and let four p-values be U shifted by a quarter each, wrapping round at 1. "
            "Each p-value on its own is uniform, so all four are valid. "
            f"The reject zone is p at most {c}. "
            "As U slides, one dot at most is ever in the zone. "
            "So the chances add exactly, and the family-wise error rate is 4 times 0.0125, which is 0.05. "
            "Bonferroni's bound is attained, so no rule can use a larger per-test level and promise 0.05 "
            "under every dependence."
        ) as t:
            self.play(Create(ax), FadeIn(zone), FadeIn(zone_l), run_time=1.0)
            t.wait_until("Here is a joint")
            self.play(Write(f1), run_time=1.2)
            self.play(FadeIn(dots), run_time=0.6)
            t.wait_until("The reject zone")
            self.pause(0.1)
            t.wait_until("As U slides")
            self.play(u.animate.set_value(0.006), run_time=t.until("So the chances") - 0.2, rate_func=linear)
            t.wait_until("So the chances")
            self.play(Write(f2), run_time=1.2)

    def sidak_fails(self):
        self.slide("sidak-fails", "Šidák's level breaks on the same example",
                   book_section="s-id-k-s-sharper-bound-under-independence")
        fw_b, fw_s = M_T * C_BONF, M_T * C_SIDAK
        tab = kit.table(
            [["Bonferroni", rf"$\alpha/m = {C_BONF:.4f}$", f"{fw_b:.4f}"],
             ["Šidák", rf"$1 - (1-\alpha)^{{1/m}} = {C_SIDAK:.5f}$", f"{fw_s:.4f}"]],
            header=["Rule", "Per-test level, $m = 4$", "FWER here"], align=["l", "l", "r"], size=th.SIZE_SMALL,
            row_gap=0.25)
        tab.cells[1][0].set_color(self.c_bonf)
        tab.cells[2][0].set_color(self.c_holm)
        ax = kit.axes([0.0495, 0.0515, 0.0005], [0, 1, 1], width=9.0, height=1.0, show_y_axis=False,
                      x_label=r"\mathrm{FWER}", x_numbers=[])
        ticks(ax, xs=[0.050, 0.051], xd=3)
        bound = kit.vline(ax, 0.05, 1.0, color=th.BAD)
        bound_l = kit.math_label(r"\alpha = 0.05", color=th.BAD).next_to(ax.c2p(0.05, 1.0), UP, buff=0.1)
        d1 = Dot(ax.c2p(fw_b, 0.0), radius=0.11, color=self.c_bonf)
        d2 = Dot(ax.c2p(fw_s, 0.0), radius=0.11, color=self.c_holm)
        note = kit.prose(r"Under independence the Šidák level gives exactly 0.05. Here the four tests are as "
                         r"negatively dependent as they can be.", size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(tab, VGroup(ax, bound, bound_l), note).arrange(DOWN, buff=0.7)
        self.place(col)
        d1.move_to(ax.c2p(fw_b, 0.0))
        d2.move_to(ax.c2p(fw_s, 0.0))
        with self.narrate(
            "The same four p-values break Šidák's level. "
            f"Šidák solves one minus the quantity one minus alpha to the power one over m for the per-test level. "
            f"For four tests that is {C_SIDAK:.5f}, a little looser than Bonferroni's {C_BONF:.4f}. "
            "Under independence it gives a family-wise error rate of exactly 0.05. "
            "On our dependent p-values the events are still disjoint, so the rate is four times the level. "
            f"Bonferroni gives {fw_b:.4f}, exactly on target. "
            f"Šidák gives {fw_s:.4f}, above the 0.05 it promised. "
            "The excess is small, and it is real. "
            "Bonferroni pays for safety under every dependence, and Šidák saves a little by assuming "
            "something it cannot check."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("For four tests")
            self.play(FadeIn(VGroup(*tab.cells[1][:2])), FadeIn(VGroup(*tab.cells[2][:2])), run_time=0.9)
            t.wait_until("Under independence")
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Bonferroni gives")
            self.play(Create(ax), Create(bound), FadeIn(bound_l), FadeIn(tab.cells[1][2]), FadeIn(d1, scale=0.5),
                      run_time=1.0)
            t.wait_until("Šidák gives")
            self.play(FadeIn(tab.cells[2][2]), FadeIn(d2, scale=0.5), run_time=0.8)

    def positive_correlation(self):
        self.slide("positive-correlation", "Positive correlation makes Bonferroni conservative",
                   book_section="s-assumptions-and-when-they-fail")
        ax = kit.axes([0, 3, 1], [0, 0.06, 0.02], width=5.8, height=3.8)
        ticks(ax, ys=[0, 0.02, 0.04, 0.06], yd=2)
        bars = VGroup()
        for i, (v, col) in enumerate(zip(FWER_CORR, [self.color, self.colors[1], self.colors[2]])):
            bars.add(kit.bars(ax, [i + 0.55, i + 1.45], [v], color=col, fill_opacity=0.5))
        bound = hline(ax, ALPHA, color=th.BAD, x0=0, x1=3, stroke=3)
        bt = kit.math_label(r"\alpha = 0.05", size=th.SIZE_LABEL, color=th.BAD).next_to(bound, UP, buff=0.08)
        bt.align_to(bound, RIGHT)
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
                         for i, s in enumerate(["0", "0.5", "0.9"])])
        names.add(kit.label("correlation between any two tests", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(1.5, 0), DOWN, buff=0.7))
        vals = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK).move_to(b.get_top() + DOWN * 0.3)
                        for v, b in zip(FWER_CORR, bars)])
        plot = VGroup(ax, bars, bound, bt, names, vals)
        side = VGroup(
            kit.prose(r"$m = 20$ one-sided $z$-tests, every null true. Bonferroni at $\alpha = 0.05$. "
                      r"100\,000 batches for each correlation.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"The more the tests move together, the less often any of them is a false alarm, "
                      r"and the more Bonferroni overpays.", size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The other side of dependence is waste. "
            "Take 20 one-sided z-tests where every null is true, and give each pair of statistics the same "
            "correlation. "
            "Run Bonferroni at 5 percent, a hundred thousand times for each correlation. "
            f"With independent tests the family-wise error rate is {FWER_CORR[0]:.3f}, close to the target. "
            f"At a correlation of 0.5 it falls to {FWER_CORR[1]:.3f}. "
            f"At 0.9 it is {FWER_CORR[2]:.3f}. "
            "The guarantee still holds. "
            "But when the statistics move together, twenty tests behave like far fewer, and Bonferroni "
            "charges you for all twenty."
        ) as t:
            self.play(FadeIn(side[0]), Create(ax), FadeIn(names), Create(bound), FadeIn(bt), run_time=1.2)
            t.wait_until("With independent")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vals[0]), run_time=0.8)
            t.wait_until("At a correlation")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vals[1]), run_time=0.8)
            t.wait_until("At 0.9")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(vals[2]), run_time=0.8)
            t.wait_until("The guarantee still")
            self.play(FadeIn(side[1]), run_time=0.7)

    def shared_control(self):
        self.slide("shared-control", "Several treatments, one control: correlation one half",
                   book_section="s-assumptions-and-when-they-fail")
        ctrl = kit.pill("control", th.INK_3, filled=False)
        treats = VGroup(*[kit.pill(f"treatment {i + 1}", self.color, filled=False) for i in range(5)]).arrange(
            DOWN, buff=0.22, aligned_edge=LEFT)
        ctrl.next_to(treats, LEFT, buff=1.6)
        links = VGroup(*[Line(ctrl.get_right(), tr.get_left(), color=th.INK_4, stroke_width=2, buff=0.08)
                         for tr in treats])
        diagram = VGroup(links, ctrl, treats)
        d = kit.Derivation(
            [
                r"Z_i &= \frac{\bar Y_i - \bar Y_0}{\sigma\sqrt{2/n}}",
                r"\operatorname{Cov}(\bar Y_i - \bar Y_0,\, \bar Y_j - \bar Y_0) &= \frac{\sigma^2}{n}",
                r"\operatorname{Corr}(Z_i, Z_j) &= \frac{\sigma^2/n}{2\sigma^2/n} = \frac{1}{2}",
            ],
            size=th.SIZE_MATH_SMALL - 4,
            buff=0.4,
        )
        top = VGroup(diagram, d).arrange(RIGHT, buff=0.7)
        res = kit.prose(rf"Five treatments, Bonferroni at $\alpha = 0.05$, every null true: FWER "
                        rf"${FWER_CTRL:.3f}$, against ${FWER_CTRL_IND:.3f}$ for independent tests.",
                        size=th.SIZE_SMALL, color=th.INK_2, width=11.4)
        col = VGroup(top, res).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "A common design makes the correlation concrete. "
            "Five treatment groups are each compared with one shared control group, all of size n. "
            "Every comparison uses the control mean, so the five test statistics share a component. "
            "Write the statistic as the treatment mean minus the control mean, over its standard error. "
            "The covariance of two such differences is sigma squared over n, which is the variance of the control "
            "mean. "
            "Each difference has variance two sigma squared over n. "
            "So any two statistics have correlation one half. "
            f"Simulated, five comparisons with every null true give a Bonferroni error rate of {FWER_CTRL:.3f}, "
            f"against {FWER_CTRL_IND:.3f} for independent tests. "
            "Bonferroni is valid under any dependence, and it overpays here. "
            "Benjamini-Hochberg is valid under this kind of positive dependence, which the postgraduate lecture "
            "names and proves."
        ) as t:
            self.play(FadeIn(ctrl), FadeIn(treats), Create(links), run_time=1.4)
            t.wait_until("Write the statistic")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The covariance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So any two")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("Simulated")
            self.play(FadeIn(res), run_time=0.8)

    # Where the BH line comes from ---------------------------------------------------

    def reject_below_t(self):
        self.slide("reject-below-t", "Reject everything below a threshold t",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        edges = np.linspace(0, 0.05, 11)
        n_null = np.histogram(P_B[~REAL_B], bins=edges)[0]
        n_all = np.histogram(P_B, bins=edges)[0]
        ax = kit.axes([0, 0.05, 0.01], [0, 60, 20], width=6.4, height=3.8, x_label="p", x_numbers=[])
        ticks(ax, xs=[0, 0.01, 0.02, 0.03, 0.04, 0.05], ys=[0, 20, 40, 60], xd=2)
        total = kit.bars(ax, edges, n_all, color=self.color, fill_opacity=0.5)
        nulls = kit.bars(ax, edges, n_null, color=th.INK_4, fill_opacity=0.55)
        total.set_z_index(0)
        nulls.set_z_index(1)
        sp = spacer(4.6, 2.8)
        row = VGroup(VGroup(ax, total, nulls), sp).arrange(RIGHT, buff=0.6)
        self.place(row)
        tt = ValueTracker(0.005)
        band = always_redraw(lambda: Rectangle(
            width=ax.c2p(tt.get_value(), 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 60)[1] - ax.c2p(0, 0)[1],
            stroke_width=0, fill_color=th.MARK, fill_opacity=0.35).move_to(ax.c2p(0, 0), aligned_edge=DL))
        edge = always_redraw(lambda: DashedLine(ax.c2p(tt.get_value(), 0), ax.c2p(tt.get_value(), 60),
                                                color=th.ORANGE, stroke_width=3))
        anchor = sp.get_corner(UL)
        gap = 0.62
        lines = [
            readout(lambda: f"threshold t = {tt.get_value():.3f}", anchor + DOWN * 0.0, color=th.ORANGE),
            readout(lambda: f"rejections R(t) = {r_of(round(tt.get_value(), 4))}", anchor + DOWN * gap),
            readout(lambda: f"of them false V(t) = {v_of(round(tt.get_value(), 4))}", anchor + DOWN * 2 * gap,
                    color=th.BAD),
            readout(lambda: f"false share V/R = {v_of(round(tt.get_value(), 4)) / r_of(round(tt.get_value(), 4)):.2f}",
                    anchor + DOWN * 3 * gap, color=th.INK_3),
        ]
        key = kit.prose(r"Grey: true nulls. Colour: real effects.", size=th.SIZE_LABEL, color=th.INK_3, width=4.6)
        key.move_to(anchor + DOWN * 3.5, aligned_edge=UL)
        t1, t2, t3 = 0.005, 0.01, 0.02
        with self.narrate(
            "Next, where the Benjamini-Hochberg line comes from. "
            "Take the screen of a thousand tests again. "
            "Choose a threshold t, and reject every test whose p-value is at most t. "
            "Count the rejections, and call the count R of t. "
            "Count the true nulls among them, and call that V of t. "
            f"Start with t equal to {t1}. "
            f"That gives {r_of(t1)} rejections, and {v_of(t1)} of them are false. "
            f"Widen the threshold to {t2}, and the count rises to {r_of(t2)}, with {v_of(t2)} false. "
            f"At {t3} there are {r_of(t3)} rejections and {v_of(t3)} false. "
            "A wider threshold finds more real effects, and lets in more false ones. "
            "You can see V only because this is a simulation, so the next slide estimates it."
        ) as t:
            self.play(Create(ax), FadeIn(nulls), FadeIn(total), run_time=1.0)
            t.wait_until("Choose a threshold")
            self.play(FadeIn(band), Create(edge), FadeIn(lines[0]), FadeIn(key), run_time=0.9)
            t.wait_until("Count the rejections")
            self.play(FadeIn(lines[1]), run_time=0.5)
            t.wait_until("Count the true nulls")
            self.play(FadeIn(lines[2]), FadeIn(lines[3]), run_time=0.5)
            t.wait_until(f"Widen the threshold")
            self.play(tt.animate.set_value(t2), run_time=t.until(f"At {t3}") - 0.2)
            t.wait_until(f"At {t3}")
            self.play(tt.animate.set_value(t3), run_time=t.until("A wider threshold") - 0.2)

    def estimate_fdp(self):
        self.slide("estimate-fdp", "You cannot see V, but you can bound its average",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        ts = [0.001, 0.005, 0.01, 0.02]
        m0_b = M_B - M1_B
        rows = []
        est, tru = [], []
        for tv in ts:
            r_, v_ = r_of(tv), v_of(tv)
            est.append(M_B * tv / r_)
            tru.append(v_ / r_)
            rows.append([f"{tv}", str(r_), str(v_), f"{m0_b * tv:g}", f"{est[-1]:.2f}", f"{tru[-1]:.2f}"])
        tab = kit.table(rows, header=["$t$", "$R(t)$", "$V(t)$", r"$m_0 t$", "estimate", r"true $V/R$"], align="r",
                        size=th.SIZE_SMALL, col_gap=0.45, row_gap=0.24)
        d = kit.Derivation(
            [
                r"\mathbb{E}\,V(t) &\le m_0\,t \le m\,t",
                r"\widehat{\text{FDP}}(t) &= \frac{m\,t}{R(t)}",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        note = kit.prose(r"$m_0 t$ is the average of $V(t)$ over many batches. One batch wobbles around it.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.0)
        col = VGroup(d, tab, note).arrange(DOWN, buff=0.5)
        self.place(col)
        above = sum(v_of(tv) > m0_b * tv for tv in ts)
        with self.narrate(
            "You cannot see V of t in real data, but you can bound its average. "
            "Each true null falls below t with probability at most t. "
            "So the average number of false rejections is at most m naught times t, and so at most m times t. "
            "Divide that by the count you can see, R of t, and you have an estimate of the false share. "
            "The table checks it on this batch, which is an ordinary random draw, not a tidy one. "
            f"At t equal to {ts[1]}, R is {r_of(ts[1])}, so the estimate is {est[1]:.2f}. "
            f"The true share is {tru[1]:.2f}. "
            f"At {ts[3]}, the estimate is {est[3]:.2f} and the true share is {tru[3]:.2f}. "
            f"The false count V is above its average at {above} of the four thresholds, so the true share "
            "sometimes lands above the estimate. "
            "That is noise, because the estimate is built for the average over many batches. "
            "On average it runs a little high, because it uses m instead of m naught, and that is the safe "
            "direction."
        ) as t:
            t.wait_until("Each true null")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Divide that")
            self.play(d.show(1), run_time=1.2)
            t.wait_until("The table checks")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[r])) for r in range(1, 5)], lag_ratio=0.15),
                      run_time=1.4)
            t.wait_until(f"At {ts[3]}")
            self.play(FadeIn(kit.mark(VGroup(*tab.cells[4]))), run_time=0.6)
            t.wait_until("The false count")
            self.play(FadeIn(note), run_time=0.6)

    def slide_the_cutoff(self):
        self.slide("slide-the-cutoff", "Slide t until the estimate reaches q",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        m = M12
        ratios = [m * P12[k] / (k + 1) for k in range(8)]
        ax = kit.axes([0.5, 8.5, 1], [0, 0.2, 0.05], width=6.4, height=3.8, x_label="k", x_numbers=[])
        ticks(ax, xs=range(1, 9), ys=[0, 0.05, 0.1, 0.15, 0.2], yd=2)
        q_line = hline(ax, ALPHA, color=self.c_bh, x0=0.5, x1=8.5, stroke=3)
        q_l = kit.math_label(r"q = 0.05", size=th.SIZE_LABEL, color=self.c_bh).next_to(ax.c2p(0.6, ALPHA), UR,
                                                                                    buff=0.08)
        dots = VGroup(*[Dot(ax.c2p(k + 1, ratios[k]), radius=0.09, color=th.INK) for k in range(8)])
        k_star = N12[2]
        assert max(i for i, r_ in enumerate(ratios) if r_ <= ALPHA) + 1 == k_star
        ylab = kit.math_label(r"m\,p_{(k)}/k", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 0.2), UP,
                                                                                         buff=0.15)
        ax.add(ylab)
        f1 = kit.formula(r"\frac{m\,p_{(k)}}{k} \le q", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"p_{(k)} \le \frac{k}{m}\,q", size=th.SIZE_MATH_SMALL, color=self.c_bh)
        eq = kit.math_label(r"\Longleftrightarrow", size=th.SIZE_MATH_SMALL, color=th.INK_3)
        side = VGroup(f1, eq, f2).arrange(DOWN, buff=0.3)
        row = VGroup(VGroup(ax, q_line, q_l, dots), side).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Slide the threshold down the sorted list. "
            "When t sits at the k-th smallest p-value, exactly k tests are rejected. "
            "So the estimated false share there is m times that p-value, over k. "
            "Here are those estimates for the twelve compounds. "
            "Choose the largest k whose estimate stays at most q, which is 0.05. "
            f"The fifth estimate is {ratios[4]:.4f}, which passes. "
            f"The sixth is {ratios[5]:.3f}, which does not. "
            f"So {k_star} compounds are rejected. "
            "Rearrange the condition, and it says p at rank k is at most k over m times q. "
            "That is the Benjamini-Hochberg line. "
            "It is the most generous threshold at which the estimated false share stays under q."
        ) as t:
            self.play(Create(ax), LaggedStart(*[FadeIn(d_, scale=0.5) for d_ in dots], lag_ratio=0.1), run_time=1.6)
            t.wait_until("Choose the largest")
            self.play(Create(q_line), FadeIn(q_l), run_time=0.8)
            t.wait_until("The fifth estimate")
            self.play(*[dots[k].animate.set_color(self.c_bh) for k in range(k_star)], run_time=0.7)
            t.wait_until("Rearrange")
            self.play(FadeIn(f1), run_time=0.6)
            self.play(FadeIn(eq), FadeIn(f2), run_time=0.8)

    def bh_large(self):
        self.slide("bh-large", "On a thousand tests, the line is a ramp",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        k_star = K_BH_B
        ymax = 0.004
        ks = [k for k in range(1, 101) if P_B_SORT[k - 1] <= ymax * 1.15]
        ax = kit.axes([0, 80, 20], [0, ymax, 0.001], width=7.0, height=3.8, x_label="rank", x_numbers=[])
        ticks(ax, xs=[0, 20, 40, 60, 80], ys=[0, 0.002, 0.004], yd=3)
        pts = poly(ax, ks, [min(P_B_SORT[k - 1], ymax) for k in ks], th.INK, stroke=3.5)
        line = ax.plot(lambda k: k * ALPHA / M_B, x_range=[0, 80, 0.5], color=self.c_bh, stroke_width=4)
        bonf = hline(ax, ALPHA / M_B, color=self.c_bonf, x0=0, x1=80, dashed=False, stroke=4)
        cut = kit.vline(ax, k_star, k_star * ALPHA / M_B, color=self.c_bh)
        cut_l = kit.math_label(rf"k = {k_star}", color=self.c_bh).next_to(ax.c2p(k_star, 0), DOWN, buff=0.55)
        fdp = V_BH_B / k_star
        side = VGroup(
            kit.prose(rf"$m = 1\,000$, $q = 0.05$. The line rises by $q/m = {ALPHA / M_B:.5f}$ per rank.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"BH rejects \textbf{{{k_star}}}; {V_BH_B} are false.", size=th.SIZE_SMALL,
                      color=self.c_bh, width=4.6),
            kit.prose(rf"Bonferroni's bar, ${ALPHA / M_B:.5f}$, sits on the floor and rejects {N_BONF_B}.",
                      size=th.SIZE_SMALL, color=self.c_bonf, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, pts, line, bonf, cut, cut_l), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Back to the screen of a thousand tests. "
            "The black curve is the sorted p-values, climbing with rank. "
            f"The Benjamini-Hochberg line starts at zero and rises by {ALPHA / M_B:.5f} for each rank. "
            f"The sorted p-values stay below it up to rank {k_star}, and then cross above. "
            f"So the procedure rejects {k_star} tests, and {V_BH_B} of them are false, "
            f"a share of {fdp:.3f}. "
            "The promise is about the average over many batches, not every batch. "
            f"Bonferroni's bar is the flat orange line at {ALPHA / M_B:.5f}. "
            f"It lies on the floor of this chart, and rejects only {N_BONF_B}."
        ) as t:
            self.play(Create(ax), Create(pts), run_time=1.6)
            t.wait_until("The Benjamini-Hochberg line")
            self.play(Create(line), FadeIn(side[0]), run_time=1.2)
            t.wait_until("The sorted p-values stay")
            self.play(Create(cut), FadeIn(cut_l), run_time=0.8)
            t.wait_until("So the procedure")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Bonferroni's bar")
            self.play(Create(bonf), FadeIn(side[2]), run_time=0.8)

    def step_up_down(self):
        self.slide("step-up-down", "BH steps up, Holm steps down",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        ps = [0.04, 0.045]
        ax = kit.axes([0.5, 2.5, 1], [0, 0.07, 0.02], width=5.6, height=3.8, x_label="rank", x_numbers=[])
        ticks(ax, xs=[1, 2], ys=[0, 0.02, 0.04, 0.06], yd=2)
        line = ax.plot(lambda k: k * ALPHA / 2, x_range=[0.5, 2.5, 0.02], color=th.INK_4, stroke_width=3)
        line_l = kit.math_label(r"k\alpha/m", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(2.5, 0.0625), LEFT,
                                                                                         buff=0.15).shift(UP * 0.3)
        dots = VGroup(*[Dot(ax.c2p(k + 1, ps[k]), radius=0.1, color=th.INK) for k in range(2)])
        holm_scan = DashedLine(ax.c2p(0.55, 0), ax.c2p(0.55, 0.07), color=self.c_holm, stroke_width=3)
        bh_scan = DashedLine(ax.c2p(2.45, 0), ax.c2p(2.45, 0.07), color=self.c_bh, stroke_width=3)
        cross = Cross(dots[0], stroke_color=self.c_holm, stroke_width=5, scale_factor=1.7)
        ring = Circle(radius=0.2, color=self.c_bh, stroke_width=4).move_to(dots[1])
        ring1 = Circle(radius=0.2, color=self.c_bh, stroke_width=4).move_to(dots[0])
        side = VGroup(
            kit.prose(r"$m = 2$, $\alpha = q = 0.05$, $p = 0.04,\ 0.045$.", size=th.SIZE_SMALL, width=5.4),
            kit.prose(r"\textbf{Holm} starts at rank 1: $0.04 > 0.025$. It stops, and rejects none.",
                      size=th.SIZE_SMALL, color=self.c_holm, width=5.4),
            kit.prose(r"\textbf{BH} looks for the last rank under the line: $0.045 \le 0.05$ at rank 2. "
                      r"It rejects both.", size=th.SIZE_SMALL, color=self.c_bh, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, line, line_l, dots, holm_scan, bh_scan, cross, ring, ring1), side).arrange(RIGHT,
                                                                                                  buff=0.6)
        self.place(row)
        dx = lambda a, b_: RIGHT * (ax.c2p(b_, 0)[0] - ax.c2p(a, 0)[0])
        for m_ in (holm_scan, bh_scan, cross, ring, ring1):
            m_.set_stroke(opacity=0)
        with self.narrate(
            "Holm and Benjamini-Hochberg read the same sorted list in opposite directions. "
            "Take two tests, with p-values 0.04 and 0.045, at a level of 0.05. "
            "For two tests the thresholds, 0.025 and 0.05, are the same for both procedures. "
            "Holm walks down from rank 1. "
            "The first p-value, 0.04, is above 0.025, so Holm stops and rejects nothing. "
            "Benjamini-Hochberg looks for the last rank that is under its line. "
            "The second p-value, 0.045, is below 0.05. "
            "So it rejects rank 2, and everything ranked before it, including the 0.04. "
            "A p-value above its own threshold can still be rejected, if a larger one clears its threshold."
        ) as t:
            self.play(Create(ax), Create(line), FadeIn(line_l), FadeIn(dots), FadeIn(side[0]), run_time=1.4)
            t.wait_until("Holm walks down")
            self.play(holm_scan.animate.set_stroke(opacity=1), run_time=0.4)
            self.play(holm_scan.animate.shift(dx(0.55, 1.0)), run_time=0.8)
            t.wait_until("The first p-value")
            self.play(cross.animate.set_stroke(opacity=1), FadeIn(side[1]), run_time=0.6)
            t.wait_until("Benjamini-Hochberg looks")
            self.play(bh_scan.animate.set_stroke(opacity=1), run_time=0.4)
            t.wait_until("The second p-value")
            self.play(bh_scan.animate.shift(dx(2.45, 2.0)), run_time=0.7)
            self.play(ring.animate.set_stroke(opacity=1), run_time=0.4)
            t.wait_until("So it rejects")
            self.play(bh_scan.animate.shift(dx(2.0, 1.4)), ring1.animate.set_stroke(opacity=1),
                      FadeIn(side[2]), run_time=1.0)
            self.play(bh_scan.animate.set_stroke(opacity=0), run_time=0.4)

    def global_null(self):
        self.slide("global-null", "When every null is true, BH is as safe as Bonferroni",
                   book_section="s-where-the-benjamini-hochberg-line-comes-from")
        ax = kit.axes([0, 3, 1], [0, 1, 0.25], width=5.8, height=3.8)
        ticks(ax, ys=[0, 0.25, 0.5, 0.75, 1.0], yd=2)
        vals = [GLOBAL["none"], GLOBAL["bonf"], GLOBAL["bh"]]
        cols = [th.INK_4, self.c_bonf, self.c_bh]
        bars = VGroup(*[kit.bars(ax, [i + 0.55, i + 1.45], [v], color=c_, fill_opacity=0.5)
                        for i, (v, c_) in enumerate(zip(vals, cols))])
        bound = hline(ax, ALPHA, color=th.BAD, x0=0, x1=3, stroke=3)
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
                         for i, s in enumerate(["uncorrected", "Bonferroni", "BH"])])
        vl = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK) for v in vals])
        for v, lab, b in zip(vals, vl, bars):
            if v > 0.5:
                lab.move_to(b.get_top() + DOWN * 0.3)
            else:
                lab.next_to(b, UP, buff=0.25)
        plot = VGroup(ax, bars, bound, names, vl)
        side = VGroup(
            kit.prose(r"$m = 50$ independent tests, every null true. Chance of any rejection, 100\,000 batches.",
                      size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"With $m_0 = m$, the bound $(m_0/m)q$ is $q$, and every rejection is false, so FDR "
                      r"and FWER coincide.", size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "One more check on Benjamini-Hochberg. "
            "Suppose every null is true, so there is nothing to find. "
            "Then every rejection is a false one, and the false discovery rate is the chance of rejecting anything "
            "at all. "
            "Fifty independent tests, all null. "
            f"With no correction at 5 percent, you reject something {GLOBAL['none']:.3f} of the time. "
            f"Bonferroni does so {GLOBAL['bonf']:.3f} of the time. "
            f"Benjamini-Hochberg does so {GLOBAL['bh']:.3f} of the time, which is its level. "
            "So when there is nothing to find, Benjamini-Hochberg is as careful as Bonferroni at the same level. "
            "It relaxes only when small p-values pile up, which is the evidence that something is there."
        ) as t:
            self.play(FadeIn(side), Create(ax), FadeIn(names), Create(bound), run_time=1.2)
            t.wait_until("With no correction")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vl[0]), run_time=0.8)
            t.wait_until("Bonferroni does so")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vl[1]), run_time=0.8)
            t.wait_until("Benjamini-Hochberg does so")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(vl[2]), run_time=0.8)

    # What correction costs -------------------------------------------------------------

    def cutoffs_rise(self):
        self.slide("cutoffs-rise", "Every extra test raises the bar", book_section="s-bonferroni-and-why-independence-is-not-required")
        ax = kit.axes([0, 4.5, 1], [1, 5, 0.5], width=7.0, height=3.9, x_label=r"m", y_label=r"c_m", x_numbers=[])
        ticks(ax, ys=[2, 3, 4, 5])
        labs = VGroup()
        for x, txt in zip(range(5), ["1", "10", "100", "1000", "10000"]):
            labs.add(kit.math_label(txt, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(x, 1.0), DOWN,
                                                                                          buff=0.16))
        ax.add(labs)
        curve = ax.plot(lambda x: stats.norm.isf(ALPHA / 10 ** x), x_range=[0, 4.5, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        ms = [1, 10, 100, 1000, 10000]
        dots = VGroup(*[Dot(ax.c2p(i, ZC[m_]), radius=0.09, color=self.c_bonf) for i, m_ in enumerate(ms)])
        tags = VGroup(*[kit.math_label(f"{ZC[m_]:.2f}", size=th.SIZE_LABEL, color=self.c_bonf).next_to(
            dots[i], UL if i else RIGHT, buff=0.1) for i, m_ in enumerate(ms)])
        f = kit.formula(r"c_m = \Phi^{-1}\!\Big(1 - \frac{\alpha}{m}\Big)", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(r"One-sided $z$-test, Bonferroni, $\alpha = 0.05$.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=4.6),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, curve, dots, tags), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Next, what correction costs. "
            "Every correction raises the bar that a single test must clear. "
            "For a one-sided z-test with Bonferroni, the cut-off is the normal quantile at one minus alpha over m. "
            f"With one test, it is {ZC[1]:.2f}. "
            f"With ten tests, {ZC[10]:.2f}. "
            f"With a hundred, {ZC[100]:.2f}. "
            f"With a thousand, {ZC[1000]:.2f}. "
            f"With ten thousand, {ZC[10000]:.2f}. "
            "Multiplying the number of tests by ten adds less than one unit each time, so the bar climbs slowly. "
            "But a statistic that far out is rare unless the effect is large."
        ) as t:
            self.play(Create(ax), FadeIn(side), run_time=1.0)
            self.play(Create(curve), run_time=1.0)
            for i, frag in enumerate(["With one test", "With ten tests", "With a hundred", "With a thousand",
                                      "With ten thousand"]):
                t.wait_until(frag)
                self.play(FadeIn(dots[i], scale=0.5), FadeIn(tags[i]), run_time=0.5)

    def power_one_test(self):
        self.slide("power-one-test", "A real effect gets harder to catch",
                   book_section="s-bonferroni-and-why-independence-is-not-required")
        ax = kit.axes([-3, 7, 1], [0, 0.45, 0.1], width=9.4, height=3.7, show_y_axis=False, x_label="z", x_numbers=[])
        ticks(ax, xs=[-2, 0, 2, 4, 6])
        null = kit.density(ax, lambda v: stats.norm.pdf(v), color=th.INK_4, fill_opacity=0.0)
        alt = kit.density(ax, lambda v: stats.norm.pdf(v, 3.0), color=self.color, fill_opacity=0.12)
        null.curve.set_stroke(width=3)
        leg = kit.legend([(r"\text{null}", th.INK_4), (r"\text{effect 3}", self.color)])
        sp = spacer(9.0, 0.5)
        col = VGroup(VGroup(ax, null, alt), sp).arrange(DOWN, buff=0.55)
        self.place(col)
        leg.next_to(ax.c2p(-2.9, 0.44), RIGHT, buff=0.0).align_to(ax.c2p(-2.9, 0.44), UP)
        cut = ValueTracker(ZC[1])
        area = always_redraw(lambda: kit.tail(ax, alt.curve, cut.get_value(), 7.0, color=self.color, opacity=0.4))
        edge = always_redraw(lambda: DashedLine(ax.c2p(cut.get_value(), 0), ax.c2p(cut.get_value(), 0.42),
                                                color=th.ORANGE, stroke_width=3))
        ro = readout(lambda: f"cut-off {cut.get_value():.2f}      power {power_at(cut.get_value()):.2f}",
                     sp.get_left(), size=th.SIZE_SMALL, color=th.INK_2)
        with self.narrate(
            "Here is the price in power. "
            "The grey curve is the test statistic when the null is true. "
            "The coloured curve is what you see when a real effect of size 3 is present. "
            f"With a single test, the cut-off is {ZC[1]:.2f}, and the test catches the effect "
            f"{power_at(ZC[1]):.2f} of the time. "
            f"Slide the cut-off out to Bonferroni's bar for a thousand tests, {ZC[1000]:.2f}. "
            f"Only {power_at(ZC[1000]):.2f} of the coloured area is left. "
            "The effect did not shrink. "
            "The bar moved. "
            "A thousand tests mean that about four real effects in five, of this size, go unnoticed."
        ) as t:
            self.play(Create(ax), FadeIn(null), FadeIn(leg), run_time=1.0)
            t.wait_until("The coloured curve")
            self.play(FadeIn(alt), run_time=0.8)
            t.wait_until("With a single")
            self.play(FadeIn(area), Create(edge), FadeIn(ro), run_time=0.8)
            t.wait_until("Slide the cut-off")
            self.play(cut.animate.set_value(ZC[1000]), run_time=t.until("Only") + 0.2, rate_func=smooth)

    def power_curves(self):
        self.slide("power-curves", "Power against effect size", book_section="s-when-you-want-family-wise-error-and-when-you-want-false-discovery-rate")
        ax = kit.axes([2, 5, 1], [0, 1, 0.25], width=6.0, height=3.9, x_label=r"\mu", x_numbers=[])
        ticks(ax, xs=[2, 3, 4, 5], ys=[0, 0.25, 0.5, 0.75, 1.0], yd=2)
        l_b = poly(ax, MUS, POWER["bonf"], self.c_bonf)
        l_h = DashedVMobject(poly(ax, MUS, POWER["holm"], self.c_holm, stroke=3), num_dashes=40)
        l_bh = poly(ax, MUS, POWER["bh"], self.c_bh)
        leg = kit.legend([(r"\text{Bonferroni}", self.c_bonf), (r"\text{Holm}", self.c_holm),
                          (r"\text{BH}", self.c_bh)])
        leg.move_to(ax.c2p(4.3, 0.17))
        i3, i4 = 2, 4
        side = VGroup(
            kit.prose(r"$m = 1\,000$ one-sided tests, 100 with mean $\mu$; level $0.05$; average share of the "
                      r"real effects found.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"At $\mu = 3$: {POWER['bonf'][i3]:.2f}, {POWER['holm'][i3]:.2f}, {POWER['bh'][i3]:.2f}.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, l_b, l_h, l_bh, leg), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "How much power do the three procedures keep? "
            "Take a thousand one-sided tests, with 100 real effects that all have the same size, mu. "
            "For each size, run each procedure at 0.05, three hundred times, and average the share of real effects "
            "found. "
            f"Bonferroni, in orange, finds {POWER['bonf'][i3]:.2f} of them at mu equal to 3. "
            f"Holm finds {POWER['holm'][i3]:.2f}, so close that the dashed line hides behind the first. "
            "With a thousand tests, Holm has little to gain, because most of the hypotheses are nulls anyway. "
            f"Benjamini-Hochberg finds {POWER['bh'][i3]:.2f}. "
            f"At mu equal to 4 the figures are {POWER['bonf'][i4]:.2f} and {POWER['bh'][i4]:.2f}. "
            "The two rates answer different questions, but the price of the stricter one is large."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Bonferroni, in orange")
            self.play(Create(l_b), FadeIn(leg), run_time=1.4)
            t.wait_until("Holm finds")
            self.play(Create(l_h), run_time=1.0)
            t.wait_until("Benjamini-Hochberg finds")
            self.play(Create(l_bh), FadeIn(side[1]), run_time=1.4)

    def power_share(self):
        self.slide("power-share", "BH gains more when more effects are real",
                   book_section="s-when-you-want-family-wise-error-and-when-you-want-false-discovery-rate")
        ax = kit.axes([0, 12, 3], [0, 1, 0.25], width=8.0, height=3.9)
        ticks(ax, ys=[0, 0.25, 0.5, 0.75, 1.0], yd=2)
        bars_b, bars_h, vl, gl = VGroup(), VGroup(), VGroup(), VGroup()
        for j, m1 in enumerate(M1S):
            b0 = j * 3 + 0.5
            vb, vh = POWER_SHARE["bonf"][j], POWER_SHARE["bh"][j]
            bars_b.add(kit.bars(ax, [b0, b0 + 1.0], [vb], color=self.c_bonf, fill_opacity=0.5))
            bars_h.add(kit.bars(ax, [b0 + 1.0, b0 + 2.0], [vh], color=self.c_bh, fill_opacity=0.5))
            vl.add(kit.math_label(f"{vb:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(bars_b[-1], UP, buff=0.06))
            vl.add(kit.math_label(f"{vh:.2f}", size=th.SIZE_LABEL, color=th.INK_2).next_to(bars_h[-1], UP, buff=0.06))
            gl.add(kit.label(str(m1), size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(j * 3 + 1.5, 0), DOWN,
                                                                                  buff=0.2))
        cap = kit.label("number of real effects among 1000 tests", size=th.SIZE_LABEL, color=th.INK_3)
        leg = kit.legend([(r"\text{Bonferroni}", self.c_bonf), (r"\text{BH}", self.c_bh)])
        side = VGroup(
            kit.prose(r"Real effects of size 3, level $0.05$, 300 batches for each count.", size=th.SIZE_SMALL,
                      width=3.9),
            leg,
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        plot = VGroup(VGroup(ax, bars_b, bars_h, vl, gl), cap).arrange(DOWN, buff=0.3)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Benjamini-Hochberg gains more when more of the effects are real. "
            "Keep the thousand tests and the effect size of 3, and change how many effects are real. "
            "Bonferroni's power does not care. "
            f"It stays near {np.mean(POWER_SHARE['bonf']):.2f} whatever the count, because its bar depends only "
            "on the number of tests. "
            f"Benjamini-Hochberg with 10 real effects finds {POWER_SHARE['bh'][0]:.2f}. "
            f"With 100 it finds {POWER_SHARE['bh'][2]:.2f}. "
            f"With 300 it finds {POWER_SHARE['bh'][3]:.2f}. "
            "Its line rises as discoveries accumulate, so a field full of real effects helps every one of them. "
            "With almost nothing to find, it offers little over Bonferroni."
        ) as t:
            self.play(Create(ax), FadeIn(gl), FadeIn(cap), FadeIn(side), run_time=1.0)
            t.wait_until("Bonferroni's power")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars_b], lag_ratio=0.2),
                      *[FadeIn(vl[2 * j]) for j in range(4)], run_time=1.4)
            t.wait_until("Benjamini-Hochberg with 10")
            self.play(GrowFromEdge(bars_h[0], DOWN), FadeIn(vl[1]), run_time=0.7)
            t.wait_until("With 100")
            self.play(GrowFromEdge(bars_h[1], DOWN), FadeIn(vl[3]), GrowFromEdge(bars_h[2], DOWN), FadeIn(vl[5]),
                      run_time=0.8)
            t.wait_until("With 300")
            self.play(GrowFromEdge(bars_h[3], DOWN), FadeIn(vl[7]), run_time=0.7)

    def sample_size(self):
        self.slide("sample-size", "A thousand tests need about 3.6 times the data",
                   book_section="s-bonferroni-and-why-independence-is-not-required")
        ms = [1, 10, 100, 1000]
        ax = kit.axes([0, 4, 1], [0, 4, 1], width=6.0, height=3.8)
        ticks(ax, ys=[0, 1, 2, 3, 4])
        bars = VGroup(*[kit.bars(ax, [i + 0.55, i + 1.45], [N_MULT[m_]], color=self.color, fill_opacity=0.5)
                        for i, m_ in enumerate(ms)])
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
                         for i, s in enumerate(["1 test", "10", "100", "1000"])])
        vals = VGroup(*[kit.label(f"×{N_MULT[m_]:.1f}", size=th.SIZE_LABEL, color=th.INK).next_to(b, UP, buff=0.08)
                        for m_, b in zip(ms, bars)])
        f = kit.formula(r"n \propto \Big(\frac{z_{\alpha/m} + z_\beta}{\delta}\Big)^2", size=th.SIZE_MATH_SMALL)
        side = VGroup(
            f,
            kit.prose(rf"Bonferroni, one-sided, 80\% power: $z_\beta = {Z_BETA:.2f}$. For $m = 1$: "
                      rf"${ZC[1]:.2f} + {Z_BETA:.2f} = {ZC[1] + Z_BETA:.2f}$. For $m = 1000$: "
                      rf"${ZC[1000]:.2f} + {Z_BETA:.2f} = {ZC[1000] + Z_BETA:.2f}$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.0),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, bars, names, vals), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Power can be bought back with data. "
            "For a fixed effect size delta, the sample size needed for a given power is proportional to the "
            "square of the cut-off plus a power term. "
            f"For 80 percent power, that power term is {Z_BETA:.2f}. "
            f"With one test, the cut-off plus {Z_BETA:.2f} is {ZC[1] + Z_BETA:.2f}. "
            f"With a thousand tests, it is {ZC[1000] + Z_BETA:.2f}. "
            "Squaring the ratio gives the multiplier on the sample size. "
            f"Ten tests need {N_MULT[10]:.1f} times the data. "
            f"A hundred need {N_MULT[100]:.1f}. "
            f"A thousand need {N_MULT[1000]:.1f}. "
            "So if you plan to correct for a thousand tests, plan the study for it. "
            "Otherwise you will have powered it for one test, and you will keep missing real effects."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(f), run_time=1.0)
            t.wait_until("For 80 percent")
            self.play(FadeIn(side[1]), run_time=0.7)
            t.wait_until("Squaring the ratio")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vals[0]), run_time=0.5)
            t.wait_until("Ten tests need")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vals[1]), run_time=0.6)
            t.wait_until("A hundred need")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(vals[2]), run_time=0.6)
            t.wait_until("A thousand need")
            self.play(GrowFromEdge(bars[3], DOWN), FadeIn(vals[3]), run_time=0.6)

    def choose_family(self):
        self.slide("choose-family", "What counts as the family?",
                   book_section="s-when-you-want-family-wise-error-and-when-you-want-false-discovery-rate")
        tab = kit.table(
            [["One pre-specified outcome", "1 test", "none needed", "0.05"],
             ["Four secondary outcomes", "4 tests", r"Holm, FWER 5\%", f"{ALPHA / 4}"],
             ["Two thousand genes, some real", "2000 tests", r"BH, FDR 5\%", f"{ALPHA / 2000:.6f}"]],
            header=["Situation", "Family", "Procedure", "First bar"], align=["l", "r", "l", "r"],
            size=th.SIZE_SMALL, col_gap=0.5, row_gap=0.3)
        rule = kit.callout("note", r"Fix each family before you see the $p$-values, and report how many tests it "
                                   r"held. A family chosen after looking is another forking path.", "advanced",
                           width=11.0, size=th.SIZE_SMALL)
        col = VGroup(tab, rule).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "How big should the correction be? "
            "That depends on what you call the family, which is the set of tests that together support one claim. "
            "A single outcome named in advance is a family of one, so test it at 0.05. "
            f"Four secondary outcomes are one family of four. Holm's first bar is {ALPHA / 4}. "
            "A screen of two thousand genes is a family of two thousand, and a false discovery rate fits it. "
            f"Its first bar is {ALPHA / 2000:.6f}, though Benjamini-Hochberg raises the bar as discoveries "
            "accumulate. "
            "Fix each family before you see the p-values, and report how many tests it held. "
            "A family that you choose after looking is another forking path."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("A single outcome")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("Four secondary")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("A screen of two")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("Fix each family")
            self.play(FadeIn(rule), run_time=0.8)

    # Forking paths in numbers ----------------------------------------------------------

    def extra_look(self):
        self.slide("extra-look", "One extra look: 5 percent becomes 7.7",
                   book_section="s-a-simulation-and-the-arithmetic-of-forking-paths")
        r = kit.rng(2165)
        sums = np.cumsum(r.normal(size=(800, 30)), axis=1)
        z20, z30 = sums[:, 19] / np.sqrt(20), sums[:, 29] / np.sqrt(30)
        out = (np.abs(z20) > Z975) | (np.abs(z30) > Z975)
        ax = kit.axes([-4, 4, 2], [-4, 4, 2], width=5.0, height=5.0, x_label=r"Z_{20}", y_label=r"Z_{30}", x_numbers=[])
        ticks(ax, xs=[-4, -2, 2, 4], ys=[-4, -2, 2, 4])
        inside = VGroup(*[Dot(ax.c2p(a, b), radius=0.032, color=th.INK_4, fill_opacity=0.5, stroke_width=0)
                          for a, b, o in zip(z20, z30, out) if not o])
        outside = VGroup(*[Dot(ax.c2p(a, b), radius=0.04, color=th.BAD, fill_opacity=0.8, stroke_width=0)
                           for a, b, o in zip(z20, z30, out) if o])
        box = Rectangle(width=ax.c2p(Z975, 0)[0] - ax.c2p(-Z975, 0)[0], height=ax.c2p(0, Z975)[1] - ax.c2p(0, -Z975)[1],
                        stroke_color=th.INK_3, stroke_width=2.5).move_to(ax.c2p(0, 0))
        side = VGroup(
            kit.prose(r"Test at $n = 20$. If it fails, add 10 and test all 30.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"$\operatorname{Corr}(Z_{20}, Z_{30}) = \sqrt{20/30} = 0.82$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.2),
            kit.prose(rf"False positive at either look: \textbf{{{EXTRA_LOOK:.3f}}}.", size=th.SIZE_SMALL,
                      color=th.BAD, width=5.2),
            kit.prose(rf"Independent looks would give {LOOKS_NAIVE[1]:.4f}.", size=th.SIZE_SMALL, color=th.INK_3,
                      width=5.2),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, inside, outside, box), side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Next, forking paths in numbers. "
            "A researcher collects 20 observations and runs a two-sided test at 5 percent. "
            "If it fails, she collects 10 more and tests again, using all 30. "
            "Each dot is one experiment in which the null is true. "
            "Its first statistic runs across, and its second runs up. "
            "The red dots cross 1.96 at one look or the other. "
            "The two statistics share their first 20 observations, so they are correlated at 0.82. "
            f"Because they move together, the damage is smaller than for independent looks, which would give "
            f"{LOOKS_NAIVE[1]:.4f}. "
            f"The exact chance of a false positive is {EXTRA_LOOK:.3f}, not 0.05."
        ) as t:
            self.play(Create(ax), Create(box), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Each dot")
            self.play(FadeIn(inside), run_time=1.6)
            t.wait_until("The red dots")
            self.play(FadeIn(outside), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The two statistics")
            self.pause(0.1)
            t.wait_until("Because they move")
            self.play(FadeIn(side[3]), run_time=0.6)
            t.wait_until("The exact chance")
            self.play(FadeIn(side[2]), run_time=0.7)

    def more_looks(self):
        self.slide("more-looks", "More looks, more false positives",
                   book_section="s-a-simulation-and-the-arithmetic-of-forking-paths")
        ks = list(range(1, 11))
        ax = kit.axes([1, 10, 1], [0, 0.45, 0.1], width=6.4, height=3.9, x_label="looks", x_numbers=[])
        ticks(ax, xs=ks, ys=[0, 0.1, 0.2, 0.3, 0.4], yd=1)
        act = poly(ax, ks, LOOKS, self.color)
        nai = DashedVMobject(poly(ax, ks, LOOKS_NAIVE, th.INK_4, stroke=3), num_dashes=50)
        hl = hline(ax, ALPHA, color=th.BAD, x0=1, x1=10, stroke=2.5)
        d3 = Dot(ax.c2p(3, LOOKS[2]), radius=0.09, color=self.color)
        d10 = Dot(ax.c2p(10, LOOKS[9]), radius=0.09, color=self.color)
        t3 = kit.math_label(f"{LOOKS[2]:.3f}", size=th.SIZE_LABEL, color=self.color).next_to(d3, DR, buff=0.12)
        t10 = kit.math_label(f"{LOOKS[9]:.3f}", size=th.SIZE_LABEL, color=self.color).next_to(d10, DOWN, buff=0.15)
        leg = kit.legend([(r"\text{equal-sized looks}", self.color), (r"\text{independent looks}", th.INK_4)])
        leg.next_to(ax.c2p(1.2, 0.43), RIGHT, buff=0).align_to(ax.c2p(1.2, 0.43), UP)
        side = VGroup(
            kit.prose(r"Test after every 10 observations, up to 10 looks, nominal level $0.05$ at each look.",
                      size=th.SIZE_SMALL, width=4.6),
            kit.prose(rf"Independent looks: ${LOOKS_NAIVE[2]:.3f}$ at 3, ${LOOKS_NAIVE[9]:.3f}$ at 10.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=4.6),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, hl, nai, act, d3, d10, t3, t10, leg), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Add more looks, and the error rate keeps climbing. "
            "Test after every 10 observations, at the usual 5 percent each time, and stop at the first significant "
            "result. "
            f"One look gives {pct(LOOKS[0])} percent. "
            f"Two looks give {pct(LOOKS[1])} percent. "
            f"Three looks give {pct(LOOKS[2])} percent. "
            f"Ten looks give {pct(LOOKS[9])} percent. "
            f"Independent looks would give {pct(LOOKS_NAIVE[2])} percent at three looks, and {pct(LOOKS_NAIVE[9], 0)} "
            "percent at ten. "
            "The real curve is lower, because each look reuses the data of the one before. "
            "It still never stops rising. "
            "A study that peeks ten times, and stops at the first significant result, rejects a true null "
            "nearly one time in five."
        ) as t:
            self.play(Create(ax), Create(hl), FadeIn(side[0]), FadeIn(leg), run_time=1.0)
            t.wait_until("One look gives")
            self.play(Create(act), run_time=t.until("Independent looks would") - 0.3, rate_func=linear)
            self.play(FadeIn(d3), FadeIn(t3), FadeIn(d10), FadeIn(t10), run_time=0.5)
            t.wait_until("Independent looks would")
            self.play(Create(nai), FadeIn(side[1]), run_time=1.2)

    def hidden_outcomes(self):
        self.slide("hidden-outcomes", "Two outcomes and their average",
                   book_section="s-a-simulation-and-the-arithmetic-of-forking-paths")
        ax = kit.axes([0, 3, 1], [0, 0.12, 0.04], width=5.8, height=3.8)
        ticks(ax, ys=[0, 0.04, 0.08, 0.12], yd=2)
        vals = [ALPHA, TWO_OUT, TWO_AVG]
        cols = [self.color, self.colors[1], self.colors[2]]
        bars = VGroup(*[kit.bars(ax, [i + 0.55, i + 1.45], [v], color=c_, fill_opacity=0.5)
                        for i, (v, c_) in enumerate(zip(vals, cols))])
        bound = hline(ax, ALPHA, color=th.BAD, x0=0, x1=3, stroke=3)
        names = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
                         for i, s in enumerate(["one", "two", "two + mean"])])
        names.add(kit.label("outcomes reported", size=th.SIZE_LABEL, color=th.INK_3).next_to(
            ax.c2p(1.5, 0), DOWN, buff=0.7))
        vl = VGroup(*[kit.math_label(f"{v:.3f}", size=th.SIZE_LABEL, color=th.INK).move_to(b.get_top() + DOWN * 0.3)
                      for v, b in zip(vals, bars)])
        side = VGroup(
            kit.prose(r"Two outcomes correlated at 0.5, no real effect. Each analysis is a test at $0.05$; "
                      r"the report uses whichever is significant.", size=th.SIZE_SMALL, width=5.2),
            kit.prose(r"The average adds little: it is strongly correlated with both outcomes.",
                      size=th.SIZE_SMALL, color=th.INK_3, width=5.2),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, bars, bound, names, vl), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "The same inflation happens with no extra data. "
            "Measure two outcomes that are correlated at 0.5, and suppose there is no real effect. "
            "Report whichever outcome is significant. "
            "The undergraduate lecture simulated four such paths; here the numbers are for two paths and for three. "
            f"With one outcome the false positive rate is the stated {ALPHA}. "
            f"With two, it is {TWO_OUT:.3f}. "
            f"Add the average of the two as a third analysis, and it is {TWO_AVG:.3f}. "
            "Each analysis looks reasonable alone. "
            "Together they come close to doubling the rate you claim. "
            "The number of paths is not the number of tests you reported. "
            "It is the number of tests your data could have led you to run."
        ) as t:
            self.play(FadeIn(side[0]), Create(ax), FadeIn(names), Create(bound), run_time=1.2)
            t.wait_until("With one outcome")
            self.play(GrowFromEdge(bars[0], DOWN), FadeIn(vl[0]), run_time=0.7)
            t.wait_until("With two")
            self.play(GrowFromEdge(bars[1], DOWN), FadeIn(vl[1]), run_time=0.8)
            t.wait_until("Add the average")
            self.play(GrowFromEdge(bars[2], DOWN), FadeIn(vl[2]), FadeIn(side[1]), run_time=0.8)

    def spending(self):
        self.slide("spending", "Plan the looks and spend the 5 percent",
                   book_section="s-a-simulation-and-the-arithmetic-of-forking-paths")
        ks = [1, 2, 3]
        ax = kit.axes([0.5, 3.5, 1], [1.5, 3.8, 0.5], width=5.2, height=3.9)
        ticks(ax, ys=[2, 3])
        xl = VGroup(*[kit.label(s, size=th.SIZE_LABEL - 2, color=th.INK_3).next_to(ax.c2p(k, 1.5), DOWN, buff=0.16)
                      for k, s in zip(ks, ["n = 10", "n = 20", "n = 30"])])
        ax.add(xl)
        naive = poly(ax, [0.5, 3.5], [Z975, Z975], th.INK_4, stroke=3)
        bonf = poly(ax, [0.5, 3.5], [Z_BONF3, Z_BONF3], self.c_bonf, stroke=3.5)
        poc = poly(ax, [0.5, 3.5], [Z_POCOCK, Z_POCOCK], self.c_holm, stroke=3.5)
        obf = VGroup(poly(ax, ks, Z_OBF, self.c_bh, stroke=4), *[Dot(ax.c2p(k, z), radius=0.08, color=self.c_bh)
                                                              for k, z in zip(ks, Z_OBF)])
        yl = kit.math_label(r"\text{cut-off } |Z|", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.5, 3.8), UP,
                                                                                               buff=0.15)
        ax.add(yl)
        tab = kit.table(
            [["Unadjusted", "1.96, 1.96, 1.96", f"{THREE_LOOKS:.3f}"],
             ["Bonferroni", f"{Z_BONF3:.2f} each", f"{ERR_BONF3:.3f}"],
             ["Pocock", f"{Z_POCOCK:.2f} each", "0.050"],
             ["O'Brien-Fleming", ", ".join(f"{z:.2f}" for z in Z_OBF), "0.050"]],
            header=["Rule", "Cut-offs", "Overall error"], align=["l", "l", "r"], size=th.SIZE_LABEL, col_gap=0.4,
            row_gap=0.22)
        for r_, c_ in zip(range(1, 5), [th.INK_3, self.c_bonf, self.c_holm, self.c_bh]):
            tab.cells[r_][0].set_color(c_)
        row = VGroup(VGroup(ax, naive, bonf, poc, obf), tab).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Instead of hiding the looks, spend the error budget on them. "
            "Plan three looks, at 10, 20, and 30 observations. "
            f"Using 1.96 at every look gives an overall error of {THREE_LOOKS:.3f}. "
            f"Bonferroni gives each look a level of 0.05 over 3, which needs a cut-off of {Z_BONF3:.2f}. "
            f"The overall error is then {ERR_BONF3:.3f}, which wastes some of the budget, because the looks are "
            "correlated. "
            f"Pocock's rule uses one constant cut-off, {Z_POCOCK:.2f}, and spends the whole 0.05. "
            f"The rule of O'Brien and Fleming starts very strict, at {Z_OBF[0]:.2f}, and finishes near the "
            f"usual cut-off, at {Z_OBF[2]:.2f}. "
            "Which you choose depends on how early you might want to stop. "
            "All of them need the looks planned in advance."
        ) as t:
            self.play(Create(ax), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.9)
            t.wait_until("Using 1.96")
            self.play(Create(naive), FadeIn(VGroup(*tab.cells[1])), run_time=0.9)
            t.wait_until("Bonferroni gives")
            self.play(Create(bonf), FadeIn(VGroup(*tab.cells[2])), run_time=0.9)
            t.wait_until("Pocock's rule")
            self.play(Create(poc), FadeIn(VGroup(*tab.cells[3])), run_time=0.9)
            t.wait_until("The rule of")
            self.play(Create(obf), FadeIn(VGroup(*tab.cells[4])), run_time=1.2)

    # Before you correct ----------------------------------------------------------------

    def p_shapes(self):
        self.slide("p-shapes", "Look at the p-values before you correct them",
                   book_section="s-assumptions-and-when-they-fail")
        edges = np.linspace(0, 1, 11)
        data = [SH_OK, SH_WIDE, SH_DISC]
        names = ["Calibrated, real effects", "Statistic too wide", "Discrete test"]
        notes = ["Flat on the right, spike at 0", "Excess at both ends", "Lumps, thin near 0"]
        panels = VGroup()
        for i, (d_, nm, nt) in enumerate(zip(data, names, notes)):
            h = np.histogram(d_, bins=edges)[0]
            ax = kit.axes([0, 1, 0.5], [0, 300, 100], width=3.3, height=2.6)
            ticks(ax, xs=[0, 0.5, 1.0], xd=1, ys=[0, 100, 200, 300])
            bars = kit.bars(ax, edges, h, color=[self.color, th.BAD, self.colors[2]][i], fill_opacity=0.5)
            cap = kit.label(nm, size=th.SIZE_LABEL, color=th.INK_2)
            sub = kit.label(nt, size=th.SIZE_LABEL, color=th.INK_3)
            panels.add(VGroup(VGroup(ax, bars), cap, sub).arrange(DOWN, buff=0.22))
        panels.arrange(RIGHT, buff=0.5, aligned_edge=UP)
        self.place(panels)
        with self.narrate(
            "Before you correct anything, look at the p-values themselves. "
            "Every procedure here assumes that a true null gives a p-value that is uniform, or stochastically "
            "larger. "
            "A histogram shows whether that holds. "
            "On the left is a healthy batch: flat to the right, with a spike near zero from real effects. "
            "In the middle, every null is true, but the test statistic is wider than the test assumes. "
            "The postgraduate lecture calls this an empirical null. "
            f"Then about {pct(SH_WIDE_EXACT, 0)} percent of the p-values fall below 0.05 instead of 5, with "
            "excess at both ends. "
            "No correction can repair that, because the individual p-values are wrong. "
            "On the right, exact tests on small counts are discrete. "
            f"The p-values sit on a few lumps, and only about {pct(SH_DISC_EXACT, 0)} percent fall below 0.05. "
            "That is safe but conservative, and you lose power before the correction even starts."
        ) as t:
            self.play(FadeIn(panels[0]), run_time=1.0)
            t.wait_until("In the middle")
            self.play(FadeIn(panels[1]), run_time=1.0)
            t.wait_until("On the right")
            self.play(FadeIn(panels[2]), run_time=1.0)

    def mistakes(self):
        self.slide("mistakes", "Five ways a correction goes wrong",
                   book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Counting only the significant tests as the family.",
                r"Choosing the family after seeing the $p$-values.",
                r"Screening on the data, then correcting for the survivors only.",
                r"Adjusting for the tests you ran, not the analyses you tried.",
                r"Reading an adjusted $p$-value as the probability of the null.",
            ],
            size=th.SIZE_BODY,
            width=11.5,
            marker_color=th.BAD,
            buff=0.4,
        )
        self.place(rows)
        with self.narrate(
            "Five common ways a correction goes wrong. "
            "First, counting only the significant tests as the family. "
            "The family is every test you ran, including the ones that came out dull. "
            "Second, choosing the family after you have seen the p-values, which is a forking path in disguise. "
            "Third, screening on the data and then correcting only for the survivors. "
            "The survivors were chosen by the same data, so the count of survivors understates the family. "
            "Fourth, adjusting for the tests you ran, and not for the analyses you tried. "
            "Fifth, reading an adjusted p-value as the probability that the null is true. "
            "Each of these changes what the guarantee covers."
        ) as t:
            for row, frag in zip(rows, ["First, counting", "Second, choosing", "Third, screening", "Fourth, adjusting",
                                        "Fifth, reading"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    # A worked screen -------------------------------------------------------------------

    def screen_setup(self):
        self.slide("screen-setup", "A screen of 200 features", book_section="s-a-worked-example")
        edges = np.linspace(0, 1, 11)
        n_null = np.histogram(P_S[~REAL_S], bins=edges)[0]
        n_all = np.histogram(P_S, bins=edges)[0]
        ax = kit.axes([0, 1, 0.25], [0, 30, 10], width=6.6, height=3.8, x_label="p", x_numbers=[])
        ticks(ax, xs=[0, 0.25, 0.5, 0.75, 1.0], ys=[0, 10, 20, 30], xd=2)
        total = kit.bars(ax, edges, n_all, color=self.color, fill_opacity=0.5)
        nulls = kit.bars(ax, edges, n_null, color=th.INK_4, fill_opacity=0.55)
        total.set_z_index(0)
        nulls.set_z_index(1)
        r0, v0, _ = SCREEN["none"]
        side = VGroup(
            kit.prose(rf"{M_S} features, {M1_S} with a real effect of size {MU_S}. The simulation knows which; "
                      rf"the analyst does not.", size=th.SIZE_SMALL, width=4.8),
            kit.prose(rf"No correction, $p \le 0.05$: \textbf{{{r0}}} rejected, {v0} false.", size=th.SIZE_SMALL,
                      color=th.BAD, width=4.8),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, total, nulls), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A last example puts everything together. "
            f"A screen tests {M_S} features for a link to an outcome. "
            f"In this simulation, {M1_S} of them have a real effect, and the rest are true nulls. "
            "You would never know that in practice, but a simulation lets us check the answers. "
            f"The histogram of p-values looks like the healthy one: flat, with a spike near zero. "
            f"At 0.05, with no correction, {r0} features pass. "
            f"{v0} of them are false."
        ) as t:
            self.play(Create(ax), FadeIn(nulls), FadeIn(total), FadeIn(side[0]), run_time=1.4)
            t.wait_until("The histogram of")
            self.pause(0.1)
            t.wait_until("At 0.05")
            self.play(FadeIn(side[1]), run_time=0.8)

    def screen_methods(self):
        self.slide("screen-methods", "Four rules, one screen", book_section="s-a-worked-example")
        names = ["No correction", "Bonferroni", "Holm", "Benjamini-Hochberg"]
        keys = ["none", "bonf", "holm", "bh"]
        guar = ["none", r"FWER $\le 0.05$", r"FWER $\le 0.05$", r"FDR $\le 0.05$"]
        rows = [[n, g, str(SCREEN[k][0]), str(SCREEN[k][1]), str(SCREEN[k][2])] for n, g, k in zip(names, guar, keys)]
        tab = kit.table(rows, header=["Rule", "Guarantee", "Rejected", "False", "Real found"], align=["l", "l", "r", "r", "r"],
                        size=th.SIZE_SMALL, col_gap=0.5, row_gap=0.3)
        cols = [th.INK_3, self.c_bonf, self.c_holm, self.c_bh]
        for r_, c_ in zip(range(1, 5), cols):
            tab.cells[r_][0].set_color(c_)
        note = kit.prose(rf"BH's false share in this one screen is {SCREEN['bh'][1]}/{SCREEN['bh'][0]} = "
                         rf"{SCREEN['bh'][1] / SCREEN['bh'][0]:.2f}, above $q$. Averaged over 20\,000 such screens "
                         rf"it is {SCREEN_FDR:.3f}, below $q = 0.05$.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=11.4)
        col = VGroup(tab, note).arrange(DOWN, buff=0.6)
        self.place(col)
        b, bh = SCREEN["bonf"], SCREEN["bh"]
        with self.narrate(
            "Here are four rules applied to that screen. "
            f"With no correction, {SCREEN['none'][0]} features are rejected, and {SCREEN['none'][1]} are false. "
            f"Bonferroni rejects {b[0]}, and none of them is false. "
            f"Holm gives the same {SCREEN['holm'][0]}, because with only {M1_S} real effects it has little to add. "
            f"Benjamini-Hochberg rejects {bh[0]}, finds {bh[2]} real effects, and lets in {bh[1]} false ones. "
            f"That is a false share of {bh[1] / bh[0]:.2f} in this screen, which is above 0.05. "
            "That is not a failure. "
            "The guarantee is about the average share over many screens, and this screen is one draw. "
            f"Repeat the whole screen 20 thousand times, and the average false share is {SCREEN_FDR:.3f}. "
            "That is below 0.05, as promised. "
            "The choice between the rules is the choice between zero tolerance and a controlled share."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            t.wait_until("With no correction")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("Bonferroni rejects")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("Holm gives")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("Benjamini-Hochberg rejects")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.7)
            t.wait_until("That is a false share")
            self.play(FadeIn(note), run_time=0.7)

    def screen_boundary(self):
        self.slide("screen-boundary", "Where Benjamini-Hochberg stops", book_section="s-a-worked-example")
        order = np.argsort(P_S)
        ps = P_S[order]
        truth = REAL_S[order]
        k_star = SCREEN["bh"][0]
        ranks = list(range(k_star - 3, k_star + 5))
        rows = []
        for k in ranks:
            line_ = k * ALPHA / M_S
            rows.append([str(k), f"{ps[k - 1]:.5f}", f"{line_:.5f}", "under" if ps[k - 1] <= line_ else "above",
                         "real" if truth[k - 1] else "null"])
        tab = kit.table(rows, header=["rank $k$", r"$p_{(k)}$", r"line $kq/m$", "", "truth"],
                        align=["r", "r", "r", "l", "l"], size=th.SIZE_SMALL, col_gap=0.5, row_gap=0.2)
        for i, k in enumerate(ranks, start=1):
            col = th.GOOD if truth[k - 1] else th.BAD
            tab.cells[i][4].set_color(col)
            if k <= k_star:
                tab.cells[i][3].set_color(self.c_bh)
        # Rule under the last rejected row.
        rule = Line(tab.rules[0].get_left(), tab.rules[0].get_right(), color=self.c_bh, stroke_width=3)
        rule.move_to(tab.cells[ranks.index(k_star) + 1][0].get_bottom() * UP + tab.get_center() * RIGHT)
        rule.shift(DOWN * 0.13)
        grp = VGroup(tab, rule)
        self.place(grp)
        rule.move_to([tab.get_center()[0], tab.cells[ranks.index(k_star) + 1][0].get_bottom()[1] - 0.12, 0])
        miss = [k for k in ranks if k > k_star and truth[k - 1]]
        fals = [k for k in ranks if k <= k_star and not truth[k - 1]]
        with self.narrate(
            "Look at the ranks around the cut. "
            f"Rank {k_star} is the last p-value under the line: {ps[k_star - 1]:.5f}, against "
            f"{k_star * ALPHA / M_S:.5f}. "
            f"Rank {k_star + 1} has {ps[k_star]:.5f}, above its line of {(k_star + 1) * ALPHA / M_S:.5f}. "
            "So the procedure rejects everything up to rank " + str(k_star) + ". "
            f"Ranks {fals[0]} and {fals[-1]} are false discoveries. "
            f"Ranks {miss[0]} and {miss[-1]} are real effects that fall short. "
            "Nothing in the p-values separates them. "
            "That is the false discovery rate at work: a controlled share of mistakes, in exchange for finding "
            "more."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, len(ranks) + 1)], lag_ratio=0.15),
                      run_time=1.6)
            t.wait_until("Rank " + str(k_star) + " is")
            self.play(Create(rule), run_time=0.7)
            t.wait_until("So the procedure")
            self.pause(0.1)
            t.wait_until(f"Ranks {fals[0]} and")
            self.play(Indicate(VGroup(*[tab.cells[ranks.index(k) + 1][4] for k in fals]), color=th.BAD), run_time=0.8)
            t.wait_until(f"Ranks {miss[0]} and")
            self.play(Indicate(VGroup(*[tab.cells[ranks.index(k) + 1][4] for k in miss]), color=th.GOOD),
                      run_time=0.8)

    def screen_report(self):
        self.slide("screen-report", "What to write down", book_section="s-a-worked-example")
        k_star = SCREEN["bh"][0]
        rep = kit.callout(
            "example",
            rf"We tested {M_S} features. We controlled the false discovery rate at 5\% with the "
            rf"Benjamini-Hochberg procedure, and {k_star} features were significant. Adjusted $p$-values for "
            rf"all {M_S} features are in the supplement.",
            "advanced", title="A reporting sentence", width=11.4, size=th.SIZE_SMALL)
        extras = kit.bullets(
            [
                r"How the family was chosen, before the data.",
                r"How many looks and analyses were planned.",
                r"The procedure, the level, and the number of tests.",
            ],
            size=th.SIZE_SMALL, width=11.0, marker_color=self.color, buff=0.28)
        col = VGroup(rep, extras).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "What do you write down? "
            "State the number of tests, the procedure, the level, and the count of discoveries. "
            f"Here that is {M_S} features, Benjamini-Hochberg, a false discovery rate of 5 percent, and "
            f"{k_star} significant features. "
            "Give the adjusted p-values for every feature, not only the significant ones. "
            "Say how the family was chosen, and that it was chosen before the data. "
            "And say how many looks and analyses were planned. "
            "A reader can then judge the claim without trusting your memory of what you tried."
        ) as t:
            self.play(FadeIn(rep), run_time=1.0)
            t.wait_until("Say how the family")
            self.play(FadeIn(extras[0]), run_time=0.6)
            t.wait_until("And say how many")
            self.play(FadeIn(extras[1]), run_time=0.6)
            t.wait_until("A reader can")
            self.play(FadeIn(extras[2]), run_time=0.6)

    def checklist(self):
        self.slide("checklist", "Before you correct anything", book_section="s-assumptions-and-when-they-fail")
        rows = kit.bullets(
            [
                r"Name the family before you see the data.",
                r"Choose the rate: family-wise if one false claim is costly, false discovery if a share is "
                r"acceptable.",
                r"Plot the $p$-values: flat away from zero?",
                r"Plan looks and outcomes, and spend the error budget on them.",
                r"Plan the sample size for the correction you will pay.",
                r"Report the number of tests, the procedure, and the adjusted $p$-values.",
            ],
            size=th.SIZE_SMALL, width=11.5, marker_color=self.color, buff=0.3)
        self.place(rows)
        with self.narrate(
            "Here is a checklist to keep. "
            "Name the family before you see the data. "
            "Choose the rate: family-wise if one false claim is costly, false discovery if a controlled share of "
            "mistakes is acceptable. "
            "Plot the p-values, and check that they are flat away from zero. "
            "Plan your looks and outcomes, and spend the error budget on them. "
            "Plan the sample size for the correction you will pay. "
            "And report the number of tests, the procedure, and the adjusted p-values."
        ) as t:
            for row, frag in zip(rows, ["Name the family", "Choose the rate", "Plot the", "Plan your looks",
                                        "Plan the sample", "And report"]):
                t.wait_until(frag)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)
