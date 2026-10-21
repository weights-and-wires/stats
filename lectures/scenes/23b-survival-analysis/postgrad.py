"""Chapter 23b, postgraduate tier: censoring, Kaplan-Meier, log-rank, Cox.

Teaches from content/chapters/23b-survival-analysis/postgrad.md.
Checked with numpy/scipy (see the running example, times in months, + censored):
group A = 3, 5, 5, 8+, 10, 14+; group B = 6, 9+, 12, 16, 20+, 24+.
Exponential fits: lambda_A = 4/45 = 0.089, lambda_B = 3/87 = 0.034 per month.
Kaplan-Meier, group A: S(3) = 0.833 (SE 0.152), S(5) = 0.500 (SE 0.204),
S(10) = 0.250 (SE 0.204); Nelson-Aalen 0.167, 0.567, 1.067; at t = 10,
exp(-1.067) = 0.344 against S = 0.250; median 5 months.
Log-rank (pooled death times 3, 5, 6, 10, 12, 16): O = 3, E = 4.724,
V = 1.301, statistic 2.29, p = 0.131.
Cox, z = 1 for B: Efron beta = -1.283, hazard ratio 0.277, SE 0.886;
Breslow beta = -1.248; Breslow score at zero is O - E = -1.724, score
statistic 2.20 against log-rank 2.29.
Competing risks, hazards 0.1 and 0.2, t = 5: 1 - exp(-0.5) = 0.393 and
cumulative incidence (0.1/0.3)(1 - exp(-1.5)) = 0.259.
"""

import numpy as np
from manim import *
from scipy import optimize, stats

import kit
from kit import theme as th

GROUP_A = [(3, 1), (5, 1), (5, 1), (8, 0), (10, 1), (14, 0)]
GROUP_B = [(6, 1), (9, 0), (12, 1), (16, 1), (20, 0), (24, 0)]
DATA = [(x, e, 0) for x, e in GROUP_A] + [(x, e, 1) for x, e in GROUP_B]


def cox_loglik(beta, ties="efron"):
    """Cox log partial likelihood for the running example (z = 1 for group B)."""
    ll = 0.0
    for t in sorted({x for x, e, z in DATA if e}):
        risk = [z for x, e, z in DATA if x >= t]
        dead = [z for x, e, z in DATA if x == t and e]
        w_r = sum(np.exp(beta * z) for z in risk)
        w_d = sum(np.exp(beta * z) for z in dead)
        d = len(dead)
        ll += sum(beta * z for z in dead)
        if ties == "efron":
            ll -= sum(np.log(w_r - k / d * w_d) for k in range(d))
        else:
            ll -= d * np.log(w_r)
    return ll


def logrank_rows():
    """Per death time: t, n, n1 (group B at risk), d, d1, E."""
    rows = []
    for t in sorted({x for x, e, z in DATA if e}):
        n = sum(1 for x, e, z in DATA if x >= t)
        n1 = sum(1 for x, e, z in DATA if x >= t and z == 1)
        d = sum(1 for x, e, z in DATA if x == t and e)
        d1 = sum(1 for x, e, z in DATA if x == t and e and z == 1)
        rows.append((t, n, n1, d, d1, d * n1 / n))
    return rows


def km_group_a_steps():
    """Kaplan-Meier steps for group A: (time, survival after the step)."""
    return [(0, 1.0), (3, 5 / 6), (5, 0.5), (10, 0.25)]


def step_curve(ax, steps, end, color, stroke=th.STROKE_CURVE):
    """A right-continuous step function as horizontal and vertical segments."""
    out = VGroup()
    for i, (t, s) in enumerate(steps):
        t_next = steps[i + 1][0] if i + 1 < len(steps) else end
        out.add(Line(ax.c2p(t, s), ax.c2p(t_next, s), color=color, stroke_width=stroke))
        if i + 1 < len(steps):
            out.add(Line(ax.c2p(t_next, s), ax.c2p(t_next, steps[i + 1][1]), color=color, stroke_width=stroke))
    return out


def censor_tick(ax, t, s, color):
    return Line(ax.c2p(t, s) + UP * 0.12, ax.c2p(t, s) + DOWN * 0.12, color=color, stroke_width=th.STROKE_CURVE)


SAY = {
    "Kaplan–Meier": "Kaplan Meier", "Nelson–Aalen": "Nelson Awlen", "Aalen": "Awlen",
    "Greenwood": "Green wood", "Schoenfeld": "Shurn feld", "Breslow": "Bres low", "Efron": "Ef ron",
    "Fine–Gray": "Fine Gray", "–": " ",
}


def respell(text):
    """The spoken form of narration: phonetic names, same sentences."""
    for k, v in SAY.items():
        text = text.replace(k, v)
    return text


class Lecture(kit.Lecture):
    def speak(self, text):
        return self.narrate(text, say=respell(text))

    def construct(self):
        self.title_slide(
            narration=(
                "Survival analysis. How do you estimate how long things last, "
                "when most of them have not failed yet?"
            )
        )
        self.censoring()
        self.hazard()
        self.likelihood()
        self.kaplan_meier()
        self.km_mle()
        self.greenwood()
        self.nelson_aalen()
        self.log_rank()
        self.cox_partial()
        self.cox_fit()
        self.competing_risks()
        self.conditions()
        self.closing_slide(
            [
                r"A censored time contributes $S(x_i)$; a death, $f(x_i)$.",
                r"Kaplan–Meier and Nelson–Aalen count deaths against the risk set.",
                r"With no ties, log-rank is the Cox score test at $\beta = 0$.",
                r"Partial likelihood cancels $\lambda_0(t)$.",
            ],
            narration=(
                "Here is what to keep. "
                "A censored subject contributes the survival probability, and a death contributes the density. "
                "Kaplan–Meier and Nelson–Aalen count deaths against the risk set. "
                "With no ties, the log-rank test is the Cox score test at beta equals zero. "
                "And the partial likelihood cancels the baseline hazard, so you estimate the effects without it. "
                "The next chapter, on missing data and the E M algorithm, treats censoring as one case of a "
                "value you never get to see."
            ),
            stepping_up=(
                "Beyond this chapter: causal survival contrasts, flexible censored-data regression, and "
                "partial identification under dependent censoring."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def censoring(self):
        self.slide("censoring", "Most subjects have not failed yet",
                   book_section="s-censoring-truncation-and-the-likelihood")
        ax = kit.axes([0, 25, 6], [0, 13, 1], width=8.2, height=4.7, x_numbers=[0, 6, 12, 18, 24],
                      show_y_axis=False, x_label=r"\text{months}")
        rows = []  # (group, time, event, row y)
        y = 12.0
        for g, data in (("A", GROUP_A), ("B", GROUP_B)):
            for x, e in data:
                rows.append((g, x, e, y))
                y -= 1
            y -= 0.6
        lines, ends, arrows = VGroup(), VGroup(), VGroup()
        cens = VGroup()
        for g, x, e, yy in rows:
            col = self.color if g == "A" else self.colors[1]
            lines.add(Line(ax.c2p(0, yy), ax.c2p(x, yy), color=col, stroke_width=3))
            if e:
                ends.add(Dot(ax.c2p(x, yy), radius=0.1, color=th.BAD))
            else:
                ring = Dot(ax.c2p(x, yy), radius=0.1, color=col, fill_opacity=1)
                ring.set_fill(th.CANVAS)
                ring.set_stroke(col, width=3)
                ends.add(ring)
                ar = Arrow(ax.c2p(x + 0.3, yy), ax.c2p(x + 2.2, yy), buff=0, color=th.INK_3, stroke_width=3,
                           max_tip_length_to_length_ratio=0.35)
                arrows.add(ar)
                cens.add(ring)
        la = kit.label("Control, A", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        lb = kit.label("Treatment, B", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD)
        la.next_to(ax.c2p(25, 9.5), RIGHT, buff=0.2)
        lb.next_to(ax.c2p(25, 3.4), RIGHT, buff=0.2)
        dot_d = Dot(radius=0.1, color=th.BAD)
        key_d = VGroup(dot_d, kit.label("death", size=th.SIZE_LABEL, color=th.INK_2)).arrange(RIGHT, buff=0.18)
        dot_c = Dot(radius=0.1, color=th.INK_3, fill_opacity=1)
        dot_c.set_fill(th.CANVAS)
        dot_c.set_stroke(th.INK_3, width=3)
        key_c = VGroup(dot_c, kit.label("censored: more than this", size=th.SIZE_LABEL, color=th.INK_2)).arrange(
            RIGHT, buff=0.18)
        key = VGroup(key_d, key_c).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        plot = VGroup(ax, lines, ends, arrows, la, lb)
        key.move_to(ax.c2p(17.5, 11.3))
        whole = VGroup(plot, key)
        self.place(whole)
        with self.speak(
            "Twelve patients, followed from enrolment, with times in months. "
            "A red dot is a death, and for those patients you observe the lifetime itself. "
            "A hollow ring is a patient still alive at the end, or lost to follow-up. "
            "For these five, the arrow says it all: you know only that the lifetime is longer than this. "
            "Drop them and you throw away the longest survivors. "
            "Treat their follow-up time as a death time, and you bias the lifetimes downwards. "
            "What you need is a likelihood that says exactly how much a censored time tells you."
        ) as t:
            self.play(Create(ax), FadeIn(la), FadeIn(lb), run_time=0.9)
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.12), run_time=2.4)
            t.wait_until("A red dot")
            self.play(FadeIn(ends, lag_ratio=0.1), FadeIn(key_d), run_time=1.6)
            t.wait_until("A hollow ring")
            self.play(FadeIn(key_c), Indicate(cens, color=th.INK_2, scale_factor=1.3), run_time=1.4)
            t.wait_until("For these five")
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=1.6)

    def hazard(self):
        self.slide("hazard", "The hazard is the rate among those at risk",
                   book_section="s-hazard-survival-and-cumulative-hazard")
        f1 = kit.formula(r"\lambda(t) = \lim_{h\downarrow 0}\frac{P(t \le T < t+h \mid T \ge t)}{h} = \frac{f(t)}{S(t)}",
                         size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"S(t) = e^{-\Lambda(t)}, \qquad f(t) = \lambda(t)\,e^{-\Lambda(t)}",
                         size=th.SIZE_MATH_SMALL, color=self.color)
        ax = kit.axes([0, 2, 0.5], [0, 2, 0.5], width=5.6, height=3.0, x_numbers=[0, 1, 2],
                      y_numbers=[0, 1, 2], x_label=r"t", y_label=r"\lambda(t)")
        c1 = ax.plot(lambda x: 0.25 / np.sqrt(x), x_range=[0.02, 2, 0.01], color=self.colors[1],
                     stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(lambda x: 0.5 + 0 * x, x_range=[0, 2], color=th.INK_3, stroke_width=th.STROKE_CURVE)
        c3 = ax.plot(lambda x: x, x_range=[0, 2], color=self.color, stroke_width=th.STROKE_CURVE)
        l1 = kit.math_label(r"k = 0.5", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(0.25, 0.9), RIGHT,
                                                                                         buff=0.15)
        l2 = kit.math_label(r"k = 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(1.9, 0.5), UP, buff=0.12)
        l3 = kit.math_label(r"k = 2", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(1.15, 1.62))
        cap = kit.prose(r"Weibull hazard $\lambda k t^{k-1}$ with $\lambda = 0.5$", size=th.SIZE_LABEL,
                        color=th.INK_3, width=6.0)
        plot = VGroup(ax, c1, c2, c3, l1, l2, l3)
        right = VGroup(plot, cap).arrange(DOWN, buff=0.3)
        col = VGroup(f1, VGroup(f2, right).arrange(RIGHT, buff=0.5)).arrange(DOWN, buff=0.45)
        self.place(col)
        with self.speak(
            "Waiting times have a natural language: the hazard. "
            "It is the event rate among those still at risk, which works out as the density over the survival function. "
            "Integrate it to get the cumulative hazard, and the three quantities determine each other. "
            "Survival is e to the minus cumulative hazard. "
            "The exponential has a constant hazard. "
            "The Weibull hazard rises when k exceeds one, and falls when k is below one."
        ) as t:
            self.play(Write(f1), run_time=2.2)
            t.wait_until("Integrate it")
            self.play(Write(f2), run_time=1.6)
            t.wait_until("The exponential")
            self.play(Create(ax), FadeIn(cap), run_time=0.8)
            self.play(Create(c2), FadeIn(l2), run_time=0.7)
            t.wait_until("The Weibull hazard")
            self.play(Create(c3), FadeIn(l3), Create(c1), FadeIn(l1), run_time=1.6)

    def likelihood(self):
        self.slide("likelihood", "A censored subject contributes S, not f",
                   book_section="s-censoring-truncation-and-the-likelihood")
        top = kit.prose(r"You observe $X_i = \min(T_i, C_i)$ and $\delta_i = \mathbf 1\{T_i \le C_i\}$. "
                        r"Independent censoring: among those still observed, the event rate is the population hazard. "
                        r"Non-informative: the censoring law is free of $\theta$. Under both:", size=th.SIZE_SMALL, width=12.4)
        like = kit.formula(r"L(\theta) \propto \prod_{i=1}^n", r"f(x_i)^{\delta_i}", r"\,", r"S(x_i)^{1-\delta_i}",
                           size=th.SIZE_MATH)
        like[1].set_color(th.BAD)
        like[3].set_color(self.color)
        b1 = Brace(like[1], DOWN, color=th.BAD)
        b2 = Brace(like[3], DOWN, color=self.color)
        t1 = kit.label("death: density", size=th.SIZE_LABEL, color=th.BAD).next_to(b1, DOWN, buff=0.12).align_to(b1, RIGHT)
        t2 = kit.label("censored: survival", size=th.SIZE_LABEL, color=self.color).next_to(b2, DOWN, buff=0.12).align_to(b2, LEFT)
        exp = kit.formula(r"\hat\lambda = \frac{d}{\sum_i x_i}, \qquad \operatorname{SE}(\hat\lambda) = \frac{\hat\lambda}{\sqrt d}",
                          size=th.SIZE_MATH_SMALL)
        nums = kit.prose(r"Control: $\hat\lambda_A = 4/45 = 0.089$. Treatment: $\hat\lambda_B = 3/87 = 0.034$ "
                         r"deaths per month.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(top, VGroup(like, b1, b2, t1, t2), exp, nums).arrange(DOWN, buff=0.4)
        self.place(col)
        with self.speak(
            "Observe the smaller of the lifetime and the censoring time, and a flag for which one it was. "
            "Censoring is independent when, among those still observed, the event rate is the population hazard. "
            "It is non-informative when its distribution does not involve the parameter. "
            "Under both conditions, the censoring factor drops out of the likelihood. "
            "A death contributes its density. "
            "A censored subject contributes its survival probability, the chance of lasting at least that long. "
            "For the exponential, the estimate is the number of deaths divided by the total time at risk. "
            "Its standard error is lambda hat over root d, so precision is counted in deaths, not subjects. "
            "In the example, the control group has four deaths in 45 months, and the treatment group three in 87."
        ) as t:
            self.play(FadeIn(top), run_time=1.0)
            t.wait_until("Under both")
            self.play(Write(like), run_time=1.6)
            t.wait_until("A death contributes")
            self.play(GrowFromCenter(b1), FadeIn(t1), run_time=0.8)
            t.wait_until("A censored subject")
            self.play(GrowFromCenter(b2), FadeIn(t2), run_time=0.8)
            t.wait_until("For the exponential")
            self.play(Write(exp), run_time=1.6)
            t.wait_until("In the example")
            self.play(FadeIn(nums), run_time=0.8)

    def kaplan_meier(self):
        self.slide("kaplan-meier", "The Kaplan–Meier product", book_section="s-the-kaplan-meier-estimator")
        ax = kit.axes([0, 16, 4], [0, 1.05, 0.25], width=6.6, height=3.8, x_numbers=[0, 4, 8, 12, 16],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\text{months}", y_label=r"\hat S(t)")
        steps = km_group_a_steps()
        curve = step_curve(ax, steps, 14, self.color)
        ticks = VGroup(censor_tick(ax, 8, 0.5, self.color), censor_tick(ax, 14, 0.25, self.color))
        med = DashedLine(ax.c2p(0, 0.5), ax.c2p(5, 0.5), color=th.INK_4, stroke_width=2)
        medl = kit.prose(r"median 5", size=th.SIZE_LABEL, color=th.INK_3, width=None).next_to(
            ax.c2p(5, 0.5), UR, buff=0.1)
        plot = VGroup(ax, curve, ticks, med, medl)
        defn = kit.formula(r"\hat S(t) = \prod_{t_j \le t}\left(1 - \frac{d_j}{n_j}\right)", size=th.SIZE_MATH_SMALL)
        l1 = kit.formula(r"\hat S(3) = 1 - \tfrac{1}{6} = 0.833", size=th.SIZE_MATH_SMALL - 4)
        l2 = kit.formula(r"\hat S(5) = 0.833\,(1 - \tfrac{2}{5}) = 0.500", size=th.SIZE_MATH_SMALL - 4)
        l3 = kit.formula(r"\hat S(10) = 0.500\,(1 - \tfrac{1}{2}) = 0.250", size=th.SIZE_MATH_SMALL - 4)
        calc = VGroup(l1, l2, l3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        right = VGroup(defn, calc).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.speak(
            "The Kaplan–Meier estimator is a product over the distinct death times. "
            "At each one, multiply by one minus the deaths over the number at risk. "
            "Take the control group. At month 3, one of six dies, and the curve drops to 0.833. "
            "At month 5, two of the five still at risk die, and the curve drops to 0.5. "
            "The patient censored at 8 counts as at risk until then, and leaves without a drop. "
            "At month 10, one of the two remaining dies, so the curve falls to 0.25. "
            "The estimated median is 5 months, where the curve first reaches one half. "
            "Beyond the censored time 14, it is undefined."
        ) as t:
            self.play(Create(ax), Write(defn), run_time=1.6)
            t.wait_until("Take the control")
            self.play(Write(l1), Create(curve[0]), Create(curve[1]), Create(curve[2]), run_time=2.0)
            t.wait_until("At month 5")
            self.play(Write(l2), Create(curve[3]), Create(curve[4]), run_time=1.8)
            t.wait_until("The patient censored")
            self.play(FadeIn(ticks[0]), run_time=0.8)
            t.wait_until("At month 10")
            self.play(Write(l3), Create(curve[5]), Create(curve[6]), run_time=1.8)
            self.play(FadeIn(ticks[1]), run_time=0.4)
            t.wait_until("The estimated median")
            self.play(Create(med), FadeIn(medl), run_time=1.2)

    def km_mle(self):
        self.slide("km-mle", "Why the product is a maximum likelihood estimator",
                   book_section="s-the-kaplan-meier-estimator")
        thm = kit.callout(
            "theorem",
            r"Under independent censoring, $\hat S$ is the nonparametric maximum likelihood estimator of $S$.",
            self.tier, title="Theorem (Kaplan and Meier, 1958)", width=12.4, size=th.SIZE_SMALL,
        )
        d = kit.Derivation(
            [
                r"L &= \prod_j h_j^{d_j}(1 - h_j)^{n_j - d_j}",
                r"\hat h_j &= d_j / n_j",
                r"S(t) &= \prod_{t_j \le t}(1 - h_j) \;\Rightarrow\; \hat S(t) = \prod_{t_j \le t}(1 - d_j/n_j)",
            ],
            size=th.SIZE_MATH_SMALL, buff=0.4,
        )
        why = kit.prose(r"Mass placed between death times only lowers the likelihood, so restrict to discrete "
                        r"hazards $h_j = P(T = t_j \mid T \ge t_j)$.", size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(thm, why, d).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.speak(
            "In what sense is this product a maximum likelihood estimator? "
            "Over all distributions, not over a parametric family. "
            "Mass placed between death times only lowers the censored likelihood. "
            "So restrict attention to discrete hazards, one at each death time. "
            "The likelihood then factorises into a product of binomial likelihoods. "
            "Each is maximised at deaths over the number at risk. "
            "Survival is the product of one minus the hazards, so invariance of the maximum likelihood "
            "estimator hands back the Kaplan–Meier product."
        ) as t:
            self.play(FadeIn(thm), run_time=1.2)
            t.wait_until("Mass placed")
            self.play(FadeIn(why), run_time=1.0)
            t.wait_until("The likelihood then")
            self.play(d.show(0), run_time=1.2)
            t.wait_until("Each is maximised")
            self.play(d.show(1), run_time=1.0)
            t.wait_until("Survival is the product")
            self.play(d.show(2), run_time=1.6)

    def greenwood(self):
        self.slide("greenwood", "Greenwood's formula for the variance", book_section="s-the-kaplan-meier-estimator")
        top = kit.prose(r"Treat $\log\hat S = \sum_j \log(1 - \hat h_j)$ as a sum of uncorrelated binomial terms, "
                        r"each with $\operatorname{Var}\log(1-\hat h_j) \approx d_j/\{n_j(n_j - d_j)\}$.",
                        size=th.SIZE_SMALL, width=12.4)
        gw = kit.formula(r"\widehat{\operatorname{Var}}\,\hat S(t) = \hat S(t)^2 \sum_{t_j \le t}"
                         r"\frac{d_j}{n_j(n_j - d_j)}", size=th.SIZE_MATH_SMALL, color=self.color)
        tab = kit.table(
            [["3", "6", "1", "0.833", "0.152"], ["5", "5", "2", "0.500", "0.204"],
             ["10", "2", "1", "0.250", "0.204"]],
            header=[r"$t_j$", r"$n_j$", r"$d_j$", r"$\hat S(t_j)$", "Greenwood SE"],
            align="c", size=th.SIZE_SMALL,
        )
        col = VGroup(top, gw, tab).arrange(DOWN, buff=0.5)
        self.place(col, "top")
        with self.speak(
            "To put an error bar on the curve, write the log of the estimator as a sum of logs. "
            "Treat the terms as uncorrelated binomial proportions, and the delta method gives each a variance. "
            "Summing them gives Greenwood's formula. "
            "For the control group, the standard error is 0.152 at month 3. "
            "It is 0.204 at month 5, and again at month 10. "
            "The estimate gets less certain as the risk set shrinks."
        ) as t:
            self.play(FadeIn(top), run_time=1.2)
            t.wait_until("Summing them")
            self.play(Write(gw), run_time=1.6)
            t.wait_until("For the control group")
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[1])), run_time=1.0)
            t.wait_until("It is 0.204")
            self.play(FadeIn(VGroup(*tab.cells[2])), run_time=0.7)
            t.wait_until("The estimate gets")
            self.play(FadeIn(VGroup(*tab.cells[3])), run_time=0.7)

    def nelson_aalen(self):
        self.slide("nelson-aalen", "Nelson–Aalen: estimate the cumulative hazard",
                   book_section="s-the-nelson-aalen-estimator")
        ax = kit.axes([0, 16, 4], [0, 1.05, 0.25], width=6.4, height=3.6, x_numbers=[0, 4, 8, 12, 16],
                      y_numbers=[0, 0.5, 1], decimals=1, x_label=r"\text{months}")
        km = step_curve(ax, km_group_a_steps(), 14, self.color)
        na_steps = [(0, 1.0)] + [(t, float(np.exp(-L))) for t, L in ((3, 1 / 6), (5, 1 / 6 + 2 / 5),
                                                                       (10, 1 / 6 + 2 / 5 + 1 / 2))]
        na = step_curve(ax, na_steps, 14, self.colors[1])
        l_km = kit.math_label(r"\hat S", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(12.6, 0.25), DOWN, buff=0.15)
        l_na = kit.math_label(r"e^{-\hat\Lambda}", size=th.SIZE_LABEL, color=self.colors[1]).next_to(
            ax.c2p(12.6, 0.344), UP, buff=0.15)
        plot = VGroup(ax, km, na, l_km, l_na)
        f1 = kit.formula(r"\hat\Lambda(t) = \sum_{t_j \le t}\frac{d_j}{n_j}, \quad "
                         r"\widehat{\operatorname{Var}}\,\hat\Lambda(t) = \sum_{t_j \le t}\frac{d_j}{n_j^2}",
                         size=th.SIZE_MATH_SMALL - 4)
        f2 = kit.formula(r"e^{-\hat\Lambda(t)} \ge \hat S(t)", size=th.SIZE_MATH_SMALL, color=self.colors[1])
        vals = kit.prose(r"Group A at $t = 10$: $\hat\Lambda = 1.067$, so $e^{-1.067} = 0.344$ against "
                         r"$\hat S = 0.250$.", size=th.SIZE_SMALL, color=th.INK_2, width=6.0)
        right = VGroup(f2, vals).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        col = VGroup(f1, row).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.speak(
            "Estimate the cumulative hazard directly and you get the Nelson–Aalen estimator. "
            "It adds up deaths over the number at risk, with variance the sum of deaths over n squared. "
            "Kaplan–Meier multiplies one minus the same increments. "
            "Because one minus x is at most e to the minus x, the exponential of minus Nelson–Aalen always sits "
            "on or above Kaplan–Meier. "
            "At month 10 in the control group, the cumulative hazard is 1.067. "
            "Its exponential is 0.344, against 0.25 for Kaplan–Meier. "
            "The two agree when the risk sets are large and each increment is small."
        ) as t:
            self.play(Write(f1), run_time=1.8)
            t.wait_until("Kaplan–Meier multiplies")
            self.play(Create(ax), Create(km), FadeIn(l_km), run_time=1.6)
            t.wait_until("Because one minus x")
            self.play(Write(f2), run_time=1.2)
            t.wait_until("At month 10")
            self.play(Create(na), FadeIn(l_na), run_time=1.6)
            t.wait_until("Its exponential")
            self.play(FadeIn(vals), run_time=0.8)

    def log_rank(self):
        self.slide("log-rank", "The log-rank test", book_section="s-the-log-rank-test")
        rows = logrank_rows()
        e_tot = sum(r[5] for r in rows)
        assert abs(e_tot - 4.724) < 0.001
        body = [[str(t), str(n), str(n1), str(d), str(d1), f"{e:.3f}"] for t, n, n1, d, d1, e in rows]
        body.append(["", "", "", "", "O = 3", f"E = {e_tot:.3f}"])
        tab = kit.table(
            body,
            header=[r"$t_j$", r"$n_j$", r"$n_{1j}$", r"$d_j$", r"$d_{1j}$", r"$E_j$"],
            align="c", size=th.SIZE_SMALL - 2, row_gap=0.2,
        )
        res = kit.callout(
            "result",
            r"$V = 1.301$, so $(O - E)^2/V = (3 - 4.724)^2/1.301 = 2.29$ and $p = 0.13$ on $\chi^2_1$.",
            self.tier, width=12.0, size=th.SIZE_SMALL,
        )
        f = kit.formula(r"E_j = \frac{d_j n_{1j}}{n_j}", size=th.SIZE_MATH_SMALL, color=self.color)
        left = VGroup(f, kit.prose(r"Group 1 is the treatment group B.", size=th.SIZE_LABEL, color=th.INK_3,
                                   width=3.8)).arrange(DOWN, buff=0.3)
        top = VGroup(left, tab).arrange(RIGHT, buff=0.8)
        col = VGroup(top, res).arrange(DOWN, buff=0.4)
        self.place(col, "top")
        with self.speak(
            "To test whether the two survival curves are equal, build a two by two table at every death time. "
            "Given its margins, the deaths in group B are hypergeometric under the null hypothesis. "
            "The expected count is deaths times the share of the risk set in group B. "
            "Run down the six death times. "
            "Group B has 3 observed deaths, against 4.724 expected. "
            "Adding the hypergeometric variances gives 1.301. "
            "The statistic is 2.29, with a p-value of 0.13. "
            "That is weak evidence of a difference with only twelve patients. "
            "The test is most powerful against proportional hazards, and it loses power when hazards cross."
        ) as t:
            self.play(FadeIn(VGroup(*tab.cells[0])), FadeIn(tab.rules), run_time=0.9)
            t.wait_until("Given its margins")
            self.play(FadeIn(left), run_time=0.8)
            t.wait_until("Run down")
            self.play(LaggedStart(*[FadeIn(VGroup(*tab.cells[i])) for i in range(1, 7)], lag_ratio=0.35), run_time=2.4)
            t.wait_until("Group B has 3")
            self.play(FadeIn(VGroup(*tab.cells[7])), run_time=0.9)
            t.wait_until("Adding the hypergeometric")
            self.play(FadeIn(res), run_time=0.9)

    def cox_partial(self):
        self.slide("cox-partial", "Partial likelihood: the baseline cancels",
                   book_section="s-the-cox-model-and-partial-likelihood")
        model = kit.formula(r"\lambda(t \mid \mathbf z) = \lambda_0(t)\exp(\mathbf z^\top \boldsymbol\beta)",
                            size=th.SIZE_MATH_SMALL, color=self.color)
        note = kit.prose(r"$\lambda_0$ is left unspecified; the hazard ratio is the same at every $t$ (proportional hazards).",
                         size=th.SIZE_SMALL, color=th.INK_2, width=12.0)
        d = kit.Derivation(
            [
                r"P(i_j \text{ dies at } t_j \mid \text{one death}) = "
                r"\frac{\lambda_0(t_j)\,e^{\mathbf z_{i_j}^\top\boldsymbol\beta}}"
                r"{\sum_{l \in R_j}\lambda_0(t_j)\,e^{\mathbf z_l^\top\boldsymbol\beta}}",
                r"P(i_j \text{ dies at } t_j \mid \text{one death}) = "
                r"\frac{e^{\mathbf z_{i_j}^\top\boldsymbol\beta}}{\sum_{l \in R_j}e^{\mathbf z_l^\top\boldsymbol\beta}}",
            ],
            mode="transform", size=th.SIZE_MATH_SMALL - 4,
        )
        pl = kit.formula(r"PL(\boldsymbol\beta) = \prod_j \frac{\exp(\mathbf z_{i_j}^\top\boldsymbol\beta)}"
                         r"{\sum_{l\in R_j}\exp(\mathbf z_l^\top\boldsymbol\beta)}", size=th.SIZE_MATH_SMALL,
                         color=th.INK)
        canc = kit.prose(r"$\lambda_0(t_j)$ is in the numerator and in every term of the denominator.",
                         size=th.SIZE_SMALL, color=self.color, width=12.0)
        stack = VGroup(model, note, d, canc, pl).arrange(DOWN, buff=0.4)
        self.place(stack, "top")
        with self.speak(
            "The Cox model multiplies an unspecified baseline hazard by an exponential of the covariates. "
            "Two subjects then have a constant hazard ratio at every time. That is the proportional hazards assumption. "
            "Look at one death time. "
            "Given that exactly one death occurs, the chance that it is subject i is a ratio of hazards over the "
            "risk set. "
            "The baseline appears in the top and in every term of the bottom. "
            "It cancels. "
            "Only the relative risks remain. "
            "Multiply these ratios over the death times and you have Cox's partial likelihood."
        ) as t:
            self.play(Write(model), run_time=1.4)
            t.wait_until("Two subjects then")
            self.play(FadeIn(note), run_time=0.9)
            t.wait_until("Look at one death")
            self.play(d.show(0), run_time=1.6)
            t.wait_until("It cancels")
            self.play(d.show(1), FadeIn(canc), run_time=1.6)
            t.wait_until("Multiply these ratios")
            self.play(Write(pl), run_time=1.6)

    def cox_fit(self):
        self.slide("cox-fit", "The log-rank test is the Cox score test",
                   book_section="s-the-cox-model-and-partial-likelihood")
        r = optimize.minimize_scalar(lambda b: -cox_loglik(b), bounds=(-5, 5), method="bounded",
                                     options={"xatol": 1e-9})
        bhat = float(r.x)
        assert abs(bhat + 1.283) < 0.001
        lmax = cox_loglik(bhat)
        xs = np.linspace(-4, 2, 7)
        lo = min(cox_loglik(x) - lmax for x in xs)
        lo_b = min(cox_loglik(x, "breslow") - lmax for x in xs)
        lo = min(lo, lo_b)
        ax = kit.axes([-4, 2, 1], [0, 0.6 - lo, 1], width=6.4, height=3.6, x_numbers=[-4, -2, 0, 2],
                      show_y_axis=False, x_label=r"\beta")
        curve = ax.plot(lambda b: cox_loglik(b) - lmax - lo, x_range=[-4, 2, 0.02], color=self.color,
                        stroke_width=th.STROKE_CURVE)
        curve_b = ax.plot(lambda b: cox_loglik(b, "breslow") - lmax - lo, x_range=[-4, 2, 0.02],
                          color=self.colors[1], stroke_width=th.STROKE_CURVE)
        mark = DashedLine(ax.c2p(bhat, 0), ax.c2p(bhat, -lo), color=self.color, stroke_width=2)
        yz = cox_loglik(0, "breslow") - lmax - lo
        zero = DashedLine(ax.c2p(0, 0), ax.c2p(0, yz), color=th.INK_4, stroke_width=2)
        dz = Dot(ax.c2p(0, yz), radius=0.09, color=th.BAD)
        dm = Dot(ax.c2p(bhat, -lo), radius=0.09, color=self.color)
        lbl = kit.math_label(r"\hat\beta = -1.283", size=th.SIZE_LABEL, color=self.color).next_to(
            ax.c2p(bhat, -lo), UL, buff=0.1)
        lz = kit.prose(r"Breslow score $O - E = -1.724$", size=th.SIZE_LABEL, color=th.BAD, width=None).next_to(
            dz, RIGHT, buff=0.15)
        key_e = kit.label("Efron", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        key_b = kit.label("Breslow", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD)
        key = VGroup(key_e, key_b).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to(
            ax.get_corner(DL) + RIGHT * 1.0 + UP * 1.3)
        plot = VGroup(ax, curve, curve_b, mark, zero, dz, dm, lbl, lz, key)
        items = kit.bullets(
            [
                r"Efron ties (plotted peak): $\hat\beta = -1.283$, hazard ratio $0.277$, SE $0.886$.",
                r"Breslow ties: $\hat\beta = -1.248$.",
                r"Breslow's score at $0$ is exactly $O - E$; its statistic is $2.20$, against log-rank $2.29$. "
                r"With no ties, the score test is the log-rank test.",
            ],
            size=th.SIZE_SMALL, width=5.8, buff=0.35, marker_color=self.color,
        )
        row = VGroup(plot, items).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.speak(
            "Fit the Cox model to the example, with a one for group B. "
            "The tied death at 5 needs a rule. "
            "With Efron's handling of the tie, the log partial likelihood peaks at beta hat equals minus 1.283. "
            "That is a hazard ratio of 0.277, with a standard error of 0.886. "
            "Breslow's handling of ties gives minus 1.248, shown as the second curve. "
            "Next, look at beta equals zero on the Breslow curve. "
            "The score there sums the group indicator minus the share of the risk set in group B. "
            "That is observed minus expected deaths, minus 1.724. "
            "With no ties this is exactly the log-rank test, and with the tie, Breslow's version gives 2.20 against "
            "2.29, because its information omits one finite-sample factor."
        ) as t:
            self.play(Create(ax), Create(curve), FadeIn(key_e), run_time=1.6)
            t.wait_until("With Efron's")
            self.play(Create(mark), FadeIn(dm), FadeIn(lbl), FadeIn(items[0]), run_time=1.4)
            t.wait_until("Breslow's handling")
            self.play(Create(curve_b), FadeIn(key_b), FadeIn(items[1]), run_time=1.2)
            t.wait_until("Next, look at beta")
            self.play(Create(zero), FadeIn(dz), run_time=0.9)
            t.wait_until("That is observed")
            self.play(FadeIn(lz), run_time=0.8)
            t.wait_until("With no ties")
            self.play(FadeIn(items[2]), run_time=0.9)

    def competing_risks(self):
        self.slide("competing-risks", "Competing risks: censoring the other cause overstates",
                   book_section="s-counting-processes-and-competing-risks")
        ax = kit.axes([0, 5, 1], [0, 0.5, 0.1], width=6.4, height=3.8, x_numbers=[0, 1, 2, 3, 4, 5],
                      y_numbers=[0, 0.2, 0.4], decimals=1, x_label=r"t")
        c1 = ax.plot(lambda t: 1 - np.exp(-0.1 * t), x_range=[0, 5], color=self.colors[1],
                     stroke_width=th.STROKE_CURVE)
        c2 = ax.plot(lambda t: (0.1 / 0.3) * (1 - np.exp(-0.3 * t)), x_range=[0, 5], color=self.color,
                     stroke_width=th.STROKE_CURVE)
        d1 = Dot(ax.c2p(5, 1 - np.exp(-0.5)), radius=0.09, color=self.colors[1])
        d2 = Dot(ax.c2p(5, 0.1 / 0.3 * (1 - np.exp(-1.5))), radius=0.09, color=self.color)
        l1 = kit.prose(r"$1 - e^{-\Lambda_1(t)}$", size=th.SIZE_LABEL, color=self.colors[1], width=None).next_to(
            ax.c2p(2.7, 0.2), UP, buff=0.55).move_to(ax.c2p(1.7, 0.31))
        l2 = kit.prose(r"$F_1(t)$", size=th.SIZE_LABEL, color=self.color, width=None).next_to(
            ax.c2p(3.0, 0.15), DOWN, buff=0.4)
        v1 = kit.prose(r"0.393", size=th.SIZE_LABEL, color=self.colors[1], width=None).next_to(d1, RIGHT, buff=0.12)
        v2 = kit.prose(r"0.259", size=th.SIZE_LABEL, color=self.color, width=None).next_to(d2, RIGHT, buff=0.12)
        plot = VGroup(ax, c1, c2, d1, d2, l1, l2, v1, v2)
        f = kit.formula(r"F_k(t) = \int_0^t S(u^-)\,\lambda_k(u)\,du", size=th.SIZE_MATH_SMALL, color=self.color)
        txt = kit.prose(r"Hazards $0.1$ and $0.2$. Treating cause 2 as censoring estimates "
                        r"$1 - e^{-\Lambda_1(t)}$, which is not $F_1(t)$ and exceeds it.", size=th.SIZE_SMALL, color=th.INK_2,
                        width=5.8)
        right = VGroup(f, txt).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.speak(
            "Sometimes the event has several causes. "
            "The cumulative incidence of cause one integrates the cause-one hazard against overall survival. "
            "Overall survival is smaller than survival from cause one alone, because someone who dies of cause two "
            "can never die of cause one. "
            "Suppose the two cause-specific hazards are 0.1 and 0.2. "
            "Treat cause two as censoring, and you estimate the chance of a cause-one death in a world with cause "
            "two removed. At time 5, that is 0.393, and it is not the cumulative incidence. "
            "The true cumulative incidence is only 0.259. "
            "Cox regression on each cause answers questions about mechanism. "
            "The Fine–Gray model targets the cumulative incidence directly."
        ) as t:
            self.play(Create(ax), Write(f), run_time=1.6)
            t.wait_until("Suppose the two")
            self.play(FadeIn(txt), run_time=0.9)
            t.wait_until("Treat cause two")
            self.play(Create(c1), FadeIn(l1), run_time=1.6)
            self.play(FadeIn(d1), FadeIn(v1), run_time=0.5)
            t.wait_until("The true cumulative")
            self.play(Create(c2), FadeIn(l2), run_time=1.4)
            self.play(FadeIn(d2), FadeIn(v2), run_time=0.5)

    def conditions(self):
        self.slide("conditions", "Where the conditions bite", book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Dependent censoring} can't be detected from $(X, \delta)$; $\hat S$ is biased upward "
                r"if sicker patients drop out.",
                r"\textbf{A censored tail:} $\hat S$ never reaches zero, so report the restricted mean "
                r"$\int_0^\tau S(t)\,dt$.",
                r"\textbf{Delayed entry:} counting subjects at risk before entry gives immortal time bias.",
                r"\textbf{Crossing hazards:} $\hat\beta$ is a censoring-weighted average, and the log-rank test "
                r"can miss a real difference.",
                r"\textbf{Hazard ratios} aren't collapsible: omit a prognostic covariate and proportionality breaks.",
            ],
            size=th.SIZE_SMALL, width=12.2, buff=0.3, marker_color=self.color,
        )
        chk = kit.prose(r"Check proportionality: plot scaled Schoenfeld residuals $+\,\hat\beta$ against time "
                        r"and test for zero slope.", size=th.SIZE_SMALL, color=th.INK_3, width=12.2)
        col = VGroup(items, chk).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.speak(
            "Every estimator here leans on conditions, and each can fail. "
            "Dependent censoring is untestable: any joint law of lifetime and censoring time has an independent "
            "counterpart that gives the same data. "
            "If the largest time is censored, the curve never reaches zero, so report a restricted mean instead. "
            "Ignore delayed entry, and you credit subjects with time in which they could not have been seen to "
            "die. "
            "With crossing hazards, the Cox estimate is a weighted average that depends on the censoring pattern. "
            "Hazard ratios are not collapsible: leave out a prognostic covariate and proportionality breaks. "
            "Check it, by plotting scaled Schoenfeld residuals against time, and test for a zero slope."
        ) as t:
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("If the largest")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Ignore delayed")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("With crossing")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Hazard ratios are")
            self.play(FadeIn(items[4], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("Check it")
            self.play(FadeIn(chk), run_time=0.8)
