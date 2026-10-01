"""Chapter 2, postgraduate tier: plug-in functionals, influence functions, Huber.

Teaches from content/chapters/02-summarising-one-variable/postgrad.md.

Numbers (checked with scipy/numpy): for standard normal, phi(0) = 0.3989 so
the asymptotic variance of the sample median is 0.25/phi(0)^2 = pi/2 = 1.571,
against Var(x-bar) = 1. Influence function of the mean at mu = 0 is the
identity; of the median it is sign(x)/(2 phi(0)), bounded by 1.253. Huber
psi_k with k = 1.5 caps at ±1.5. Reading-challenge illustration reused only
as motivation (mean moves, median holds); no new sample numbers.
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

PHI0 = float(stats.norm.pdf(0))
MED_ASYM_VAR = 0.25 / PHI0**2
IF_MED_BOUND = 1 / (2 * PHI0)


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Summarising one variable, as functionals. Which few numbers can stand in for a thousand? "
                "The school and undergraduate lectures already compared means, medians, and spreads on a "
                "concrete sample. "
                "This lecture puts every summary behind one construction: a functional of the empirical "
                "measure, with influence functions and breakdown points as the language of robustness."
            )
        )
        self.empirical_measure()
        self.plugin()
        self.glivenko()
        self.influence_def()
        self.if_mean()
        self.if_median()
        self.m_estimators()
        self.quantile_asymp()
        self.breakdown()
        self.conditions()
        self.closing_slide(
            [
                r"Every summary is $T(\mathbb{P}_n)$ for a functional $T$.",
                r"Glivenko–Cantelli: $\hat F_n$ converges uniformly to $F$.",
                r"Bounded influence function $\Leftrightarrow$ infinitesimal robustness.",
                r"Breakdown point $\le 1/2$ for any translation-equivariant location estimator.",
            ],
            narration=(
                "Here is what to keep. Every summary in this chapter is a functional of the empirical "
                "measure. "
                "Glivenko–Cantelli says the empirical distribution converges uniformly to F. "
                "A bounded influence function is the formal content of infinitesimal robustness, and it is "
                "why the median resists a single far outlier while the mean does not. "
                "No translation-equivariant location estimator can beat a breakdown point of one half. "
                "Huber's loss sits between them, with a tuning constant that trades efficiency for robustness. "
                "Keep the plug-in picture, the influence function, and the breakdown ceiling as one "
                "vocabulary when you meet estimators later in the course. "
                "Next: how two quantities move together."
            ),
            stepping_up=(
                r"Research asks what happens when contamination is a fixed fraction of a large sample, "
                r"and when you see only a private or streamed summary."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def empirical_measure(self):
        self.slide("empirical-measure", "The empirical measure",
                   book_section="s-the-empirical-measure-and-the-plug-in-principle")
        f = kit.formula(r"\mathbb{P}_n = \frac{1}{n}\sum_{i=1}^{n}\delta_{X_i}")
        note = kit.prose(
            r"A genuine probability measure putting mass $1/n$ on each observed point. "
            r"For every measurable $A$, $\mathbb{E}[\mathbb{P}_n(A)] = P(A)$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=11.5,
        )
        # Draw n point masses on a line (stems go up into reserved gap below the formula).
        line = NumberLine(x_range=[0, 10, 1], length=10, color=th.INK_3, stroke_width=th.STROKE_AXIS,
                          include_numbers=False)
        vals = [1.2, 2.5, 2.5, 4.0, 5.5, 7.8, 8.5]
        masses = VGroup()
        for v in vals:
            x = line.n2p(v)
            stem = Line(x, x + UP * 0.85, color=self.color, stroke_width=3)
            head = Dot(x + UP * 0.85, radius=0.08, color=self.color)
            masses.add(VGroup(stem, head))
        masses[2].shift(RIGHT * 0.15)
        mass_label = kit.math_label(r"\tfrac{1}{n}\ \text{each}", size=th.SIZE_LABEL - 2, color=self.color)
        edf_note = kit.prose(
            r"$\hat F_n(x) = \mathbb{P}_n\big((-\infty, x]\big)$ is the special case.",
            size=th.SIZE_SMALL, color=self.color, width=None,
        )
        # Formula, then gap for stems, line, label, prose — stems never climb into note.
        gap = Rectangle(width=10, height=1.05, stroke_opacity=0, fill_opacity=0)
        col = VGroup(f, gap, line, mass_label, note, edf_note).arrange(DOWN, buff=0.28)
        self.place(col)
        for m, v in zip(masses, vals):
            x = line.n2p(v if m is not masses[2] else 2.5)
            if m is masses[2]:
                x = x + RIGHT * 0.15
            m[0].put_start_and_end_on(x, x + UP * 0.85)
            m[1].move_to(x + UP * 0.85)
        with self.narrate(
            "The undergraduate tier treated each summary as a separate formula. "
            "What is missing is one object that generates them all. "
            "Every observation induces a point mass at its value. "
            "The empirical measure is the average of those point masses: mass 1 over n on each observed "
            "point. "
            "It is a genuine probability measure, and it is unbiased for the true law in the strongest "
            "sense available: for every measurable set A, its mass on A has expectation P of A. "
            "The empirical distribution function from the last lecture is the special case where A is the "
            "half-line up to x."
        ) as t:
            t.wait_until("Every observation")
            self.play(Write(f), run_time=1.2)
            t.wait_until("The empirical measure")
            self.play(Create(line), FadeIn(mass_label), run_time=0.9)
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in masses], lag_ratio=0.12), run_time=1.6)
            self.play(FadeIn(note), run_time=0.8)
            t.wait_until("The empirical distribution")
            self.play(FadeIn(edf_note), run_time=0.8)

    def plugin(self):
        self.slide("plugin", "The plug-in principle",
                   book_section="s-the-empirical-measure-and-the-plug-in-principle")
        idea = kit.formula(r"\text{sample statistic} = T(\mathbb{P}_n)")
        rows = [
            (r"mean", r"$T(F)=\int x\,dF(x)$", r"$T(\mathbb{P}_n)=\bar X$"),
            (r"median", r"$T(F)=F^{-1}(1/2)$", r"$T(\mathbb{P}_n)=\text{sample median}$"),
            (r"variance", r"$T(F)=\int(x-T_1(F))^2\,dF$", r"$T(\mathbb{P}_n)=m_2$"),
        ]
        tab = kit.table(
            [[a, b, c] for a, b, c in rows],
            header=["functional", r"$T(F)$", r"$T(\mathbb{P}_n)$"],
            align=["l", "c", "c"],
            col_gap=0.7,
        )
        foot = kit.prose(
            r"Every summary in this chapter, and every estimator later, is $T(\mathbb{P}_n)$ for some $T$.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(idea, tab, foot).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "A statistical functional T maps distributions to numbers. "
            "The mean functional integrates x against F. "
            "The median functional takes the inverse of F at one half. "
            "The variance functional integrates squared deviations from the mean. "
            "The plug-in principle produces a statistic by evaluating T at the empirical measure instead of "
            "at the truth. "
            "That recovers x̄, the sample median, and m 2. "
            "Nothing in the construction forces T to be a location functional: any map from laws to numbers "
            "is fair game. "
            "Every summary in this chapter is T of P n for some choice of T."
        ) as t:
            t.wait_until("A statistical functional")
            self.play(Write(idea), run_time=1.0)
            t.wait_until("The mean functional")
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), FadeIn(VGroup(*tab.cells[1])),
                      run_time=0.9)
            t.wait_until("The median functional")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The variance functional")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)
            t.wait_until("The plug-in principle")
            self.play(FadeIn(foot), run_time=0.8)

    def glivenko(self):
        self.slide("glivenko", "Glivenko–Cantelli: uniform convergence",
                   book_section="s-the-empirical-measure-and-the-plug-in-principle")
        thm = kit.callout(
            "theorem",
            r"For i.i.d. real-valued $X_i$ with distribution $F$, "
            r"$\displaystyle\sup_x |\hat F_n(x) - F(x)| \xrightarrow{\mathrm{a.s.}} 0$.",
            self.tier, title="Glivenko–Cantelli", width=12.0, size=th.SIZE_SMALL,
        )
        ax = kit.axes([-3, 3, 1], [0, 1.05, 0.25], width=9.0, height=3.2,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3], y_numbers=[0, 0.25, 0.5, 0.75, 1])
        true_curve = ax.plot(stats.norm.cdf, x_range=[-3, 3], color=th.INK_4, stroke_width=th.STROKE_CURVE)
        r = kit.rng(2201)
        sample = np.sort(r.normal(0, 1, 40))
        pts = [ax.c2p(-3, 0)]
        for i, v in enumerate(sample):
            y = (i + 1) / 40
            if i == 0:
                pts.append(ax.c2p(v, 0))
            else:
                pts.append(ax.c2p(v, i / 40))
            pts.append(ax.c2p(v, y))
        pts.append(ax.c2p(3, 1))
        step = VMobject(color=self.color, stroke_width=th.STROKE_CURVE)
        step.set_points_as_corners(pts)
        key = kit.legend([(r"F", th.INK_4), (r"\hat F_{40}", self.color)])
        note = kit.prose(
            r"The whole distribution function, not only its value at one point, is estimated uniformly. "
            r"No moment condition beyond $F$ being a distribution on $\mathbb{R}$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        col = VGroup(thm, VGroup(ax, true_curve, step), note).arrange(DOWN, buff=0.4)
        self.place(col)
        key.next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        with self.narrate(
            "The plug-in principle is only as trustworthy as the empirical measure's resemblance to the "
            "truth. "
            "Glivenko–Cantelli is the reason that resemblance can be trusted. "
            "For i.i.d. real-valued observations, the supremum over x of the absolute gap between the "
            "empirical distribution and F goes to zero almost surely. "
            "Here is F, a standard normal, and the empirical distribution from 40 draws. "
            "The whole curve is estimated uniformly, and the result needs no moment condition. "
            "It is sometimes called the fundamental theorem of statistics for exactly that reason: "
            "once you control the whole empirical distribution, every continuous functional of F becomes "
            "a candidate for consistent estimation by plug-in."
        ) as t:
            t.wait_until("Glivenko–Cantelli is")
            self.play(FadeIn(thm, shift=UP * 0.1), run_time=0.9)
            t.wait_until("For i.i.d.")
            self.play(Create(ax), Create(true_curve), FadeIn(key), run_time=1.0)
            t.wait_until("Here is F")
            self.play(Create(step), run_time=1.6)
            t.wait_until("The whole curve")
            self.play(FadeIn(note), run_time=0.8)

    def influence_def(self):
        self.slide("influence-def", "The influence function",
                   book_section="s-the-influence-function")
        contam = kit.formula(r"F_{\epsilon,x} = (1-\epsilon)F + \epsilon\,\delta_x")
        iff = kit.formula(
            r"IF(x; T, F) = \lim_{\epsilon\to 0^+} \frac{T(F_{\epsilon,x}) - T(F)}{\epsilon}"
        )
        words = kit.prose(
            r"The Gateaux derivative of $T$ at $F$ in the direction of a point-mass contamination at $x$. "
            r"It measures how an infinitesimal bad observation moves $T$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        # Small picture: F and a spike at x.
        ax = kit.axes([-4, 4, 1], [0, 0.45, 0.1], width=8.0, height=2.4, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4])
        dens = kit.density(ax, stats.norm.pdf, color=self.colors[1], fill_opacity=0.12)
        spike = Line(ax.c2p(2.5, 0), ax.c2p(2.5, 0.4), color=th.BAD, stroke_width=4)
        spike_tag = kit.math_label(r"\epsilon\,\delta_x", size=th.SIZE_LABEL, color=th.BAD)
        spike_tag.next_to(spike, UP, buff=0.1)
        col = VGroup(contam, iff, words, VGroup(ax, dens, spike, spike_tag)).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.narrate(
            "Uniform consistency as n grows says nothing about how a functional responds to one bad "
            "observation at finite n. "
            "Contaminate F with a point mass at x, with weight epsilon. "
            "The influence function is the Gateaux derivative of T at F in that direction: the rate at which "
            "T moves as epsilon leaves zero. "
            "It is the precise measure of how an infinitesimal contamination at x shifts the functional. "
            "Large influence at some x means a single observation there can dominate the estimator; "
            "bounded influence is the infinitesimal form of robustness."
        ) as t:
            t.wait_until("Contaminate F")
            self.play(Write(contam), run_time=1.0)
            self.play(Create(ax), FadeIn(dens), Create(spike), FadeIn(spike_tag), run_time=1.2)
            t.wait_until("The influence function")
            self.play(Write(iff), run_time=1.4)
            t.wait_until("It is the precise")
            self.play(FadeIn(words), run_time=0.8)

    def if_mean(self):
        self.slide("if-mean", "The mean's influence function is unbounded",
                   book_section="s-the-influence-function")
        d = kit.Derivation(
            [
                r"T(F) &= \int y\,dF(y)",
                r"T(F_{\epsilon,x}) &= (1-\epsilon)\mu + \epsilon x",
                r"IF(x;\text{mean},F) &= x - \mu",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.4,
        )
        ax = kit.axes([-4, 4, 1], [-4, 4, 1], width=5.2, height=3.4,
                      x_numbers=[-4, -2, 0, 2, 4], y_numbers=[-4, -2, 0, 2, 4],
                      x_label="x", y_label=r"IF")
        line = ax.plot(lambda x: x, x_range=[-4, 4], color=th.BAD, stroke_width=th.STROKE_CURVE)
        note = kit.prose(
            r"Unbounded in $x$: an infinitesimal contamination far enough out moves the mean by an "
            r"arbitrarily large amount. Formal content of breakdown point $0$.",
            size=th.SIZE_SMALL, color=th.INK_3, width=5.5,
        )
        right = VGroup(VGroup(ax, line), note).arrange(DOWN, buff=0.35)
        row = VGroup(d, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "For the mean functional, the contaminated value is exactly one minus epsilon times μ, plus "
            "epsilon times x. "
            "It is linear in epsilon, so the influence function is x minus μ. "
            "That grows without bound as x goes to infinity. "
            "An infinitesimal amount of contamination, placed far enough out, moves the mean by an "
            "arbitrarily large amount. "
            "Unboundedness of the influence function is the formal statement of the mean's fragility."
        ) as t:
            t.wait_until("For the mean")
            self.play(d.show(0), run_time=0.8)
            t.wait_until("the contaminated value")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("It is linear")
            self.play(d.show(2), Create(ax), Create(line), run_time=1.4)
            t.wait_until("An infinitesimal")
            self.play(FadeIn(note), run_time=0.8)

    def if_median(self):
        self.slide("if-median", "The median's influence function is bounded",
                   book_section="s-the-influence-function")
        f = kit.formula(
            r"IF(x;\text{median},F) = \frac{\operatorname{sign}(x-\theta)}{2f(\theta)}"
        )
        bound = kit.prose(
            rf"Magnitude at most $1/(2f(\theta))$. For standard normal: "
            rf"$1/(2\phi(0)) \approx {IF_MED_BOUND:.2f}$.",
            size=th.SIZE_SMALL, color=self.color, width=6.0,
        )
        claim = kit.prose(
            r"Whether the contaminating point sits immediately past $\theta$ or arbitrarily far away, its "
            r"effect on the median is capped. Bounded influence is the formal content of robustness.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.0,
        )
        ax = kit.axes([-4, 4, 1], [-2, 2, 1], width=5.4, height=3.4,
                      x_numbers=[-4, -2, 0, 2, 4], y_numbers=[-2, -1, 0, 1, 2],
                      x_label="x", y_label=r"IF")
        b = IF_MED_BOUND
        left = ax.plot(lambda x: -b, x_range=[-4, -0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        right = ax.plot(lambda x: b, x_range=[0.02, 4], color=self.color, stroke_width=th.STROKE_CURVE)
        # Mean IF for contrast (scaled down visually we show dashed).
        mean_if = ax.plot(lambda x: x, x_range=[-2, 2], color=th.BAD, stroke_width=2)
        mean_if.set_stroke(opacity=0.45)
        key = kit.legend([(r"median", self.color), (r"mean", th.BAD)])
        plot = VGroup(ax, left, right, mean_if)
        text = VGroup(f, bound, claim).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(text, plot).arrange(RIGHT, buff=0.6)
        self.place(row)
        key.next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        with self.narrate(
            "For the median, with a density continuous and positive at the median θ, the influence "
            "function is the sign of x minus θ, over twice the density at θ. "
            "Its magnitude never exceeds 1 over 2 f of θ, a constant that does not depend on how far x is "
            "from θ. "
            "For a standard normal that bound is about 1.25. "
            "Moving a contaminating point from immediately past θ to infinity changes its effect on the "
            "median hardly at all. "
            "That is exactly what a bounded influence function means, and it is why the sample median "
            "barely moved when one student read 97 pages."
        ) as t:
            t.wait_until("For the median")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Its magnitude")
            self.play(Create(ax), Create(left), Create(right), Create(mean_if), FadeIn(key), FadeIn(bound),
                      run_time=1.4)
            t.wait_until("Moving a contaminating")
            self.play(FadeIn(claim), run_time=0.8)

    def m_estimators(self):
        self.slide("m-estimators", "M-estimators and Huber's loss",
                   book_section="s-m-estimators-and-huber-s-loss")
        defn = kit.formula(r"\hat\theta = \operatorname*{arg\,min}_\theta \sum_i \rho(X_i - \theta)")
        cases = kit.prose(
            r"$\rho(u)=u^2/2$ recovers the mean. $\rho(u)=|u|$ recovers the median.",
            size=th.SIZE_SMALL, color=th.INK_3, width=6.0,
        )
        huber = kit.formula(
            r"\psi_k(u) = \max(-k,\min(k,u))",
            size=th.SIZE_MATH_SMALL,
        )
        huber_note = kit.prose(
            r"Huber: quadratic near zero, linear with capped slope beyond $k$. "
            r"Bounded $\psi$ gives a bounded influence function.",
            size=th.SIZE_SMALL, color=self.color, width=6.0,
        )
        ax = kit.axes([-4, 4, 1], [-2.5, 2.5, 1], width=5.4, height=3.6,
                      x_numbers=[-4, -2, 0, 2, 4], y_numbers=[-2, -1, 0, 1, 2],
                      x_label="u", y_label=r"\psi")
        k = 1.5
        mean_psi = ax.plot(lambda u: u, x_range=[-2.4, 2.4], color=th.BAD, stroke_width=2)
        mean_psi.set_stroke(opacity=0.4)
        med_psi = VGroup(
            ax.plot(lambda u: -1.0, x_range=[-4, -0.02], color=th.INK_4, stroke_width=2),
            ax.plot(lambda u: 1.0, x_range=[0.02, 4], color=th.INK_4, stroke_width=2),
        )
        hub = VGroup(
            ax.plot(lambda u: -k, x_range=[-4, -k], color=self.color, stroke_width=th.STROKE_CURVE),
            ax.plot(lambda u: u, x_range=[-k, k], color=self.color, stroke_width=th.STROKE_CURVE),
            ax.plot(lambda u: k, x_range=[k, 4], color=self.color, stroke_width=th.STROKE_CURVE),
        )
        key = kit.legend([(r"Huber\ k=1.5", self.color), (r"mean", th.BAD), (r"median", th.INK_4)])
        left = VGroup(defn, cases, huber, huber_note).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, VGroup(ax, mean_psi, med_psi, hub)).arrange(RIGHT, buff=0.55)
        self.place(row)
        key.next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        with self.narrate(
            "Both the mean and the median are special cases of a broader family. "
            "An M-estimator minimises a sum of losses rho of X i minus theta. "
            "Quadratic loss recovers the mean; absolute loss recovers the median. "
            "Huber's loss interpolates: quadratic near the centre, and linear with a capped slope beyond a "
            "tuning constant k. "
            "Here is psi, the derivative of rho, for k equals 1.5. "
            "Because psi is bounded by k, the resulting estimator has a bounded influence function. "
            "As k goes to infinity you recover the mean; as k goes to zero you recover the median. "
            "The tuning constant is a dial between efficiency and robustness, not a way to avoid the trade-off."
        ) as t:
            t.wait_until("An M-estimator")
            self.play(Write(defn), FadeIn(cases), run_time=1.2)
            t.wait_until("Huber's loss")
            self.play(Write(huber), FadeIn(huber_note), run_time=1.2)
            t.wait_until("Here is psi")
            self.play(Create(ax), Create(mean_psi), FadeIn(med_psi), Create(hub), FadeIn(key), run_time=1.6)

    def quantile_asymp(self):
        self.slide("quantile-asymp", "Why a flat density makes a quantile hard",
                   book_section="s-asymptotic-normality-of-sample-quantiles")
        f = kit.formula(
            r"\sqrt{n}\big(\hat\xi_p - \xi_p\big) \xrightarrow{d} "
            r"N\!\left(0,\ \frac{p(1-p)}{f(\xi_p)^2}\right)"
        )
        note = kit.prose(
            r"Binomial variance $p(1-p)$ from $\hat F_n(\xi_p)$; the $1/f(\xi_p)^2$ converts that into "
            r"position along the $x$-axis.",
            size=th.SIZE_SMALL, color=th.INK_3, width=12.0,
        )
        # Two densities: peaked vs flat near the median.
        ax1 = kit.axes([-3, 3, 1], [0, 0.55, 0.1], width=5.2, height=2.4, show_y_axis=False,
                       x_numbers=[-2, 0, 2])
        ax2 = kit.axes([-3, 3, 1], [0, 0.55, 0.1], width=5.2, height=2.4, show_y_axis=False,
                       x_numbers=[-2, 0, 2])
        peaked = kit.density(ax1, lambda x: stats.norm.pdf(x, 0, 0.6), color=self.color, fill_opacity=0.15)
        flat = kit.density(ax2, lambda x: stats.norm.pdf(x, 0, 1.8), color=self.colors[1], fill_opacity=0.15)
        v1 = float(0.25 / (stats.norm.pdf(0, 0, 0.6) ** 2))
        v2 = float(0.25 / (stats.norm.pdf(0, 0, 1.8) ** 2))
        t1 = kit.prose(rf"peaked: asym.\ var.\ $\approx {v1:.2f}$", size=th.SIZE_LABEL, color=self.color,
                       width=None)
        t2 = kit.prose(rf"flat: asym.\ var.\ $\approx {v2:.2f}$", size=th.SIZE_LABEL, color=self.colors[1],
                       width=None)
        c1 = VGroup(t1, VGroup(ax1, peaked)).arrange(DOWN, buff=0.2)
        c2 = VGroup(t2, VGroup(ax2, flat)).arrange(DOWN, buff=0.2)
        plots = VGroup(c1, c2).arrange(RIGHT, buff=0.7)
        compare = kit.prose(
            rf"For $N(0,1)$, median asym.\ variance $={MED_ASYM_VAR:.2f}$ against "
            rf"$\operatorname{{Var}}(\bar X)=1$. Means and quantiles fail in different places.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.0,
        )
        col = VGroup(f, note, plots, compare).arrange(DOWN, buff=0.35)
        self.place(col)
        with self.narrate(
            "For a sample quantile, under a density positive at the population quantile, the root-n error "
            "is asymptotically normal. "
            "The variance is p times one minus p, over the density at the quantile, squared. "
            "Where the density is peaked, the quantile is pinned down precisely. "
            "Where the density is flat, many x values look nearly as good, and the asymptotic variance "
            "blows up. "
            "For a standard normal, the median's asymptotic variance is about 1.57, against 1 for the mean. "
            "Means and quantiles fail in different places, because they are governed by different "
            "local-versus-global properties of F."
        ) as t:
            t.wait_until("For a sample quantile")
            self.play(Write(f), run_time=1.4)
            self.play(FadeIn(note), run_time=0.7)
            t.wait_until("Where the density is peaked")
            self.play(FadeIn(c1), run_time=0.9)
            t.wait_until("Where the density is flat")
            self.play(FadeIn(c2), run_time=0.9)
            t.wait_until("For a standard normal")
            self.play(FadeIn(compare), run_time=0.8)

    def breakdown(self):
        self.slide("breakdown", "Breakdown point, defined properly",
                   book_section="s-breakdown-point-defined-properly")
        f = kit.formula(
            r"\epsilon_n^*(T_n,x) = \frac{1}{n}\min\Big\{m : "
            r"\sup_{x'}\|T_n(x')-T_n(x)\|=\infty\Big\}"
        )
        rows = kit.table(
            [
                [r"mean", r"$1/n$", r"$\to 0$"],
                [r"median", r"$\approx 1/2$", r"$\to 1/2$"],
            ],
            header=["estimator", r"$\epsilon_n^*$", "limit"],
            align=["l", "c", "c"],
            col_gap=0.8,
        )
        cap = kit.prose(
            r"No translation-equivariant estimator exceeds $1/2$: past that threshold an adversary can "
            r"swap the roles of good and bad points and shift them arbitrarily.",
            size=th.SIZE_SMALL, color=self.color, width=12.0,
        )
        col = VGroup(f, rows, cap).arrange(DOWN, buff=0.55)
        self.place(col)
        with self.narrate(
            "The finite-sample breakdown point is the smallest corrupted fraction that can send the "
            "estimator arbitrarily far from its value on the clean sample. "
            "For the mean, corrupting a single point already achieves this, so the rate is 1 over n, which "
            "goes to zero. "
            "For the median, fewer than half is not enough, and a bit more than half is, so the rate tends "
            "to one half. "
            "No translation-equivariant estimator can exceed one half. "
            "Past that threshold, an adversary can construct a corrupted sample that looks exactly like an "
            "uncorrupted one with the roles reversed and shifted, and no equivariant procedure can tell them "
            "apart."
        ) as t:
            t.wait_until("The finite-sample")
            self.play(Write(f), run_time=1.4)
            t.wait_until("For the mean")
            self.play(FadeIn(rows.rules), FadeIn(VGroup(*rows.cells[0])), FadeIn(VGroup(*rows.cells[1])),
                      run_time=0.9)
            t.wait_until("For the median")
            self.play(FadeIn(VGroup(*rows.cells[2])), run_time=0.7)
            t.wait_until("No translation-equivariant")
            self.play(FadeIn(cap), run_time=0.8)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Median IF needs $f(\theta)>0$.} A flat or gapped density at the median makes "
                r"the bound, and $\sqrt{n}$-normality, fail.",
                r"\textbf{Discrete $F$.} A jump at $\xi_p$ breaks the normal limit; the quantile may not "
                r"even be unique.",
                r"\textbf{Huber's $k$ is not free.} Every $k$ trades bounded influence against efficiency "
                r"under a clean model.",
                r"\textbf{Glivenko–Cantelli gives no rate.} Uniform convergence is guaranteed; a "
                r"distribution-free rate needs DKW or more.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            buff=0.38,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Four places the conditions bite. "
            "The median's influence function needs a positive density at the median; a flat region or a gap "
            "makes the bound, and the root-n normal limit, fail. "
            "Discrete distributions break quantile asymptotics outright, and the population quantile may not "
            "even be unique. "
            "Huber's tuning constant is not free: every value of k trades robustness against efficiency, "
            "and no value achieves both extremes at once. "
            "And Glivenko–Cantelli gives no rate: uniform convergence is guaranteed, but a distribution-free "
            "rate needs an extra tool such as the Dvoretzky–Kiefer–Wolfowitz inequality."
        ) as t:
            for i, cue in enumerate([
                "The median's influence",
                "Discrete distributions",
                "Huber's tuning",
                "And Glivenko–Cantelli",
            ]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.55)
