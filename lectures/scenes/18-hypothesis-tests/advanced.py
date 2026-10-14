"""Chapter 18, advanced undergraduate lecture: does a test keep its promise?

Follows content/chapters/18-hypothesis-tests/undergrad.md and draws on
deep/undergrad.md ("Breaking each assumption on purpose", "How p-values
behave ... when data are discrete"). It audits actual size against nominal
size in five settings that neither the undergraduate nor the postgraduate
lecture works through. Numbers (checked with numpy 2.4 and scipy 1.17):

Foundations
- Monte Carlo error of a simulated size near 0.05: sqrt(0.05 * 0.95 / N) =
  0.0034 for N = 4000, 0.0015 for N = 20,000, 0.0005 for N = 200,000.
- Audit grid: 400 null z-tests from kit.rng(1831); 19 of them reject at 5% (two-sided).

One-sided against two-sided (sigma = 1, n = 25, z_0.05 = 1.645, z_0.025 = 1.960)
- Power at delta = 0.5: one-sided 0.804, two-sided 0.705. At delta = -0.5:
  one-sided 1.7e-5, two-sided 0.705.
- n for power 0.8 at delta = sigma/2: one-sided 24.7 (so 25), two-sided 31.4 (32).
- Choosing the side after looking = reject when |Z| > 1.645: size 0.10 exactly.
  4000 null z from kit.rng(1841): 10.25% reject this way (5.6% for |Z| > 1.96).
  Of the first 400 shown as dots, 41 are red.

Exact against approximate tests for a proportion (H0: p = 0.1, H1: p > 0.1, n = 50, x = 9)
- Null mean 5, sd sqrt(4.5) = 2.121; skewness 0.8/2.121 = 0.377.
- Exact upper tails: P(X >= 8) = 0.122, P(X >= 9) = 0.0579, P(X >= 10) = 0.0245.
  Exact p-value 0.0579; exact 5% test rejects for X >= 10, actual size 0.0245.
- Score z (null SE) = 4/2.121 = 1.886, p = 0.0297. Continuity-corrected z =
  3.5/2.121 = 1.650, p = 0.0495. Both reject for X >= 9: actual size 0.0579.
- Wald z (SE at p-hat = 0.18) = 1.472, p = 0.0705. Signed root likelihood
  ratio = sqrt(2.947) = 1.717, p = 0.0430.
- Actual size for n = 20..200: exact 0.0144 to 0.0497 (never above 0.05);
  score z 0.0398 to 0.0980 (largest at n = 25), above 0.05 for 71% of n;
  continuity-corrected 0.0182 to 0.0579.
- Largest score-z size over n in 50..100 / 100..200 / 200..400: p0 = 0.1 uncorrected 0.0805 / 0.0726 /
  0.0672; p0 = 0.1 continuity-corrected 0.0579 / 0.0549 / 0.0542; p0 = 0.5 uncorrected 0.0632 / 0.0591 /
  0.0571.
- Exact test sawtooth: n = 27 rejects X >= 6, size 0.0471; n = 28 rejects X >= 7, size 0.0179.

Pooled against Welch (two-sided, 5%)
- n1 = 10, sigma1 = 4; n2 = 40, sigma2 = 1: E-based pooled variance
  (9*16 + 39*1)/48 = 3.81, pooled SE 0.690, true SE sqrt(1.6 + 0.025) = 1.275.
- 200,000 simulations, rng(1851): pooled size 0.294, Welch 0.0505; sd of the
  pooled T 1.98 (t_48 has sd 1.02). In-scene 4000, kit.rng(1855): 28.7%.
- Swapped (n1 = 10, sigma1 = 1; n2 = 40, sigma2 = 4): pooled SE 1.284, true 0.707;
  pooled size 0.0007, Welch 0.0497.
- Welch size over the same 27 settings: 0.0477 to 0.0521.
- Size against log2(sigma1/sigma2) = -2..2 in steps of 0.5 (50,000 each):
  (10, 40): 0.0009 0.0018 0.0056 0.0172 0.0503 0.1098 0.1816 0.2468 0.2941;
  (25, 25): 0.0552 0.0535 0.0526 0.0497 0.0506 0.0494 0.0520 0.0514 0.0531;
  (40, 10): 0.2955 0.2467 0.1788 0.1083 0.0504 0.0182 0.0046 0.0013 0.0007.
- Equal sizes 10 and 10, sigma ratio 4: pooled 0.060, Welch 0.050.
- Welch df for s1 = 4, n1 = 10, s2 = 1, n2 = 40: (1.6 + 0.025)^2 /
  (1.6^2/9 + 0.025^2/39) = 9.28.
- Equal variances, n = 10 per group, delta = sigma: pooled power 0.562
  (noncentral t), Welch 0.558 (simulated).

Robustness of the one-sample t-test (two-sided 5%, each tail nominal 2.5%)
- Exponential, n = 10, 4000 from kit.rng(1856): lower 9.2%, upper 0.4%.
- corr(x-bar, s), exponential n = 10: 0.76 (300 samples, kit.rng(1857)).
- Tail rates (100,000 simulations each), lower / upper:
  exponential (skewness 2): n = 10: 9.5 / 0.43; 50: 5.6 / 0.94; 200: 3.9 / 1.5;
  1000: 3.1 / 2.0 (percent).
  lognormal(0, 1) (skewness 6.2): 10: 15.9 / 0.11; 50: 9.7 / 0.29; 200: 6.2 / 0.69;
  1000: 4.2 / 1.4.
  t_3, n = 10: 2.07 / 2.05 (total 4.1%); normal n = 10: 2.47 / 2.51.

Equivalence testing (paired differences, margin Delta = 2.5 mmHg, alpha = 0.05)
- n = 40, mean 0.8, s = 4.0: SE 0.632; ordinary t = 1.26, p = 0.21;
  t_U = (0.8 - 2.5)/0.632 = -2.69, p_U = 0.0053; t_L = 5.22, p_L < 0.0001;
  t_{39,0.05} = 1.685; 90% CI (-0.27, 1.87); 95% CI (-0.48, 2.08). Equivalent.
- n = 8, same mean and s: SE 1.414; t = 0.57, p = 0.59; t_{7,0.05} = 1.895;
  90% CI (-1.88, 3.48); 95% CI (-2.54, 4.14); t_U = -1.20, p_U = 0.134. Inconclusive.
- TOST power at true mean 0, 1, 2, 2.5 (sigma = 4, exact integral over S):
  n = 10: 0.214 0.163 0.072 0.039; n = 20: 0.706 0.472 0.134 0.050;
  n = 40: 0.975 0.753 0.193 0.050; n = 80: 1.000 0.954 0.296 0.050.
"""

from manim import *
from scipy import integrate, stats

import kit
from kit import theme as th
from kit.narration import split_sentences, spoken

Z05 = stats.norm.isf(0.05)
Z025 = stats.norm.isf(0.025)

# The proportion example.
NB, P0, XOBS = 50, 0.1, 9
BIN = stats.binom(NB, P0)
MU0, SD0 = NB * P0, np.sqrt(NB * P0 * (1 - P0))

# The equivalence example.
DELTA_M, SIG_BP = 2.5, 4.0

# Precomputed tail rates (percent), 100,000 simulations each; see the docstring.
TAIL_N = [10, 20, 50, 100, 200, 500, 1000]
EXP_LO = [9.50, 7.49, 5.57, 4.51, 3.85, 3.40, 3.07]
EXP_HI = [0.43, 0.59, 0.94, 1.33, 1.49, 1.82, 1.99]
LOG_LO = [15.94, 12.93, 9.65, 7.73, 6.21, 4.92, 4.18]
LOG_HI = [0.11, 0.16, 0.29, 0.51, 0.69, 1.02, 1.36]

# Pooled-test size against log2(sigma1 / sigma2); 50,000 simulations each.
RATIO_L = [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2]
SIZE_MAP = {
    (10, 40): [0.0009, 0.0018, 0.0056, 0.0172, 0.0503, 0.1098, 0.1816, 0.2468, 0.2941],
    (25, 25): [0.0552, 0.0535, 0.0526, 0.0497, 0.0506, 0.0494, 0.0520, 0.0514, 0.0531],
    (40, 10): [0.2955, 0.2467, 0.1788, 0.1083, 0.0504, 0.0182, 0.0046, 0.0013, 0.0007],
}

_FIX = [("H₀", "H nought"), ("H₁", "H one"), ("μ₀", "mew nought"), ("p₀", "p nought"), ("p̂", "p hat"),
        ("TOST", "T O S T"), ("Δ", "capital delta"), ("s_p", "s p"), ("mmHg", "millimetres of mercury"), ("ν", "nu")]


def voice(text: str) -> str:
    """The spoken form of `text`, with the chapter's symbols read aloud."""
    out = []
    for s in split_sentences(text):
        for a, b in _FIX:
            s = s.replace(a, b)
        out.append(spoken(s))
    return " ".join(out)


def note(tex, size=th.SIZE_LABEL, color=th.INK_3, width=None):
    """A short line of prose for captions and annotations."""
    return kit.prose(tex, size=size, color=color, width=width)


def pmf_bars(ax, ks, ps, color, opacity=0.3, width=0.72):
    """One bar per integer `k`, centred on it, of height `p`."""
    group = VGroup()
    for k, p in zip(ks, ps):
        p0, p1 = ax.c2p(k - width / 2, 0), ax.c2p(k + width / 2, p)
        group.add(Rectangle(width=p1[0] - p0[0], height=max(p1[1] - p0[1], 1e-3), fill_color=color,
                            fill_opacity=opacity, stroke_color=color, stroke_width=1.5)
                  .move_to([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0]))
    return group


def hist(ax, values, edges, color, opacity=0.3):
    """Density histogram bars of `values` on `edges` (values outside are dropped)."""
    counts, _ = np.histogram(values, bins=edges)
    return kit.bars(ax, edges, counts / (len(values) * np.diff(edges)), color=color, fill_opacity=opacity)


def mk_axes(x_range, y_range, width, height, xn=(), yn=(), xfmt="{:g}", yfmt="{:g}", x_label=None,
            y_label=None, show_y_axis=True):
    """`kit.axes` with tick numbers formatted per axis, and the x label clear of them."""
    ax = kit.axes(x_range, y_range, width=width, height=height, show_y_axis=show_y_axis)
    size = th.SIZE_LABEL - 2
    for v in xn:
        ax.add(kit.math_label(xfmt.format(v), size=size, color=th.INK_3)
               .next_to(ax.c2p(v, y_range[0]), DOWN, buff=0.16))
    for v in yn:
        ax.add(kit.math_label(yfmt.format(v), size=size, color=th.INK_3)
               .next_to(ax.c2p(x_range[0], v), LEFT, buff=0.14))
    if x_label:
        xl = kit.math_label(x_label, size=th.SIZE_LABEL, color=th.INK_3)
        xl.next_to(ax.c2p(x_range[1], y_range[0]), DOWN, buff=0.6 if len(xn) else 0.2)
        xl.align_to(ax.c2p(x_range[1], y_range[0]), RIGHT)
        ax.add(xl)
    if y_label and show_y_axis:
        ax.add(kit.math_label(y_label, size=th.SIZE_LABEL, color=th.INK_3)
               .next_to(ax.c2p(x_range[0], y_range[1]), UP, buff=0.15))
    return ax


def edge_axes(ax):
    """Hides an axis line that would cross the plot's interior; draws it at the edge."""
    (x0, x1), (y0, y1) = ax.x_range[:2], ax.y_range[:2]
    if y0 < 0 < y1:
        ax.x_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x1, y0), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    if x0 < 0 < x1 and ax.y_axis.get_stroke_opacity() > 0:
        ax.y_axis.set_opacity(0)
        ax.add(Line(ax.c2p(x0, y0), ax.c2p(x0, y1), color=th.INK_3, stroke_width=th.STROKE_AXIS))
    return ax


def binom_sizes(n, p0=P0, alpha=0.05):
    """Actual sizes of the exact, score-z, and continuity-corrected upper-tail tests."""
    b = stats.binom(n, p0)
    k = np.arange(n + 1)
    pm = b.pmf(k)
    mu, sd = n * p0, np.sqrt(n * p0 * (1 - p0))
    za = stats.norm.isf(alpha)
    exact = pm[b.sf(k - 1) <= alpha].sum()
    score = pm[(k - mu) / sd > za].sum()
    cc = pm[(k - 0.5 - mu) / sd > za].sum()
    return exact, score, cc


def tost_power(mu, n, sigma=SIG_BP, margin=DELTA_M, alpha=0.05):
    """Exact power of the paired TOST: integrate the normal mean over the law of S."""
    tc = stats.t.isf(alpha, n - 1)
    k = n - 1
    se = sigma / np.sqrt(n)

    def f(s):
        hi = (margin - tc * s / np.sqrt(n) - mu) / se
        lo = (-margin + tc * s / np.sqrt(n) - mu) / se
        inside = max(0.0, stats.norm.cdf(hi) - stats.norm.cdf(lo))
        return inside * stats.chi.pdf(s * np.sqrt(k) / sigma, k) * np.sqrt(k) / sigma

    return integrate.quad(f, 0, 6 * sigma, limit=200)[0]


class Lecture(kit.Lecture):
    def narrate(self, text, say=None, **kw):
        return super().narrate(text, say=say or voice(text), **kw)

    def construct(self):
        self.title_slide(
            narration=(
                "Hypothesis tests, an advanced lecture. When is a difference big enough to believe, and does "
                "your test keep the promise it makes?"
            )
        )
        self.recap()
        self.three_choices()
        self.promise_audit()
        self.roadmap()
        # One-sided against two-sided.
        self.one_two_regions()
        self.one_two_power()
        self.side_after_looking()
        self.side_legitimate()
        # Exact against approximate tests for a proportion.
        self.defect_scenario()
        self.exact_binomial()
        self.normal_approx()
        self.continuity()
        self.actual_size_n50()
        self.sawtooth()
        self.why_liberal()
        self.null_or_estimated()
        self.proportion_advice()
        # Pooled against Welch.
        self.pooled_assumes()
        self.pooled_se_wrong()
        self.pooled_sim()
        self.pooled_swap()
        self.equal_n()
        self.size_map()
        self.welch_df()
        self.welch_cost()
        # Robustness to shape.
        self.shapes()
        self.skew_hist()
        self.why_skew()
        self.tails_vs_n()
        self.heavy_tails()
        self.large_enough()
        self.shape_advice()
        # Equivalence.
        self.absence()
        self.flip()
        self.tost_def()
        self.tost_ci()
        self.tost_size()
        self.four_outcomes()
        self.tost_worked()
        self.tost_small()
        self.tost_power_slide()
        self.non_inferiority()
        self.closing_slide(
            [
                r"Audit actual size against nominal $\alpha$; a side chosen after looking doubles it.",
                r"Exact binomial tests stay below $\alpha$; the normal test can run hot.",
                r"Use Welch by default; under skew, $n = 30$ is not a guarantee.",
                r"To show a negligible effect, use TOST: a 90\% interval inside $\pm\Delta$.",
            ],
            narration=(
                "Here is what to keep. A nominal α is a promise, and you can audit the actual size exactly or "
                "by simulation. "
                "Fix the side of a test before you see the data, because a side chosen after looking doubles α. "
                "For a proportion, the exact binomial test never exceeds α, while the normal approximation can "
                "run hot. "
                "Use Welch's test by default, and remember that the t-test's tails recover from skewness slowly. "
                "And to claim that an effect is negligible, test that claim directly, with two one-sided tests "
                "or a 90 percent interval inside the margin. "
                "The next chapter asks which of the many valid tests is the most powerful."
            ),
            stepping_up=(
                "Chapter 19 builds the Wald, score, and likelihood ratio tests and Wilks' theorem; chapters 21 "
                "and 21b handle many tests and continuous monitoring."
            ),
            book_section="s-stepping-up",
        )

    # Foundations ----------------------------------------------------------

    def recap(self):
        self.slide("recap", "What the other two lectures cover", book_section="s-what-you-already-know")
        ug = kit.callout(
            "note",
            r"Rejection regions, size, and power; $z$- and $t$-tests for one mean, two means, and pairs; sample "
            r"size; tests and intervals; the uniform p-value; practical significance.",
            self.tier, title="The undergraduate lecture covers", width=12.4, size=th.SIZE_SMALL,
        )
        pg = kit.callout(
            "note",
            r"Randomised tests for exact size with discrete data; unbiased, similar, and invariant tests; "
            r"p-values as random variables; peeking; Fisher against Neyman and Pearson.",
            self.tier, title="The postgraduate lecture covers", width=12.4, size=th.SIZE_SMALL,
        )
        me = kit.callout(
            "result",
            r"Does a test keep its promised size? One side or two; exact or approximate tests for a proportion; "
            r"pooled or Welch; the $t$-test under skew and heavy tails; equivalence testing.",
            self.tier, title="This lecture is new material", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(ug, pg, me).arrange(DOWN, buff=0.3)
        self.place(col)
        with self.narrate(
            "Before the new material, here is where it sits. "
            "The undergraduate lecture covers a test as a rejection region, its size and power function, the z "
            "and t tests for one mean, two means, and pairs, sample size, the duality with confidence "
            "intervals, the uniform p-value, and practical significance. "
            "The postgraduate lecture covers tests as functions that can randomise, unbiased and invariant "
            "tests, p-values as random variables, and the danger of peeking. "
            "This lecture is new material. "
            "It asks one practical question in five settings: does the test you run keep the size it promises? "
            "If you are meeting tests for the first time, the next two slides give you everything you need."
        ) as t:
            t.wait_until("The undergraduate lecture")
            self.play(FadeIn(ug, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The postgraduate lecture")
            self.play(FadeIn(pg, shift=UP * 0.1), run_time=0.8)
            t.wait_until("This lecture is new")
            self.play(FadeIn(me, shift=UP * 0.1), run_time=0.8)

    def three_choices(self):
        self.slide("three-choices", "A test is three choices", book_section="s-a-test-as-a-decision-rule")
        ax = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=6.4, height=3.0, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="T")
        dens = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.06)
        area = kit.tail(ax, dens.curve, Z05, 4, color=th.BAD, opacity=0.5)
        cut = kit.vline(ax, Z05, 0.3, color=th.BAD)
        ctag = kit.math_label("c", color=th.BAD).next_to(cut, UP, buff=0.08)
        atag = kit.math_label(r"\alpha", color=th.BAD).move_to(ax.c2p(2.6, 0.08))
        ntag = note(r"null distribution of $T$", color=th.INK_3).move_to(ax.c2p(-2.4, 0.36))
        plot = VGroup(ax, dens, area, cut, ctag, atag, ntag)
        items = kit.bullets(
            [
                r"\textbf{A statistic} $T$ that grows as the data move away from $H_0$.",
                r"\textbf{Its distribution under $H_0$}, exact or approximate.",
                r"\textbf{A cut-off} $c$ with $P_{H_0}(T > c) = \alpha$.",
            ],
            size=th.SIZE_SMALL, width=5.6, buff=0.4,
        )
        size = kit.formula(r"\text{size} = P_{H_0}(\text{reject})", size=th.SIZE_MATH_SMALL)
        right = VGroup(items, size).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Here is the minimum you need. "
            "A test is three choices. "
            "First, a statistic, T, that tends to grow when the data move away from the null hypothesis. "
            "Second, the distribution of T when the null is true, which is either exact or an approximation. "
            "Third, a cut-off c, chosen so that T exceeds c with probability α when the null is true. "
            "You reject the null when T lands beyond c. "
            "The probability of rejecting when the null is true is the size of the test. "
            "The probability of rejecting when the alternative is true is its power, and the p-value is the "
            "chance, under the null, of a statistic at least as extreme as the one you observed. "
            "Every number in this lecture is a size or a power, computed for a real test under a real "
            "data-generating process."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("First, a statistic")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Second, the distribution")
            self.play(Create(dens.curve), FadeIn(dens.area), FadeIn(ntag), FadeIn(items[1], shift=RIGHT * 0.15),
                      run_time=1.0)
            t.wait_until("Third, a cut-off")
            self.play(Create(cut), FadeIn(ctag), FadeIn(area), FadeIn(atag), FadeIn(items[2], shift=RIGHT * 0.15),
                      run_time=1.0)
            t.wait_until("The probability of rejecting when the null")
            self.play(Write(size), run_time=1.0)

    def promise_audit(self):
        self.slide("promise-audit", "Nominal size is a promise; actual size is a fact",
                   book_section="s-breaking-each-assumption-on-purpose")
        z = kit.rng(1831).normal(size=400)
        hit = np.abs(z) > Z025
        self.null_grid_hits = int(hit.sum())
        dots = VGroup()
        for i in range(400):
            r, c = divmod(i, 25)
            dots.add(Dot([c * 0.24, -r * 0.24, 0], radius=0.075, color=th.BAD if hit[i] else th.INK_4,
                          fill_opacity=0.95 if hit[i] else 0.55))
        cap = note(rf"400 datasets with $H_0$ true; red: rejected at 5\%. Here {int(hit.sum())} of 400.",
                   width=6.0)
        left = VGroup(dots, cap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        nominal = kit.formula(r"\text{nominal: } \alpha = 0.05", size=th.SIZE_MATH_SMALL)
        actual = kit.formula(r"\text{actual: } P_{\text{true model}}(\text{reject} \mid H_0)",
                             size=th.SIZE_MATH_SMALL, color=self.color)
        mc = kit.formula(r"\text{Monte Carlo error} \approx \sqrt{\frac{\alpha(1-\alpha)}{N}}",
                         size=th.SIZE_MATH_SMALL)
        mcn = note(r"$N = 4000$: $\pm 0.0034$. \quad $N = 200{,}000$: $\pm 0.0005$.", width=None)
        right = VGroup(nominal, actual, mc, mcn).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "The α you write down is a promise. "
            "It is computed from a model: normal data, equal variances, a large sample, or whatever the "
            "derivation assumed. "
            "The actual size is the rejection rate under the process that really generates your data. "
            "When the model is right, the two agree. "
            "Here are four hundred datasets with the null true and every assumption met, and about 5 percent "
            "of them are rejected. "
            "To audit a test, compute its actual size exactly when you can, and simulate it when you cannot. "
            "A simulated rate carries its own error, about the square root of α times one minus α over N. "
            "With two hundred thousand runs, that is half a thousandth."
        ) as t:
            self.play(Write(nominal), run_time=0.9)
            t.wait_until("The actual size is")
            self.play(Write(actual), run_time=1.0)
            t.wait_until("Here are four hundred")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.006), run_time=2.6)
            self.play(FadeIn(cap), run_time=0.5)
            t.wait_until("A simulated rate")
            self.play(Write(mc), run_time=1.0)
            t.wait_until("With two hundred")
            self.play(FadeIn(mcn), run_time=0.6)

    def roadmap(self):
        self.slide("roadmap", "Five audits", book_section="s-breaking-each-assumption-on-purpose")
        rows = [
            ("1", "One side or two", "Is the side fixed before the data?"),
            ("2", "A proportion", "Exact binomial or normal approximation?"),
            ("3", "Two means", "Pooled variance or Welch?"),
            ("4", "Non-normal data", "When is n large enough for the t-test?"),
            ("5", "Equivalence", "How do you show an effect is negligible?"),
        ]
        group = VGroup()
        for num, name, q in rows:
            badge = kit.pill(num, self.color, size=th.SIZE_LABEL)
            nm = kit.label(name, size=th.SIZE_BODY, color=th.INK, font=th.SERIF, weight=SEMIBOLD)
            qq = kit.label(q, size=th.SIZE_SMALL, color=th.INK_3, font=th.SERIF)
            group.add(VGroup(badge, nm, qq))
        name_w = max(g[1].width for g in group)
        for g in group:
            g[1].next_to(g[0], RIGHT, buff=0.35)
            g[2].next_to(g[0], RIGHT, buff=0.35 + name_w + 0.6)
        group.arrange(DOWN, buff=0.42, aligned_edge=LEFT)
        self.place(group)
        with self.narrate(
            "The lecture runs five audits. "
            "First, one-sided against two-sided tests, and what happens when you pick the side after looking. "
            "Second, a proportion, where the exact test and the normal approximation disagree. "
            "Third, two means with unequal variances, where the pooled t-test can fail badly. "
            "Fourth, skewed and heavy-tailed data, and the question of when n is large enough. "
            "Fifth, equivalence testing, which answers a question an ordinary test cannot: is the effect "
            "negligible?"
        ) as t:
            for i, cue in enumerate(["First, one-sided", "Second, a proportion", "Third, two means",
                                     "Fourth, skewed", "Fifth, equivalence"]):
                t.wait_until(cue)
                self.play(FadeIn(group[i], shift=RIGHT * 0.15), run_time=0.6)

    # One-sided against two-sided -----------------------------------------

    def one_two_regions(self):
        self.slide("one-two-regions", "One tail or two: same α, different regions",
                   book_section="s-a-test-as-a-decision-rule")
        plots = VGroup()
        for kind in ("one", "two"):
            ax = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=6.6, height=2.0, show_y_axis=False,
                          x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="Z")
            dens = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.05)
            if kind == "one":
                shade = VGroup(kit.tail(ax, dens.curve, Z05, 4, color=self.color, opacity=0.55))
                cuts = VGroup(kit.vline(ax, Z05, 0.3, color=self.color))
                tags = VGroup(kit.math_label("1.645", color=self.color).next_to(cuts[0], UP, buff=0.06))
                head = note(r"one-sided: $H_1: \mu > \mu_0$, all $0.05$ in one tail")
            else:
                shade = VGroup(kit.tail(ax, dens.curve, Z025, 4, color=self.colors[1], opacity=0.55),
                               kit.tail(ax, dens.curve, -4, -Z025, color=self.colors[1], opacity=0.55))
                cuts = VGroup(kit.vline(ax, Z025, 0.3, color=self.colors[1]),
                              kit.vline(ax, -Z025, 0.3, color=self.colors[1]))
                tags = VGroup(kit.math_label("1.96", color=self.colors[1]).next_to(cuts[0], UP, buff=0.06),
                              kit.math_label("-1.96", color=self.colors[1]).next_to(cuts[1], UP, buff=0.06))
                head = note(r"two-sided: $H_1: \mu \ne \mu_0$, $0.025$ in each tail")
            head.next_to(ax, UP, buff=0.12).align_to(ax, LEFT)
            plots.add(VGroup(head, ax, dens, shade, cuts, tags))
        plots.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        side = kit.bullets(
            [
                r"Both have size $0.05$ when $\mu = \mu_0$.",
                r"The one-sided cut-off is closer: easier to reach on its side.",
                r"It never rejects on the other side, however large the effect.",
            ],
            size=th.SIZE_SMALL, width=5.0, buff=0.4,
        )
        row = VGroup(plots, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Take the z-test for a mean with σ known. "
            "The one-sided version puts the whole 5 percent in the upper tail, so its cut-off is 1.645. "
            "The two-sided version splits it, 2.5 percent in each tail, so its cut-offs sit at plus and minus "
            "1.96. "
            "Both tests have size exactly 5 percent at the null. "
            "The one-sided cut-off is closer to the centre, so it is easier to reach on its side. "
            "The price is that it never rejects on the other side, however large the effect there."
        ) as t:
            top, bot = plots
            t.wait_until("The one-sided version")
            self.play(FadeIn(top[0]), Create(top[1]), FadeIn(top[2]), run_time=0.8)
            self.play(FadeIn(top[3]), Create(top[4]), FadeIn(top[5]), run_time=0.8)
            t.wait_until("The two-sided version")
            self.play(FadeIn(bot[0]), Create(bot[1]), FadeIn(bot[2]), run_time=0.8)
            self.play(FadeIn(bot[3]), Create(bot[4]), FadeIn(bot[5]), run_time=0.8)
            t.wait_until("Both tests have")
            self.play(FadeIn(side[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The one-sided cut-off")
            self.play(FadeIn(side[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The price is")
            self.play(FadeIn(side[2], shift=RIGHT * 0.15), run_time=0.6)

    def one_two_power(self):
        self.slide("one-two-power", "What one side buys, and what it gives up",
                   book_section="s-power-as-a-function-of-the-alternative")
        n = 25
        ax = kit.axes([-0.8, 0.8, 0.2], [0, 1.05, 0.25], width=7.4, height=3.9,
                      x_numbers=[-0.8, -0.4, 0, 0.4, 0.8], y_numbers=[0, 0.5, 1], decimals=1,
                      x_label=r"\delta/\sigma", y_label=r"\text{power}")
        edge_axes(ax)
        one = lambda d: stats.norm.sf(Z05 - d * np.sqrt(n))
        two = lambda d: stats.norm.sf(Z025 - d * np.sqrt(n)) + stats.norm.cdf(-Z025 - d * np.sqrt(n))
        c1 = ax.plot(one, x_range=[-0.8, 0.8, 0.005], color=self.color, stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(two, x_range=[-0.8, 0.8, 0.005], color=self.colors[1], stroke_width=th.STROKE_CURVE)
        aline = DashedLine(ax.c2p(-0.8, 0.05), ax.c2p(0.8, 0.05), color=th.BAD, stroke_width=2)
        d1 = Dot(ax.c2p(0.5, one(0.5)), radius=0.08, color=self.color)
        d2 = Dot(ax.c2p(0.5, two(0.5)), radius=0.08, color=self.colors[1])
        t1 = kit.math_label("0.804", color=self.color).next_to(d1, LEFT, buff=0.15)
        t2 = kit.math_label("0.705", color=self.colors[1]).next_to(d2, RIGHT, buff=0.15)
        d3 = Dot(ax.c2p(-0.5, one(-0.5)), radius=0.08, color=self.color)
        t3 = kit.math_label(r"\approx 0", color=self.color).next_to(d3, UP, buff=0.15)
        key = kit.legend([(r"\text{one-sided}", self.color), (r"\text{two-sided}", self.colors[1])])
        key.move_to(ax.c2p(-0.42, 0.85))
        plot = VGroup(ax, aline, c1, c2, key, d1, d2, t1, t2, d3, t3)
        tab = kit.table(
            [["one-sided", "0.804", "25"], ["two-sided", "0.705", "32"]],
            header=["", r"power at $\delta = \sigma/2$", r"$n$ for power $0.8$"], align=["l", "r", "r"],
            size=th.SIZE_SMALL, col_gap=0.4,
        )
        cap = note(r"$\sigma$ known, $n = 25$, $\alpha = 0.05$.", width=None)
        right = VGroup(tab, cap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "You saw power curves like these in the other two lectures, so here is only the comparison they "
            "skip. "
            "With 25 observations, at half a standard deviation above the null, splitting α across two tails "
            "costs power: 0.705 instead of 0.804. "
            "Put another way, power 0.8 needs 32 observations two-sided instead of 25. "
            "The cost of one side is on the left. "
            "At half a standard deviation below the null, the one-sided test almost never rejects. "
            "That trade is sound only if an effect on the far side truly does not matter to you."
        ) as t:
            self.play(Create(ax), Create(aline), run_time=0.8)
            self.play(Create(c1), Create(c2), FadeIn(key), run_time=1.6)
            t.wait_until("With 25 observations, at half")
            self.play(FadeIn(d1), FadeIn(d2), FadeIn(t1), FadeIn(t2), FadeIn(tab.rules),
                      FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1][:2])),
                      FadeIn(VGroup(*tab.cells[2][:2])), run_time=1.0)
            t.wait_until("Put another way")
            self.play(FadeIn(tab.cells[1][2]), FadeIn(tab.cells[2][2]), FadeIn(cap), run_time=0.8)
            t.wait_until("At half a standard deviation below")
            self.play(FadeIn(d3, scale=0.5), FadeIn(t3), Indicate(c1, color=self.color), run_time=1.0)

    def side_after_looking(self):
        self.slide("side-after-looking", "Choosing the side after looking doubles α",
                   book_section="s-assumptions-and-when-they-fail")
        z = kit.rng(1841).normal(size=4000)
        share = float((np.abs(z) > Z05).mean())
        show = z[:400]
        self.side_hits = int((np.abs(show) > Z05).sum())
        ax = kit.axes([-3.6, 3.6, 1], [0, 1, 1], width=7.6, height=3.4, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], x_label="Z")
        bw = 0.2
        inside = show[np.abs(show) <= Z05]
        outside = show[np.abs(show) > Z05]
        # Stack all values in one pass so red and grey dots share bins without overlapping.
        counts: dict[int, int] = {}
        grey, red = VGroup(), VGroup()
        r = 0.045
        for v in show:
            k = int(np.floor(v / bw))
            c = counts.get(k, 0)
            counts[k] = c + 1
            base = ax.c2p((k + 0.5) * bw, 0)
            hot = abs(v) > Z05
            d = Dot(base + UP * (r + c * (2 * r + 0.012)), radius=r, color=th.BAD if hot else th.INK_4,
                    stroke_width=0, fill_opacity=0.95 if hot else 0.6)
            (red if hot else grey).add(d)
        cuts = VGroup(kit.vline(ax, Z05, 0.95, color=th.BAD), kit.vline(ax, -Z05, 0.95, color=th.BAD))
        plot = VGroup(ax, grey, red, cuts)
        rule = kit.prose(r"Rule: if $\bar x > \mu_0$, test $\mu > \mu_0$; if $\bar x < \mu_0$, test $\mu < \mu_0$; "
                         r"each at $5\%$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        res = kit.formula(r"P_{H_0}(|Z| > 1.645) = 0.10", size=th.SIZE_MATH_SMALL, color=th.BAD)
        cap = note(rf"4000 null datasets: {100 * share:.1f}\% rejected. 400 of them shown.", width=None)
        bottom = VGroup(res, cap).arrange(RIGHT, buff=0.7)
        col = VGroup(rule, plot, bottom).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is the tempting shortcut. "
            "Look at the sample mean first, then run a one-sided test in whichever direction it points, each "
            "at 5 percent. "
            "Simulate it with the null true. "
            "Every dataset whose z lands beyond 1.645 on either side is rejected. "
            "That is the two-sided test with a cut-off of 1.645, and its size is exactly 10 percent. "
            "Of four thousand null datasets, about 10 percent are rejected. "
            "The same arithmetic applies to the softer version: a two-sided p-value of 0.08 quietly becomes a "
            "one-sided 0.04. "
            "The promise of 5 percent was made for a side fixed in advance."
        ) as t:
            self.play(FadeIn(rule), run_time=0.8)
            t.wait_until("Simulate it")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in grey], lag_ratio=0.004), run_time=2.0)
            t.wait_until("Every dataset whose")
            self.play(Create(cuts), LaggedStart(*[FadeIn(d, scale=0.5) for d in red], lag_ratio=0.03),
                      run_time=1.4)
            t.wait_until("That is the two-sided")
            self.play(Write(res), run_time=1.0)
            t.wait_until("Of four thousand")
            self.play(FadeIn(cap), run_time=0.6)

    def side_legitimate(self):
        self.slide("side-legitimate", "When a one-sided test is legitimate",
                   book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"The direction is written into the protocol \textbf{before} any data are seen.",
                r"An effect in the other direction would lead to the \textbf{same action} as no effect.",
                r"You accept reporting a large effect on the wrong side as ``not significant''.",
            ],
            size=th.SIZE_BODY, width=12.0, buff=0.45,
        )
        warn = kit.callout(
            "warning",
            r"Switching from two-sided to one-sided after seeing $p = 0.08$ is the doubled-$\alpha$ rule of the "
            r"last slide. Report the two-sided p-value.",
            self.tier, width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(items, warn).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "So when is a one-sided test honest? "
            "Three conditions. "
            "The direction is fixed in the written protocol before any data exist. "
            "An effect in the other direction would lead you to do exactly what you would do with no effect, "
            "so you lose nothing by being blind to it. "
            "And you accept, in advance, that a large effect on the wrong side will be reported as not "
            "significant. "
            "A screening test for whether a new process lowers a defect rate can meet all three. "
            "A drug trial usually cannot, because harm matters. "
            "Switching sides after seeing the data is the doubled-α rule you just saw."
        ) as t:
            for i, cue in enumerate(["The direction is fixed", "An effect in the other", "And you accept"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Switching sides")
            self.play(FadeIn(warn, shift=UP * 0.1), run_time=0.8)

    # A proportion ---------------------------------------------------------

    def _pmf_axes(self, width=7.2, height=3.4, top=0.2):
        ax = mk_axes([-0.5, 16.5, 1], [0, top, 0.05], width, height, xn=[0, 2, 4, 6, 8, 10, 12, 14, 16],
                     yn=[0, 0.1, 0.2], x_label="k")
        return ax

    def defect_scenario(self):
        self.slide("defect-scenario", "A defect rate: the exact null distribution",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        ax = self._pmf_axes()
        ks = np.arange(0, 17)
        bars = pmf_bars(ax, ks, BIN.pmf(ks), th.INK_3, opacity=0.25)
        obs = pmf_bars(ax, [XOBS], [BIN.pmf(XOBS)], self.colors[1], opacity=0.8)
        otag = kit.math_label(r"x = 9", color=self.colors[1]).next_to(obs, UP, buff=0.1)
        plot = VGroup(ax, bars, obs, otag)
        hyp = kit.formula(r"H_0: p = 0.1 \qquad H_1: p > 0.1", size=th.SIZE_MATH_SMALL)
        model = kit.formula(r"X \sim \operatorname{Binomial}(50,\ 0.1)", size=th.SIZE_MATH_SMALL)
        facts = kit.bullets(
            [r"Mean $np_0 = 5$, sd $\sqrt{np_0(1-p_0)} = 2.12$.",
             r"Observed: 9 defective of 50, $\hat p = 0.18$."],
            size=th.SIZE_SMALL, width=5.0, buff=0.35,
        )
        right = VGroup(hyp, model, facts).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The second audit uses one running example. "
            "A supplier promises that at most 10 percent of parts are defective. "
            "You inspect 50 parts and find 9 defective, a sample proportion of 0.18. "
            "Test the null that p is 0.1 against the alternative that it is larger. "
            "Here the null distribution is known exactly: the number of defectives is binomial with 50 trials "
            "and probability 0.1. "
            "Its mean is 5 and its standard deviation about 2.12. "
            "It is discrete, and it is skewed to the right, with a longer upper tail. "
            "Both facts will matter."
        ) as t:
            t.wait_until("You inspect 50")
            self.play(FadeIn(facts[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Test the null")
            self.play(Write(hyp), run_time=1.0)
            t.wait_until("Here the null distribution")
            self.play(Write(model), Create(ax), run_time=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), run_time=1.4)
            t.wait_until("Its mean is 5")
            self.play(FadeIn(facts[0], shift=RIGHT * 0.15), FadeIn(obs), FadeIn(otag), run_time=0.8)

    def exact_binomial(self):
        self.slide("exact-binomial", "The exact binomial test",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        ax = self._pmf_axes()
        ks = np.arange(0, 17)
        bars = pmf_bars(ax, ks, BIN.pmf(ks), th.INK_3, opacity=0.25)
        tail9 = pmf_bars(ax, np.arange(9, 17), BIN.pmf(np.arange(9, 17)), th.BAD, opacity=0.55)
        tail10 = pmf_bars(ax, np.arange(10, 17), BIN.pmf(np.arange(10, 17)), self.color, opacity=0.65)
        plot = VGroup(ax, bars, tail9, tail10)
        pval = kit.formula(r"p = P(X \ge 9) = 0.058", size=th.SIZE_MATH_SMALL, color=th.BAD)
        tab = kit.table(
            [[r"$X \ge 8$", "0.122"], [r"$X \ge 9$", "0.058"], [r"$X \ge 10$", "0.0245"]],
            header=["reject when", "size"], align=["l", "r"], size=th.SIZE_SMALL, highlight_rows=[2],
        )
        foot = note(r"No region has size exactly $0.05$. The $5\%$ test rejects for $X \ge 10$; its actual size "
                    r"is $0.0245$.", width=5.2, color=th.INK_2, size=th.SIZE_SMALL)
        right = VGroup(pval, tab, foot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The exact test uses this binomial distribution directly. "
            "The p-value is the probability of 9 or more defectives when p is 0.1. "
            "Add up the red bars, and you get 0.058. "
            "That is above 0.05, so the exact test does not reject. "
            "Now look at the test as a rule fixed in advance. "
            "Rejecting at 8 or more has size 0.122, at 9 or more 0.058, and at 10 or more 0.0245. "
            "No region has size exactly 0.05. "
            "The largest region that keeps the promise rejects at 10 or more, so the exact 5 percent test has "
            "actual size about 2.5 percent. "
            "It keeps its promise by delivering less than it promised."
        ) as t:
            self.play(Create(ax), FadeIn(bars), run_time=0.8)
            t.wait_until("Add up the red")
            self.play(FadeIn(tail9), Write(pval), run_time=1.0)
            t.wait_until("Rejecting at 8")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The largest region")
            self.play(FadeIn(tab.bands), FadeOut(tail9), FadeIn(tail10), FadeIn(foot), run_time=1.0)

    def normal_approx(self):
        self.slide("normal-approx", "The normal approximation disagrees",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        ax = self._pmf_axes()
        ks = np.arange(0, 17)
        bars = pmf_bars(ax, ks, BIN.pmf(ks), th.INK_3, opacity=0.25)
        norm = ax.plot(lambda x: stats.norm.pdf(x, MU0, SD0), x_range=[-0.5, 16.5, 0.05], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        ntail = ax.get_area(norm, x_range=[XOBS, 16.5], color=self.color, opacity=0.45).set_stroke(width=0)
        btail = pmf_bars(ax, np.arange(9, 17), BIN.pmf(np.arange(9, 17)), th.BAD, opacity=0.35)
        plot = VGroup(ax, bars, btail, norm, ntail)
        d = kit.Derivation(
            [
                r"z &= \frac{x - np_0}{\sqrt{np_0(1-p_0)}}",
                r"&= \frac{9 - 5}{2.121} = 1.886",
                r"p &= 1 - \Phi(1.886) = 0.030",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.35,
        )
        verdict = note(r"Rejects at $5\%$. The exact test did not ($p = 0.058$).", color=th.BAD,
                       size=th.SIZE_SMALL, width=5.0)
        right = VGroup(d, verdict).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The textbook shortcut replaces the binomial with a normal curve of the same mean and standard "
            "deviation. "
            "Standardise the count: 9 minus 5, over 2.121, gives z of about 1.89. "
            "The upper tail of the normal beyond that point is 0.030. "
            "So the normal test rejects, while the exact test did not. "
            "Past 9, the red bars hold more probability than the teal area under the curve. "
            "Two things cause that. "
            "The bars for 9 and above start at 8.5, half a unit before the shaded area does. "
            "And the binomial is skewed, so its upper tail is longer than the symmetric normal's."
        ) as t:
            self.play(Create(ax), FadeIn(bars), run_time=0.6)
            self.play(Create(norm), d.show(0), run_time=1.2)
            t.wait_until("Standardise the count")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The upper tail of the normal")
            self.play(d.show(2), FadeIn(ntail), run_time=1.0)
            t.wait_until("So the normal test")
            self.play(FadeIn(verdict), run_time=0.6)
            t.wait_until("Past 9, the red")
            self.play(FadeIn(btail), run_time=0.8)

    def continuity(self):
        self.slide("continuity", "The continuity correction",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        ax = mk_axes([4.5, 14.5, 1], [0, 0.2, 0.05], 6.6, 3.2, xn=[5, 7, 9, 11, 13], yn=[0, 0.1, 0.2],
                     x_label="k")
        ks = np.arange(5, 15)
        bars = pmf_bars(ax, ks, BIN.pmf(ks), th.INK_3, opacity=0.2, width=1.0)
        norm = ax.plot(lambda x: stats.norm.pdf(x, MU0, SD0), x_range=[4.5, 14.5, 0.05], color=self.color,
                       stroke_width=th.STROKE_CURVE)
        area = ax.get_area(norm, x_range=[8.5, 14.5], color=self.color, opacity=0.45).set_stroke(width=0)
        cut = kit.vline(ax, 8.5, 0.15, color=self.color)
        ctag = kit.math_label("8.5", color=self.color).next_to(cut, UP, buff=0.06)
        plot = VGroup(ax, bars, norm, area, cut, ctag)
        f = kit.formula(r"z_{cc} = \frac{8.5 - 5}{2.121} = 1.650,\quad p = 0.0495", size=th.SIZE_MATH_SMALL)
        tab = kit.table(
            [["exact binomial", "0.058", "no"], ["normal", "0.030", "yes"], ["normal, corrected", "0.0495", "yes, barely"]],
            header=["method", r"$p$", r"reject at $5\%$?"], align=["l", "r", "l"], size=th.SIZE_SMALL, col_gap=0.45,
        )
        right = VGroup(f, tab).arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "A partial repair is the continuity correction. "
            "Draw each binomial probability as a bar one unit wide, centred on its count. "
            "The event of 9 or more then covers everything from 8.5 upwards, so take the normal tail from 8.5, "
            "not from 9. "
            "That gives z of 1.650 and a p-value of 0.0495. "
            "It is much closer to the exact 0.058, but it still sits on the other side of 0.05. "
            "So three methods give three p-values and two verdicts on the same data. "
            "Which one is right is the wrong question. "
            "The useful question is which test keeps its promised size."
        ) as t:
            self.play(Create(ax), run_time=0.6)
            t.wait_until("Draw each binomial")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.06), Create(norm),
                      run_time=1.4)
            t.wait_until("The event of 9")
            self.play(Create(cut), FadeIn(ctag), FadeIn(area), run_time=1.0)
            t.wait_until("That gives z")
            self.play(Write(f), run_time=1.0)
            t.wait_until("So three methods")
            self.play(FadeIn(tab), run_time=1.0)

    def actual_size_n50(self):
        self.slide("actual-size-n50", "Audit each rule at n = 50",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        ex, sc, cc = binom_sizes(NB)
        tab = kit.table(
            [["exact binomial", r"$X \ge 10$", f"{ex:.4f}", "below the promise"],
             ["normal", r"$X \ge 9$", f"{sc:.4f}", "above the promise"],
             ["normal, corrected", r"$X \ge 9$", f"{cc:.4f}", "above the promise"]],
            header=["test", "rejects when", "actual size", ""], align=["l", "l", "r", "l"], size=th.SIZE_SMALL,
        )
        tab.cells[1][3].set_color(self.color)
        tab.cells[2][3].set_color(th.BAD)
        tab.cells[3][3].set_color(th.BAD)
        f = kit.formula(r"\text{actual size} = \sum_{k \in R} \binom{50}{k} 0.1^k\, 0.9^{50-k}",
                        size=th.SIZE_MATH_SMALL)
        msg = note(r"Discrete data make an exact $0.05$ impossible here; only the exact test errs on the safe "
                   r"side.", width=11.5, color=th.INK_2, size=th.SIZE_SMALL)
        col = VGroup(f, tab, msg).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "Each method is a rule that rejects for counts above some cut-off. "
            "Its actual size is the binomial probability of that set of counts, which you can compute exactly. "
            "The exact test rejects at 10 or more, and its size is 0.0245. "
            "The normal test rejects at 9 or more, so its size is 0.058, above the 5 percent it promises. "
            "The corrected test also rejects at 9 or more here, so it has the same size. "
            "With discrete data no rule hits 0.05 exactly. "
            "The postgraduate lecture shows how randomising at the boundary fixes that. "
            "Among non-randomised rules, only the exact test errs on the safe side."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("The exact test rejects")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("The normal test rejects")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The corrected test")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("Among non-randomised")
            self.play(FadeIn(msg), run_time=0.7)

    def sawtooth(self):
        self.slide("sawtooth", "Actual size as n grows", book_section="s-randomised-tests-and-exact-size")
        ns = np.arange(20, 201)
        S = np.array([binom_sizes(int(m)) for m in ns])
        ax = mk_axes([20, 200, 20], [0, 0.1, 0.025], 9.6, 4.0, xn=[20, 60, 100, 140, 200],
                     yn=[0, 0.05, 0.1], yfmt="{:.2f}", x_label="n", y_label=r"\text{actual size}")
        aline = DashedLine(ax.c2p(20, 0.05), ax.c2p(200, 0.05), color=th.INK_2, stroke_width=2)
        exact = VMobject(color=self.color, stroke_width=3).set_points_as_corners([ax.c2p(m, s) for m, s in zip(ns, S[:, 0])])
        score = VMobject(color=self.colors[1], stroke_width=3).set_points_as_corners([ax.c2p(m, s) for m, s in zip(ns, S[:, 1])])
        key = kit.legend([(r"\text{exact binomial}", self.color), (r"\text{normal } z", self.colors[1])])
        key.move_to(ax.c2p(160, 0.092))
        plot = VGroup(ax, aline, exact, score, key)
        cap = note(r"$H_0: p = 0.1$, one-sided, nominal $5\%$. Exact: $0.014$ to $0.050$. "
                   r"Normal: $0.040$ to $0.098$, above $0.05$ for $71\%$ of these $n$.", width=11.5)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Repeat the audit for every sample size from 20 to 200. "
            "The exact test's size is a sawtooth. "
            "As n grows, the size of a fixed rejection region creeps up, until it would pass 0.05. "
            "Then the cut-off moves up by one count, and the size drops: from 0.047 at n of 27 to 0.018 at n of "
            "28. "
            "It always stays at or below 0.05, and it dips as low as 0.014. "
            "The normal test's size is a sawtooth too, but it sits mostly above the line. "
            "It exceeds 0.05 for about 70 percent of these sample sizes, and reaches almost 0.10 at n of 25. "
            "Neither test delivers exactly 5 percent. "
            "One fails safe, the other fails loud."
        ) as t:
            self.play(Create(ax), Create(aline), run_time=0.8)
            t.wait_until("The exact test's size")
            self.play(Create(exact), FadeIn(key[0]), run_time=t.until("The normal test's size") or 3.0,
                      rate_func=linear)
            t.wait_until("The normal test's size")
            self.play(Create(score), FadeIn(key[1]), run_time=2.5, rate_func=linear)
            t.wait_until("It exceeds 0.05")
            self.play(FadeIn(cap), run_time=0.7)

    def why_liberal(self):
        self.slide("why-liberal", "Why the normal test runs hot: two causes",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        causes = kit.bullets(
            [r"\textbf{Discreteness.} $X \ge 9$ starts at $8.5$, so the uncorrected tail starts too late. At "
             r"$n = 50$: $0.030$, against $0.0495$ corrected and $0.058$ exact.",
             r"\textbf{Skewness} $(1 - 2p_0)/\sqrt{np_0(1-p_0)}$, $0.38$ here: the binomial's upper tail is "
             r"longer than the normal's."],
            size=th.SIZE_SMALL, width=12.0, buff=0.35,
        )
        tab = kit.table(
            [[r"50 to 100", "0.063", "0.081", "0.058"], [r"100 to 200", "0.059", "0.073", "0.055"],
             [r"200 to 400", "0.057", "0.067", "0.054"]],
            header=[r"$n$", r"$p_0 = 0.5$, uncorrected", r"$p_0 = 0.1$, uncorrected", r"$p_0 = 0.1$, corrected"],
            align=["l", "r", "r", "r"], size=th.SIZE_SMALL, col_gap=0.5,
        )
        tcap = note(r"Worst actual size of the one-sided normal test, nominal $0.05$.", width=None)
        col = VGroup(causes, tcap, tab).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Two things push the normal test's size above 5 percent. "
            "The first is discreteness. "
            "The event of 9 or more defectives really begins at 8.5, so a normal tail measured from 9 is too "
            "small. "
            "At n of 50 that accounts for most of the gap: the uncorrected p-value is 0.030, the corrected one "
            "0.0495, and the exact one 0.058. "
            "The second is skewness. "
            "With p nought of 0.1 the binomial's upper tail is longer than a normal tail, and the continuity "
            "correction does not fix that. "
            "The table separates the two. "
            "With a symmetric null proportion of a half, only discreteness acts, and the uncorrected test's "
            "worst size is still about 0.06. "
            "With p nought of 0.1 and no correction, both act, and the worst size reaches 0.081. "
            "Correct for discreteness, and skewness alone still leaves it near 0.055. "
            "Both errors fade only like one over root n."
        ) as t:
            t.wait_until("The first is discreteness")
            self.play(FadeIn(causes[0], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The second is skewness")
            self.play(FadeIn(causes[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("The table separates")
            self.play(FadeIn(tcap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*[r[0] for r in tab.cells[1:]])), run_time=0.8)
            t.wait_until("With a symmetric")
            self.play(FadeIn(VGroup(*[r[1] for r in tab.cells[1:]])), run_time=0.6)
            t.wait_until("With p nought of 0.1 and no")
            self.play(FadeIn(VGroup(*[r[2] for r in tab.cells[1:]])), run_time=0.6)
            t.wait_until("Correct for discreteness")
            self.play(FadeIn(VGroup(*[r[3] for r in tab.cells[1:]])), run_time=0.6)

    def null_or_estimated(self):
        self.slide("null-or-estimated", "Null or estimated standard error?",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        tab = kit.table(
            [["score", r"$\dfrac{\hat p - p_0}{\sqrt{p_0(1-p_0)/n}}$", "1.886", "0.030"],
             ["Wald", r"$\dfrac{\hat p - p_0}{\sqrt{\hat p(1-\hat p)/n}}$", "1.472", "0.070"],
             ["likelihood ratio", r"signed $\sqrt{2\log\Lambda}$", "1.717", "0.043"],
             ["exact", r"$P(X \ge 9)$", "", "0.058"]],
            header=["test", "statistic", "value", r"$p$"], align=["l", "l", "r", "r"], size=th.SIZE_SMALL,
            row_gap=0.3,
        )
        cap = note(r"Same data: $x = 9$ of $n = 50$, $H_0: p = 0.1$, one-sided.", width=None)
        point = kit.callout(
            "note",
            r"These are the large-sample trio. Chapter 19 builds them from the likelihood and gives Wilks' "
            r"theorem; chapter 16 inverts the score test to get the Wilson interval.",
            self.tier, title="Where they come from", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(cap, tab, point).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The normal test you have used so far divides by the standard error computed at the null value, "
            "p nought. "
            "That is called the score test. "
            "The Wald test divides by the standard error at the estimate, p̂, which is 0.18 here. "
            "Its z falls to 1.47 and its p-value rises to 0.070. "
            "A third option, the likelihood ratio test, lands in between at 0.043. "
            "All three agree as n grows, and all three are approximations to the exact 0.058. "
            "These three tests are the large-sample trio. "
            "Chapter 19 builds them from the likelihood and explains why they share a chi-square limit, and "
            "chapter 16 turns the score test into the Wilson interval."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("That is called the score")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.7)
            t.wait_until("The Wald test")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("A third option")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("All three agree")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.7)
            t.wait_until("These three tests")
            self.play(FadeIn(point, shift=UP * 0.1), run_time=0.8)

    def proportion_advice(self):
        self.slide("proportion-advice", "Choosing a test for a proportion",
                   book_section="s-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete")
        items = kit.bullets(
            [
                r"\textbf{Small $n$, or $p_0$ near 0 or 1:} use the exact binomial test. Its size never exceeds "
                r"$\alpha$, at the cost of some power.",
                r"\textbf{Large $n$:} the score $z$-test is usually adequate; the continuity correction moves it towards the "
                r"exact answer.",
                r"\textbf{Either way:} say which test you ran. Two honest analysts can disagree near $0.05$.",
                r"\textbf{Size exactly $\alpha$} needs a randomised test (postgraduate lecture); two proportions "
                r"and tables are chapter 20.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.4,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Here is the practical summary for a single proportion. "
            "With a small sample, or a null proportion near zero or one, use the exact binomial test. "
            "Its size never exceeds α, and the price is some lost power, because the actual size can be well "
            "below α. "
            "With a large sample, the score z-test is usually adequate, and the continuity correction moves it towards the "
            "exact answer. "
            "Either way, report which test you ran, because near 0.05 two honest analysts can reach different "
            "verdicts, as you saw. "
            "A test of size exactly α needs randomisation, which the postgraduate lecture covers, and "
            "comparisons of two proportions belong to chapter 20."
        ) as t:
            for i, cue in enumerate(["With a small sample", "With a large sample", "Either way", "A test of size"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    # Pooled against Welch -------------------------------------------------

    def pooled_assumes(self):
        self.slide("pooled-assumes", "What pooling assumes", book_section="s-the-t-test-one-mean-and-two")
        truth = kit.formula(r"\operatorname{Var}(\bar X_1 - \bar X_2) = \frac{\sigma_1^2}{n_1} + \frac{\sigma_2^2}{n_2}",
                            size=th.SIZE_MATH)
        tl = note("always true for independent samples", width=None)
        pooled = kit.formula(r"\text{pooled estimate: } s_p^2\left(\frac{1}{n_1} + \frac{1}{n_2}\right),\quad "
                             r"s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}", size=th.SIZE_MATH_SMALL)
        pl = note(r"right on average only when $\sigma_1 = \sigma_2$", width=None, color=th.BAD)
        welch = kit.formula(r"\text{Welch estimate: } \frac{s_1^2}{n_1} + \frac{s_2^2}{n_2}", size=th.SIZE_MATH_SMALL,
                            color=self.color)
        wl = note("estimates each variance separately", width=None, color=self.color)
        col = VGroup(VGroup(truth, tl).arrange(DOWN, buff=0.2), VGroup(pooled, pl).arrange(DOWN, buff=0.2),
                     VGroup(welch, wl).arrange(DOWN, buff=0.2)).arrange(DOWN, buff=0.6)
        self.place(col)
        with self.narrate(
            "The third audit compares two means. "
            "For independent samples, the variance of the difference in sample means is always σ₁² over n₁ "
            "plus σ₂² over n₂. "
            "The pooled t-test estimates it with one combined variance, s_p², times one over n₁ plus one over "
            "n₂. "
            "That estimate is right on average only if the two population variances are equal. "
            "Welch's test estimates each variance separately and adds them, which matches the true formula "
            "whatever the variances are. "
            "The question is how much the pooled test suffers when its assumption fails."
        ) as t:
            self.play(Write(truth), FadeIn(tl), run_time=1.2)
            t.wait_until("The pooled t-test")
            self.play(Write(pooled), run_time=1.4)
            t.wait_until("That estimate is right")
            self.play(FadeIn(pl), run_time=0.6)
            t.wait_until("Welch's test")
            self.play(Write(welch), FadeIn(wl), run_time=1.2)

    def pooled_se_wrong(self):
        self.slide("pooled-se-wrong", "A small noisy group, a large quiet one", book_section="s-breaking-each-assumption-on-purpose")
        d = kit.Derivation(
            [
                r"n_1 = 10,\ \sigma_1 = 4; \quad n_2 = 40,\ \sigma_2 = 1",
                r"\mathbb E[s_p^2] &= \frac{9 \cdot 16 + 39 \cdot 1}{48} = 3.81",
                r"\text{pooled SE} &\approx \sqrt{3.81\,(0.1 + 0.025)} = 0.69",
                r"\text{true SE} &= \sqrt{1.6 + 0.025} = 1.27",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.38,
        )
        scale = 3.2
        b1 = Rectangle(width=0.69 * scale, height=0.4, fill_color=th.BAD, fill_opacity=0.6, stroke_width=0)
        b2 = Rectangle(width=1.27 * scale, height=0.4, fill_color=self.color, fill_opacity=0.6, stroke_width=0)
        l1 = kit.label("pooled 0.69", size=th.SIZE_LABEL, color=th.BAD)
        l2 = kit.label("true 1.27", size=th.SIZE_LABEL, color=self.color)
        r1 = VGroup(b1, l1).arrange(RIGHT, buff=0.2)
        r2 = VGroup(b2, l2).arrange(RIGHT, buff=0.2)
        barsg = VGroup(r1, r2).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        for r in (r1, r2):
            r[1].next_to(r[0], RIGHT, buff=0.2)
        msg = note(r"The denominator is about half what it should be, so $|T|$ is inflated by about $1.85$.",
                   width=5.4, color=th.INK_2, size=th.SIZE_SMALL)
        right = VGroup(barsg, msg).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(d, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Take a design where it fails badly. "
            "Group one has 10 observations with standard deviation 4, and group two has 40 with standard "
            "deviation 1. "
            "The pooled variance weights each sample variance by its degrees of freedom, so the large quiet "
            "group dominates: on average it is 3.81. "
            "That makes the pooled standard error about 0.69. "
            "The true standard error is the square root of 1.6 plus 0.025, about 1.27. "
            "The pooled test divides by roughly half the right amount, so every t statistic it computes is "
            "inflated by a factor of about 1.85."
        ) as t:
            t.wait_until("Group one has")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("The pooled variance")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("That makes the pooled")
            self.play(d.show(2), GrowFromEdge(b1, LEFT), FadeIn(l1), run_time=1.0)
            t.wait_until("The true standard error")
            self.play(d.show(3), GrowFromEdge(b2, LEFT), FadeIn(l2), run_time=1.0)
            t.wait_until("The pooled test divides")
            self.play(FadeIn(msg), run_time=0.7)

    def _t_hist_slide(self, seed, s1, s2, title_tex, xr=6.0, ytop=0.5):
        ax = kit.axes([-xr, xr, 1], [0, ytop, 0.1], width=7.4, height=3.6, show_y_axis=False,
                      x_numbers=list(range(-int(xr) + 1, int(xr), 2 if xr > 4 else 1)), x_label="T")
        r = kit.rng(seed)
        x = r.normal(0, s1, (4000, 10))
        y = r.normal(0, s2, (4000, 40))
        T = stats.ttest_ind(x, y, axis=1).statistic
        c = stats.t.isf(0.025, 48)
        edges = np.linspace(-xr, xr, int(4 * xr) + 1)
        bars = hist(ax, T, edges, self.colors[1], opacity=0.35)
        ref = kit.density(ax, lambda v: stats.t.pdf(v, 48), color=th.INK_2, fill_opacity=0)
        cuts = VGroup(kit.vline(ax, c, ytop * 0.9, color=th.BAD), kit.vline(ax, -c, ytop * 0.9, color=th.BAD))
        share = float((np.abs(T) > c).mean())
        return ax, bars, ref, cuts, share

    def pooled_sim(self):
        self.slide("pooled-sim", "Simulate it: the pooled test cries wolf",
                   book_section="s-breaking-each-assumption-on-purpose")
        ax, bars, ref, cuts, share = self._t_hist_slide(1855, 4, 1, "")
        key = kit.legend([(r"t_{48}\text{ (what the test assumes)}", th.INK_2),
                          (r"\text{simulated pooled } T", self.colors[1])])
        key.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, bars, ref, cuts, key)
        tab = kit.table(
            [["pooled", r"29.4\%"], ["Welch", r"5.0\%"]],
            header=["test", "actual size"], align=["l", "r"], size=th.SIZE_BODY,
        )
        tcap = note(r"200{,}000 simulations, nominal $5\%$.", width=None)
        loc = note(rf"Here 4000: {100 * share:.1f}\% beyond $\pm t_{{48,0.025}}$.", width=None,
                   color=self.colors[1])
        right = VGroup(loc, tab, tcap).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        self.pooled_share = share
        with self.narrate(
            "Simulate it with the means equal, so the null is true. "
            "The pooled test assumes its statistic follows t with 48 degrees of freedom, the dark curve. "
            "The simulated statistics spread about twice as wide. "
            "The red lines mark the 5 percent cut-offs, and far more than 5 percent of the statistics land "
            "beyond them. "
            "In four thousand runs it is about 29 percent. "
            "With two hundred thousand runs, the pooled test rejects a true null 29.4 percent of the time. "
            "Welch's test, on the same data, rejects 5.0 percent of the time."
        ) as t:
            self.play(Create(ax), Create(ref.curve), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The simulated statistics")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), FadeIn(key[1]),
                      run_time=1.6)
            t.wait_until("The red lines")
            self.play(Create(cuts), run_time=0.7)
            t.wait_until("In four thousand")
            self.play(FadeIn(loc), run_time=0.6)
            t.wait_until("With two hundred")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(tcap), run_time=0.8)
            t.wait_until("Welch's test, on")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)

    def pooled_swap(self):
        self.slide("pooled-swap", "Swap the variances: the test goes quiet",
                   book_section="s-breaking-each-assumption-on-purpose")
        ax, bars, ref, cuts, share = self._t_hist_slide(1858, 1, 4, "", xr=4.0, ytop=0.8)
        key = kit.legend([(r"t_{48}", th.INK_2), (r"\text{simulated pooled } T", self.colors[1])])
        key.next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        plot = VGroup(ax, bars, ref, cuts, key)
        d = kit.Derivation(
            [
                r"n_1 = 10,\ \sigma_1 = 1; \quad n_2 = 40,\ \sigma_2 = 4",
                r"\text{pooled SE} &\approx 1.28",
                r"\text{true SE} &= 0.71",
                r"\text{actual size} &= 0.07\%",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.35,
        )
        msg = note("Not a safe error: the same shrinkage throws away power.", width=4.8, color=th.BAD,
                   size=th.SIZE_SMALL)
        right = VGroup(d, msg).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Now swap the spreads, so the large group is the noisy one. "
            "The pooled variance is dominated by the noisy group, and the pooled standard error, about 1.28, "
            "is far larger than the true 0.71. "
            "The statistics bunch tightly around zero, and almost none reach the cut-offs. "
            "The actual size is about seven in ten thousand. "
            "That may sound safe, but it is not. "
            "A test that divides by too large a standard error also misses real differences, so its power "
            "collapses along with its size."
        ) as t:
            self.play(d.show(0), Create(ax), Create(ref.curve), FadeIn(key[0]), run_time=1.0)
            t.wait_until("The pooled variance")
            self.play(d.show(1), run_time=0.8)
            self.play(d.show(2), run_time=0.8)
            t.wait_until("The statistics bunch")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.04), FadeIn(key[1]),
                      Create(cuts), run_time=1.6)
            t.wait_until("The actual size is")
            self.play(d.show(3), run_time=0.8)
            t.wait_until("A test that divides")
            self.play(FadeIn(msg), run_time=0.7)
        self.swap_share = share

    def equal_n(self):
        self.slide("equal-n", "Equal group sizes rescue the pooled test", book_section="s-breaking-each-assumption-on-purpose")
        d = kit.Derivation(
            [
                r"n_1 = n_2 = n: \quad s_p^2 &= \tfrac{1}{2}(s_1^2 + s_2^2)",
                r"s_p^2 \cdot \tfrac{2}{n} &= \frac{s_1^2}{n} + \frac{s_2^2}{n}",
            ],
            size=th.SIZE_MATH, buff=0.45,
        )
        same = note(r"The pooled and Welch statistics are identical; only the degrees of freedom differ "
                    r"($2n - 2$ against Welch's).", width=11.0, color=th.INK_2, size=th.SIZE_SMALL)
        tab = kit.table(
            [[r"$10, 10$", "4", r"6.0\%", r"5.0\%"], [r"$25, 25$", r"from $\tfrac14$ to 4", r"4.9\% to 5.5\%",
                                                       r"about 5\%"]],
            header=[r"$n_1, n_2$", r"$\sigma_1/\sigma_2$", "pooled size", "Welch size"], align=["l", "l", "r", "r"],
            size=th.SIZE_SMALL,
        )
        col = VGroup(d, same, tab).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "There is one design where the pooled test is nearly safe: equal group sizes. "
            "With n in each group, the pooled variance is the plain average of the two sample variances. "
            "Multiply by two over n, and you get exactly Welch's variance estimate. "
            "So the two statistics are identical, and only the reference distribution differs. "
            "With 10 per group and one standard deviation four times the other, the pooled test's size is "
            "about 6 percent. "
            "With 25 per group it stays between 4.9 and 5.5 percent across standard-deviation ratios from a "
            "quarter to four. "
            "Balanced designs buy robustness for free."
        ) as t:
            t.wait_until("With n in each")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("Multiply by two")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("So the two statistics")
            self.play(FadeIn(same), run_time=0.7)
            t.wait_until("With 10 per group")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=0.8)
            t.wait_until("With 25 per group")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)

    def size_map(self):
        self.slide("size-map", "Actual size against the variance ratio", book_section="s-breaking-each-assumption-on-purpose")
        ax = mk_axes([-2, 2, 1], [0, 0.3, 0.05], 8.4, 4.0, yn=[0, 0.05, 0.1, 0.2, 0.3], yfmt="{:.2f}",
                     y_label=r"\text{pooled-test size}")
        edge_axes(ax)
        ticks = VGroup()
        for l, txt in zip([-2, -1, 0, 1, 2], [r"\tfrac14", r"\tfrac12", "1", "2", "4"]):
            ticks.add(kit.math_label(txt, size=th.SIZE_LABEL - 2).next_to(ax.c2p(l, 0), DOWN, buff=0.16))
        ticks.add(kit.math_label(r"\sigma_1/\sigma_2", color=th.INK_3).next_to(ax.c2p(2, 0), DOWN, buff=0.7)
                  .align_to(ax.c2p(2, 0), RIGHT))
        aline = DashedLine(ax.c2p(-2, 0.05), ax.c2p(2, 0.05), color=th.INK_2, stroke_width=2)
        curves = VGroup()
        tags = VGroup()
        spots = {(10, 40): (1.55, UL), (25, 25): (-0.75, UP), (40, 10): (-1.55, UR)}
        for (k, vals), c in zip(SIZE_MAP.items(), [self.colors[0], self.colors[1], self.colors[3]]):
            pts = [ax.c2p(l, v) for l, v in zip(RATIO_L, vals)]
            curve = VMobject(color=c, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts)
            dots = VGroup(*[Dot(p, radius=0.06, color=c) for p in pts])
            curves.add(VGroup(curve, dots))
            x, direction = spots[k]
            y = float(np.interp(x, RATIO_L, vals))
            tag = kit.math_label(rf"n_1 = {k[0]},\ n_2 = {k[1]}", color=c)
            if k == (25, 25):
                tag.move_to(ax.c2p(0, 0.165))
            else:
                tag.next_to(ax.c2p(x, y), direction, buff=0.12)
            tags.add(tag)
        plot = VGroup(ax, ticks, aline, curves, tags)
        cap = note(r"Nominal $5\%$, two-sided; 50{,}000 simulations per point. Welch stays within $4.8\%$ to "
                   r"$5.2\%$ everywhere here.", width=11.5)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Here is the whole picture, as the ratio of standard deviations runs from a quarter to four. "
            "With balanced groups of 25, the size hugs 5 percent. "
            "With the small group noisier, the size climbs towards 30 percent. "
            "With the large group noisier, it sinks towards zero, and the test goes deaf. "
            "The danger lies in unequal sample sizes combined with unequal variances, which is common in "
            "observational data. "
            "Welch's test stays between 4.8 and 5.2 percent at every point on this plot."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), Create(aline), run_time=0.8)
            t.wait_until("With balanced groups")
            self.play(Create(curves[1]), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("With the small group")
            self.play(Create(curves[0]), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("With the large group")
            self.play(Create(curves[2]), FadeIn(tags[2]), run_time=1.0)
            t.wait_until("Welch's test stays")
            self.play(FadeIn(cap), run_time=0.6)

    def welch_df(self):
        self.slide("welch-df", "Welch's statistic and its degrees of freedom", book_section="s-the-t-test-one-mean-and-two")
        stat = kit.formula(r"T_W = \frac{\bar X_1 - \bar X_2}{\sqrt{s_1^2/n_1 + s_2^2/n_2}}", size=th.SIZE_MATH_SMALL)
        df = kit.formula(r"\nu = \frac{\left(s_1^2/n_1 + s_2^2/n_2\right)^2}{\dfrac{(s_1^2/n_1)^2}{n_1 - 1} + "
                         r"\dfrac{(s_2^2/n_2)^2}{n_2 - 1}}", size=th.SIZE_MATH_SMALL)
        why = note(r"Choose $\nu$ so that a scaled $\chi^2_\nu$ matches the mean and variance of the estimated "
                   r"variance (Satterthwaite).", width=6.0, color=th.INK_3, size=th.SIZE_SMALL)
        left = VGroup(stat, df, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ex = kit.Derivation(
            [
                r"s_1 = 4,\ n_1 = 10;\ s_2 = 1,\ n_2 = 40",
                r"\nu &= \frac{(1.6 + 0.025)^2}{1.6^2/9 + 0.025^2/39}",
                r"&= 9.28",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.35,
        )
        bound = note(r"Always $\min(n_1, n_2) - 1 \le \nu \le n_1 + n_2 - 2$.", width=None, color=self.color,
                     size=th.SIZE_SMALL)
        right = VGroup(ex, bound).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Welch's statistic divides by the unpooled standard error. "
            "Under the null it is not exactly t, because its denominator mixes two variance estimates. "
            "Satterthwaite's idea is to treat that denominator as if it were a scaled chi-square, and choose "
            "the degrees of freedom ν to match its mean and variance. "
            "That gives this formula. "
            "In the example, the noisy group of 10 dominates, and ν comes out at about 9.3, close to that "
            "group's 9 degrees of freedom. "
            "In general ν lies between the smaller group size minus one and the pooled degrees of freedom. "
            "The approximation is excellent in practice, as the size plot showed."
        ) as t:
            self.play(Write(stat), run_time=1.0)
            t.wait_until("Satterthwaite's idea")
            self.play(FadeIn(why), run_time=0.7)
            t.wait_until("That gives this")
            self.play(Write(df), run_time=1.4)
            t.wait_until("In the example")
            self.play(ex.show(0), run_time=0.7)
            self.play(ex.show(1), run_time=0.8)
            self.play(ex.show(2), run_time=0.7)
            t.wait_until("In general")
            self.play(FadeIn(bound), run_time=0.7)

    def welch_cost(self):
        self.slide("welch-cost", "Welch costs almost nothing", book_section="s-the-t-test-one-mean-and-two")
        ax = kit.axes([0, 1, 1], [0, 0.65, 0.1], width=5.6, height=3.4, show_y_axis=False)
        ax.x_axis.set_opacity(0)
        base = Line(ax.c2p(0, 0), ax.c2p(1, 0), color=th.INK_3, stroke_width=th.STROKE_AXIS)
        w = 0.28
        b1 = Rectangle(width=ax.c2p(w, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 0.562)[1] - ax.c2p(0, 0)[1],
                       fill_color=self.colors[1], fill_opacity=0.5, stroke_width=0)
        b1.move_to(ax.c2p(0.28, 0.281))
        b2 = Rectangle(width=ax.c2p(w, 0)[0] - ax.c2p(0, 0)[0], height=ax.c2p(0, 0.558)[1] - ax.c2p(0, 0)[1],
                       fill_color=self.color, fill_opacity=0.6, stroke_width=0)
        b2.move_to(ax.c2p(0.72, 0.279))
        l1 = kit.label("pooled 0.562", size=th.SIZE_LABEL, color=self.colors[1]).next_to(b1, UP, buff=0.12)
        l2 = kit.label("Welch 0.558", size=th.SIZE_LABEL, color=self.color).next_to(b2, UP, buff=0.12)
        cap = note(r"Power, equal variances, $n = 10$ per group, $\delta = \sigma$.", width=5.6)
        plot = VGroup(ax, base, b1, b2, l1, l2)
        left = VGroup(plot, cap).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        tab = kit.table(
            [["equal", "power 0.562", "power 0.558"], ["unequal", r"size up to 29\%", r"size 5\%"]],
            header=["variances", "pooled", "Welch"], align=["l", "r", "r"], size=th.SIZE_SMALL,
        )
        msg = kit.callout("result", r"Use Welch's test by default. Pool only when equal variances are known "
                          r"from design, not from a preliminary test.", self.tier, width=6.2, size=th.SIZE_SMALL)
        right = VGroup(tab, msg).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "What does Welch's test cost when the variances really are equal? "
            "Almost nothing. "
            "With 10 per group and a true difference of one standard deviation, the pooled test has power "
            "0.562 and Welch's test 0.558. "
            "Compare that with the downside of pooling when the variances differ: a size of up to 29 percent. "
            "This is cheap insurance against an expensive failure. "
            "So use Welch's test by default. "
            "And do not choose between them with a preliminary test of equal variances, because that two-stage "
            "procedure has its own, unpromised size."
        ) as t:
            self.play(Create(base), run_time=0.5)
            t.wait_until("With 10 per group")
            self.play(GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.8)
            self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), FadeIn(cap), run_time=0.8)
            t.wait_until("Compare that with")
            self.play(FadeIn(tab), run_time=0.9)
            t.wait_until("So use Welch's")
            self.play(FadeIn(msg, shift=UP * 0.1), run_time=0.8)

    # Robustness to shape -------------------------------------------------

    def shapes(self):
        self.slide("shapes", "Three populations, one t-test", book_section="s-breaking-each-assumption-on-purpose")
        ax = kit.axes([-3, 4, 1], [0, 1.0, 0.25], width=8.0, height=3.8, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4], x_label=r"(x - \mu)/\sigma")
        s3 = np.sqrt(3)
        nor = kit.density(ax, stats.norm.pdf, color=th.INK_3, fill_opacity=0.04)
        expo = kit.density(ax, lambda x: stats.expon.pdf(x + 1), x_range=[-0.999, 4], color=self.colors[1],
                           fill_opacity=0.08)
        heavy = kit.density(ax, lambda x: s3 * stats.t.pdf(x * s3, 3), color=self.color, fill_opacity=0.06)
        key = kit.legend([(r"\text{normal}", th.INK_3), (r"\text{exponential: skewed}", self.colors[1]),
                          (r"t_3\text{: heavy tails}", self.color)])
        key.move_to(ax.c2p(2.4, 0.75))
        plot = VGroup(ax, nor, expo, heavy, key)
        q = kit.formula(r"T = \frac{\bar X - \mu_0}{S/\sqrt n} \overset{?}{\sim} t_{n-1}", size=th.SIZE_MATH_SMALL)
        qs = note(r"Exact only for normal data. Every curve here has mean 0 and variance 1.", width=4.2,
                  size=th.SIZE_SMALL, color=th.INK_2)
        right = VGroup(q, qs).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "The fourth audit is the one-sample t-test on data that are not normal. "
            "The t distribution is exact only for normal data. "
            "Here are three populations, each scaled to mean zero and variance one. "
            "The normal. "
            "The exponential, which is strongly skewed to the right. "
            "And a t distribution with 3 degrees of freedom, which is symmetric but has heavy tails. "
            "The central limit theorem promises that the t-test works for all three when n is large. "
            "The audit asks how large, and what goes wrong before then."
        ) as t:
            self.play(Create(ax), Write(q), run_time=1.0)
            t.wait_until("Here are three")
            self.play(FadeIn(qs), run_time=0.6)
            t.wait_until("The normal.")
            self.play(Create(nor.curve), FadeIn(nor.area), FadeIn(key[0]), run_time=0.8)
            t.wait_until("The exponential")
            self.play(Create(expo.curve), FadeIn(expo.area), FadeIn(key[1]), run_time=0.8)
            t.wait_until("And a t distribution")
            self.play(Create(heavy.curve), FadeIn(heavy.area), FadeIn(key[2]), run_time=0.8)

    def skew_hist(self):
        self.slide("skew-hist", "Skewed data bend the t statistic", book_section="s-breaking-each-assumption-on-purpose")
        x = kit.rng(1856).exponential(1, (4000, 10))
        T = (x.mean(1) - 1) / (x.std(1, ddof=1) / np.sqrt(10))
        c = stats.t.isf(0.025, 9)
        lo, hi = float((T < -c).mean()), float((T > c).mean())
        ax = kit.axes([-7, 4, 1], [0, 0.45, 0.1], width=8.4, height=3.6, show_y_axis=False,
                      x_numbers=[-6, -4, -2, 0, 2, 4], x_label="T")
        edges = np.linspace(-7, 4, 45)
        bars = hist(ax, T, edges, self.colors[1], opacity=0.35)
        ref = kit.density(ax, lambda v: stats.t.pdf(v, 9), color=th.INK_2, fill_opacity=0)
        cuts = VGroup(kit.vline(ax, c, 0.42, color=th.BAD), kit.vline(ax, -c, 0.42, color=th.BAD))
        tl = note(rf"lower tail: {100 * lo:.1f}\%", color=th.BAD).move_to(ax.c2p(-5.0, 0.3))
        th_ = note(rf"upper tail: {100 * hi:.1f}\%", color=th.BAD).move_to(ax.c2p(3.0, 0.4))
        key = kit.legend([(r"t_9", th.INK_2), (r"\text{simulated } T", self.colors[1])]).move_to(ax.c2p(2.8, 0.22))
        plot = VGroup(ax, bars, ref, cuts, tl, th_, key)
        cap = note(r"Exponential data, $n = 10$, 4000 samples. Each tail should hold $2.5\%$. "
                   r"With 100{,}000 samples: $9.5\%$ and $0.43\%$.", width=11.5)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.3)
        self.place(col)
        self.skew_tails = (lo, hi)
        with self.narrate(
            "Draw samples of 10 from the exponential with the null true, and compute the t statistic each time. "
            "The dark curve is the t distribution the test assumes. "
            "The simulated statistics are lopsided: a long tail to the left, and a short one to the right. "
            "Each tail should hold 2.5 percent. "
            "In these four thousand samples the lower tail holds about 9.2 percent, almost four times too many. "
            "The upper tail holds less than half a percent. "
            "A hundred thousand samples give 9.5 and 0.43 percent. "
            "The two-sided size, about 10 percent, hides how wrong each one-sided test is."
        ) as t:
            self.play(Create(ax), Create(ref.curve), FadeIn(key[0]), run_time=0.8)
            t.wait_until("The simulated statistics")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), FadeIn(key[1]),
                      run_time=1.6)
            t.wait_until("Each tail should")
            self.play(Create(cuts), run_time=0.6)
            t.wait_until("In these four thousand")
            self.play(FadeIn(tl), run_time=0.6)
            t.wait_until("The upper tail")
            self.play(FadeIn(th_), run_time=0.6)
            t.wait_until("A hundred thousand")
            self.play(FadeIn(cap), run_time=0.6)

    def why_skew(self):
        self.slide("why-skew", "Why: the mean and the spread move together", book_section="s-breaking-each-assumption-on-purpose")
        x = kit.rng(1857).exponential(1, (300, 10))
        m, s = x.mean(1), x.std(1, ddof=1)
        rho = float(np.corrcoef(m, s)[0, 1])
        c = stats.t.isf(0.025, 9)
        ax = kit.axes([0, 2.6, 0.5], [0, 2.6, 0.5], width=5.0, height=4.4, x_numbers=[0, 0.5, 1, 1.5, 2, 2.5],
                      y_numbers=[0, 1, 2], decimals=1, x_label=r"\bar x", y_label="s")
        Tv = (m - 1) / (s / np.sqrt(10))
        keep = (m < 2.55) & (s < 2.55)
        rej = Tv < -c
        pts_in = kit.scatter(ax, m[keep & ~rej], s[keep & ~rej], color=th.INK_4, radius=0.04, opacity=0.7)
        pts_rej = kit.scatter(ax, m[keep & rej], s[keep & rej], color=th.BAD, radius=0.055, opacity=0.95)
        # Boundary T = -c: s = sqrt(10) (1 - xbar) / c, for xbar < 1.
        xb = 1 - 2.55 * c / np.sqrt(10)
        bound = Line(ax.c2p(max(xb, 0), np.sqrt(10) * (1 - max(xb, 0)) / c), ax.c2p(1, 0), color=th.BAD,
                     stroke_width=2.5)
        region = note(r"red: $T < -t_{9,0.025}$", color=th.BAD).next_to(ax.c2p(0.05, 2.35), RIGHT, buff=0.1)
        plot = VGroup(ax, pts_in, pts_rej, bound)
        items = kit.bullets(
            [rf"For exponential data $\bar X$ and $S$ are strongly correlated: here $r = {rho:.2f}$.",
             r"A low mean comes with a small $S$, so $T$ is driven far negative.",
             r"A high mean comes with a large $S$, so $T$ stays modest."],
            size=th.SIZE_SMALL, width=6.0, buff=0.4,
        )
        row = VGroup(VGroup(plot, region), items).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Why lopsided? "
            "Plot each sample's standard deviation against its mean. "
            "For normal data these two are independent. "
            "For exponential data they are strongly correlated: here the correlation is about 0.76. "
            "A sample that happens to miss the long right tail has a low mean and also a small standard "
            "deviation. "
            "Dividing a negative deviation by a small s drives T far below zero, into the red region. "
            "A sample that catches a large value has a high mean, but its standard deviation grows too, so T "
            "stays modest."
        ) as t:
            t.wait_until("Plot each sample")
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in pts_in], lag_ratio=0.01),
                      run_time=2.0)
            t.wait_until("For exponential data")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("A sample that happens")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Dividing a negative")
            self.play(Create(bound), FadeIn(region), LaggedStart(*[FadeIn(d, scale=0.5) for d in pts_rej],
                                                                 lag_ratio=0.05), run_time=1.2)
            t.wait_until("A sample that catches")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)

    def tails_vs_n(self):
        self.slide("tails-vs-n", "How fast the tails recover", book_section="s-breaking-each-assumption-on-purpose")
        ax = mk_axes([1, 3, 1], [0, 16, 2.5], 8.4, 4.0, yn=[0, 2.5, 5, 10, 15], y_label=r"\text{tail rate, \%}")
        ticks = VGroup()
        ticks.add(kit.math_label("n", color=th.INK_3).next_to(ax.c2p(3, 0), DOWN, buff=0.6)
                  .align_to(ax.c2p(3, 0), RIGHT))
        for n in [10, 20, 50, 100, 200, 500, 1000]:
            ticks.add(kit.math_label(str(n), size=th.SIZE_LABEL - 2).next_to(ax.c2p(np.log10(n), 0), DOWN, buff=0.16))
        aline = DashedLine(ax.c2p(1, 2.5), ax.c2p(3, 2.5), color=th.INK_2, stroke_width=2)
        lx = np.log10(TAIL_N)

        def curve(ys, color, dashed=False):
            pts = [ax.c2p(a, b) for a, b in zip(lx, ys)]
            c = VMobject(color=color, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts)
            if dashed:
                c = DashedVMobject(c, num_dashes=40)
            return VGroup(c, VGroup(*[Dot(p, radius=0.05, color=color) for p in pts]))

        e_lo, e_hi = curve(EXP_LO, self.colors[1]), curve(EXP_HI, self.colors[1], dashed=True)
        l_lo, l_hi = curve(LOG_LO, self.colors[3]), curve(LOG_HI, self.colors[3], dashed=True)
        key = kit.legend([(r"\text{exponential}", self.colors[1]), (r"\text{lognormal}", self.colors[3])])
        key.move_to(ax.c2p(2.55, 13))
        kl = note("solid: lower tail; dashed: upper tail", width=None).next_to(key, DOWN, buff=0.2)
        plot = VGroup(ax, ticks, aline, e_lo, e_hi, l_lo, l_hi, key, kl)
        cap = note(r"One-sample $t$-test, nominal $2.5\%$ per tail, 100{,}000 simulations per point. Logarithmic "
                   r"$n$ axis.", width=11.5)
        col = VGroup(plot, cap).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "Track each tail as n grows, on a logarithmic scale. "
            "For the exponential, the lower tail falls from 9.5 percent at n of 10 to 5.6 at 50 and 3.9 at 200. "
            "The upper tail climbs slowly from below half a percent. "
            "Even at a thousand observations the two tails are 3.1 and 2.0 percent. "
            "The lognormal is more skewed still. "
            "At n of 200 its lower tail is still above 6 percent. "
            "The pattern is the same in both: each tail's error shrinks roughly like the skewness over root n, "
            "so quadrupling the sample only halves the error."
        ) as t:
            self.play(Create(ax), FadeIn(ticks), Create(aline), run_time=0.8)
            t.wait_until("For the exponential")
            self.play(Create(e_lo), FadeIn(key[0]), run_time=1.6)
            t.wait_until("The upper tail climbs")
            self.play(Create(e_hi), FadeIn(kl), run_time=1.2)
            t.wait_until("The lognormal")
            self.play(Create(l_lo), Create(l_hi), FadeIn(key[1]), run_time=1.6)
            t.wait_until("The pattern is")
            self.play(FadeIn(cap), run_time=0.6)

    def heavy_tails(self):
        self.slide("heavy-tails", "Heavy tails: conservative, not liberal", book_section="s-breaking-each-assumption-on-purpose")
        r = kit.rng(1859)
        x = r.standard_t(3, (4000, 10))
        T = x.mean(1) / (x.std(1, ddof=1) / np.sqrt(10))
        c = stats.t.isf(0.025, 9)
        share = float((np.abs(T) > c).mean())
        self.heavy_share = share
        ax = kit.axes([-5, 5, 1], [0, 0.45, 0.1], width=7.0, height=3.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4], x_label="T")
        bars = hist(ax, T, np.linspace(-5, 5, 41), self.color, opacity=0.35)
        ref = kit.density(ax, lambda v: stats.t.pdf(v, 9), color=th.INK_2, fill_opacity=0)
        cuts = VGroup(kit.vline(ax, c, 0.4, color=th.BAD), kit.vline(ax, -c, 0.4, color=th.BAD))
        key = kit.legend([(r"t_9", th.INK_2), (r"\text{simulated } T", self.color)]).next_to(ax, UP, buff=0.12)
        key.align_to(ax, LEFT)
        plot = VGroup(ax, bars, ref, cuts, key)
        items = kit.bullets(
            [r"$t_3$ data, $n = 10$: each tail $2.1\%$, total $4.1\%$.",
             r"An outlier inflates $\bar X$ and $S$ together, so $T$ rarely gets extreme.",
             r"The size is safe. The cost is \textbf{power}: rank tests (chapter 24a) do far better here."],
            size=th.SIZE_SMALL, width=5.2, buff=0.4,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Heavy tails behave differently. "
            "With samples of 10 from the t distribution with 3 degrees of freedom, the statistic is symmetric "
            "and, if anything, a little too concentrated. "
            "Each tail holds about 2.1 percent, so the two-sided size is about 4.1 percent, below the promise. "
            "The reason is that one wild observation inflates the mean and the standard deviation together, "
            "and their ratio stays moderate. "
            "So heavy tails do not break the size. "
            "They break the power, because the mean is a poor summary of heavy-tailed data. "
            "Rank tests, in chapter 24a, keep their size and lose much less power here."
        ) as t:
            self.play(Create(ax), Create(ref.curve), FadeIn(key[0]), run_time=0.8)
            t.wait_until("With samples of 10")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.03), FadeIn(key[1]),
                      Create(cuts), run_time=1.6)
            t.wait_until("Each tail holds")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The reason is")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("They break the power")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)

    def large_enough(self):
        self.slide("large-enough", "When is n large enough?", book_section="s-breaking-each-assumption-on-purpose")
        tab = kit.table(
            [["normal", "0", r"2.5 / 2.5", "", "", ""],
             [r"$t_3$", "0", r"2.1 / 2.1", "", "", ""],
             ["exponential", "2", r"9.5 / 0.4", r"5.6 / 0.9", r"3.9 / 1.5", r"3.1 / 2.0"],
             ["lognormal", "6.2", r"15.9 / 0.1", r"9.7 / 0.3", r"6.2 / 0.7", r"4.2 / 1.4"]],
            header=["population", "skewness", r"$n = 10$", r"$n = 50$", r"$n = 200$", r"$n = 1000$"],
            align=["l", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL, col_gap=0.5,
        )
        cap = note(r"Lower / upper tail rates in percent; nominal $2.5$ each.", width=None)
        msg = kit.callout(
            "result",
            r"There is no universal $n = 30$. What matters is skewness: each tail's error is roughly "
            r"proportional to skewness$/\sqrt n$. Two-sided tests hide it because the tails partly cancel.",
            self.tier, title="Large enough depends on the shape", width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(cap, tab, msg).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Here are the numbers side by side. "
            "Normal data give 2.5 percent in each tail at any n. "
            "Heavy, symmetric tails give slightly less. "
            "The exponential, with skewness 2, needs hundreds of observations before both tails are within a "
            "percentage point of 2.5. "
            "The lognormal, with skewness about 6, is still far off at a thousand. "
            "So the familiar advice that n of 30 is enough is not a theorem. "
            "How large is large enough depends on the skewness, and on whether you run a one-sided test, "
            "where the error shows in full, or a two-sided test, where the tails partly cancel."
        ) as t:
            self.play(FadeIn(cap), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("Normal data give")
            self.play(FadeIn(VGroup(*tab.cells[1])), run_time=0.6)
            t.wait_until("Heavy, symmetric")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.6)
            t.wait_until("The exponential, with")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("The lognormal, with")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("So the familiar")
            self.play(FadeIn(msg, shift=UP * 0.1), run_time=0.8)

    def shape_advice(self):
        self.slide("shape-advice", "What to do with non-normal data", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Look at the shape}, not only at $n$. Strong skew plus a one-sided test is the danger zone.",
                r"\textbf{Transform} when the question allows: a $t$-test on $\log X$ tests the geometric mean, a "
                r"different hypothesis.",
                r"\textbf{Resample}: a bootstrap-$t$ or permutation test (chapter 24) corrects much of the skew error.",
                r"\textbf{Rank tests} (chapter 24a) for heavy tails, where the $t$-test is safe but weak.",
                r"\textbf{Audit your own design}: simulating a plausible population takes a few lines of code.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.35,
        )
        self.place(items, "top-left")
        with self.narrate(
            "What should you do about it? "
            "First, look at the shape of your data, not only at the sample size. "
            "Strong skew combined with a one-sided test is where the t-test misleads most. "
            "Second, transform when the scientific question allows it, but notice that a t-test on the "
            "logarithms tests the geometric mean, which is a different hypothesis. "
            "Third, resampling methods, in chapter 24, correct much of the skewness error. "
            "Fourth, for heavy tails, rank tests in chapter 24a recover the lost power. "
            "And fifth, audit your own design: simulating a plausible population takes a few lines of code."
        ) as t:
            for i, cue in enumerate(["First, look", "Second, transform", "Third, resampling", "Fourth, for heavy",
                                     "And fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)

    # Equivalence ---------------------------------------------------------

    def _ci_line(self, lo=-5, hi=5, length=11.0):
        line = NumberLine(x_range=[lo, hi, 1], length=length, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        nums = VGroup(*[kit.math_label(f"{v:g}", size=th.SIZE_LABEL - 2).next_to(line.n2p(v), DOWN, 0.18)
                        for v in range(lo, hi + 1)])
        return line, nums

    def absence(self):
        self.slide("absence", "Not significant is not evidence of no effect",
                   book_section="s-statistical-against-practical-significance")
        line, nums = self._ci_line()
        lo, hi = -2.54, 4.14
        band = Line(line.n2p(lo), line.n2p(hi), color=th.INK_3, stroke_width=10).shift(UP * 0.6)
        ends = VGroup(*[Line(line.n2p(v) + UP * 0.4, line.n2p(v) + UP * 0.8, color=th.INK_3, stroke_width=4)
                        for v in (lo, hi)])
        centre = Dot(line.n2p(0.8) + UP * 0.6, radius=0.1, color=th.INK)
        ctag = kit.math_label(r"\bar d = 0.8", color=th.INK).next_to(centre, UP, buff=0.3)
        zero = DashedLine(line.n2p(0) + DOWN * 0.1, line.n2p(0) + UP * 1.3, color=th.INK_4, stroke_width=2)
        marg = VGroup(*[DashedLine(line.n2p(v) + DOWN * 0.1, line.n2p(v) + UP * 1.3, color=self.color,
                                   stroke_width=2.5) for v in (-2.5, 2.5)])
        mtag = note(r"$\pm 2.5$ mmHg: differences too small to matter", color=self.color).next_to(
            line.n2p(0) + UP * 1.3, UP, buff=0.15)
        pic = VGroup(line, nums, band, ends, centre, ctag, zero, marg, mtag)
        cap = note(r"Home monitor minus clinic device, 8 people: mean $0.8$, $s = 4.0$, $t = 0.57$, $p = 0.59$. "
                   r"95\% interval $(-2.54,\ 4.14)$ mmHg.", width=12.0)
        msg = note(r"The interval contains 0, and it also contains differences of 4 mmHg. The data cannot tell "
                   r"them apart.", width=12.0, color=th.BAD, size=th.SIZE_SMALL)
        col = VGroup(cap, pic, msg).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "The fifth audit is about what a test does not say. "
            "A company wants to show that its home blood-pressure monitor agrees with a clinic device. "
            "Eight people are measured on both, and the mean difference is 0.8 millimetres of mercury, with "
            "standard deviation 4. "
            "The t-test of no difference gives a p-value of 0.59, nowhere near significant. "
            "It is tempting to announce that the devices agree. "
            "But look at the 95 percent interval: minus 2.54 to 4.14. "
            "Clinicians say differences within 2.5 do not matter. "
            "The interval contains zero, and it also contains differences of 4, which do matter. "
            "Failing to reject is not evidence of no effect."
        ) as t:
            t.wait_until("Eight people")
            self.play(FadeIn(cap), Create(line), FadeIn(nums), run_time=0.8)
            t.wait_until("The t-test of no")
            self.play(Create(zero), run_time=0.6)
            t.wait_until("But look at the 95")
            self.play(Create(band), FadeIn(ends), FadeIn(centre), FadeIn(ctag), run_time=1.0)
            t.wait_until("Clinicians say")
            self.play(Create(marg), FadeIn(mtag), run_time=0.8)
            t.wait_until("The interval contains zero")
            self.play(FadeIn(msg), run_time=0.7)

    def flip(self):
        self.slide("flip", "Flip the hypotheses", book_section="s-statistical-against-practical-significance")
        line, nums = self._ci_line()
        H = 0.9
        bad1 = Rectangle(width=line.n2p(-2.5)[0] - line.n2p(-5)[0], height=H, fill_color=th.BAD, fill_opacity=0.15,
                         stroke_width=0).move_to((line.n2p(-5) + line.n2p(-2.5)) / 2 + UP * (H / 2 + 0.05))
        bad2 = Rectangle(width=line.n2p(5)[0] - line.n2p(2.5)[0], height=H, fill_color=th.BAD, fill_opacity=0.15,
                         stroke_width=0).move_to((line.n2p(2.5) + line.n2p(5)) / 2 + UP * (H / 2 + 0.05))
        good = Rectangle(width=line.n2p(2.5)[0] - line.n2p(-2.5)[0], height=H, fill_color=th.GOOD, fill_opacity=0.15,
                         stroke_width=0).move_to(line.n2p(0) + UP * (H / 2 + 0.05))
        tb1 = kit.math_label(r"H_0", color=th.BAD).move_to(bad1)
        tb2 = kit.math_label(r"H_0", color=th.BAD).move_to(bad2)
        tg = kit.math_label(r"H_1", color=th.GOOD).move_to(good)
        pic = VGroup(line, nums, bad1, bad2, good, tb1, tb2, tg)
        f = kit.formula(r"H_0: |\mu| \ge \Delta \qquad \text{against} \qquad H_1: |\mu| < \Delta",
                        size=th.SIZE_MATH)
        notes = kit.bullets(
            [r"Rejecting $H_0$ now \textbf{is} evidence that the difference is negligible.",
             r"The margin $\Delta$ comes from subject knowledge, fixed before the data. Here $\Delta = 2.5$ mmHg."],
            size=th.SIZE_SMALL, width=12.0, buff=0.35,
        )
        col = VGroup(f, pic, notes).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The fix is to make the claim you want to support the alternative hypothesis. "
            "Choose a margin, capital delta, inside which differences do not matter. "
            "The null becomes: the true difference is at least Δ in size. "
            "The alternative becomes: it is smaller than Δ. "
            "Now rejecting the null is positive evidence that the devices agree within the margin, with the "
            "error rate controlled at α. "
            "The margin is a scientific decision, fixed in the protocol before any data, never tuned "
            "afterwards. "
            "Here it is 2.5 millimetres of mercury."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.6)
            t.wait_until("Choose a margin")
            self.play(FadeIn(good), run_time=0.6)
            t.wait_until("The null becomes")
            self.play(FadeIn(bad1), FadeIn(bad2), FadeIn(tb1), FadeIn(tb2), run_time=0.8)
            t.wait_until("The alternative becomes")
            self.play(FadeIn(tg), Write(f), run_time=1.2)
            t.wait_until("Now rejecting")
            self.play(FadeIn(notes[0], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("The margin is a scientific")
            self.play(FadeIn(notes[1], shift=RIGHT * 0.15), run_time=0.6)

    def tost_def(self):
        self.slide("tost-def", "Two one-sided tests", book_section="s-statistical-against-practical-significance")
        lower = kit.callout(
            "definition",
            kit.formula(r"H_{0L}: \mu \le -\Delta. \quad \text{Reject if } T_L = \frac{\bar x + \Delta}{s/\sqrt n} > "
                        r"t_{n-1,\alpha}", size=th.SIZE_MATH_SMALL),
            self.tier, title="Lower test: is the difference above $-\\Delta$?", width=12.4,
        )
        upper = kit.callout(
            "definition",
            kit.formula(r"H_{0U}: \mu \ge \Delta. \quad \text{Reject if } T_U = \frac{\bar x - \Delta}{s/\sqrt n} < "
                        r"-t_{n-1,\alpha}", size=th.SIZE_MATH_SMALL),
            self.tier, title="Upper test: is the difference below $\\Delta$?", width=12.4,
        )
        both = kit.callout(
            "result",
            r"Declare equivalence only if \textbf{both} reject. The TOST p-value is $\max(p_L, p_U)$.",
            self.tier, width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(lower, upper, both).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "The composite null has two pieces, so test each with an ordinary one-sided t-test. "
            "The lower test asks whether the difference is above minus Δ. "
            "Shift the mean by plus Δ and reject if the t statistic exceeds the one-sided critical value. "
            "The upper test asks whether the difference is below Δ, and rejects if its statistic falls below "
            "minus the same critical value. "
            "You declare equivalence only when both tests reject. "
            "This is the two one-sided tests procedure, or TOST. "
            "Its p-value is the larger of the two one-sided p-values."
        ) as t:
            t.wait_until("The lower test")
            self.play(FadeIn(lower, shift=UP * 0.1), run_time=0.8)
            t.wait_until("The upper test")
            self.play(FadeIn(upper, shift=UP * 0.1), run_time=0.8)
            t.wait_until("You declare")
            self.play(FadeIn(both, shift=UP * 0.1), run_time=0.8)

    def tost_ci(self):
        self.slide("tost-ci", "The same rule as a 90% interval", book_section="s-the-duality-with-confidence-intervals")
        d = kit.Derivation(
            [
                r"T_L > t_{n-1,\alpha} &\iff \bar x - t_{n-1,\alpha}\tfrac{s}{\sqrt n} > -\Delta",
                r"T_U < -t_{n-1,\alpha} &\iff \bar x + t_{n-1,\alpha}\tfrac{s}{\sqrt n} < \Delta",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4,
        )
        res = note(r"Both hold exactly when the $(1 - 2\alpha)$ interval $\bar x \pm t_{n-1,\alpha}\,s/\sqrt n$ "
                   r"lies inside $(-\Delta, \Delta)$. At $\alpha = 0.05$ that is the \textbf{90\%} interval.",
                   width=12.0, color=th.INK_2, size=th.SIZE_SMALL)
        line, nums = self._ci_line(length=10.0)
        marg = VGroup(*[DashedLine(line.n2p(v) + DOWN * 0.1, line.n2p(v) + UP * 1.0, color=self.color,
                                   stroke_width=2.5) for v in (-2.5, 2.5)])
        lo, hi = -0.27, 1.87
        band = Line(line.n2p(lo), line.n2p(hi), color=th.GOOD, stroke_width=10).shift(UP * 0.5)
        ends = VGroup(*[Line(line.n2p(v) + UP * 0.3, line.n2p(v) + UP * 0.7, color=th.GOOD, stroke_width=4)
                        for v in (lo, hi)])
        pic = VGroup(line, nums, marg, band, ends)
        col = VGroup(d, res, pic).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Rearrange each test. "
            "The lower test rejects exactly when the mean minus t times the standard error is above minus Δ. "
            "The upper test rejects exactly when the mean plus t times the standard error is below Δ. "
            "Together, they say that the interval, mean plus or minus t α times the standard error, sits "
            "entirely inside the margin. "
            "Because each test uses α in one tail, that interval has coverage one minus two α. "
            "At α of 5 percent it is the 90 percent interval, not the 95. "
            "So the picture is simple: draw the 90 percent interval, and check that it fits between the margins."
        ) as t:
            t.wait_until("The lower test rejects")
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The upper test rejects")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Together, they say")
            self.play(FadeIn(res), run_time=0.8)
            t.wait_until("So the picture")
            self.play(Create(line), FadeIn(nums), Create(marg), run_time=0.8)
            self.play(Create(band), FadeIn(ends), run_time=0.8)

    def tost_size(self):
        self.slide("tost-size", "Why two tests need no correction", book_section="s-statistical-against-practical-significance")
        n = 40
        mus = np.linspace(-4, 4, 81)
        pw = [tost_power(abs(m), n) for m in mus]
        ax = mk_axes([-4, 4, 1], [0, 1.05, 0.25], 6.8, 3.6, xn=[-4, -2, 0, 2, 4], yn=[0, 0.5, 1], yfmt="{:.1f}",
                     x_label=r"\mu\ (\text{mmHg})", y_label=r"P(\text{equivalent})")
        edge_axes(ax)
        curve = VMobject(color=self.color, stroke_width=th.STROKE_CURVE).set_points_smoothly(
            [ax.c2p(m, p) for m, p in zip(mus, pw)])
        aline = DashedLine(ax.c2p(-4, 0.05), ax.c2p(4, 0.05), color=th.BAD, stroke_width=2)
        marg = VGroup(*[DashedLine(ax.c2p(v, 0), ax.c2p(v, 1.0), color=th.INK_4, stroke_width=2) for v in (-2.5, 2.5)])
        dot = Dot(ax.c2p(2.5, tost_power(2.5, n)), radius=0.08, color=th.BAD)
        dtag = kit.math_label(r"0.05", color=th.BAD).next_to(dot, UR, buff=0.08)
        plot = VGroup(ax, marg, aline, curve, dot, dtag)
        d = kit.Derivation(
            [
                r"\text{At } \mu \ge \Delta:\ P(\text{both reject})",
                r"&\le P(\text{upper test rejects})",
                r"&\le \alpha",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.35,
        )
        why = note(r"An intersection--union test: you need every test to reject, so no multiplicity "
                   r"correction applies. $n = 40$, $\sigma = 4$, $\Delta = 2.5$.", width=5.0,
                   color=th.INK_3, size=th.SIZE_LABEL)
        right = VGroup(d, why).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Two tests at 5 percent each might sound like a multiple-testing problem. "
            "It is not, and the reason runs the opposite way from chapter 21. "
            "Suppose the true difference is Δ or more, so the null is true. "
            "To declare equivalence, both tests must reject, and that is no more likely than the upper test "
            "rejecting alone. "
            "The upper test has size α, so TOST has size at most α. "
            "Requiring every test to reject can only lower the error rate. "
            "Here is the probability of declaring equivalence with 40 pairs. "
            "It is high near zero, falls to 5 percent at the margins, and stays below it outside."
        ) as t:
            t.wait_until("Suppose the true")
            self.play(d.show(0), run_time=0.9)
            t.wait_until("To declare equivalence")
            self.play(d.show(1), run_time=0.9)
            t.wait_until("The upper test has")
            self.play(d.show(2), run_time=0.8)
            t.wait_until("Requiring every test")
            self.play(FadeIn(why), run_time=0.6)
            t.wait_until("Here is the probability")
            self.play(Create(ax), Create(aline), Create(marg), run_time=0.8)
            self.play(Create(curve), run_time=1.6)
            t.wait_until("It is high near zero")
            self.play(FadeIn(dot, scale=0.5), FadeIn(dtag), run_time=0.6)

    def four_outcomes(self):
        self.slide("four-outcomes", "Four ways an interval can fall", book_section="s-statistical-against-practical-significance")
        line, nums = self._ci_line(lo=-3, hi=6, length=8.4)
        cases = [
            ((2.4, 5.6), (2.65, 5.35), 4.0, "different, not equivalent"),
            ((0.6, 1.8), (0.7, 1.7), 1.2, "different, yet equivalent"),
            ((-2.54, 4.14), (-1.88, 3.48), 0.8, "inconclusive (8 pairs)"),
            ((-0.48, 2.08), (-0.27, 1.87), 0.8, "equivalent, not different (40 pairs)"),
        ]
        rows = VGroup()
        ys = [3.4, 2.5, 1.6, 0.7]
        colors = [th.BAD, th.GOOD, th.INK_3, th.GOOD]
        for (w95, w90, m, txt), y, c in zip(cases, ys, colors):
            thin = Line(line.n2p(w95[0]) + UP * y, line.n2p(w95[1]) + UP * y, color=c, stroke_width=2.5)
            thick = Line(line.n2p(w90[0]) + UP * y, line.n2p(w90[1]) + UP * y, color=c, stroke_width=10)
            dot = Dot(line.n2p(m) + UP * y, radius=0.08, color=th.INK)
            lab = kit.label(txt, size=th.SIZE_LABEL, color=c, font=th.SERIF)
            lab.next_to(line.n2p(6) + UP * y, RIGHT, buff=0.3)
            rows.add(VGroup(thin, thick, dot, lab))
        zero = DashedLine(line.n2p(0), line.n2p(0) + UP * 3.9, color=th.INK_4, stroke_width=2)
        marg = VGroup(*[DashedLine(line.n2p(v), line.n2p(v) + UP * 3.9, color=self.color, stroke_width=2.5)
                        for v in (-2.5, 2.5)])
        pic = VGroup(line, nums, zero, marg, rows)
        cap = note(r"Thick: 90\% interval (equivalence, against $\pm 2.5$). Thin: 95\% interval (difference, "
                   r"against 0). The top two are illustrative.", width=12.0)
        col = VGroup(pic, cap).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Put the two questions together, and an interval can fall four ways. "
            "The thick bar is the 90 percent interval for equivalence; the thin bar is the 95 percent "
            "interval for an ordinary test of zero. "
            "First, a large effect: different from zero and not equivalent. "
            "Second, a small effect measured very precisely: significantly different from zero, yet inside the "
            "margin, so practically equivalent. "
            "Third, the eight-person study: neither, because the interval is too wide to say anything. "
            "Fourth, the same mean from forty people: not significantly different, and equivalent. "
            "Only the fourth supports the claim the company wanted to make."
        ) as t:
            self.play(Create(line), FadeIn(nums), Create(zero), Create(marg), FadeIn(cap), run_time=1.0)
            for i, cue in enumerate(["First, a large", "Second, a small", "Third, the eight", "Fourth, the same"]):
                t.wait_until(cue)
                self.play(Create(rows[i][0]), Create(rows[i][1]), FadeIn(rows[i][2]), FadeIn(rows[i][3]),
                          run_time=0.8)

    def tost_worked(self):
        self.slide("tost-worked", "Worked example: 40 pairs", book_section="s-a-worked-example")
        d = kit.Derivation(
            [
                r"\bar d = 0.8,\ s = 4.0,\ n = 40:\ \ \text{SE} = 4.0/\sqrt{40} = 0.632",
                r"T_U &= (0.8 - 2.5)/0.632 = -2.69 < -1.685",
                r"T_L &= (0.8 + 2.5)/0.632 = 5.22 > 1.685",
                r"90\%\ \text{CI} &= (-0.27,\ 1.87) \subset (-2.5,\ 2.5)",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4,
        )
        crit = note(r"$t_{39,0.05} = 1.685$. TOST p-value $= \max(0.0053,\ <0.0001) = 0.0053$.", width=None,
                    color=th.INK_3)
        verdict = kit.callout(
            "result",
            r"Equivalent within $\pm 2.5$ mmHg at $\alpha = 0.05$. The ordinary test of zero gives $t = 1.26$, "
            r"$p = 0.21$: the two analyses answer different questions.",
            self.tier, width=12.4, size=th.SIZE_SMALL,
        )
        col = VGroup(d, crit, verdict).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Now the company runs a proper study with 40 people. "
            "The mean difference is again 0.8, with standard deviation 4, so the standard error is 0.632. "
            "The upper test's statistic is 0.8 minus 2.5, over 0.632, about minus 2.69, beyond the critical "
            "value of minus 1.685. "
            "The lower test's statistic is about 5.22, far beyond plus 1.685. "
            "Both reject, so the devices are equivalent within the margin. "
            "The TOST p-value is the larger of the two, about 0.005. "
            "Equivalently, the 90 percent interval, minus 0.27 to 1.87, sits inside minus 2.5 to 2.5. "
            "The ordinary test of zero still gives p of 0.21, and that is fine: it answers a different question."
        ) as t:
            self.play(d.show(0), run_time=1.0)
            t.wait_until("The upper test's")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("The lower test's")
            self.play(d.show(2), run_time=1.0)
            t.wait_until("The TOST p-value")
            self.play(FadeIn(crit), run_time=0.6)
            t.wait_until("Equivalently, the 90")
            self.play(d.show(3), run_time=1.0)
            t.wait_until("The ordinary test")
            self.play(FadeIn(verdict, shift=UP * 0.1), run_time=0.8)

    def tost_small(self):
        self.slide("tost-small", "The same estimate from 8 pairs", book_section="s-a-worked-example")
        tab = kit.table(
            [[r"$n$", "8", "40"],
             ["standard error", "1.414", "0.632"],
             [r"ordinary test of 0", r"$p = 0.59$", r"$p = 0.21$"],
             [r"90\% interval", r"$(-1.88,\ 3.48)$", r"$(-0.27,\ 1.87)$"],
             [r"TOST p-value", "0.134", "0.0053"],
             ["conclusion", "inconclusive", "equivalent"]],
            header=["", "small study", "proper study"], align=["l", "r", "r"], size=th.SIZE_SMALL, row_gap=0.28,
        )
        tab.cells[6][1].set_color(th.INK_3)
        tab.cells[6][2].set_color(th.GOOD)
        msg = note(r"Both studies have $\bar d = 0.8$ and $s = 4.0$. Neither ordinary test rejects; only one "
                   r"supports agreement.", width=11.5, color=self.color, size=th.SIZE_SMALL)
        col = VGroup(tab, msg).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Set the two studies side by side. "
            "They have the same mean difference and the same standard deviation. "
            "Neither ordinary test rejects zero. "
            "But with 8 people, the 90 percent interval runs from minus 1.9 to 3.5, past the upper margin. "
            "The upper one-sided test gives p of 0.134, so the TOST cannot claim equivalence. "
            "The small study is inconclusive. "
            "The large one supports agreement. "
            "An ordinary p-value cannot tell these two situations apart; an equivalence test can."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("Neither ordinary test")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("But with 8 people")
            self.play(FadeIn(VGroup(*tab.cells[4])), run_time=0.6)
            t.wait_until("The upper one-sided")
            self.play(FadeIn(VGroup(*tab.cells[5])), run_time=0.6)
            t.wait_until("The small study")
            self.play(FadeIn(VGroup(*tab.cells[6])), run_time=0.6)
            t.wait_until("An ordinary p-value")
            self.play(FadeIn(msg), run_time=0.6)

    def tost_power_slide(self):
        self.slide("tost-power", "Equivalence needs a larger sample", book_section="s-sample-size-for-a-required-power")
        mus = np.linspace(-4, 4, 65)
        ax = mk_axes([-4, 4, 1], [0, 1.05, 0.25], 7.0, 3.8, xn=[-4, -2, 0, 2, 4], yn=[0, 0.5, 1], yfmt="{:.1f}",
                     x_label=r"\mu\ (\text{mmHg})", y_label=r"P(\text{equivalent})")
        edge_axes(ax)
        curves = VGroup()
        tags = VGroup()
        for n, c, x in zip((10, 20, 40, 80), [th.INK_4, self.colors[1], self.color, self.colors[3]],
                           (0, 0, 0, 0)):
            pw = [tost_power(abs(m), n) for m in mus]
            curves.add(VMobject(color=c, stroke_width=th.STROKE_CURVE).set_points_smoothly(
                [ax.c2p(m, p) for m, p in zip(mus, pw)]))
        key = kit.legend([(r"n = 10", th.INK_4), (r"n = 20", self.colors[1]), (r"n = 40", self.color),
                          (r"n = 80", self.colors[3])])
        marg = VGroup(*[DashedLine(ax.c2p(v, 0), ax.c2p(v, 1.0), color=th.INK_4, stroke_width=2) for v in (-2.5, 2.5)])
        plot = VGroup(ax, marg, curves)
        tab = kit.table(
            [["10", "0.21"], ["20", "0.71"], ["40", "0.98"], ["80", "1.00"]],
            header=[r"$n$", r"power at $\mu = 0$"], align=["r", "r"], size=th.SIZE_SMALL,
        )
        tcap = note(r"$\sigma = 4$, $\Delta = 2.5$, $\alpha = 0.05$.", width=None)
        right = VGroup(key, tab, tcap).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Equivalence is harder to show than a difference, because the whole interval must fit inside the "
            "margin. "
            "Here is the probability of declaring equivalence for 10, 20, 40, and 80 pairs, with σ of 4. "
            "Even when the devices agree perfectly, 10 pairs succeed only about 21 percent of the time, and 20 "
            "pairs about 71 percent. "
            "Forty pairs reach 98 percent, and eighty pairs make it almost certain. "
            "So plan an equivalence study with its own power calculation at the start. "
            "An underpowered study that ends in an inconclusive interval has told you very little."
        ) as t:
            self.play(Create(ax), Create(marg), run_time=0.8)
            t.wait_until("Here is the probability")
            for i in range(4):
                self.play(Create(curves[i]), FadeIn(key[i]), run_time=0.7)
            t.wait_until("Even when the devices")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      FadeIn(VGroup(*tab.cells[2])), FadeIn(tcap), run_time=0.8)
            t.wait_until("Forty pairs reach")
            self.play(FadeIn(VGroup(*tab.cells[3])), FadeIn(VGroup(*tab.cells[4])), run_time=0.6)

    def non_inferiority(self):
        self.slide("non-inferiority", "Non-inferiority: one side, chosen in advance",
                   book_section="s-statistical-against-practical-significance")
        f = kit.formula(r"H_0: \mu \le -\Delta \qquad \text{against} \qquad H_1: \mu > -\Delta", size=th.SIZE_MATH)
        line, nums = self._ci_line(lo=-4, hi=4, length=10.0)
        m = DashedLine(line.n2p(-2.5) + DOWN * 0.1, line.n2p(-2.5) + UP * 1.1, color=th.BAD, stroke_width=2.5)
        mt = kit.math_label(r"-\Delta", color=th.BAD).next_to(m, UP, buff=0.1)
        lo = -1.6
        arrow = Arrow(line.n2p(lo) + UP * 0.5, line.n2p(4) + UP * 0.5, buff=0, color=th.GOOD, stroke_width=8,
                      max_tip_length_to_length_ratio=0.05)
        tick = Line(line.n2p(lo) + UP * 0.3, line.n2p(lo) + UP * 0.7, color=th.GOOD, stroke_width=4)
        tt = note("one-sided lower confidence bound", color=th.GOOD).next_to(line.n2p(lo) + UP * 0.7, UR, buff=0.1)
        pic = VGroup(line, nums, m, mt, arrow, tick, tt)
        items = kit.bullets(
            [r"A cheaper treatment need only be \textbf{not worse} by more than $\Delta$: one TOST half.",
             r"It is the legitimate one-sided test from earlier: direction and margin fixed in the protocol.",
             r"Regulators often run it at $2.5\%$, matching the lower end of a two-sided 95\% interval."],
            size=th.SIZE_SMALL, width=12.0, buff=0.35,
        )
        col = VGroup(f, pic, items).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Sometimes only one side matters. "
            "A cheaper or safer treatment does not need to match the standard one exactly. "
            "It only needs to be not worse by more than a margin. "
            "That is a non-inferiority test: one half of TOST, with the null that the new treatment is worse "
            "by at least Δ. "
            "You conclude non-inferiority when the one-sided lower confidence bound clears minus Δ. "
            "This is the legitimate one-sided test from the first audit: its direction and margin are fixed in "
            "the protocol before any data. "
            "Regulators often run it at 2.5 percent, matching the lower end of a two-sided 95 percent interval."
        ) as t:
            self.play(Create(line), FadeIn(nums), run_time=0.6)
            t.wait_until("That is a non-inferiority")
            self.play(Write(f), Create(m), FadeIn(mt), FadeIn(items[0], shift=RIGHT * 0.15), run_time=1.2)
            t.wait_until("You conclude non-inferiority")
            self.play(Create(tick), GrowArrow(arrow), FadeIn(tt), run_time=1.0)
            t.wait_until("This is the legitimate")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Regulators often")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)
