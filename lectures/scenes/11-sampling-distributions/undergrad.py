"""Chapter 11, undergraduate tier: deriving the four sampling distributions.

Teaches from content/chapters/11-sampling-distributions/undergrad.md.
Numbers (checked with scipy): worked example Z = 2.1 (two-sided p 0.036),
T = 2.1/1.15 = 1.826 (two-sided p 0.088 on 15 df), (n-1)s^2/sigma^2 =
19.84 (upper-tail p 0.178); t_{15, 0.025} = 2.131; P(|T| > 2) = 0.139 on
3 df and 0.055 on 30 df; P(|Z| > 2) = 0.046. For an exponential population
with n = 10, P((n-1)S^2/sigma^2 > chi^2_{9, 0.05}) is about 0.12 (4e5
simulated samples), not 0.05.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Sampling distributions, derived. If a statistic is computed from random data, "
                "what is the statistic's own distribution?"
            )
        )
        self.four_results()
        self.mean_by_mgf()
        self.mean_simulated()
        self.independence()
        self.chi_square_family()
        self.split_sum()
        self.lost_df()
        self.t_definition()
        self.t_tails()
        self.f_distribution()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"$\bar X \sim N(\mu, \sigma^2/n)$, by the MGF.",
                r"$(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, independent of $\bar X$.",
                r"$T = Z/\sqrt{V/\nu}$ gives $t_{n-1}$; $F$ is a ratio of chi-squares.",
                r"All of it needs a normal population.",
            ],
            narration=(
                "Here is what to keep. The MGF shows that x̄ is exactly normal, with variance σ² over n. "
                "Splitting a sum of squares shows that n minus 1 times S² over σ² is chi-square with n minus 1 "
                "degrees of freedom, independent of x̄. "
                "A normal over the root of an independent chi-square per degree of freedom gives t, "
                "and a ratio of two chi-squares gives F. "
                "Every step used a normal population. The next chapter asks why these results survive, "
                "approximately, when it is not."
            ),
            stepping_up=(
                "The postgraduate lecture replaces the MGF argument with Cochran's theorem, derives the t and "
                "F densities, and adds noncentral distributions for power."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def four_results(self):
        self.slide("four-results", "Four results, one assumption", book_section="s-what-you-already-know")
        setup = kit.prose(r"Take $X_1,\dots,X_n$ i.i.d. $N(\mu, \sigma^2)$.", size=th.SIZE_BODY, width=None)
        cards = VGroup()
        items = [
            ("Mean", r"\bar X \sim N\!\left(\mu, \tfrac{\sigma^2}{n}\right)"),
            ("Variance", r"\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}"),
            ("Mean, $\\sigma$ unknown", r"\frac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}"),
            ("Two variances", r"\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\,n_2-1}"),
        ]
        for i, (name, tex) in enumerate(items):
            body = kit.formula(tex, size=th.SIZE_MATH_SMALL)
            cards.add(kit.callout("result", body, self.tier, title=name, width=5.9))
        grid = VGroup(VGroup(cards[0], cards[1]).arrange(RIGHT, buff=0.4, aligned_edge=UP),
                      VGroup(cards[2], cards[3]).arrange(RIGHT, buff=0.4, aligned_edge=UP)).arrange(DOWN, buff=0.35)
        col = VGroup(setup, grid).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The school lecture stated four results without deriving any of them. "
            "This lecture derives all four, for exactly the case they were stated in: a sample of n independent "
            "draws from a normal population. "
            "The sample mean is normal. "
            "A scaled sample variance is chi-square. "
            "Replacing σ by S gives the t-distribution. "
            "And a ratio of two scaled variances gives F. "
            "The tools are moment generating functions, and one fact about independence."
        ) as t:
            t.wait_until("This lecture derives")
            self.play(FadeIn(setup), run_time=0.8)
            for card, cue in zip(cards, ["The sample mean is normal", "A scaled sample variance",
                                         "Replacing σ by S", "And a ratio"]):
                t.wait_until(cue)
                self.play(FadeIn(card, shift=UP * 0.1), run_time=0.7)

    def mean_by_mgf(self):
        self.slide("mean-by-mgf", "The sample mean, by moment generating functions",
                   book_section="s-the-exact-distribution-of-the-sample-mean")
        d = kit.Derivation(
            [
                r"M_{X_i}(t) &= \exp\!\left(\mu t + \tfrac{1}{2}\sigma^2 t^2\right)",
                r"M_{\sum X_i}(t) &= \prod_{i=1}^{n} M_{X_i}(t) = \exp\!\left(n\mu t + \tfrac{1}{2} n\sigma^2 t^2\right)",
                r"M_{\bar X}(t) &= M_{\sum X_i}\!\left(\tfrac{t}{n}\right) = \exp\!\left(\mu t + \tfrac{1}{2}\tfrac{\sigma^2}{n} t^2\right)",
                r"\bar X &\sim N\!\left(\mu, \tfrac{\sigma^2}{n}\right)",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.45,
        )
        notes = ["normal MGF", "independence: product", "scale by $1/n$", "MGF is unique"]
        tags = VGroup(*[kit.prose(n, size=th.SIZE_LABEL, color=self.color, width=None) for n in notes])
        self.place(d, "left")
        d.shift(RIGHT * 0.2)
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Start from the moment generating function of one normal observation: "
            "the exponential of μ t plus a half σ² t². "
            "Independence turns the MGF of the sum into a product of n identical factors, "
            "so the exponent is multiplied by n. "
            "The mean is the sum divided by n, and dividing a variable by n divides the argument of its MGF by n. "
            "That leaves μ t plus a half σ² over n t². "
            "This is the MGF of a normal with mean μ and variance σ² over n. "
            "An MGF that exists near zero determines its distribution, so x̄ has exactly that distribution."
        ) as t:
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Independence turns")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.2)
            t.wait_until("The mean is the sum")
            self.play(d.show(2), FadeIn(tags[2]), run_time=1.2)
            t.wait_until("This is the MGF")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.2)
            t.wait_until("An MGF that exists")
            self.play(Circumscribe(d.lines[3], color=self.color, buff=0.12), run_time=1.2)

    def mean_simulated(self):
        self.slide("mean-simulated", "What the result predicts", book_section="s-the-exact-distribution-of-the-sample-mean")
        mu, sigma, n = 100, 4, 16
        top = kit.axes([88, 112, 4], [0, 0.11, 0.05], width=11.5, height=1.6, show_y_axis=False,
                       x_numbers=[88, 92, 96, 100, 104, 108, 112])
        bottom = kit.axes([88, 112, 4], [0, 0.45, 0.1], width=11.5, height=2.0, show_y_axis=False,
                          x_numbers=[88, 92, 96, 100, 104, 108, 112])
        group = VGroup(top, bottom).arrange(DOWN, buff=0.75)
        self.place(group)
        group.shift(DOWN * 0.15)
        pop = kit.density(top, lambda x: stats.norm.pdf(x, mu, sigma), color=self.colors[1])
        lab1 = kit.math_label(r"X_i \sim N(100,\ 4^2)", size=th.SIZE_LABEL, color=self.colors[1])
        lab1.next_to(top, UP, buff=0.02).align_to(top, LEFT)
        lab2 = kit.math_label(r"\bar X \text{ from } n = 16", size=th.SIZE_LABEL, color=self.color)
        lab2.next_to(bottom, UP, buff=0.02).align_to(bottom, LEFT)
        pred = kit.math_label(r"N(100,\ 1^2)", size=th.SIZE_LABEL, color=self.color)
        pred.move_to(bottom.c2p(104.6, 0.3))
        demo = kit.RepeatedSampling(self, top, bottom, kit.rng(1102), draw=lambda r: r.normal(mu, sigma, n),
                                    statistic=np.mean, bin_width=0.5, color=self.color,
                                    sample_color=self.colors[1])
        with self.narrate(
            "Here is the prediction tested. "
            "The population is normal with mean 100 and standard deviation 4, and each sample has 16 observations. "
            "The result says x̄ is normal, centred on 100, with standard deviation 4 over root 16, which is 1. "
            "Draw samples, record each mean, and repeat thousands of times. "
            "The histogram of means settles onto exactly that curve."
        ) as t:
            self.play(Create(top), FadeIn(pop), FadeIn(lab1), Create(bottom), FadeIn(lab2), run_time=1.2)
            t.wait_until("Draw samples")
            demo.one(run_time=2.0)
            for _ in range(4):
                demo.one(run_time=0.8)
            demo.many(4000, edges=np.arange(96, 104.01, 0.5), run_time=1.6)
            t.wait_until("The histogram of means")
            curve = kit.density(bottom, lambda x: stats.norm.pdf(x, mu, 1), x_range=[95.5, 104.5],
                                color=self.color, fill_opacity=0)
            self.play(Create(curve.curve), FadeIn(pred), run_time=1.2)

    def independence(self):
        self.slide("independence", "Why the mean and the variance are independent",
                   book_section="s-independence-of-the-sample-mean-and-the-sample-variance")
        origin = np.array([-3.6, -2.0, 0])
        u = np.array([1, 1, 0]) / np.sqrt(2)  # the direction (1, ..., 1)
        w = np.array([-1, 1, 0]) / np.sqrt(2)  # the hyperplane sum v_i = 0
        one_line = Line(origin - 0.6 * u, origin + 5.2 * u, color=self.color, stroke_width=3)
        plane = Line(origin - 2.4 * w, origin + 2.4 * w, color=self.colors[1], stroke_width=3)
        x_point = origin + 3.4 * u + 1.9 * w
        proj = origin + 3.4 * u
        vec = Arrow(origin, x_point, buff=0, color=th.INK, stroke_width=5, max_tip_length_to_length_ratio=0.08)
        along = Arrow(origin, proj, buff=0, color=self.color, stroke_width=6, max_tip_length_to_length_ratio=0.1)
        dev = Arrow(proj, x_point, buff=0, color=self.colors[1], stroke_width=6, max_tip_length_to_length_ratio=0.15)
        corner = RightAngle(Line(proj, origin), Line(proj, x_point), length=0.25, color=th.INK_3, quadrant=(1, 1))
        l_vec = kit.math_label(r"\mathbf{X}", size=th.SIZE_BODY, color=th.INK).next_to(x_point, UP, buff=0.1)
        l_along = kit.math_label(r"\bar X\,(1,\dots,1)", size=th.SIZE_LABEL, color=self.color)
        l_along.next_to(origin + 2.0 * u, DR, buff=0.12)
        l_dev = kit.math_label(r"(X_i - \bar X)_i", size=th.SIZE_LABEL, color=self.colors[1])
        l_dev.move_to(proj + 1.3 * w + 0.95 * u)
        l_one = kit.prose(r"direction $(1,\dots,1)$", size=th.SIZE_LABEL, color=self.color, width=None)
        l_one.next_to(origin + 4.8 * u, DR, buff=0.05)
        l_plane = kit.prose(r"hyperplane $\sum_i v_i = 0$", size=th.SIZE_LABEL, color=self.colors[1], width=None)
        l_plane.next_to(origin + 2.4 * w, UP, buff=0.1)
        picture = VGroup(one_line, plane, vec, along, dev, corner, l_vec, l_along, l_dev, l_one, l_plane)
        text = kit.bullets(
            [
                r"$\bar X$ depends only on the part of $\mathbf{X}$ along $(1,\dots,1)$.",
                r"$S^2$ depends only on the deviations, which lie in the orthogonal hyperplane.",
                r"For a normal sample, coordinates along orthogonal directions are independent.",
            ],
            size=th.SIZE_SMALL,
            width=5.6,
        )
        row = VGroup(picture, text).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "The school lecture used one fact without comment: for a normal population, x̄ and S² are "
            "independent. "
            "Here is the geometric reason. "
            "Write the sample as a vector in n dimensions. "
            "The mean is built from its component along the direction one, one, and so on. "
            "The deviations from the mean always sum to zero, so they lie in the hyperplane at right angles "
            "to that direction. "
            "S² is built only from those deviations. "
            "For a normal sample, coordinates along orthogonal directions are independent, "
            "so anything built from the deviations is independent of x̄. "
            "The postgraduate tier makes this precise as Cochran's theorem."
        ) as t:
            t.wait_until("Write the sample")
            self.play(GrowArrow(vec), FadeIn(l_vec), run_time=1.0)
            t.wait_until("The mean is built")
            self.play(Create(one_line), FadeIn(l_one), GrowArrow(along), FadeIn(l_along), FadeIn(text[0]),
                      run_time=1.4)
            t.wait_until("The deviations from")
            self.play(Create(plane), FadeIn(l_plane), GrowArrow(dev), FadeIn(l_dev), Create(corner), run_time=1.4)
            t.wait_until("S² is built")
            self.play(FadeIn(text[1]), run_time=0.7)
            t.wait_until("For a normal sample")
            self.play(FadeIn(text[2]), run_time=0.7)

    def chi_square_family(self):
        self.slide("chi-square", "Squared normals make a chi-square",
                   book_section="s-from-a-sum-of-squares-to-the-chi-square-distribution")
        f = kit.formula(r"Z_1^2 + Z_2^2 + \dots + Z_k^2 \sim \chi^2_k")
        sub = kit.prose(r"$Z_i$ independent $N(0,1)$. \quad Mean $k$, variance $2k$.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=None)
        mgf = kit.formula(r"M_{\chi^2_k}(t) = (1 - 2t)^{-k/2}, \quad t < \tfrac12", size=th.SIZE_MATH_SMALL,
                          color=self.color)
        ax = kit.axes([0, 20, 2], [0, 0.5, 0.1], width=10.5, height=3.0, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20])
        ks = [1, 3, 5, 8]
        curves = VGroup()
        tags = VGroup()
        spots = {1: ((0.8, 0.45), RIGHT), 3: ((1.6, 0.235), UR), 5: ((3.3, 0.155), UR), 8: ((6.5, 0.107), UR)}
        for k in ks:
            lo = 0.05 if k == 1 else 0.001
            c = ax.plot(lambda x, k=k: min(stats.chi2.pdf(x, k), 0.5), x_range=[lo, 20, 0.02],
                        color=self.color, stroke_width=th.STROKE_CURVE)
            curves.add(c)
            (px, py), side = spots[k]
            tag = kit.math_label(rf"k = {k}", size=th.SIZE_LABEL - 2, color=self.color)
            tag.next_to(ax.c2p(px, py), side, buff=0.1)
            tags.add(tag)
        top = VGroup(f, sub, mgf).arrange(DOWN, buff=0.28)
        col = VGroup(top, VGroup(ax, curves, tags)).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "The chi-square distribution with k degrees of freedom is, by definition, the distribution of a sum "
            "of k squared independent standard normals. "
            "With one square it piles up near zero. "
            "Add more squares and it spreads out and moves right: its mean is k and its variance is 2k. "
            "Its MGF is one minus 2t, raised to the power minus k over 2, for t below a half. "
            "That MGF is all the next step needs."
        ) as t:
            self.play(Write(f), run_time=1.2)
            self.play(FadeIn(sub), Create(ax), run_time=0.8)
            t.wait_until("With one square")
            self.play(Create(curves[0]), FadeIn(tags[0]), run_time=0.8)
            t.wait_until("Add more squares")
            for i in range(1, len(ks)):
                self.play(curves[i - 1].animate.set_stroke(color=th.INK_4, width=2.5),
                          tags[i - 1].animate.set_color(th.INK_4),
                          Create(curves[i]), FadeIn(tags[i]), run_time=0.9)
            t.wait_until("Its MGF")
            self.play(FadeIn(mgf, shift=UP * 0.1), run_time=0.8)

    def split_sum(self):
        self.slide("split-sum", "Splitting the sum of squares",
                   book_section="s-from-a-sum-of-squares-to-the-chi-square-distribution")
        ident = kit.formula(
            r"\sum_{i=1}^{n} (X_i - \mu)^2 = \sum_{i=1}^{n} (X_i - \bar X)^2 + n(\bar X - \mu)^2",
            size=th.SIZE_MATH_SMALL,
        )
        split = kit.formula(
            r"\underbrace{\sum_{i=1}^{n} Z_i^2}_{\chi^2_n}", r"=",
            r"\underbrace{\frac{(n-1)S^2}{\sigma^2}}_{U}", r"+",
            r"\underbrace{\left(\frac{\bar X - \mu}{\sigma/\sqrt n}\right)^2}_{\chi^2_1}",
            size=th.SIZE_MATH_SMALL,
        )
        split[2].set_color(self.color)
        mgf = kit.Derivation(
            [
                r"(1-2t)^{-n/2} &= M_U(t)\,(1-2t)^{-1/2}",
                r"M_U(t) &= (1-2t)^{-(n-1)/2}",
                r"\frac{(n-1)S^2}{\sigma^2} &\sim \chi^2_{n-1}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        why = kit.prose(r"The two right-hand pieces are independent, because $\bar X$ and $S^2$ are, so their MGFs "
                        r"multiply.", size=th.SIZE_LABEL, color=th.INK_3, width=5.0)
        lower = VGroup(mgf, why).arrange(RIGHT, buff=0.6)
        col = VGroup(ident, split, lower).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "Now the sample variance. "
            "Add and subtract x̄ inside each squared deviation from μ, and the cross term vanishes, "
            "leaving this identity. "
            "Divide through by σ². "
            "The left side is a sum of n squared standard normals, so it is chi-square with n degrees of freedom. "
            "The last term is one squared standard normal: chi-square with one. "
            "Call the middle term U. "
            "U depends only on S², and S² is independent of x̄, so the MGFs on the right multiply. "
            "Solve for the MGF of U: it is one minus 2t to the minus n minus 1 over 2. "
            "So n minus 1 times S² over σ² is chi-square with n minus 1 degrees of freedom."
        ) as t:
            t.wait_until("Add and subtract")
            self.play(Write(ident), run_time=1.6)
            t.wait_until("Divide through")
            self.play(FadeIn(split[0:2]), run_time=1.0)
            t.wait_until("The last term")
            self.play(FadeIn(split[3:]), run_time=1.0)
            t.wait_until("Call the middle")
            self.play(FadeIn(split[2]), run_time=0.8)
            t.wait_until("U depends only")
            self.play(mgf.show(0), FadeIn(why), run_time=1.0)
            t.wait_until("Solve for the MGF")
            self.play(mgf.show(1), run_time=1.0)
            t.wait_until("So n minus 1")
            self.play(mgf.show(2), run_time=1.0)

    def lost_df(self):
        self.slide("lost-degree", "Where the lost degree of freedom goes",
                   book_section="s-from-a-sum-of-squares-to-the-chi-square-distribution")
        n = 5
        r = kit.rng(1103)
        x = r.normal(0, 1, size=(20000, n))
        q = (n - 1) * x.var(axis=1, ddof=1)
        edges = np.arange(0, 20.01, 0.5)
        counts, _ = np.histogram(q, bins=edges)
        ax = kit.axes([0, 20, 2], [0, 0.2, 0.05], width=8.0, height=3.6, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16, 20], x_label=r"(n-1)S^2/\sigma^2")
        hist = kit.bars(ax, edges, counts / (len(q) * 0.5), color=self.color, fill_opacity=0.3)
        right = kit.density(ax, lambda v: stats.chi2.pdf(v, n - 1), x_range=[0.01, 20], color=self.color,
                            fill_opacity=0)
        wrong = kit.density(ax, lambda v: stats.chi2.pdf(v, n), x_range=[0.01, 20], color=self.colors[1],
                            fill_opacity=0)
        key = kit.legend([(r"\chi^2_4", self.color), (r"\chi^2_5", self.colors[1])])
        key.move_to(ax.c2p(16, 0.15))
        plot = VGroup(ax, hist, right, wrong, key)
        con = kit.formula(r"\sum_{i=1}^{n} (X_i - \bar X) = 0", size=th.SIZE_MATH_SMALL)
        txt = kit.prose(
            r"Using $\bar X$ in place of $\mu$ imposes this one linear constraint on the $n$ deviations, "
            r"so only $n-1$ of them are free.",
            size=th.SIZE_SMALL, color=th.INK_2, width=4.4,
        )
        sim = kit.prose(rf"20{{,}}000 samples of $n = {n}$: mean {q.mean():.2f}.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=4.4)
        side = VGroup(con, txt, sim).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Where did the missing degree of freedom go? "
            "The deviations from x̄ always sum to zero. "
            "Using x̄ in place of the unknown μ imposes that one linear constraint, so only n minus 1 of the "
            "deviations are free. "
            "A simulation makes the difference visible. "
            "Twenty thousand normal samples of size 5 give this histogram. "
            "It matches chi-square with 4 degrees of freedom, not 5, and its average is close to 4."
        ) as t:
            t.wait_until("The deviations from")
            self.play(Write(con), run_time=1.0)
            t.wait_until("Using x̄")
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("Twenty thousand")
            self.play(Create(ax), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            t.wait_until("It matches")
            self.play(Create(right.curve), Create(wrong.curve), FadeIn(key), FadeIn(sim), run_time=1.4)

    def t_definition(self):
        self.slide("t-definition", "Building the t-distribution", book_section="s-the-t-distribution")
        defn = kit.callout(
            "definition",
            kit.formula(r"T = \frac{Z}{\sqrt{V/\nu}}, \qquad Z \sim N(0,1),\ \ V \sim \chi^2_\nu \text{ independent}",
                        size=th.SIZE_MATH_SMALL),
            self.tier,
            title=r"The t-distribution with $\nu$ degrees of freedom",
            width=11.5,
        )
        build = kit.formula(
            r"\frac{\bar X - \mu}{S/\sqrt n}", r"=",
            r"\frac{\;\dfrac{\bar X - \mu}{\sigma/\sqrt n}\;}{\sqrt{\dfrac{(n-1)S^2/\sigma^2}{n-1}}}",
            size=th.SIZE_MATH_SMALL,
        )
        num_note = kit.math_label(r"Z \sim N(0,1)", size=th.SIZE_LABEL, color=self.color)
        den_note = kit.math_label(r"V \sim \chi^2_{n-1}\ \text{over}\ n - 1", size=th.SIZE_LABEL,
                                  color=self.colors[1])
        frac = build[2]
        num_note.next_to(frac, RIGHT, buff=0.6).align_to(frac, UP).shift(DOWN * 0.2)
        den_note.next_to(frac, RIGHT, buff=0.6).align_to(frac, DOWN).shift(UP * 0.2)
        concl = kit.prose(r"Independent, because $\bar X$ and $S^2$ are. So $T \sim t_{n-1}$.",
                          size=th.SIZE_BODY, color=th.INK, width=None)
        eq = VGroup(build, num_note, den_note)
        col = VGroup(defn, eq, concl).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "In practice σ is unknown, and replacing it by S no longer gives a normal statistic. "
            "Define the t-distribution with ν degrees of freedom as a standard normal divided by the square root "
            "of an independent chi-square over its degrees of freedom. "
            "Now rewrite the statistic by dividing top and bottom by σ over root n. "
            "The numerator is exactly Z. "
            "Under the root sits the chi-square with n minus 1 degrees of freedom, divided by n minus 1. "
            "The two are independent, because x̄ and S² are. "
            "So T has the t-distribution with n minus 1 degrees of freedom."
        ) as t:
            t.wait_until("Define the t")
            self.play(FadeIn(defn, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Now rewrite")
            self.play(Write(build), run_time=1.6)
            t.wait_until("The numerator")
            self.play(FadeIn(num_note), run_time=0.6)
            t.wait_until("Under the root")
            self.play(FadeIn(den_note), run_time=0.6)
            t.wait_until("The two are independent")
            self.play(FadeIn(concl), run_time=0.8)

    def t_tails(self):
        self.slide("t-tails", "Heavy tails, and the normal limit", book_section="s-the-t-distribution")
        ax = kit.axes([-5, 5, 1], [0, 0.42, 0.1], width=8.2, height=3.6, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        normal = kit.density(ax, stats.norm.pdf, color=th.INK_4, fill_opacity=0)
        nu = ValueTracker(1)

        def curve():
            return kit.density(ax, lambda x: stats.t.pdf(x, nu.get_value()), color=self.color, fill_opacity=0.12)

        live = always_redraw(curve)
        nu_label = always_redraw(lambda: kit.math_label(rf"\nu = {int(round(nu.get_value()))}", size=th.SIZE_BODY,
                                                        color=self.color).move_to(ax.c2p(3.4, 0.34)))
        key = kit.legend([(r"N(0,1)", th.INK_4), (r"t_\nu", self.color)])
        key.move_to(ax.c2p(-3.4, 0.34))
        rows = [[r"$t_3$", "$0.139$"], [r"$t_{30}$", "$0.055$"], [r"$N(0,1)$", "$0.046$"]]
        tab = kit.table(rows, header=["", r"$P(|T| > 2)$"], align=["l", "r"])
        why = kit.prose(r"As $\nu \to \infty$, $V/\nu \xrightarrow{p} 1$ by the law of large numbers, so "
                        r"$t_\nu \xrightarrow{d} N(0,1)$.", size=th.SIZE_SMALL, color=th.INK_2, width=4.3)
        side = VGroup(tab, why).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(VGroup(ax, normal, key), side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Because T divides a normal by an independent, fluctuating quantity, it takes extreme values more "
            "often than Z. "
            "When the denominator happens to be small, T is large. "
            "With few degrees of freedom the tails are heavy: for 3 degrees of freedom, T lands more than 2 from "
            "zero about 14 percent of the time. "
            "As ν grows, V over ν is an average of ν independent chi-square ones, so it converges to 1 by the "
            "law of large numbers. "
            "Dividing Z by something that converges to 1 sends t towards the standard normal."
        ) as t:
            self.play(Create(ax), Create(normal.curve), FadeIn(key), run_time=1.0)
            self.add(live, nu_label)
            self.play(FadeIn(live), run_time=0.6)
            t.wait_until("With few degrees")
            self.play(nu.animate.set_value(3), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])),
                      FadeIn(VGroup(*tab.cells[1])), run_time=1.2)
            t.wait_until("As ν grows")
            self.play(nu.animate.set_value(30), run_time=3.0, rate_func=smooth)
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(VGroup(*tab.cells[3])), run_time=0.6)
            t.wait_until("Dividing Z")
            self.play(FadeIn(why), run_time=0.8)

    def f_distribution(self):
        self.slide("f-distribution", "The F-distribution, and t squared",
                   book_section="s-the-f-distribution-and-its-link-to-t")
        defn = kit.formula(r"F = \frac{U/d_1}{V/d_2}, \quad U \sim \chi^2_{d_1},\ V \sim \chi^2_{d_2} \text{ independent}",
                           size=th.SIZE_MATH_SMALL)
        use = kit.formula(r"\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\,n_2-1}", size=th.SIZE_MATH_SMALL)
        link = kit.Derivation(
            [r"T^2 &= \frac{Z^2}{V/\nu}", r"&= \frac{\chi^2_1/1}{\chi^2_\nu/\nu} \sim F_{1,\nu}"],
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([0, 4, 1], [0, 1.0, 0.25], width=5.4, height=2.6, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4])
        curves = VGroup()
        pairs = [(4, 20), (9, 9), (20, 20)]
        for (d1, d2), c in zip(pairs, self.colors[:3]):
            curves.add(kit.density(ax, lambda x, a=d1, b=d2: stats.f.pdf(x, a, b), x_range=[0.005, 4], color=c,
                                   fill_opacity=0.06))
        key = kit.legend([(rf"F_{{{a},{b}}}", c) for (a, b), c in zip(pairs, self.colors[:3])])
        key.move_to(ax.c2p(3.2, 0.72))
        plot = VGroup(ax, curves, key)
        left = VGroup(defn, use, link).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(left, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        note = kit.prose(r"So a two-sided t-test and an $F_{1,\nu}$ test give the same p-value.",
                         size=th.SIZE_SMALL, color=self.color, width=None)
        note.next_to(row, DOWN, buff=0.35).align_to(row, LEFT)
        if note.get_bottom()[1] < th.SAFE_BOTTOM:
            VGroup(row, note).shift(UP * (th.SAFE_BOTTOM - note.get_bottom()[1] + 0.05))
        with self.narrate(
            "The F-distribution with d1 and d2 degrees of freedom is the ratio of two independent chi-squares, "
            "each divided by its degrees of freedom. "
            "Comparing two independent normal samples uses it directly: each scaled sample variance is a "
            "chi-square over its degrees of freedom, so their ratio is F with n1 minus 1 and n2 minus 1. "
            "And t and F are not separate inventions. "
            "Square T, and the numerator Z² is chi-square with one degree of freedom. "
            "So T² follows F with 1 and ν degrees of freedom, and every two-sided t-test has an F-test computing "
            "the same thing."
        ) as t:
            self.play(Write(defn), Create(ax), run_time=1.2)
            self.play(LaggedStart(*[Create(c.curve) for c in curves], lag_ratio=0.3), FadeIn(key), run_time=1.4)
            t.wait_until("Comparing two")
            self.play(Write(use), run_time=1.2)
            t.wait_until("Square T")
            self.play(link.show(0), run_time=1.0)
            t.wait_until("So T² follows")
            self.play(link.show(1), run_time=1.0)
            self.play(FadeIn(note), run_time=0.6)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and what breaks", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Normal population.} Every result used the normal MGF or squared normals.",
                r"\textbf{Independent observations.} Otherwise the MGF of the sum is not a product.",
                r"\textbf{$\bar X$ independent of $S^2$.} True for a normal population, false in general.",
                r"\textbf{Independent samples for $F$.} Matched pairs need a paired analysis.",
            ],
            size=th.SIZE_SMALL,
            width=6.3,
            buff=0.3,
        )
        n = 10
        r = kit.rng(1104)
        x = r.exponential(1.0, size=(20000, n))
        q = (n - 1) * x.var(axis=1, ddof=1)  # sigma^2 = 1 for Exponential(1)
        edges = np.arange(0, 40.01, 1.0)
        counts, _ = np.histogram(q, bins=edges)
        ax = kit.axes([0, 40, 5], [0, 0.12, 0.04], width=5.6, height=2.8, show_y_axis=False,
                      x_numbers=[0, 10, 20, 30, 40])
        hist = kit.bars(ax, edges, counts / (len(q) * 1.0), color=self.colors[1], fill_opacity=0.3)
        chi = kit.density(ax, lambda v: stats.chi2.pdf(v, n - 1), x_range=[0.01, 40], color=self.color,
                          fill_opacity=0)
        cap = kit.prose(r"Exponential population, $n = 10$: histogram of $(n-1)S^2/\sigma^2$ against "
                        r"$\chi^2_9$.", size=th.SIZE_LABEL, color=th.INK_3, width=5.6)
        res = kit.prose(r"It passes the $\chi^2_9$ 5\% cut-off about 12\% of the time.", size=th.SIZE_SMALL,
                        color=th.BAD, width=5.6)
        right = VGroup(cap, VGroup(ax, hist, chi), res).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        row = VGroup(items, right).arrange(RIGHT, buff=0.6, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Four assumptions carried the derivations. "
            "First, the population is exactly normal. "
            "Second, the observations are independent, or the MGF of the sum is not a product. "
            "Third, x̄ and S² are independent, which holds for a normal population and fails in general. "
            "Fourth, the F comparison needs two independent samples. "
            "Here is the first assumption failing. "
            "Take samples of 10 from an exponential population and compute the scaled variance. "
            "The histogram is far more spread out than chi-square with 9 degrees of freedom. "
            "A test built on that chi-square rejects about 12 percent of the time instead of 5."
        ) as t:
            for i, cue in enumerate(["First, the population", "Second, the observations", "Third, x̄",
                                     "Fourth, the F"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("Take samples")
            self.play(FadeIn(cap), Create(ax), Create(chi.curve), run_time=1.0)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), run_time=1.6)
            t.wait_until("A test built")
            self.play(FadeIn(res), run_time=0.8)

    def worked_example(self):
        self.slide("worked-example", "A worked example", book_section="s-a-worked-example")
        given = kit.prose(r"Target $\mu = 100$ mm, $\sigma = 4$ mm, normal output. A sample of $n = 16$ gives "
                          r"$\bar x = 102.1$, $s = 4.6$.", size=th.SIZE_BODY, width=12.8)
        rows = [
            [r"$\sigma$ known", r"$Z = \dfrac{102.1 - 100}{4/\sqrt{16}} = 2.1$", r"$N(0,1)$", r"$\pm 1.96$",
             r"$0.036$"],
            [r"$\sigma$ estimated", r"$T = \dfrac{2.1}{4.6/\sqrt{16}} \approx 1.83$", r"$t_{15}$", r"$\pm 2.131$",
             r"$0.088$"],
            [r"spread", r"$\dfrac{15 \times 4.6^2}{16} \approx 19.84$", r"$\chi^2_{15}$", r"$6.26,\ 27.49$",
             r"$0.18$ (upper)"],
        ]
        tab = kit.table(rows, header=["", "Statistic", "Reference", "5% cut-offs", "p-value"],
                        align=["l", "l", "c", "c", "r"], size=th.SIZE_SMALL, row_gap=0.32)
        read = kit.prose(
            r"If $\sigma = 4$ is right, $Z$ sits just past $1.96$. With $\sigma$ estimated by $s$, $T$ and the "
            r"spread check both fall well inside their ranges.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.8,
        )
        col = VGroup(given, tab, read).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "A machine's output is normal, targeted at 100 millimetres with σ equal to 4. "
            "A sample of 16 parts gives a mean of 102.1 and a standard deviation of 4.6. "
            "Treat σ as known, and Z is 2.1 over 1, which is 2.1, against a standard normal. "
            "Estimate σ by s instead, and T is 2.1 over 1.15, about 1.83, against t with 15 degrees of freedom. "
            "To check the spread, 15 times 4.6 squared over 16 is about 19.84, against chi-square with 15. "
            "Read the answers carefully. "
            "If σ really is 4, a Z of 2.1 is just past the two-sided cut-off of 1.96. "
            "With σ estimated, T at 1.83 sits inside t fifteen's cut-off of 2.131, "
            "and 19.84 is an ordinary value for chi-square with 15 degrees of freedom."
        ) as t:
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Treat σ as known")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("Estimate σ by s")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.8)
            t.wait_until("To check the spread")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.8)
            t.wait_until("If σ really is 4")
            self.play(FadeIn(read), run_time=0.8)
