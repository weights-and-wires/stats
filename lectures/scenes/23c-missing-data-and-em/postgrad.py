"""Chapter 23c, postgraduate tier: ignorability, EM, multiple imputation, weighting.

Teaches from content/chapters/23c-missing-data-and-em/postgrad.md.
Checked with numpy/scipy (the scene asserts the displayed values too):
- Linkage, y = (125, 18, 20, 34), theta0 = 0.5: iterates 0.6082, 0.6243, 0.6265,
  0.6268; MLE 0.62682 (root of the score); x2 at the MLE 29.83; I_com 435.3,
  I_mis = 125 p (1-p) / theta^2 = 57.8 with p = theta/(2+theta); ratio 0.1328;
  I_obs = 377.5 (equals the direct second derivative); se = 0.0515; the
  error ratios |theta_{t+1} - MLE| / |theta_t - MLE| tend to 0.1328.
- MAR sample (seed 2301): X ~ N(0,1), Y = 1 + 0.8 X + 0.6 e, response
  probability expit(0.2 - X), n = 400, 231 respond (response rate 0.5775):
  complete-case mean of Y 0.655 against 1.012 for all 400; observed variance
  1.023, mean-imputed variance 0.589 (factor 230/399), all-data variance 1.095;
  complete-case slope 0.843, all-data slope 0.819.
- Mixture (seed 2302): 120 points, 40% N(3, 0.8^2) and 60% N(0, 1); EM from
  lambda (.5,.5), mu (-0.5, 1), sigma (1.5, 1.5); log-likelihood -261.67 at the
  start, -238.51 after 100 steps, nondecreasing at every step; final lambda
  (0.538, 0.462), mu (-0.277, 2.756), sigma (1.089, 1.046).
- Censored normal (seed 2303): n = 100, mu = 0.5, c = 1, 22 censored; E step at
  mu = 0 gives E[X | X > 1] = 1.525; iterates 0, 0.2923, 0.3063, 0.3070; limit
  0.30705 equals the direct maximiser (0.3070518).
- Multiple imputation (seed 2304, m = 5, proper regression imputation): Q =
  0.945, 0.975, 1.001, 0.993, 0.986; Qbar 0.980; W 0.002887; B 0.000468;
  T = W + 1.2 B = 0.003449; r = 0.195; nu = 150.6; interval 0.864 to 1.096;
  interval ignoring B 0.874 to 1.086 (se 0.0537 against 0.0587).
- Inverse probability weighting: logistic fit of R on X in the n = 400 sample;
  over 2000 samples (seed 2305) the mean of the complete-case estimate is 0.697,
  of the IPW estimate 0.998 and of the Hajek estimate 0.998 (truth 1).
- Sensitivity: mu(delta) = Qbar + P(R = 0) delta with P(R = 0) = 0.4225, and
  interval half-width t_nu sqrt(T); the lower limit reaches 0.5 at delta = -0.861.
"""

from manim import *
from scipy import optimize, special, stats

import kit
from kit import theme as th


# ---------------------------------------------------------------------------
# Computed once, shared by the slides.


def _linkage():
    th_, its = 0.5, [0.5]
    for _ in range(8):
        x2 = 125 * (th_ / 4) / (0.5 + th_ / 4)
        th_ = (x2 + 34) / (x2 + 34 + 18 + 20)
        its.append(th_)
    mle = optimize.brentq(lambda t: 125 / (2 + t) - 38 / (1 - t) + 34 / t, 0.1, 0.9)
    x2 = 125 * (mle / 4) / (0.5 + mle / 4)
    i_com = (x2 + 34) / mle**2 + 38 / (1 - mle) ** 2
    p = mle / (2 + mle)
    i_mis = 125 * p * (1 - p) / mle**2
    return its, mle, i_com, i_mis


def _loglik_link(t):
    return 125 * np.log(2 + t) + 38 * np.log(1 - t) + 34 * np.log(t)


def _mar_sample():
    r = np.random.default_rng(2301)
    x = r.normal(size=400)
    y = 1 + 0.8 * x + 0.6 * r.normal(size=400)
    resp = r.random(400) < special.expit(0.2 - x)
    return x, y, resp


def _mixture_data():
    r = np.random.default_rng(2302)
    z = r.random(120) < 0.4
    return np.where(z, r.normal(3.0, 0.8, 120), r.normal(0, 1.0, 120))


def _mixture_states(x, steps=100):
    lam, mu, sg = np.array([0.5, 0.5]), np.array([-0.5, 1.0]), np.array([1.5, 1.5])
    states = []
    for _ in range(steps + 1):
        dens = lam * stats.norm.pdf(x[:, None], mu, sg)
        ll = np.log(dens.sum(1)).sum()
        states.append((lam.copy(), mu.copy(), sg.copy(), ll))
        w = dens / dens.sum(1, keepdims=True)
        lam = w.mean(0)
        mu = (w * x[:, None]).sum(0) / w.sum(0)
        sg = np.sqrt((w * (x[:, None] - mu) ** 2).sum(0) / w.sum(0))
    return states


def _censored():
    r = np.random.default_rng(2303)
    xs = r.normal(0.5, 1, 100)
    cens = xs > 1.0
    xo = xs[~cens]
    mu, its = 0.0, [0.0]
    for _ in range(40):
        e = mu + stats.norm.pdf(1 - mu) / stats.norm.sf(1 - mu)
        mu = (xo.sum() + cens.sum() * e) / 100
        its.append(mu)
    return int(cens.sum()), its


def _multiple_imputation():
    x, y, resp = _mar_sample()
    n = len(y)
    rr = np.random.default_rng(2304)
    xo = np.c_[np.ones(resp.sum()), x[resp]]
    yo = y[resp]
    no = len(yo)
    xtxi = np.linalg.inv(xo.T @ xo)
    bh = xtxi @ xo.T @ yo
    res = yo - xo @ bh
    s2 = res @ res / (no - 2)
    m = 5
    q, u = [], []
    for _ in range(m):
        sig2 = (no - 2) * s2 / rr.chisquare(no - 2)
        beta = rr.multivariate_normal(bh, sig2 * xtxi)
        yc = y.copy()
        yc[~resp] = beta[0] + beta[1] * x[~resp] + np.sqrt(sig2) * rr.normal(size=(~resp).sum())
        q.append(yc.mean())
        u.append(yc.var(ddof=1) / n)
    q, u = np.array(q), np.array(u)
    qbar, w, b = q.mean(), u.mean(), q.var(ddof=1)
    t = w + (1 + 1 / m) * b
    r_ = (1 + 1 / m) * b / w
    nu = (m - 1) * (1 + 1 / r_) ** 2
    return q, u, qbar, w, b, t, nu


def _fit_logit(x, resp):
    def nll(b):
        eta = b[0] + b[1] * x
        return -(resp * eta - np.log1p(np.exp(eta))).sum()

    return optimize.minimize(nll, [0.0, 0.0]).x


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Missing data and the EM algorithm, at postgraduate level. "
                "What can you still learn from a dataset when some of the values you meant to record never "
                "arrived?"
            )
        )
        self.mechanisms()
        self.ignorability()
        self.complete_cases()
        self.em_algorithm()
        self.ascent()
        self.linkage()
        self.mixture()
        self.censored()
        self.missing_information()
        self.multiple_imputation()
        self.weighting()
        self.sensitivity()
        self.where_bite()
        self.closing_slide(
            [
                r"Missing at random with distinct parameters: ignore the mechanism.",
                r"EM never lowers $\ell$; its rate is the fraction of missing information.",
                r"Rubin's rules add $B$ to $W$; weighting divides by $\pi$.",
                r"Missing not at random: state a shift $\delta$, find the tipping point.",
            ],
            narration=(
                "When values are missing at random and the parameters are distinct, you can ignore the "
                "mechanism and maximise the observed-data likelihood. "
                "EM never lowers that likelihood, and converges at the fraction of missing information. "
                "Multiple imputation adds the between-imputation variance, and inverse probability weighting "
                "divides by the propensity. "
                "When values are missing not at random, state a shift and find where your conclusion tips. "
                "The next chapter asks what you can still conclude without naming a model."
            ),
            stepping_up=(
                "The same lower bound is the evidence lower bound of variational inference, and amortising it "
                "gives the variational autoencoder. Finite-sample guarantees for EM are still being proved."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def mechanisms(self):
        self.slide("mechanisms", "Three ways a value goes missing",
                   book_section="s-missingness-mechanisms-and-ignorability")
        r = kit.rng(2310)
        n = 70
        x = r.normal(size=n)
        y = 0.8 * x + 0.6 * r.normal(size=n)
        u = r.random(n)
        gone = [
            u < 0.4,
            u < special.expit(2.2 * x - 0.4),
            u < special.expit(3.0 * y - 0.4),
        ]
        names = [("MCAR", self.color), ("MAR", self.colors[1]), ("MNAR", th.BAD)]
        conds = [
            r"$P(R \mid y;\psi)$ does not depend on $y$.",
            r"$P(R \mid y;\psi) = P(R \mid y_{\text{obs}};\psi)$.",
            r"$R$ depends on $y_{\text{mis}}$.",
        ]
        cols, panels = VGroup(), []
        for k in range(3):
            ax = kit.axes([-3, 3, 1], [-3, 3, 1], width=3.7, height=2.6, x_label="x", y_label="y")
            kept = kit.scatter(ax, x[~gone[k]], y[~gone[k]], color=names[k][1], radius=0.055, opacity=0.9)
            lost = kit.scatter(ax, x[gone[k]], y[gone[k]], color=th.INK_4, radius=0.055, opacity=0.35)
            plot = VGroup(ax, lost, kept)
            pill = kit.pill(names[k][0], names[k][1])
            cond = kit.prose(conds[k], size=th.SIZE_LABEL, color=th.INK_2, width=3.9)
            col = VGroup(plot, pill, cond).arrange(DOWN, buff=0.3)
            panels.append((ax, kept, lost, pill, cond))
            cols.add(col)
        cols.arrange(RIGHT, buff=0.45, aligned_edge=UP)
        self.place(cols)
        cues = ["If R does not depend", "If R depends only", "If R depends on the missing"]
        with self.narrate(
            "Rubin named three ways a value can go missing. "
                        "If R does not depend on the data at all, the values are missing completely at random. "
                        "If R depends only on what you observed, the values are missing at random. "
            "If R depends on the missing value itself, the values are missing not at random. "
            "Here the large y values vanish, and nothing in the observed data can confirm it."
        ) as t:
            self.play(*[Create(p[0]) for p in panels], run_time=0.9)
            for k, cue in enumerate(cues):
                t.wait_until(cue)
                ax, kept, lost, pill, cond = panels[k]
                self.play(FadeIn(kept), FadeIn(lost), run_time=0.9)
                self.play(FadeIn(pill), FadeIn(cond), run_time=0.7)

    def ignorability(self):
        self.slide("ignorability", "When you may ignore the mechanism",
                   book_section="s-missingness-mechanisms-and-ignorability")
        d = kit.Derivation(
            [
                r"L(\theta,\psi \mid y_{\text{obs}}, R) &= \int f(y_{\text{obs}}, y_{\text{mis}};\theta)\, "
                r"P(R \mid y_{\text{obs}}, y_{\text{mis}};\psi)\, dy_{\text{mis}}",
                r"&= P(R \mid y_{\text{obs}};\psi)\int f(y;\theta)\, dy_{\text{mis}} \quad \text{(MAR)}",
                r"&= P(R \mid y_{\text{obs}};\psi)\cdot L(\theta \mid y_{\text{obs}})",
            ],
            size=th.SIZE_MATH_SMALL - 2,
            buff=0.4,
        )
        res = kit.callout(
            "result",
            r"If also $\theta$ and $\psi$ are \textbf{distinct}, ranging over a product space, the mechanism is "
            r"\textbf{ignorable}: maximise $L(\theta \mid y_{\text{obs}})$ and nothing else.",
            self.tier,
            title="Ignorable",
            width=12.4,
            size=th.SIZE_SMALL,
        )
        caution = kit.prose(
            r"MAR is a statement about the realised data. Repeated-sampling claims need it for every possible "
            r"response pattern.",
            size=th.SIZE_LABEL,
            color=th.INK_3,
            width=12.4,
        )
        col = VGroup(d, res, caution).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col, "top")
        with self.narrate(
            "The full likelihood of what you saw integrates the model for the data, times the mechanism, over "
            "the missing values. "
            "Under missing at random, the mechanism depends only on the observed data, so it leaves the "
            "integral. "
            "The likelihood splits into a mechanism factor and the observed-data likelihood of θ. "
            "If θ and psi are also distinct, meaning the pair ranges over a product space, the mechanism factor "
            "carries no information about θ. "
            "Then the mechanism is ignorable: maximise the observed-data likelihood, and forget why values are "
            "missing."
        ) as t:
            self.play(d.show(0), run_time=1.6)
            t.wait_until("Under missing at random")
            self.play(d.show(1), run_time=1.4)
            t.wait_until("The likelihood splits")
            self.play(d.show(2), run_time=1.2)
            t.wait_until("If θ and psi")
            self.play(FadeIn(res, shift=UP * 0.1), run_time=1.0)
            self.play(FadeIn(caution), run_time=0.8)

    def complete_cases(self):
        self.slide("complete-cases", "Why deleting or filling once misleads",
                   book_section="s-why-complete-cases-and-single-imputation-mislead")
        x, y, resp = _mar_sample()
        n, no = len(y), int(resp.sum())
        cc_mean, full_mean = y[resp].mean(), y.mean()
        var_obs, var_full = y[resp].var(ddof=1), y.var(ddof=1)
        var_imp = (no - 1) * var_obs / (n - 1)
        cc_slope, full_slope = np.polyfit(x[resp], y[resp], 1)[0], np.polyfit(x, y, 1)[0]
        assert (round(cc_mean, 3), round(full_mean, 3)) == (0.655, 1.012)
        assert (round(var_imp, 3), round(var_full, 3), round(var_obs, 2)) == (0.589, 1.095, 1.02)
        assert (round(cc_slope, 3), round(full_slope, 3)) == (0.843, 0.819)
        ax = kit.axes([-4, 4, 1], [-3, 4, 1], width=5.6, height=4.0, x_label="x", y_label="y")
        miss = kit.scatter(ax, x[~resp], y[~resp], color=th.INK_4, radius=0.04, opacity=0.4)
        seen = kit.scatter(ax, x[resp], y[resp], color=self.color, radius=0.04, opacity=0.85)
        lo = DashedLine(ax.c2p(-4, cc_mean), ax.c2p(4, cc_mean), color=self.color, stroke_width=3)
        hi = DashedLine(ax.c2p(-4, full_mean), ax.c2p(4, full_mean), color=th.INK_3, stroke_width=3)
        filled = kit.scatter(ax, x[~resp], np.full((~resp).sum(), cc_mean), color=th.BAD, radius=0.04, opacity=0.8)
        tag_lo = kit.math_label(r"0.655", size=th.SIZE_LABEL, color=self.color).next_to(lo, RIGHT, buff=0.08).shift(DOWN * 0.15)
        tag_hi = kit.math_label(r"1.012", size=th.SIZE_LABEL, color=th.INK_3).next_to(hi, RIGHT, buff=0.08).shift(UP * 0.15)
        plot = VGroup(ax, miss, seen, lo, hi, filled, tag_lo, tag_hi)
        tab = kit.table(
            [
                [r"Mean of $Y$, complete cases", "0.655", "1.012"],
                [r"Variance, mean imputed", "0.589", "1.095"],
                [r"Slope on $X$, complete cases", "0.843", "0.819"],
            ],
            header=["", "computed", "all 400"],
            align=["l", "r", "r"],
            size=th.SIZE_LABEL,
            col_gap=0.4,
        )
        note = kit.prose(r"Simulated illustration: $Y$ goes missing more often when $X$ is large; $n = 400$, 231 respond.",
                         size=th.SIZE_LABEL, color=th.INK_3, width=6.4)
        right = VGroup(note, tab).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "What goes wrong if you ignore the gaps, or fill them once? "
            "Here are 400 invented pairs. Y goes missing more often when X is large, so the grey points never arrived. "
            "The mean of the complete cases is 0.655, but the mean of all 400 values is 1.012. "
            "Large X units are under-represented, so the complete-case mean can be biased. "
            "The regression of Y on X behaves better. Missingness depends on X alone, so conditioning on X "
            "removes the selection, and the slope stays close to the full-data value. "
            "Filling every gap with the mean leaves that mean where it was and breaks the variance. "
            "The red points sit on one line, and the variance drops from 1.02 to 0.59. "
            "Intervals from the completed data are too short."
        ) as t:
            self.play(FadeIn(note), Create(ax), run_time=0.8)
            self.play(FadeIn(seen), FadeIn(miss), run_time=1.2)
            t.wait_until("The mean of the complete")
            self.play(Create(lo), FadeIn(tag_lo), run_time=0.7)
            self.play(Create(hi), FadeIn(tag_hi), run_time=0.7)
            t.wait_until("The regression of Y")
            self.play(FadeIn(tab, shift=UP * 0.1), run_time=1.0)
            t.wait_until("Filling every gap")
            self.play(FadeIn(filled, shift=DOWN * 0.1), run_time=1.4)

    def em_algorithm(self):
        self.slide("em-algorithm", "The EM algorithm", book_section="s-the-em-algorithm")
        q = kit.formula(
            r"Q(\theta \mid \theta^{(t)}) = \mathbb{E}_{\theta^{(t)}}\big[\log f(y_{\text{obs}}, Y_{\text{mis}};\theta)"
            r" \mid y_{\text{obs}}\big]",
            size=th.SIZE_MATH_SMALL,
        )
        m = kit.formula(r"\theta^{(t+1)} = \operatorname*{arg\,max}_\theta\, Q(\theta \mid \theta^{(t)})",
                        size=th.SIZE_MATH_SMALL, color=self.color)
        e_box = kit.callout("definition", q, self.tier, title="E-step", width=12.4)
        m_box = kit.callout("definition", m, self.tier, title="M-step", width=12.4)
        note = kit.prose(
            r"Exponential-family complete data: the E-step computes expected sufficient statistics, and the "
            r"M-step is the complete-data MLE with those in place of the unseen ones.",
            size=th.SIZE_SMALL, color=th.INK_2, width=12.4)
        col = VGroup(e_box, m_box, note).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        self.place(col, "top")
        down = Arrow(e_box.get_bottom() + DOWN * 0.02, m_box.get_top() + UP * 0.02, buff=0, color=th.INK_3,
                     stroke_width=4, max_tip_length_to_length_ratio=0.5)
        down.set_x(e_box.get_left()[0] + 1.0)
        with self.narrate(
            "Maximising the observed-data likelihood needs an integral over the missing values. "
            "Dempster, Laird, and Rubin noticed that the complete-data likelihood is usually easy, and "
            "alternated two steps. "
            "The E step averages the complete-data log-likelihood over the missing values, using the current "
            "guess θ t. "
            "The M step maximises that average over θ, and the maximiser becomes the next guess. "
            "For an exponential family, the E step computes expected sufficient statistics."
        ) as t:
            t.wait_until("The E step averages")
            self.play(FadeIn(e_box, shift=UP * 0.1), run_time=1.2)
            t.wait_until("The M step maximises")
            self.play(FadeIn(m_box, shift=UP * 0.1), run_time=1.2)
            self.play(GrowArrow(down), run_time=0.5)
            t.wait_until("For an exponential family")
            self.play(FadeIn(note), run_time=0.9)

    def ascent(self):
        self.slide("ascent", "Every step climbs", book_section="s-the-em-algorithm")
        its, mle, i_com, i_mis = _linkage()
        base = _loglik_link(mle)

        def ell(t):
            return _loglik_link(t) - base

        def bound(t0):
            x2 = 125 * (t0 / 4) / (0.5 + t0 / 4)
            q = lambda t: (x2 + 34) * np.log(t) + 38 * np.log(1 - t)
            return lambda t: q(t) - q(t0) + ell(t0)

        ax = kit.axes([0.4, 0.8, 0.1], [-4.5, 0.6, 1], width=6.6, height=3.7, x_label=r"\theta",
                      x_numbers=[0.4, 0.5, 0.6, 0.7, 0.8], decimals=1)
        ylo = -4.4

        def clip(f):
            xs = np.arange(0.4, 0.8001, 0.002)
            ok = xs[np.array([f(v) > ylo for v in xs])]
            return [float(ok.min()), float(ok.max()), 0.002]

        curve = ax.plot(ell, x_range=clip(ell), color=self.color, stroke_width=th.STROKE_CURVE)
        b0 = bound(its[0])
        b1 = bound(its[1])
        bc0 = ax.plot(b0, x_range=clip(b0), color=self.colors[1], stroke_width=3.5)
        bc1 = ax.plot(b1, x_range=clip(b1), color=self.colors[2], stroke_width=3.5)
        d0 = Dot(ax.c2p(its[0], ell(its[0])), radius=0.09, color=self.colors[1])
        top0 = Dot(ax.c2p(its[1], b0(its[1])), radius=0.09, color=self.colors[1])
        up0 = Dot(ax.c2p(its[1], ell(its[1])), radius=0.09, color=self.color)
        drop0 = DashedLine(top0.get_center(), up0.get_center(), color=th.INK_3, stroke_width=2.5)
        top1 = Dot(ax.c2p(its[2], b1(its[2])), radius=0.09, color=self.colors[2])
        up1 = Dot(ax.c2p(its[2], ell(its[2])), radius=0.09, color=self.color)
        drop1 = DashedLine(top1.get_center(), up1.get_center(), color=th.INK_3, stroke_width=2.5)
        lab_l = kit.math_label(r"\ell(\theta)", size=th.SIZE_LABEL, color=self.color).move_to(ax.c2p(0.75, -0.9))
        lab_b = kit.math_label(r"\text{bound at } \theta^{(0)}", size=th.SIZE_LABEL, color=self.colors[1]).move_to(
            ax.c2p(0.6, -3.9))
        plot = VGroup(ax, curve, bc0, bc1, d0, top0, up0, drop0, top1, up1, drop1, lab_l, lab_b)
        steps = kit.bullets(
            [
                r"$\ell(\theta) = Q(\theta \mid \theta^{(t)}) - H(\theta \mid \theta^{(t)})$",
                r"The M-step raises $Q$.",
                r"Jensen: $H(\theta \mid \theta^{(t)}) - H(\theta^{(t)} \mid \theta^{(t)}) = "
                r"-\mathrm{KL}(k_{\theta^{(t)}} \,\Vert\, k_\theta) \le 0$.",
                r"So $\ell(\theta^{(t+1)}) \ge \ell(\theta^{(t)})$.",
            ],
            size=th.SIZE_SMALL,
            width=6.4,
            buff=0.34,
        )
        row = VGroup(plot, steps).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "No iteration lowers the observed-data log-likelihood. "
            "Split it as Q minus H, where H is the expected log of the conditional density of the missing "
            "data. "
            "The M step raises Q. "
            "Jensen's inequality says H can only fall: its change is minus a Kullback–Leibler divergence, which "
            "is at most zero. "
            "So minus H cannot fall, and neither can the log-likelihood. "
                        "From the first guess, the bound touches the curve, and its top lies above the guess. "
            "Rebuild the bound there, and climb again."
        ) as t:
            self.play(FadeIn(steps[0], shift=RIGHT * 0.15), Create(ax), Create(curve), FadeIn(lab_l), run_time=1.4)
            t.wait_until("The M step raises")
            self.play(FadeIn(steps[1], shift=RIGHT * 0.15), run_time=0.7)
            t.wait_until("Jensen's inequality")
            self.play(FadeIn(steps[2], shift=RIGHT * 0.15), run_time=1.0)
            t.wait_until("So minus H")
            self.play(FadeIn(steps[3], shift=RIGHT * 0.15), run_time=0.8)
            t.wait_until("From the first guess")
            self.play(Create(bc0), FadeIn(d0), FadeIn(lab_b), run_time=1.2)
            self.play(FadeIn(top0), run_time=0.5)
            self.play(Create(drop0), FadeIn(up0), run_time=0.8)
            t.wait_until("Rebuild the bound")
            self.play(Create(bc1), run_time=1.0)
            self.play(FadeIn(top1), Create(drop1), FadeIn(up1), run_time=1.0)

    def linkage(self):
        self.slide("linkage", "Example one: genetic linkage", book_section="s-three-examples")
        its, mle, i_com, i_mis = _linkage()
        assert [round(v, 4) for v in its[:5]] == [0.5, 0.6082, 0.6243, 0.6265, 0.6268]
        assert round(mle, 4) == 0.6268
        counts = [125, 18, 20, 34]
        width = 11.0
        total = sum(counts)
        x0 = -width / 2
        cells = VGroup()
        shades = [self.color, self.colors[2], self.colors[3], self.colors[1]]
        for c, col in zip(counts, shades):
            rect = Rectangle(width=width * c / total, height=0.85, stroke_color=th.CANVAS, stroke_width=3,
                             fill_color=col, fill_opacity=0.28)
            cells.add(rect)
        cells.arrange(RIGHT, buff=0)
        nums = VGroup(*[kit.label(str(c), size=th.SIZE_LABEL, color=th.INK_2).move_to(r) for c, r in
                        zip(counts, cells)])
        # The first cell splits into two unseen parts, x1 and x2.
        w1 = cells[0].width * (0.5 / (0.5 + 0.25 * 0.5))
        divider = DashedLine(cells[0].get_top() + LEFT * (cells[0].width / 2 - w1), cells[0].get_bottom() + LEFT *
                             (cells[0].width / 2 - w1), color=th.INK, stroke_width=3)
        px1 = kit.math_label(r"x_1", size=th.SIZE_LABEL, color=th.INK_2).move_to(
            cells[0].get_center() + LEFT * (cells[0].width / 2 - w1 / 2) + UP * 0.0)
        px2 = kit.math_label(r"x_2", size=th.SIZE_LABEL, color=th.INK_2)
        px2.move_to(cells[0].get_right() + LEFT * ((cells[0].width - w1) / 2))
        probs = VGroup(
            kit.math_label(r"\tfrac12 + \tfrac{\theta}{4}", size=th.SIZE_LABEL, color=th.INK_3),
            kit.math_label(r"\tfrac{1-\theta}{4}", size=th.SIZE_LABEL, color=th.INK_3),
            kit.math_label(r"\tfrac{1-\theta}{4}", size=th.SIZE_LABEL, color=th.INK_3),
            kit.math_label(r"\tfrac{\theta}{4}", size=th.SIZE_LABEL, color=th.INK_3),
        )
        for p, r_ in zip(probs, cells):
            p.next_to(r_, DOWN, buff=0.2)
        pxs = VGroup(
            kit.math_label(r"\tfrac12", size=th.SIZE_LABEL, color=th.INK_3).next_to(px1, UP, buff=0.55),
            kit.math_label(r"\tfrac{\theta}{4}", size=th.SIZE_LABEL, color=th.INK_3).next_to(px2, UP, buff=0.55),
        )
        pxs[0].set_x(px1.get_x())
        pxs[1].set_x(px2.get_x())
        strip = VGroup(cells, nums, divider, px1, px2, probs, pxs)
        f = kit.formula(
            r"x_2^{(t)} = 125\,\frac{\theta^{(t)}/4}{1/2 + \theta^{(t)}/4}, \qquad "
            r"\theta^{(t+1)} = \frac{x_2^{(t)} + 34}{x_2^{(t)} + 34 + 18 + 20}",
            size=th.SIZE_MATH_SMALL - 2,
        )
        tab = kit.table(
            [[f"{v:.4f}" for v in its[:5]] + [f"{mle:.4f}"]],
            header=[r"$t=0$", "1", "2", "3", "4", r"$\hat\theta$"],
            align="c",
            size=th.SIZE_SMALL,
            col_gap=0.55,
        )
        col = VGroup(strip, f, tab).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Take the genetic linkage example. "
            "Counts 125, 18, 20, and 34 fall in four cells, with probabilities that depend on one parameter, θ. "
            "Split the first cell into two unseen parts, x 1 and x 2, with probabilities one half and θ over 4. "
            "The E step shares out the 125 in proportion, and the M step is a binomial proportion. "
            "Start from θ equal to 0.5. "
            "After four steps the iterate agrees with the maximum likelihood estimate, 0.6268, to four decimal "
            "places."
        ) as t:
            self.play(FadeIn(cells), FadeIn(nums), run_time=1.0)
            self.play(FadeIn(probs), run_time=0.8)
            t.wait_until("Split the first cell")
            self.play(Create(divider), FadeIn(px1), FadeIn(px2), FadeIn(pxs), run_time=1.2)
            t.wait_until("The E step shares")
            self.play(Write(f), run_time=1.8)
            t.wait_until("Start from")
            self.play(FadeIn(tab), run_time=1.0)

    def mixture(self):
        self.slide("mixture", "Example two: a Gaussian mixture", book_section="s-three-examples")
        x = _mixture_data()
        states = _mixture_states(x)
        assert round(states[0][3], 2) == -261.67 and round(states[100][3], 2) == -238.51
        assert all(states[i + 1][3] >= states[i][3] - 1e-9 for i in range(100))
        ax = kit.axes([-4, 7, 1], [0, 0.34, 0.1], width=7.4, height=3.1, show_y_axis=False,
                      x_numbers=[-4, -2, 0, 2, 4, 6])
        jit = kit.rng(2311).random(len(x))
        c0, c1 = self.colors[1], self.color
        tracker = ValueTracker(0.0)

        def params():
            tt = tracker.get_value()
            i = int(np.floor(tt))
            j = min(i + 1, 100)
            a = tt - i
            lam = (1 - a) * states[i][0] + a * states[j][0]
            mu = (1 - a) * states[i][1] + a * states[j][1]
            sg = (1 - a) * states[i][2] + a * states[j][2]
            return lam, mu, sg

        def mix_pdf(v):
            lam, mu, sg = params()
            return float((lam * stats.norm.pdf(v, mu, sg)).sum())

        def curve():
            lam, mu, sg = params()
            return ax.plot(lambda v: float((lam * stats.norm.pdf(v, mu, sg)).sum()), x_range=[-4, 7, 0.05],
                           color=th.INK_2, stroke_width=th.STROKE_CURVE)

        def dots():
            lam, mu, sg = params()
            dens = lam * stats.norm.pdf(x[:, None], mu, sg)
            w1 = dens[:, 1] / dens.sum(1)
            return VGroup(*[
                Dot(ax.c2p(v, 0.012 + 0.04 * jr), radius=0.065, color=interpolate_color(c0, c1, float(w)),
                    fill_opacity=0.85, stroke_width=0)
                for v, jr, w in zip(x, jit, w1)
            ])

        live_curve = always_redraw(curve)
        live_dots = always_redraw(dots)
        counter = always_redraw(lambda: kit.label(f"iteration {int(round(tracker.get_value()))}",
                                                  size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(-2.0, 0.3)))
        ll_live = always_redraw(lambda: kit.label(
            f"log-likelihood {states[int(round(tracker.get_value()))][3]:.1f}".replace("-", "\u2212"),
            size=th.SIZE_LABEL, color=th.INK_3).move_to(ax.c2p(-2.0, 0.24)))
        side = VGroup(
            kit.formula(r"w_{ij} = \frac{\lambda_j\,\phi_j(x_i)}{\sum_{l}\lambda_l\,\phi_l(x_i)}",
                        size=th.SIZE_MATH_SMALL - 2),
            kit.formula(r"\lambda_j = \tfrac1n\sum_i w_{ij}", size=th.SIZE_MATH_SMALL - 2),
            kit.formula(r"\mu_j = \frac{\sum_i w_{ij} x_i}{\sum_i w_{ij}}", size=th.SIZE_MATH_SMALL - 2),
            kit.prose(r"$\sigma_j^2$: the $w$-weighted variance. Data simulated for illustration.", size=th.SIZE_LABEL, color=th.INK_2, width=4.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        e_tag = kit.label("E-step", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        m_tag = kit.label("M-step", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        e_tag.next_to(side[0], UP, buff=0.15).align_to(side[0], LEFT)
        m_tag.next_to(side[1], UP, buff=0.15).align_to(side[1], LEFT)
        side = VGroup(e_tag, side[0], m_tag, side[1], side[2], side[3])
        side.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        plot = VGroup(ax, counter)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "For a Gaussian mixture, the component label is the missing datum. "
            "The E step computes responsibilities: the probability, under the current parameters, that each "
            "point belongs to each component. "
            "The M step sets each weight to the average responsibility, and each mean and variance to its "
            "responsibility-weighted version. "
            "Here are 120 simulated points, started from a poor guess. "
            "The colours shift as the curve finds both groups. "
            "The log-likelihood rises from minus 261.7 to minus 238.5 over 100 steps, and never falls on the "
            "way."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), FadeIn(side[1]), run_time=1.0)
            t.wait_until("The M step sets")
            self.play(FadeIn(side[2]), FadeIn(side[3]), FadeIn(side[4]), FadeIn(side[5]), run_time=1.2)
            t.wait_until("Here are 120")
            self.add(live_curve, live_dots, counter, ll_live)
            self.play(FadeIn(live_dots), FadeIn(live_curve), run_time=1.0)
            t.wait_until("The colours shift")
            self.play(tracker.animate.set_value(100), run_time=4.5, rate_func=lambda a: a**2.5)
            t.wait_until("The log-likelihood rises")
            self.wait(0.2)

    def censored(self):
        self.slide("censored", "Example three: a censored normal", book_section="s-three-examples")
        n_cens, its = _censored()
        assert n_cens == 22 and [round(v, 4) for v in its[:4]] == [0.0, 0.2923, 0.3063, 0.3070]
        assert round(its[-1], 4) == 0.3071 and round(0 + stats.norm.pdf(1) / stats.norm.sf(1), 3) == 1.525
        c = 1.0
        ax = kit.axes([-3, 4, 1], [0, 0.46, 0.1], width=7.4, height=3.3, show_y_axis=False,
                      x_numbers=[-3, -2, -1, 0, 1, 2, 3, 4])
        mu = ValueTracker(its[0])
        cut = kit.vline(ax, c, 0.44, color=th.INK_3)
        cut_tag = kit.math_label(r"c = 1", size=th.SIZE_LABEL, color=th.INK_3).next_to(cut, UP, buff=0.08)
        curve = always_redraw(lambda: ax.plot(lambda v: float(stats.norm.pdf(v, mu.get_value(), 1)),
                                              x_range=[-3, 4, 0.02], color=self.color, stroke_width=th.STROKE_CURVE))
        tail = always_redraw(lambda: ax.get_area(
            ax.plot(lambda v: float(stats.norm.pdf(v, mu.get_value(), 1)), x_range=[c, 4, 0.02]),
            x_range=[c, 4], color=th.BAD, opacity=0.35).set_stroke(width=0))

        def e_val():
            m = mu.get_value()
            return m + stats.norm.pdf(c - m) / stats.norm.sf(c - m)

        marker = always_redraw(lambda: VGroup(
            DashedLine(ax.c2p(e_val(), 0), ax.c2p(e_val(), 0.28), color=th.BAD, stroke_width=3),
            Dot(ax.c2p(e_val(), 0), radius=0.09, color=th.BAD),
        ))
        side = VGroup(
            kit.prose(r"$X_i \sim N(\mu, 1)$; values above $c$ are recorded only as exceeding $c$. "
                      r"Simulated illustration: 22 of 100 are censored.", size=th.SIZE_SMALL, width=4.8),
            kit.formula(r"\mathbb{E}[X \mid X > c] = \mu + \frac{\phi(c-\mu)}{1-\Phi(c-\mu)}",
                        size=th.SIZE_MATH_SMALL - 6, color=th.BAD),
            kit.prose(r"E-step: put this value in each censored slot. M-step: average.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.8),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        plot = VGroup(ax, cut, cut_tag)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.5)
        self.place(row)
        left_x = plot.get_left()[0]
        top_y = plot.get_bottom()[1] - 0.3
        read = always_redraw(lambda: kit.label(
            f"\u03bc = {mu.get_value():.3f}", size=th.SIZE_LABEL, color=self.color).move_to(
            [left_x + 1.0, top_y - 0.1, 0]))
        read2 = always_redraw(lambda: kit.label(
            f"E[X | X > c] = {e_val():.3f}", size=th.SIZE_LABEL, color=th.BAD).move_to(
            [left_x + 4.3, top_y - 0.1, 0]))
        with self.narrate(
            "For a censored normal, values above c are recorded only as exceeding c. "
            "Here 22 of 100 simulated values are censored at c equal to 1. "
            "The E step replaces each censored value by the mean of a normal beyond c: μ plus φ of c minus μ, "
            "over 1 minus Φ of c minus μ. "
            "The M step averages. "
            "Starting from μ equal to 0, the E step puts every censored value at 1.53. "
            "The average moves μ to 0.292, then 0.306, and the iterates settle at 0.307."
        ) as t:
            self.play(Create(ax), FadeIn(side[0]), run_time=0.9)
            self.play(Create(cut), FadeIn(cut_tag), run_time=0.6)
            t.wait_until("The E step replaces")
            self.add(curve, tail, marker, read, read2)
            self.play(FadeIn(curve), FadeIn(tail), FadeIn(read), run_time=0.8)
            self.play(Write(side[1]), run_time=1.6)
            t.wait_until("The M step averages")
            self.play(FadeIn(side[2]), run_time=0.7)
            t.wait_until("Starting from")
            self.play(FadeIn(marker), FadeIn(read2), run_time=0.8)
            t.wait_until("The average moves")
            for v in its[1:4]:
                self.play(mu.animate.set_value(v), run_time=1.1)
            self.play(mu.animate.set_value(its[-1]), run_time=0.8)

    def missing_information(self):
        self.slide("missing-information", "How fast, and how sure",
                   book_section="s-rate-of-convergence-and-missing-information")
        its, mle, i_com, i_mis = _linkage()
        assert (round(i_com, 1), round(i_mis, 1), round(i_com - i_mis, 1)) == (435.3, 57.8, 377.5)
        assert round(i_mis / i_com, 3) == 0.133 and round((i_com - i_mis) ** -0.5, 4) == 0.0515
        errs = [abs(v - mle) for v in its[:7]]
        logs = [np.log10(e) for e in errs]
        rate = i_mis / i_com
        ax = kit.axes([0, 6, 1], [-7, 0, 1], width=5.4, height=3.7, x_label="t",
                      x_numbers=list(range(7)), y_numbers=[-6, -4, -2, 0])
        dots = VGroup(*[Dot(ax.c2p(t_, v), radius=0.09, color=self.color) for t_, v in enumerate(logs)])
        slope = Line(ax.c2p(0, logs[0]), ax.c2p(6, logs[0] + 6 * np.log10(rate)), color=self.colors[1],
                     stroke_width=3.5)
        ylab = kit.math_label(r"\log_{10}\lvert\theta^{(t)} - \hat\theta\rvert", size=th.SIZE_LABEL,
                              color=th.INK_3).next_to(ax, UP, buff=0.05).align_to(ax, LEFT)
        sl = kit.math_label(r"\text{slope } \log_{10} 0.133 \approx -0.88", size=th.SIZE_LABEL,
                            color=self.colors[1]).move_to(ax.c2p(3.7, -1.2))
        plot = VGroup(ax, ylab, slope, dots, sl)
        right = VGroup(
            kit.callout("result", kit.formula(r"I_{\text{obs}}(\hat\theta) = I_{\text{com}}(\hat\theta) - "
                                              r"I_{\text{mis}}(\hat\theta)", size=th.SIZE_MATH_SMALL - 6),
                        self.tier, title="Missing information principle", width=6.8),
            kit.formula(r"DM = I_{\text{com}}^{-1} I_{\text{mis}}, \quad \text{rate} = \frac{57.8}{435.3} = 0.133",
                        size=th.SIZE_MATH_SMALL - 6),
            kit.formula(r"\operatorname{se}(\hat\theta) = 377.5^{-1/2} = 0.0515", size=th.SIZE_MATH_SMALL - 6,
                        color=self.color),
            kit.prose(r"Louis: $I_{\text{mis}} = \operatorname{Var}[\nabla \ell_c \mid y_{\text{obs}}] = "
                      r"125\,p(1-p)/\hat\theta^2$.", size=th.SIZE_LABEL, color=th.INK_3, width=6.8),
        ).arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Differentiating the split of the log-likelihood twice gives the missing information principle: "
            "observed information equals complete-data information minus missing information. "
            "Near the maximum, the error shrinks by the matrix I com inverse times I mis, so EM converges "
            "linearly, at the largest fraction of missing information. "
            "In the linkage example, I com is 435.3 and I mis is 57.8, a rate of 0.133. "
            "The plot confirms it, one more digit per step. "
            "Louis' formula computes I mis as a conditional variance, so I obs is 377.5, and the standard "
            "error is 0.0515."
        ) as t:
            self.play(FadeIn(right[0], shift=UP * 0.1), run_time=1.2)
            t.wait_until("Near the maximum")
            self.play(Create(ax), FadeIn(ylab), run_time=0.8)
            self.play(FadeIn(right[1]), run_time=0.9)
            t.wait_until("In the linkage example")
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.2), run_time=1.6)
            t.wait_until("The plot confirms")
            self.play(Create(slope), FadeIn(sl), run_time=1.0)
            t.wait_until("Louis' formula")
            self.play(FadeIn(right[2]), FadeIn(right[3]), run_time=0.9)

    def multiple_imputation(self):
        self.slide("multiple-imputation", "Multiple imputation and Rubin's rules",
                   book_section="s-multiple-imputation-and-rubin-s-rules")
        q, u, qbar, w, b, t_, nu = _multiple_imputation()
        m = 5
        assert [round(v, 3) for v in q] == [0.945, 0.975, 1.001, 0.993, 0.986]
        assert (round(qbar, 3), round(w, 6), round(b, 6), round(t_, 6), round(nu, 1)) == (
            0.980, 0.002887, 0.000468, 0.003449, 150.6)
        tcrit = stats.t.ppf(0.975, nu)
        ax = kit.axes([0.8, 1.15, 0.1], [-0.4, 6.4, 1], width=6.6, height=3.9, x_numbers=[0.8, 0.9, 1.0, 1.1],
                      show_y_axis=False, decimals=1)
        rows = VGroup()
        bars = []
        for j in range(m):
            y_ = 6.0 - j
            half = 1.96 * np.sqrt(u[j])
            bar = Line(ax.c2p(q[j] - half, y_), ax.c2p(q[j] + half, y_), color=self.colors[1], stroke_width=6)
            dot = Dot(ax.c2p(q[j], y_), radius=0.08, color=self.colors[1])
            lab = kit.math_label(rf"j={j + 1}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.8, y_), LEFT,
                                                                                         buff=0.35)
            bars.append(VGroup(bar, dot, lab))
            rows.add(bars[-1])
        half_t = tcrit * np.sqrt(t_)
        half_w = tcrit * np.sqrt(w)
        rubin = VGroup(
            Line(ax.c2p(qbar - half_t, 1.4), ax.c2p(qbar + half_t, 1.4), color=self.color, stroke_width=9),
            Dot(ax.c2p(qbar, 1.4), radius=0.1, color=self.color),
            kit.math_label("Rubin", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(0.8, 1.4), LEFT, buff=0.35),
        )
        alone = VGroup(
            Line(ax.c2p(qbar - half_w, 0.6), ax.c2p(qbar + half_w, 0.6), color=th.INK_4, stroke_width=9),
            Dot(ax.c2p(qbar, 0.6), radius=0.1, color=th.INK_4),
            kit.math_label(r"W \text{ only}", size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.8, 0.6), LEFT,
                                                                                       buff=0.35),
        )
        plot = VGroup(ax, rows, rubin, alone)
        right = VGroup(
            kit.formula(r"\bar Q = \tfrac1m\sum_j \hat Q_j = 0.980", size=th.SIZE_MATH_SMALL - 6),
            kit.formula(r"W = 0.00289, \quad B = 0.00047", size=th.SIZE_MATH_SMALL - 6),
            kit.formula(r"T = W + \Big(1+\tfrac1m\Big)B = 0.00345", size=th.SIZE_MATH_SMALL - 6, color=self.color),
            kit.prose(r"$t$ interval with $\nu = (m-1)(1+1/r)^2 = 151$ degrees of freedom: $0.864$ to $1.096$. Valid only for a proper imputation model.",
                      size=th.SIZE_LABEL, color=th.INK_3, width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Multiple imputation separates filling from analysing. "
            "Draw the parameters from their posterior, then draw the missing values given those parameters, and "
            "repeat 5 times, here on a simulated example. "
            "Each gives an estimate and an interval, the five bars. "
            "Rubin's rules average the estimates, giving 0.980. "
            "They add the within-imputation variance W, the average of the five variances, to the "
            "between-imputation variance B, inflated by one plus one over m. "
            "The total T is 0.00345, against 0.00289 for W alone, so the standard error grows from 0.054 to "
            "0.059. "
                        "The rules need a proper imputation model: one that draws the parameters rather than fixing them, "
            "and agrees with the analysis model."
        ) as t:
            self.play(Create(ax), run_time=0.7)
            t.wait_until("Draw the parameters")
            self.play(LaggedStart(*[FadeIn(bb, shift=RIGHT * 0.2) for bb in bars], lag_ratio=0.35), run_time=2.8)
            t.wait_until("Rubin's rules average")
            self.play(FadeIn(right[0]), run_time=0.8)
            t.wait_until("They add the within")
            self.play(FadeIn(right[1]), run_time=0.8)
            self.play(FadeIn(alone), run_time=0.8)
            t.wait_until("The total T")
            self.play(FadeIn(right[2]), FadeIn(rubin), run_time=1.2)
            self.play(FadeIn(right[3]), run_time=0.8)

    def weighting(self):
        self.slide("weighting", "Inverse probability weighting",
                   book_section="s-inverse-probability-weighting")
        x, y, resp = _mar_sample()
        b = _fit_logit(x, resp)
        pi = special.expit(b[0] + b[1] * x)
        rr = kit.rng(2305)
        res = []
        for _ in range(2000):
            xx = rr.normal(size=400)
            yy = 1 + 0.8 * xx + 0.6 * rr.normal(size=400)
            rs = rr.random(400) < special.expit(0.2 - xx)
            bb = _fit_logit(xx, rs)
            ph = special.expit(bb[0] + bb[1] * xx)
            res.append((yy[rs].mean(), (rs * yy / ph).sum() / 400, (rs * yy / ph).sum() / (rs / ph).sum()))
        mean_ = np.array(res).mean(0)
        assert [round(v, 3) for v in mean_] == [0.697, 0.998, 0.998], mean_
        top = kit.formula(
            r"\mathbb{E}\Big[\frac{R\,Y}{\pi(X)}\Big] = \mathbb{E}\Big[\frac{Y\,\mathbb{E}[R \mid X, Y]}{\pi(X)}\Big]"
            r" = \mathbb{E}[Y]",
            size=th.SIZE_MATH_SMALL,
        )
        ax = kit.axes([-4, 4, 1], [-3, 4, 1], width=5.4, height=3.5, x_label="x", y_label="y")
        w = 1 / pi[resp]
        pts = VGroup(*[Dot(ax.c2p(a, c), radius=0.025 + 0.012 * wi, color=self.color, fill_opacity=0.5,
                           stroke_width=0) for a, c, wi in zip(x[resp], y[resp], w)])
        cap = kit.prose(r"Dot area grows with the weight $1/\hat\pi(x)$.", size=th.SIZE_LABEL, color=th.INK_3,
                        width=5.4)
        left = VGroup(VGroup(ax, pts), cap).arrange(DOWN, buff=0.25)
        tab = kit.table(
            [["Complete cases", "0.697"], ["IPW", "0.998"], [r"H\'ajek, divided by $\sum R_i/\hat\pi_i$", "0.998"]],
            header=["Estimator", "mean of 2000 simulated"],
            align=["l", "r"],
            size=th.SIZE_LABEL,
            col_gap=0.5,
        )
        truth = kit.prose(r"Truth: $\mathbb{E}[Y] = 1$. Needs $\pi > 0$ and a correct response model.", size=th.SIZE_SMALL, color=th.INK_2, width=5.4)
        right = VGroup(tab, truth).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        low = VGroup(left, right).arrange(RIGHT, buff=0.6)
        col = VGroup(top, low).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Let π of x be the probability that a unit responds, given X equals x. "
            "If data are missing at random given X, and π is positive, then R times Y over π has expectation "
            "equal to the mean of Y. "
            "In practice you estimate π, here by logistic regression, and weight each responder by one over its "
            "fitted propensity. "
            "That is consistent only if the response model is right. "
                        "Over 2000 simulated samples, invented for illustration, the complete-case mean averages 0.697, while the weighted means "
            "average 0.998, against a truth of 1. "
            "This is Horvitz-Thompson weighting, with response in place of selection."
        ) as t:
            self.play(Write(top), run_time=2.0)
            t.wait_until("In practice you estimate")
            self.play(Create(ax), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(p) for p in pts], lag_ratio=0.01), FadeIn(cap), run_time=1.6)
            t.wait_until("Over 2000")
            self.play(FadeIn(tab), run_time=1.0)
            self.play(FadeIn(truth), run_time=0.6)

    def sensitivity(self):
        self.slide("sensitivity", "When data are missing not at random",
                   book_section="s-sensitivity-analysis-when-data-are-missing-not-at-random")
        q, u, qbar, w, b, t_, nu = _multiple_imputation()
        x, y, resp = _mar_sample()
        p0 = 1 - resp.mean()
        half = stats.t.ppf(0.975, nu) * np.sqrt(t_)
        tip = (0.5 - (qbar - half)) / p0
        assert round(p0, 4) == 0.4225 and round(tip, 3) == -0.861
        ax = kit.axes([-1.5, 0.5, 0.5], [0, 1.4, 0.5], width=6.6, height=3.7, x_label=r"\delta",
                      x_numbers=[-1.5, -1.0, -0.5, 0, 0.5], y_numbers=[0, 0.5, 1.0], decimals=1)
        est = lambda d: qbar + p0 * d
        mid = ax.plot(est, x_range=[-1.5, 0.5, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        low = ax.plot(lambda d: est(d) - half, x_range=[-1.5, 0.5, 0.02], color=self.color, stroke_width=2.5)
        up = ax.plot(lambda d: est(d) + half, x_range=[-1.5, 0.5, 0.02], color=self.color, stroke_width=2.5)
        band = ax.get_area(up, x_range=[-1.5, 0.5], bounded_graph=low, color=self.color, opacity=0.14)
        band.set_stroke(width=0)
        thr = DashedLine(ax.c2p(-1.5, 0.5), ax.c2p(0.5, 0.5), color=th.BAD, stroke_width=3)
        thr_tag = kit.math_label(r"\text{claim: mean} > 0.5", size=th.SIZE_LABEL, color=th.BAD).move_to(
            ax.c2p(-0.44, 0.38))
        mar = Dot(ax.c2p(0, est(0)), radius=0.1, color=self.color)
        mar_tag = kit.math_label(r"\text{MAR}: \delta = 0", size=th.SIZE_LABEL, color=self.color).move_to(
            ax.c2p(0.32, 0.72))
        tipdot = Dot(ax.c2p(tip, 0.5), radius=0.1, color=th.BAD)
        tipline = DashedLine(ax.c2p(tip, 0), ax.c2p(tip, 0.5), color=th.BAD, stroke_width=3)
        tip_tag = kit.math_label(r"\delta \approx -0.86", size=th.SIZE_LABEL, color=th.BAD).move_to(
            ax.c2p(tip - 0.4, 0.2))
        plot = VGroup(ax, band, low, up, mid, thr, thr_tag, mar, mar_tag, tipdot, tipline, tip_tag)
        right = VGroup(
            kit.prose(r"Pattern mixture:", size=th.SIZE_SMALL, color=th.INK_2, width=None),
            kit.formula(r"\mathbb{E}[Y \mid x, R=0] = \mathbb{E}[Y \mid x, R=1] + \delta", size=th.SIZE_MATH_SMALL - 8),
            kit.formula(r"\mu(\delta) = \hat\mu_{\text{MAR}} + P(R=0)\,\delta", size=th.SIZE_MATH_SMALL - 8,
                        color=self.color),
            kit.prose(r"$P(R=0) = 0.42$. The claim is illustrative.", size=th.SIZE_LABEL, color=th.INK_3, width=5.6),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.5)
        self.place(row)
        with self.narrate(
            "Under missing not at random, the observed data cannot identify θ without untestable assumptions. "
            "A pattern-mixture model makes the assumption explicit: the nonrespondents at each x have a mean "
            "that differs from the respondents' by a shift δ. "
            "Missing at random is δ equal to zero. "
            "The line is the estimate, and the band its 95 percent interval. "
            "Suppose, for illustration, the claim is that the mean exceeds 0.5. "
            "The lower limit reaches 0.5 at the tipping point, δ of about minus 0.86. "
            "A domain expert then judges whether nonrespondents averaging that much below respondents, at the "
            "same x, is plausible."
        ) as t:
            self.play(FadeIn(right[0]), FadeIn(right[1]), run_time=1.2)
            t.wait_until("Missing at random is")
            self.play(Create(ax), run_time=0.7)
            self.play(FadeIn(right[2]), FadeIn(right[3]), run_time=1.0)
            t.wait_until("The line is")
            self.play(Create(mid), FadeIn(band), Create(low), Create(up), FadeIn(mar), FadeIn(mar_tag),
                      run_time=1.8)
            t.wait_until("Suppose, for illustration")
            self.play(Create(thr), FadeIn(thr_tag), run_time=0.8)
            t.wait_until("The lower limit")
            self.play(FadeIn(tipdot), Create(tipline), FadeIn(tip_tag), run_time=1.0)

    def where_bite(self):
        self.slide("where-the-conditions-bite", "Where the conditions bite",
                   book_section="s-where-the-conditions-bite")
        items = kit.bullets(
            [
                r"\textbf{Missing at random cannot be tested.} Every not-at-random model has a random one that "
                r"fits the observed data equally well.",
                r"\textbf{Ascent is not the MLE.} Limit points are stationary points, possibly saddles or local "
                r"maxima; unequal-variance mixtures have unbounded likelihood.",
                r"\textbf{A rate near one is a warning.} EM crawls, and the parameter is close to unidentified.",
                r"\textbf{Weights explode.} The variance grows like $\mathbb{E}[1/\pi(X)]$; where positivity "
                r"fails, the mean is unidentified; a wrong response model biases it.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=self.color,
            buff=0.4,
        )
        self.place(items, "top")
        with self.narrate(
            "First, missing at random cannot be tested. "
            "Every not-at-random model has a random one that fits the observed data equally well. "
            "Second, ascent is not convergence to the maximum. "
            "EM can stop at a saddle point or a local maximum, so start from several places. "
            "A mixture with unequal variances even has an unbounded likelihood. "
            "Third, a rate near one is a warning, because EM crawls. "
            "Fourth, weights explode. "
            "Where positivity fails, the mean is unidentified, not merely noisy. "
            "A wrong response model biases the estimate."
        ) as t:
            for i, cue in enumerate(["First, missing", "Second, ascent", "Third, a rate", "Fourth, weights"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.8)
