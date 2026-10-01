"""Chapter 20, undergraduate tier: why Pearson's statistic is chi-square.

Teaches from content/chapters/20-counts-and-categories/undergrad.md.
Numbers (checked with scipy and numpy):

- Multinomial, n = 60, p = (1/3, 1/3, 1/3): Var(O_i) = 13.33,
  Cov(O_1, O_2) = -6.67, correlation -0.5. 400 simulated tables (seed
  2011) give a sample correlation of -0.46.
- Geometry, k = 3, p = (0.5, 0.3, 0.2), n = 200, 2000 tables (seed 2012):
  sqrt(p) . Y = 0 to 4e-16 for every table; the in-plane coordinates have
  covariance close to the identity (diagonal 1.06, 1.03); mean X^2 = 2.09.
- Typos per page, Poisson(1.4), 200 pages, cells 0, 1, 2, 3, 4 or more,
  lambda estimated by maximum likelihood on the grouped counts, 3000
  manuscripts (seed 2013): mean X^2 = 3.04; it passes the chi2_3 5% point
  (7.81) 5.1% of the time and the chi2_4 point (9.49) 2.7% of the time.
- Fisher's exact test, illustration table 4, 1 / 1, 5 (margins 5, 6 and
  5, 6): hypergeometric numerators 6, 75, 200, 150, 30, 1 over C(11, 5) =
  462; one-sided p = 31/462 = 0.067, two-sided p = 37/462 = 0.080.
  Pearson X^2 = 4.41, chi2_1 p = 0.036; expected counts 2.27 to 3.27.
- Die from the school tier, counts 6, 13, 11, 7, 15, 8, E = 10: Pearson
  residuals -1.26, 0.95, 0.32, -0.95, 1.58, -0.63; X^2 = 6.4 on 5 df,
  p = 0.27.
- Stream table 40, 20 / 30, 35 / 20, 35: X^2 = 11.14 on 2 df,
  p = exp(-11.14/2) = 0.0038 (equals chi2.sf); residuals +-1.83 (Science),
  -+0.44 (Commerce), -+1.43 (Arts).
"""

from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

DIE = [6, 13, 11, 7, 15, 8]
TABLE = [[40, 20], [30, 35], [20, 35]]
STREAMS = ["Science", "Commerce", "Arts"]


def _cell_box(w, h, fill=th.RAISE, stroke=th.RULE_STRONG, opacity=1.0):
    return RoundedRectangle(width=w, height=h, corner_radius=0.07, stroke_color=stroke, stroke_width=2,
                            fill_color=fill, fill_opacity=opacity)


def _grouped_poisson(lam):
    q = stats.poisson.pmf(np.arange(4), lam)
    return np.r_[q, 1 - q.sum()]


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Counts and categories, derived. How do you test a claim when the data are counts in boxes?"
            )
        )
        self.recipe()
        self.multinomial()
        self.covariance()
        self.standardise()
        self.squared_length()
        self.estimated()
        self.designs()
        self.fisher()
        self.residuals()
        self.assumptions()
        self.worked_example()
        self.closing_slide(
            [
                r"Counts are multinomial: $\operatorname{Cov}(O_i, O_j) = -np_ip_j$.",
                r"Standardised counts tend to $N(0, M)$, $M$ a rank-$(k-1)$ projection.",
                r"$X^2 = \lVert Y \rVert^2 \xrightarrow{d} \chi^2_{k-1}$; $df = k - 1 - m$ with $m$ estimated.",
                r"Small expected counts: Fisher's exact test. Then read the residuals.",
            ],
            narration=(
                "Here is what to keep. A table of counts is a multinomial random vector, and its counts move "
                "against each other. "
                "Standardised, the counts tend to a normal vector whose covariance is a projection of rank k "
                "minus 1, so Pearson's statistic, a squared length, tends to chi-square with k minus 1 degrees "
                "of freedom. "
                "Each parameter you estimate costs one more. "
                "When expected counts are small, use Fisher's exact test, and after any significant result, read "
                "the residuals. "
                "The next chapter asks what happens to all of this when you run many tests at once."
            ),
            stepping_up=(
                "The postgraduate lecture shows that $X^2$ is the score test, pairs it with the likelihood ratio "
                "statistic $G^2$, and derives the hypergeometric law from sufficiency."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def recipe(self):
        self.slide("recipe", "A recipe that needs a reason", book_section="s-what-you-already-know")
        f = kit.formula(r"X^2 = \sum_{i=1}^{k} \frac{(O_i - E_i)^2}{E_i}")
        ask = kit.prose(r"Why should this sum follow a chi-square distribution?", size=th.SIZE_BODY,
                        color=self.color, width=None)
        tools = VGroup(
            kit.callout("result", kit.formula(r"\sum_{j=1}^{m} Z_j^2 \sim \chi^2_m", size=th.SIZE_MATH_SMALL),
                        self.tier, title="Squared standard normals", width=6.2),
            kit.callout("result", kit.prose(r"Standardised sums of i.i.d.\ random vectors tend to a "
                                            r"multivariate normal.", size=th.SIZE_SMALL, width=5.3),
                        self.tier, title="Multivariate central limit theorem", width=6.2),
        ).arrange(RIGHT, buff=0.4, aligned_edge=UP)
        col = VGroup(f, ask, tools).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The school lecture gave a recipe. "
            "Square each gap between observed and expected counts, divide by the expected count, add, and "
            "compare the total with a chi-square distribution. "
            "It never said why that sum should be chi-square. "
            "Two facts you already have will answer that. "
            "A sum of m squared independent standard normals is chi-square with m degrees of freedom. "
            "And standardised sums of independent random vectors tend to a multivariate normal."
        ) as t:
            self.play(Write(f), run_time=1.4)
            t.wait_until("It never said")
            self.play(FadeIn(ask, shift=UP * 0.1), run_time=0.8)
            t.wait_until("A sum of m")
            self.play(FadeIn(tools[0], shift=UP * 0.1), run_time=0.8)
            t.wait_until("And standardised sums")
            self.play(FadeIn(tools[1], shift=UP * 0.1), run_time=0.8)

    def multinomial(self):
        self.slide("multinomial", "A table of counts is a random vector", book_section="s-the-multinomial-model")
        p = [0.5, 0.3, 0.2]
        n = 24
        r = kit.rng(2010)
        cats = r.choice(3, size=n, p=p)
        colw, gap, rad = 1.25, 0.35, 0.11
        bases = [np.array([i * (colw + gap), 0, 0]) for i in range(3)]
        floor = VGroup(*[Line(b + LEFT * colw / 2, b + RIGHT * colw / 2, color=th.INK_3, stroke_width=2)
                         for b in bases])
        names = VGroup(*[kit.math_label(rf"p_{i + 1} = {p[i]:g}", size=th.SIZE_LABEL, color=th.INK_3)
                         .next_to(bases[i], DOWN, buff=0.2) for i in range(3)])
        counts = [int((cats == i).sum()) for i in range(3)]
        tallies = VGroup(*[kit.math_label(rf"O_{i + 1} = {counts[i]}", size=th.SIZE_BODY - 2, color=self.colors[i])
                           .next_to(bases[i], UP, buff=1.9) for i in range(3)])
        picture = VGroup(floor, names, tallies)
        eqs = VGroup(
            kit.prose(r"$n$ independent trials, each in one of $k$ boxes, box $i$ with probability $p_i$.",
                      size=th.SIZE_SMALL, width=5.4),
            kit.formula(r"O_i \sim \mathrm{Bin}(n, p_i)", size=th.SIZE_MATH_SMALL),
            kit.formula(r"\mathbb{E}[O_i] = np_i, \quad \operatorname{Var}(O_i) = np_i(1-p_i)",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Cov}(O_i, O_j) = -np_ip_j, \quad i \neq j", size=th.SIZE_MATH_SMALL,
                        color=self.color),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(picture, eqs).arrange(RIGHT, buff=0.9)
        self.place(row)
        # Stack positions, computed after placing so they follow any scaling.
        s = floor[0].width / colw
        filled = [0, 0, 0]
        dots, targets = VGroup(), []
        start = floor[1].get_center() + UP * 2.6 * s
        for c in cats:
            k = filled[c]
            filled[c] += 1
            col, lev = k % 3, k // 3
            targets.append(floor[c].get_center() + s * np.array([(col - 1) * 0.34, rad + 0.04 + lev * (2 * rad + 0.06), 0]))
            dots.add(Dot(start, radius=rad * s, color=self.colors[c], stroke_width=0))
        with self.narrate(
            "Treat the table as a random vector. "
            "A multinomial experiment runs n independent trials, and each trial lands in exactly one of k boxes, "
            "box i with probability p i. "
            "Here are 24 trials falling into three boxes. "
            "On its own, each count is binomial, so its mean is n p i and its variance is n p i times one "
            "minus p i. "
            "But the counts are not independent. "
            "A trial that lands in box i cannot land in box j, so any two counts have a negative covariance, "
            "minus n p i p j."
        ) as t:
            self.play(Create(floor), FadeIn(names), FadeIn(eqs[0]), run_time=1.0)
            t.wait_until("Here are 24")
            self.play(LaggedStart(*[Succession(FadeIn(d, run_time=0.1), d.animate(run_time=0.5).move_to(p_))
                                    for d, p_ in zip(dots, targets)], lag_ratio=0.12), run_time=4.0)
            self.play(FadeIn(tallies), run_time=0.6)
            t.wait_until("On its own")
            self.play(Write(eqs[1]), run_time=0.8)
            self.play(Write(eqs[2]), run_time=1.0)
            t.wait_until("A trial that lands")
            self.play(Write(eqs[3]), run_time=1.0)

    def covariance(self):
        self.slide("negative-covariance", "One more in one box, one fewer elsewhere",
                   book_section="s-the-multinomial-model")
        n = 60
        r = kit.rng(2011)
        o = r.multinomial(n, [1 / 3, 1 / 3, 1 / 3], size=400)
        ax = kit.axes([8, 34, 2], [8, 34, 2], width=5.0, height=5.0, x_numbers=[10, 20, 30],
                      y_numbers=[10, 20, 30], x_label="O_1", y_label="O_2")
        jit = r.uniform(-0.3, 0.3, size=(400, 2))
        cloud = kit.scatter(ax, o[:, 0] + jit[:, 0], o[:, 1] + jit[:, 1], color=self.color, radius=0.035,
                            opacity=0.5)
        trend = Line(ax.c2p(12, 28), ax.c2p(28, 12), color=self.colors[1], stroke_width=4)
        plot = VGroup(ax, cloud, trend)
        corr = float(np.corrcoef(o[:, 0], o[:, 1])[0, 1])
        side = VGroup(
            kit.prose(r"$n = 60$ rolls into three equally likely boxes, 400 times.", size=th.SIZE_SMALL, width=5.6),
            kit.formula(r"\operatorname{Var}(O_i) = 60 \cdot \tfrac13 \cdot \tfrac23 \approx 13.3",
                        size=th.SIZE_MATH_SMALL),
            kit.formula(r"\operatorname{Cov}(O_1, O_2) = -60 \cdot \tfrac19 \approx -6.67",
                        size=th.SIZE_MATH_SMALL, color=self.color),
            kit.prose(rf"Correlation $-0.5$; the 400 tables give ${corr:.2f}$.", size=th.SIZE_SMALL,
                      color=th.INK_3, width=5.6),
        ).arrange(DOWN, buff=0.42, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Here is the negative covariance in a picture. "
            "Sort 60 trials into three equally likely boxes, and repeat the experiment 400 times. "
            "Each dot is one experiment: the first count across, the second count up. "
            "The cloud tilts downwards, because the counts share a fixed total of 60. "
            "Each count has variance about 13.3, and the covariance is minus 6.67, a correlation of minus a half. "
            "That fixed total is the constraint that will cost one degree of freedom."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=1.0)
            t.wait_until("Each dot is one")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in cloud], lag_ratio=0.006), run_time=2.4)
            t.wait_until("The cloud tilts")
            self.play(Create(trend), run_time=0.8)
            t.wait_until("Each count has")
            self.play(Write(side[1]), run_time=0.8)
            self.play(Write(side[2]), FadeIn(side[3]), run_time=1.0)

    def standardise(self):
        self.slide("standardise", "Standardise, and a projection appears",
                   book_section="s-why-pearson-s-statistic-is-asymptotically-chi-square")
        d = kit.Derivation(
            [
                r"\frac{O - np}{\sqrt n} &\xrightarrow{d} N(0, \Sigma), \qquad \Sigma = \operatorname{diag}(p) - pp^\top",
                r"Y_i = \frac{O_i - np_i}{\sqrt{np_i}} &\xrightarrow{d} N(0, M), \qquad M = I - \sqrt p\,\sqrt p^\top",
                r"M^2 &= I - 2\sqrt p\,\sqrt p^\top + \sqrt p\,(\sqrt p^\top \sqrt p)\,\sqrt p^\top = M",
                r"\operatorname{rank}(M) &= \operatorname{tr}(M) = k - \operatorname{tr}(\sqrt p\,\sqrt p^\top) = k - 1",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.5,
        )
        notes = ["multivariate CLT", r"divide coordinate $i$ by $\sqrt{p_i}$", r"$\sqrt p^\top \sqrt p = 1$",
                 "a projection"]
        tags = VGroup(*[kit.prose(s, size=th.SIZE_LABEL, color=self.color, width=None) for s in notes])
        self.place(d, "left")
        for tag, line in zip(tags, d.lines):
            tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        if d.get_right()[0] > min(t.get_left()[0] for t in tags) - 0.3:
            d.scale((min(t.get_left()[0] for t in tags) - 0.3 - th.SAFE_LEFT) / d.width, about_edge=LEFT)
            for tag, line in zip(tags, d.lines):
                tag.move_to([th.SAFE_RIGHT - tag.width / 2, line.get_center()[1], 0])
        with self.narrate(
            "Fix k and let n grow. "
            "By the multivariate central limit theorem, the centred counts over root n tend to a normal vector "
            "with covariance diag p minus p p transpose. "
            "Now standardise each count by its own null standard deviation, root n p i. "
            "Call the result Y. "
            "Its limit is normal with covariance M, the identity minus root p times root p transpose. "
            "Root p is a unit vector, because the p i sum to one. "
            "So M squared collapses back to M: M is a projection. "
            "A projection's rank equals its trace, and the trace of M is k minus 1."
        ) as t:
            t.wait_until("By the multivariate")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.2)
            t.wait_until("Now standardise")
            self.play(d.show(1), FadeIn(tags[1]), run_time=1.2)
            t.wait_until("Root p is a unit")
            self.play(FadeIn(tags[2]), run_time=0.6)
            t.wait_until("So M squared")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("A projection's rank")
            self.play(d.show(3), FadeIn(tags[3]), run_time=1.2)

    def squared_length(self):
        self.slide("squared-length", "Pearson's statistic is a squared length",
                   book_section="s-why-pearson-s-statistic-is-asymptotically-chi-square")
        p = np.array([0.5, 0.3, 0.2])
        n = 200
        r = kit.rng(2012)
        o = r.multinomial(n, p, size=2000)
        y = (o - n * p) / np.sqrt(n * p)
        sp = np.sqrt(p)
        u1 = np.array([1.0, -1.0, 0.0])
        u1 -= (u1 @ sp) * sp
        u1 /= np.linalg.norm(u1)
        u2 = np.cross(sp, u1)
        c1, c2 = y @ u1, y @ u2
        x2 = (y ** 2).sum(axis=1)
        ax = kit.axes([-3.6, 3.6, 1], [-3.6, 3.6, 1], width=4.4, height=4.4)
        cloud = kit.scatter(ax, c1[:900], c2[:900], color=self.color, radius=0.028, opacity=0.45)
        unit = ax.x_axis.get_unit_size()
        rings = VGroup(*[Circle(radius=rr * unit, color=th.INK_4, stroke_width=2).move_to(ax.c2p(0, 0))
                         for rr in (1, 2, 3)])
        pt = 7
        vec = Arrow(ax.c2p(0, 0), ax.c2p(c1[pt], c2[pt]), buff=0, color=self.colors[1], stroke_width=5,
                    max_tip_length_to_length_ratio=0.15)
        cap1 = kit.prose(r"$Y$ in coordinates of the plane $\sqrt p^\top y = 0$", size=th.SIZE_LABEL,
                         color=th.INK_3, width=4.6)
        left = VGroup(VGroup(ax, rings, cloud, vec), cap1).arrange(DOWN, buff=0.25)
        ax2 = kit.axes([0, 12, 2], [0, 0.5, 0.1], width=5.4, height=3.0, show_y_axis=False,
                       x_numbers=[0, 2, 4, 6, 8, 10, 12])
        edges = np.arange(0, 12.01, 0.5)
        counts, _ = np.histogram(x2, bins=edges)
        hist = kit.bars(ax2, edges, counts / (len(x2) * 0.5), color=self.color, fill_opacity=0.3)
        chi = kit.density(ax2, lambda v: stats.chi2.pdf(v, 2), x_range=[0.0, 12], color=self.colors[1],
                          fill_opacity=0)
        key = kit.legend([(r"X^2 \text{ from 2000 tables}", self.color), (r"\chi^2_2", self.colors[1])])
        key.move_to(ax2.c2p(8.3, 0.36))
        f = kit.formula(r"X^2 = \lVert Y \rVert^2 \xrightarrow{d} \chi^2_{k-1}", size=th.SIZE_MATH_SMALL)
        right = VGroup(f, VGroup(ax2, hist, chi, key)).arrange(DOWN, buff=0.5)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "Pearson's statistic is exactly the squared length of Y. "
            "Watch it with three categories, probabilities a half, 0.3, and 0.2, and 200 trials. "
            "Y has three coordinates, but root p dotted with Y is exactly zero, so every table's Y lies in a plane. "
            "Here are the simulated Y's, drawn in that plane. "
            "The cloud is round: a standard normal in k minus 1, which is 2, dimensions. "
            "X² is the squared distance of one point from the centre. "
            "A squared length of a standard normal in 2 dimensions is chi-square with 2 degrees of freedom, "
            "and the histogram of X² follows it. "
            "Nothing here used a distribution for individual observations, only that counts are sums of "
            "independent category indicators."
        ) as t:
            self.play(Create(ax), FadeIn(cap1), run_time=0.8)
            t.wait_until("Here are the simulated")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in cloud], lag_ratio=0.003), run_time=2.2)
            t.wait_until("The cloud is round")
            self.play(Create(rings), run_time=1.0)
            t.wait_until("X² is the squared")
            self.play(GrowArrow(vec), Write(f), run_time=1.0)
            t.wait_until("A squared length")
            self.play(Create(ax2), run_time=0.5)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.04), run_time=1.4)
            self.play(Create(chi.curve), FadeIn(key), run_time=0.9)

    def estimated(self):
        self.slide("estimated-parameters", "Each estimated parameter costs a degree of freedom",
                   book_section="s-degrees-of-freedom-categories-minus-one-minus-parameters-estimated")
        lam, pages, reps = 1.4, 200, 3000
        r = kit.rng(2013)
        x2 = []
        for _ in range(reps):
            x = r.poisson(lam, pages)
            o = np.bincount(np.minimum(x, 4), minlength=5)
            fit_ = optimize.minimize_scalar(lambda v: -(o * np.log(_grouped_poisson(v))).sum(), bounds=(0.2, 5),
                                            method="bounded")
            e = pages * _grouped_poisson(fit_.x)
            x2.append(float(((o - e) ** 2 / e).sum()))
        x2 = np.array(x2)
        rule = kit.formula(r"df = k - 1 - m", size=th.SIZE_MATH)
        book = kit.table(
            [["cells: 0, 1, 2, 3, 4 or more", "$5$"],
             [r"counts sum to $n$", "$-1$"],
             [r"rate $\hat\lambda$ estimated", "$-1$"],
             [r"\textbf{degrees of freedom}", r"$\mathbf{3}$"]],
            align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.24,
        )
        note = kit.prose(r"Holds when $\hat\lambda$ is the maximum likelihood estimate from the grouped counts.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=5.2)
        left = VGroup(rule, book, note).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        ax = kit.axes([0, 16, 2], [0, 0.26, 0.05], width=6.0, height=3.4, show_y_axis=False,
                      x_numbers=[0, 4, 8, 12, 16])
        edges = np.arange(0, 16.01, 0.5)
        counts, _ = np.histogram(x2, bins=edges)
        hist = kit.bars(ax, edges, counts / (len(x2) * 0.5), color=th.INK_4, fill_opacity=0.3)
        c3 = kit.density(ax, lambda v: stats.chi2.pdf(v, 3), x_range=[0.01, 16], color=self.color, fill_opacity=0)
        c4 = kit.density(ax, lambda v: stats.chi2.pdf(v, 4), x_range=[0.01, 16], color=self.colors[1],
                         fill_opacity=0)
        key = kit.legend([(r"\chi^2_3", self.color), (r"\chi^2_4", self.colors[1])])
        key.move_to(ax.c2p(13, 0.19))
        cap = kit.prose(rf"3000 manuscripts of 200 Poisson pages: mean $X^2 = {x2.mean():.2f}$.",
                        size=th.SIZE_LABEL, color=th.INK_3, width=6.0)
        right = VGroup(VGroup(ax, hist, c3, c4, key), cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        body = [VGroup(*book.cells[i]) for i in range(4)]
        with self.narrate(
            "The k minus 1 assumed every p i was stated in advance. "
            "Often the null names a family instead, and you estimate its parameters from the same counts. "
            "Each of the m estimated parameters removes one more degree of freedom. "
            "Check a manuscript for a Poisson number of typos per page, with the rate unknown. "
            "Group the pages into 5 cells: 0, 1, 2, 3, and 4 or more typos. "
            "One degree goes to the fixed total, and one to the estimated rate, which leaves 3. "
            "Simulate it: three thousand manuscripts of 200 pages, the rate estimated by maximum likelihood "
            "from the grouped counts each time. "
            "The statistic follows chi-square with 3 degrees of freedom, not 4."
        ) as t:
            self.play(Write(rule), run_time=1.0)
            t.wait_until("Check a manuscript")
            self.play(FadeIn(book.rules), run_time=0.4)
            t.wait_until("Group the pages")
            self.play(FadeIn(body[0]), run_time=0.6)
            t.wait_until("One degree goes")
            self.play(FadeIn(body[1]), run_time=0.5)
            self.play(FadeIn(body[2]), run_time=0.5)
            self.play(FadeIn(body[3]), run_time=0.5)
            t.wait_until("Simulate it")
            self.play(Create(ax), FadeIn(note), run_time=0.6)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in hist], lag_ratio=0.03), FadeIn(cap), run_time=1.6)
            t.wait_until("The statistic follows")
            self.play(Create(c3.curve), Create(c4.curve), FadeIn(key), run_time=1.2)

    def designs(self):
        self.slide("two-designs", "Two designs, one table", book_section="s-tests-of-independence-and-homogeneity")
        r = kit.rng(2014)
        bw, bh, gap = 1.2, 0.8, 0.12

        def grid(col_names, row_names):
            cells = {}
            g = VGroup()
            for i in range(len(row_names)):
                for j in range(len(col_names)):
                    b = _cell_box(bw, bh)
                    b.move_to([j * (bw + gap), -i * (bh + gap), 0])
                    cells[(i, j)] = b
                    g.add(b)
            rl = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(cells[(i, 0)], LEFT, buff=0.2)
                          for i, s in enumerate(row_names)])
            cl = VGroup(*[kit.label(s, size=th.SIZE_LABEL, color=th.INK_2).next_to(cells[(0, j)], UP, buff=0.15)
                          for j, s in enumerate(col_names)])
            for c in cl[1:]:
                c.align_to(cl[0], UP)
            return cells, VGroup(g, rl, cl)

        cells_a, board_a = grid(["Boys", "Girls"], STREAMS)
        cells_b, board_b = grid(["Recovered", "Not"], ["Hospital A", "Hospital B", "Hospital C"])
        head_a = kit.label("Independence", size=th.SIZE_BODY - 2, color=self.color, weight=SEMIBOLD)
        head_b = kit.label("Homogeneity", size=th.SIZE_BODY - 2, color=self.colors[1], weight=SEMIBOLD)
        sub_a = kit.prose(r"One sample, two labels each. Only $n$ is fixed.", size=th.SIZE_LABEL, color=th.INK_3,
                          width=5.2)
        sub_b = kit.prose(r"A sample from each population. Row totals fixed by design.", size=th.SIZE_LABEL,
                          color=th.INK_3, width=5.2)
        col_a = VGroup(head_a, sub_a, board_a).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        col_b = VGroup(head_b, sub_b, board_b).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        both = VGroup(col_a, col_b).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        same = kit.prose(r"Same arithmetic: $E_{ij} = R_iC_j/n$, $df = (r-1)(c-1)$, the same $X^2$. "
                         r"Different hypothesis.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(both, same).arrange(DOWN, buff=0.55)
        self.place(col)
        sc = cells_a[(0, 0)].width / bw

        def slot(cell, k):
            cx, cy = cell.get_center()[:2]
            return np.array([cx, cy, 0]) + sc * np.array([-0.42 + (k % 6) * 0.17, 0.2 - (k // 6) * 0.17, 0])

        def scatter_in(box_group, count):
            x0, y0 = box_group.get_corner(DL)[:2]
            x1, y1 = box_group.get_corner(UR)[:2]
            return [np.array([r.uniform(x0 + 0.15, x1 - 0.15), r.uniform(y0 + 0.15, y1 - 0.15), 0])
                    for _ in range(count)]

        # Design A: 30 students from one pool can land in any of the six cells.
        a_cells = r.choice(6, size=30, p=[0.22, 0.11, 0.17, 0.19, 0.11, 0.2])
        used = {k: 0 for k in cells_a}
        a_dots, a_targets = VGroup(), []
        grid_a = VGroup(*cells_a.values())
        for c, pos in zip(a_cells, scatter_in(grid_a, 30)):
            key = (int(c) // 2, int(c) % 2)
            a_dots.add(Dot(pos, radius=0.06 * sc, color=th.INK_4, stroke_width=0))
            a_targets.append(slot(cells_a[key], used[key]))
            used[key] += 1
        # Design B: 10 patients per hospital; each patient stays in its own row.
        b_dots, b_targets = VGroup(), []
        used_b = {k: 0 for k in cells_b}
        for i in range(3):
            row_band = VGroup(cells_b[(i, 0)], cells_b[(i, 1)])
            outcome = r.random(10) < [0.6, 0.5, 0.4][i]
            for rec, pos in zip(outcome, scatter_in(row_band, 10)):
                key = (i, 0 if rec else 1)
                b_dots.add(Dot(pos, radius=0.06 * sc, color=th.INK_4, stroke_width=0))
                b_targets.append(slot(cells_b[key], used_b[key]))
                used_b[key] += 1
        with self.narrate(
            "Two different designs produce a table that looks the same on the page. "
            "In a test of independence, you draw one sample and record two labels on each unit. "
            "Only the grand total is fixed; both sets of margins are random. "
            "In a test of homogeneity, you draw a separate sample from each population, such as patients from "
            "three hospitals, and record one outcome. "
            "The row totals are fixed by the design. "
            "The arithmetic is identical in both cases. "
            "What changes is the hypothesis: two labels unrelated, or several populations sharing one distribution."
        ) as t:
            self.play(FadeIn(head_a), FadeIn(sub_a), FadeIn(board_a), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in a_dots], lag_ratio=0.03), run_time=0.8)
            t.wait_until("Only the grand total")
            self.play(LaggedStart(*[d.animate.move_to(p_).set_color(self.color) for d, p_ in zip(a_dots, a_targets)],
                                  lag_ratio=0.04), run_time=2.2)
            t.wait_until("In a test of homogeneity")
            self.play(FadeIn(head_b), FadeIn(sub_b), FadeIn(board_b), run_time=0.8)
            t.wait_until("The row totals are fixed")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in b_dots], lag_ratio=0.02), run_time=0.6)
            self.play(LaggedStart(*[d.animate.move_to(p_).set_color(self.colors[1])
                                    for d, p_ in zip(b_dots, b_targets)], lag_ratio=0.04), run_time=2.0)
            t.wait_until("The arithmetic is identical")
            self.play(FadeIn(same, shift=UP * 0.1), run_time=0.8)

    def fisher(self):
        self.slide("fisher-exact", "Fisher's exact test: hold both margins fixed",
                   book_section="s-fisher-s-exact-test-for-small-tables")
        tab = kit.table([["Treatment", "4", "1", "5"], ["Placebo", "1", "5", "6"],
                         [r"\textit{Total}", "5", "6", "11"]],
                        header=["", "Recovered", "Not", "Total"], align=["l", "r", "r", "r"], size=th.SIZE_SMALL)
        hyper = kit.formula(r"P(A = a) = \frac{\binom{5}{a}\binom{6}{5-a}}{\binom{11}{5}}", size=th.SIZE_MATH_SMALL)
        nums = [6, 75, 200, 150, 30, 1]
        ax = kit.axes([-0.6, 5.6, 1], [0, 0.48, 0.1], width=5.8, height=3.0, show_y_axis=False,
                      x_numbers=[0, 1, 2, 3, 4, 5])
        bars = VGroup()
        for a, v in enumerate(nums):
            pr = v / 462
            col = th.BAD if a >= 4 else th.INK_4
            bars.add(kit.bars(ax, [a - 0.32, a + 0.32], [pr], color=col, fill_opacity=0.45 if a >= 4 else 0.25))
        vals = VGroup(*[kit.math_label(str(v), size=th.SIZE_LABEL, color=th.INK_3)
                        .next_to(bars[a], UP, buff=0.08) for a, v in enumerate(nums)])
        xlab = kit.math_label(r"a = \text{recoveries under treatment; heights out of } 462", size=th.SIZE_LABEL,
                              color=th.INK_3)
        xlab.next_to(ax, DOWN, buff=0.5)
        plot = VGroup(ax, bars, vals, xlab)
        res = kit.table([[r"Fisher, one-sided $P(A \ge 4)$", "$31/462 = 0.067$"],
                         [r"Fisher, two-sided", "$0.080$"],
                         [r"Pearson $X^2 = 4.41$ on $\chi^2_1$", "$0.036$"]],
                        align=["l", "r"], size=th.SIZE_SMALL, row_gap=0.2)
        left = VGroup(tab, hyper).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        top = VGroup(left, plot).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        warn = kit.prose(r"Expected counts here are $2.27$ to $3.27$: the chi-square approximation claims "
                         r"evidence the exact test does not.", size=th.SIZE_SMALL, color=th.BAD, width=12.0)
        col = VGroup(top, VGroup(res, warn).arrange(DOWN, buff=0.3, aligned_edge=LEFT)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.narrate(
            "When expected counts fall below about 5, the chi-square approximation is unreliable. "
            "For a two by two table, Fisher's exact test avoids it. "
            "Take an illustration: a pilot study gives a treatment to 5 patients and a placebo to 6. "
            "Hold both margins fixed. "
            "Then the count in one cell, the recoveries under treatment, is hypergeometric. "
            "The exact test adds the probabilities of every table at least as extreme as the one observed. "
            "Four or more recoveries has probability 31 over 462, about 0.067, and the two-sided value is 0.080. "
            "Pearson's statistic for the same table gives 0.036, because its approximation fails at expected "
            "counts near 3."
        ) as t:
            self.play(FadeIn(tab), run_time=0.8)
            t.wait_until("Hold both margins")
            self.play(Indicate(VGroup(*tab.cells[3]), color=self.color), run_time=1.0)
            t.wait_until("Then the count")
            self.play(Write(hyper), Create(ax), FadeIn(xlab), run_time=1.2)
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.15), FadeIn(vals),
                      run_time=1.4)
            t.wait_until("Four or more")
            self.play(FadeIn(res.rules), FadeIn(VGroup(*res.cells[0])), FadeIn(VGroup(*res.cells[1])), run_time=0.8)
            t.wait_until("Pearson's statistic")
            self.play(FadeIn(VGroup(*res.cells[2])), FadeIn(warn), run_time=0.8)

    def residuals(self):
        self.slide("residuals", "Residuals say which cells disagree",
                   book_section="s-residuals-from-a-chi-square-test")
        f = kit.formula(r"r_i = \frac{O_i - E_i}{\sqrt{E_i}}")
        sub = kit.prose(r"Approximately $N(0,1)$ under $H_0$. $X^2 = \sum_i r_i^2$.", size=th.SIZE_SMALL,
                        color=th.INK_3, width=4.6)
        res = [(o - 10) / np.sqrt(10) for o in DIE]
        ax = kit.axes([0.4, 6.6, 1], [-2.6, 2.6, 1], width=6.6, height=4.0, y_numbers=[-2, -1, 0, 1, 2])
        band = VGroup(DashedLine(ax.c2p(0.4, 2), ax.c2p(6.6, 2), color=th.BAD, stroke_width=2.5),
                      DashedLine(ax.c2p(0.4, -2), ax.c2p(6.6, -2), color=th.BAD, stroke_width=2.5))
        zero = Line(ax.c2p(0.4, 0), ax.c2p(6.6, 0), color=th.INK_3, stroke_width=2)
        bars = VGroup()
        tags = VGroup()
        for i, v in enumerate(res, start=1):
            b0, b1 = ax.c2p(i - 0.3, 0), ax.c2p(i + 0.3, v)
            rect = Rectangle(width=b1[0] - b0[0], height=abs(b1[1] - b0[1]), fill_color=self.color,
                             fill_opacity=0.4, stroke_color=self.color, stroke_width=1.5)
            rect.move_to([(b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2, 0])
            bars.add(rect)
            tag = kit.math_label(f"{v:.2f}", size=th.SIZE_LABEL - 2, color=self.color)
            tag.next_to(rect, UP if v > 0 else DOWN, buff=0.08)
            tags.add(tag)
        faces = VGroup(*[kit.math_label(str(i), size=th.SIZE_LABEL - 2, color=th.INK_3)
                         .move_to(ax.c2p(i, -2.45)) for i in range(1, 7)])
        plot = VGroup(ax, band, zero, bars, tags, faces)
        verdict = kit.prose(r"The die: no face beyond $\pm 2$, matching $X^2 = 6.4$ on 5 degrees of freedom.",
                            size=th.SIZE_SMALL, color=th.INK_2, width=4.6)
        side = VGroup(f, sub, verdict).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(side, plot).arrange(RIGHT, buff=0.8)
        self.place(row)
        with self.narrate(
            "A single X² says whether a table disagrees with the hypothesis, not where. "
            "The Pearson residual is one cell's standardised gap before squaring, and X² is the sum of their "
            "squares. "
            "Under the null, each behaves roughly like a standard normal, so a value beyond about 2 marks a cell "
            "worth a closer look. "
            "For the school tier's die, the six residuals run from minus 1.26 to 1.58. "
            "No face stands out, which matches a statistic of 6.4 that was not significant."
        ) as t:
            self.play(Write(f), run_time=1.0)
            t.wait_until("The Pearson residual")
            self.play(FadeIn(sub), run_time=0.6)
            t.wait_until("Under the null")
            self.play(Create(ax), Create(zero), Create(band), FadeIn(faces), run_time=1.0)
            t.wait_until("For the school")
            self.play(LaggedStart(*[GrowFromEdge(b, DOWN if v > 0 else UP) for b, v in zip(bars, res)],
                                  lag_ratio=0.15), FadeIn(tags), run_time=1.6)
            t.wait_until("No face stands")
            self.play(FadeIn(verdict), run_time=0.7)

    def assumptions(self):
        self.slide("assumptions", "Assumptions, and when they fail", book_section="s-assumptions-and-when-they-fail")
        items = kit.bullets(
            [
                r"\textbf{Independent trials.} Before-and-after data on the same patients need McNemar's test.",
                r"\textbf{The design named correctly.} Independence or homogeneity changes the conclusion, "
                r"not the arithmetic.",
                r"\textbf{Expected counts large enough.} Comfortably above 5, or use Fisher's exact test.",
                r"\textbf{Degrees of freedom counted.} Forgetting $-m$ makes the test too conservative.",
                r"\textbf{Boxes exclusive and exhaustive.} Every unit in exactly one box.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five assumptions carry the argument. "
            "The trials must be independent: the same patients measured before and after treatment need a "
            "paired method such as McNemar's test. "
            "The design must be named correctly, because it decides what the p-value supports. "
            "The expected counts must be large enough for the limit to apply. "
            "Estimated parameters must come off the degrees of freedom, or the test is too conservative. "
            "And every unit must land in exactly one box, with no real category left off the table."
        ) as t:
            for row, cue in zip(items, ["The trials must", "The design must", "The expected counts",
                                        "Estimated parameters", "And every unit"]):
                t.wait_until(cue)
                self.play(FadeIn(row, shift=RIGHT * 0.15), run_time=0.6)

    def worked_example(self):
        self.slide("worked-example", "The stream table, checked", book_section="s-a-worked-example")
        t_ = np.array(TABLE, dtype=float)
        x2, pval, dof, exp = stats.chi2_contingency(t_, correction=False)
        res = (t_ - exp) / np.sqrt(exp)
        shown = float(f"{x2:.2f}")
        calc = kit.Derivation(
            [
                rf"X^2 &= {shown:.2f}, \qquad df = (3-1)(2-1) = {dof}",
                r"P(\chi^2_2 > x) &= e^{-x/2}",
                rf"p &= e^{{-{shown:.2f}/2}} \approx {pval:.4f}",
            ],
            size=th.SIZE_MATH_SMALL,
        )
        bw, bh, gap = 1.9, 1.0, 0.14
        cells = VGroup()
        nums = VGroup()
        for i in range(3):
            for j in range(2):
                v = float(res[i, j])
                col = self.color if v > 0 else self.colors[1]
                box = _cell_box(bw, bh, fill=col, stroke=col, opacity=min(abs(v) / 2.0, 1) * 0.55 + 0.05)
                box.move_to([j * (bw + gap), -i * (bh + gap), 0])
                cells.add(box)
                nums.add(kit.math_label(f"{v:+.2f}", size=th.SIZE_BODY, color=th.INK).move_to(box))
        rl = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(cells[2 * i], LEFT, buff=0.25)
                      for i, s in enumerate(STREAMS)])
        cl = VGroup(*[kit.label(s, size=th.SIZE_SMALL, color=th.INK_2).next_to(cells[j], UP, buff=0.18)
                      for j, s in enumerate(["Boys", "Girls"])])
        cl[1].align_to(cl[0], UP)
        title = kit.label("Pearson residuals", size=th.SIZE_LABEL, color=th.INK_3, weight=SEMIBOLD)
        grid = VGroup(cells, nums, rl, cl)
        title.next_to(grid, UP, buff=0.35).align_to(grid, LEFT)
        right = VGroup(title, grid)
        note = kit.prose(r"Science carries the largest gaps: more boys and fewer girls than independence "
                         r"predicts.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        left = VGroup(calc, note).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9)
        self.place(row)
        with self.narrate(
            "Back to the stream and gender table from the school tier, checked with scipy. "
            f"It reproduces X² of {shown:.2f} on 2 degrees of freedom. "
            "For 2 degrees of freedom the chi-square tail has a closed form: e to the minus x over 2. "
            f"So the p-value is e to the minus {shown / 2:.2f}, about {pval:.4f}. "
            "The residuals show where that comes from. "
            "Science sits at about plus and minus 1.8, the largest gaps in the table. "
            "Arts adds about 1.4 each way, and Commerce hardly contributes."
        ) as t:
            t.wait_until("It reproduces")
            self.play(calc.show(0), run_time=1.0)
            t.wait_until("For 2 degrees")
            self.play(calc.show(1), run_time=1.0)
            t.wait_until("So the p-value")
            self.play(calc.show(2), run_time=1.0)
            t.wait_until("The residuals show")
            self.play(FadeIn(title), FadeIn(rl), FadeIn(cl), FadeIn(cells), run_time=0.8)
            t.wait_until("Science sits")
            self.play(FadeIn(nums[0]), FadeIn(nums[1]), Indicate(VGroup(cells[0], cells[1]), scale_factor=1.03),
                      FadeIn(note), run_time=1.0)
            t.wait_until("Arts adds")
            self.play(FadeIn(nums[4]), FadeIn(nums[5]), run_time=0.6)
            self.play(FadeIn(nums[2]), FadeIn(nums[3]), run_time=0.6)
