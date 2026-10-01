"""Chapter 25, school tier: training error, test error, and adjusted R².

Teaches from content/chapters/25-model-selection-and-regularisation/school.md.
Numbers (checked with numpy and scipy):

- Twelve students (illustration; the tier gives no data): hours 1 to 12,
  marks 35 + 5 x hours plus N(0, 6^2) noise (seed 2505). Least-squares
  line training MSE 25.3; a natural cubic spline through all 12 points has
  training MSE 0. Eleven unseen students at 1.5, 2.5, ..., 11.5 hours (same
  generator): test MSE 35.6 for the line and 55.6 for the curve.
- Too simple, too complex (illustration): marks 30 + 60(1 - e^{-x/3}) plus
  N(0, 6^2) noise at 20 equally spaced hours on [0, 12], polynomials of
  degree 1 to 10, averaged over 4000 simulated classes (seed 2551), test
  error on fresh marks at the same hours. Training MSE 90.6, 36.8, 29.4,
  27.2, 25.3, 23.5, 21.7, 19.9, 18.1, 16.3; test MSE 97.9, 47.4, 43.4,
  44.9, 46.8, 48.7, 50.6, 52.3, 54.0, 55.8 (smallest at degree 3).
- R² never falls (illustration, seed 2566, n = 12, hours plus 0 to 4
  pure-noise predictors): R² 0.890, 0.898, 0.907, 0.907, 0.912; adjusted
  R² 0.879, 0.875, 0.872, 0.854, 0.838.
- Worked example (tier): n = 10. Model A, p = 1, R² = 0.72:
  1 - 0.28 x 9/8 = 1 - 0.315 = 0.685. Model B, p = 2, R² = 0.75:
  1 - 0.25 x 9/7 = 1 - 0.321 = 0.679.
"""

from manim import *
from scipy.interpolate import CubicSpline

import kit
from kit import theme as th

HOURS = np.arange(1, 13, dtype=float)
NEW_HOURS = np.arange(1.5, 12, 1.0)
DEGREES = list(range(1, 11))
TRAIN = [90.6, 36.8, 29.4, 27.2, 25.3, 23.5, 21.7, 19.9, 18.1, 16.3]
TEST = [97.9, 47.4, 43.4, 44.9, 46.8, 48.7, 50.6, 52.3, 54.0, 55.8]


def students():
    r = kit.rng(2505)
    marks = 35 + 5 * HOURS + r.normal(0, 6, 12)
    new = 35 + 5 * NEW_HOURS + r.normal(0, 6, 11)
    return marks, new


def junk_r2():
    r = kit.rng(2566)
    n = 12
    h = r.uniform(1, 11, n)
    y = 35 + 5 * h + r.normal(0, 6, n)
    junk = r.normal(size=(n, 5))
    out = []
    for p in range(1, 6):
        X = np.c_[np.ones(n), h, junk[:, :p - 1]]
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        rss = np.sum((y - X @ b) ** 2)
        tss = np.sum((y - y.mean()) ** 2)
        r2 = 1 - rss / tss
        out.append((r2, 1 - (1 - r2) * (n - 1) / (n - p - 1)))
    return out


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Model selection and regularisation. How do you choose among models without fooling yourself?"
            )
        )
        self.two_fits()
        self.new_students()
        self.test_set()
        self.trade_off()
        self.r_squared()
        self.formulas()
        self.worked_example()
        self.coffee()
        self.mistakes()
        self.closing_slide(
            [
                r"Training error flatters a model; judge it on data it never saw.",
                r"Hold back a test set before you fit anything.",
                r"Too simple misses the pattern; too complex chases the noise.",
                r"$R^2$ never falls when you add a predictor; adjusted $R^2$ can.",
            ],
            narration=(
                "Here is what to keep. "
                "A model's error on the data that built it flatters the model, so judge it on data it never saw. "
                "Hold back a test set before you fit anything. "
                "A model that is too simple misses the pattern, and one that is too complex chases the noise. "
                "And R squared can only rise when you add a predictor, while adjusted R squared can fall. "
                "The next chapter asks what a model that predicts well can and cannot tell you about changing "
                "something."
            ),
            stepping_up=(
                "The undergraduate lecture derives the bias-variance decomposition, estimates test error by "
                "cross-validation, and introduces ridge regression and the lasso."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def scatter_axes(self):
        return kit.axes([0, 13, 1], [30, 105, 10], width=7.2, height=4.2, x_numbers=[0, 2, 4, 6, 8, 10, 12],
                        y_numbers=[40, 60, 80, 100], x_label=r"\text{hours studied}", y_label=r"\text{mark}")

    def two_fits(self):
        self.slide("two-fits", "Twelve students, two fits", book_section="s-the-idea")
        marks, _ = students()
        ax = self.scatter_axes()
        dots = kit.scatter(ax, HOURS, marks, color=th.INK_2, radius=0.08, opacity=1)
        b = np.polyfit(HOURS, marks, 1)
        line = ax.plot(lambda v: np.polyval(b, v), x_range=[0.5, 12.5, 0.05], color=self.colors[1],
                       stroke_width=th.STROKE_CURVE)
        cs = CubicSpline(HOURS, marks, bc_type="natural")
        curve = ax.plot(lambda v: float(cs(v)), x_range=[1, 12, 0.02], color=self.color, stroke_width=th.STROKE_CURVE)
        plot = VGroup(ax, dots, line, curve)
        mse_line = np.mean((marks - np.polyval(b, HOURS)) ** 2)
        rows = [
            [r"Straight line", f"${mse_line:.1f}$"],
            [r"Wiggly curve", "$0$"],
        ]
        tab = kit.table(rows, header=["Model", "Training error"], align=["l", "r"])
        swatches = VGroup(*[Line(LEFT * 0.2, RIGHT * 0.2, color=c, stroke_width=th.STROKE_CURVE)
                            for c in (self.colors[1], self.color)])
        for sw, row in zip(swatches, tab.cells[1:]):
            sw.next_to(row[0], LEFT, buff=0.2)
        note = kit.prose(r"Training error: the mean squared miss on the 12 students the model was fitted to.",
                         size=th.SIZE_SMALL, color=th.INK_3, width=4.8)
        right = VGroup(VGroup(tab, swatches), note).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "A student who memorises last year's exam paper word for word scores perfectly on that paper, and "
            "has nothing to fall back on when this year's paper asks the same ideas in different words. "
            "Choosing a model has the same trap built in. "
            "Here are 12 students: hours studied, and the mark each one got. "
            "A straight line misses most of them by a little. "
            "A wiggly curve, allowed to bend as much as it likes, passes through every point exactly. "
            "Judged only on these 12 students, the curve wins completely. Its error is zero."
        ) as t:
            t.wait_until("Here are 12")
            self.play(Create(ax), LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.06), run_time=1.4)
            t.wait_until("A straight line")
            self.play(Create(line), FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=1.0)
            self.play(FadeIn(VGroup(*tab.cells[1])), FadeIn(swatches[0]), run_time=0.6)
            t.wait_until("A wiggly curve")
            self.play(Create(curve), run_time=1.8)
            t.wait_until("Judged only")
            self.play(FadeIn(VGroup(*tab.cells[2])), FadeIn(swatches[1]), FadeIn(note), run_time=0.8)

    def new_students(self):
        self.slide("new-students", "Zero training error is the trap", book_section="s-the-idea")
        marks, new = students()
        ax = self.scatter_axes()
        dots = kit.scatter(ax, HOURS, marks, color=th.INK_4, radius=0.07, opacity=1)
        b = np.polyfit(HOURS, marks, 1)
        cs = CubicSpline(HOURS, marks, bc_type="natural")
        line = ax.plot(lambda v: np.polyval(b, v), x_range=[0.5, 12.5, 0.05], color=self.colors[1],
                       stroke_width=3)
        curve = ax.plot(lambda v: float(cs(v)), x_range=[1, 12, 0.02], color=self.color, stroke_width=3)
        fresh = VGroup(*[Square(side_length=0.2, color=th.BAD, fill_color=th.BAD, fill_opacity=0.9, stroke_width=0)
                         .move_to(ax.c2p(x, y)) for x, y in zip(NEW_HOURS, new)])
        misses = VGroup(*[Line(ax.c2p(x, y), ax.c2p(x, float(cs(x))), color=self.color, stroke_width=2.5)
                          for x, y in zip(NEW_HOURS, new)])
        plot = VGroup(ax, dots, line, curve, fresh, misses)
        te_line = np.mean((new - np.polyval(b, NEW_HOURS)) ** 2)
        te_curve = np.mean((new - cs(NEW_HOURS)) ** 2)
        tr_line = np.mean((marks - np.polyval(b, HOURS)) ** 2)
        rows = [
            ["Straight line", f"${tr_line:.1f}$", f"${te_line:.1f}$"],
            ["Wiggly curve", "$0$", f"${te_curve:.1f}$"],
        ]
        tab = kit.table(rows, header=["Model", "Training", "Test"], align=["l", "r", "r"])
        tab.cells[2][2].set_color(th.BAD)
        note = kit.prose(r"The bends that hit the awkward points were noise, not a rule about studying.",
                         size=th.SIZE_SMALL, color=th.INK_2, width=4.8)
        key = kit.legend([(r"\text{unseen students}", th.BAD)])
        right = VGroup(tab, note, key).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        row = VGroup(plot, right).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "That zero is the trap. "
            "The curve did not find a rule about how studying affects marks. "
            "It found a shape that threads through 12 particular, slightly noisy points. "
            "Then eleven more students arrive, ones the models never saw. "
            "The curve's misses on them are large and uneven. "
            "On these unseen students the line's error is about 36, and the curve's is about 56. "
            "Error on data the model never saw is called test error, and it is the only kind that matters once "
            "the model leaves your desk."
        ) as t:
            self.play(Create(ax), FadeIn(dots), Create(line), Create(curve), run_time=1.2)
            t.wait_until("Then eleven")
            self.play(LaggedStart(*[FadeIn(s, scale=0.5) for s in fresh], lag_ratio=0.08), FadeIn(key),
                      run_time=1.4)
            t.wait_until("The curve's misses")
            self.play(LaggedStart(*[Create(m) for m in misses], lag_ratio=0.08), run_time=1.4)
            t.wait_until("On these unseen")
            self.play(FadeIn(tab), run_time=0.9)
            t.wait_until("Error on data")
            self.play(FadeIn(note), run_time=0.7)

    def test_set(self):
        self.slide("test-set", "Stop letting a model mark its own work", book_section="s-the-idea")
        n = 12
        test_idx = {2, 5, 8, 11}
        boxes = VGroup(*[RoundedRectangle(width=0.75, height=0.75, corner_radius=0.08, stroke_width=0,
                                          fill_color=th.INK_4, fill_opacity=0.6) for _ in range(n)])
        boxes.arrange(RIGHT, buff=0.15)
        all_name = kit.label("All 12 students", size=th.SIZE_LABEL, color=th.INK_3).next_to(boxes, UP, buff=0.2)
        all_name.align_to(boxes, LEFT)
        train = [boxes[i] for i in range(n) if i not in test_idx]
        test = [boxes[i] for i in sorted(test_idx)]
        tr_row = VGroup(*[b.copy().set_fill(self.colors[1], 0.7) for b in train]).arrange(RIGHT, buff=0.15)
        te_row = VGroup(*[b.copy().set_fill(th.BAD, 0.7) for b in test]).arrange(RIGHT, buff=0.15)
        lower = VGroup(tr_row, te_row).arrange(RIGHT, buff=1.4)
        lower.next_to(boxes, DOWN, buff=1.3)
        tr_name = kit.label("Training set: fit every model here", size=th.SIZE_LABEL, color=self.colors[1],
                            weight=SEMIBOLD).next_to(tr_row, DOWN, buff=0.25).align_to(tr_row, LEFT)
        te_name = kit.label("Test set: hidden while fitting", size=th.SIZE_LABEL, color=th.BAD,
                            weight=SEMIBOLD).next_to(te_row, DOWN, buff=0.25).align_to(te_row, LEFT)
        steps = kit.bullets(
            [
                r"Before fitting anything, set aside a \textbf{test set}.",
                r"Fit each candidate model on the \textbf{training set} only.",
                r"Compare the models on the test set. The smallest test error wins.",
            ],
            size=th.SIZE_SMALL,
            width=12.0,
            buff=0.25,
        )
        group = VGroup(VGroup(all_name, boxes, lower, tr_name, te_name), steps).arrange(DOWN, buff=0.6,
                                                                                         aligned_edge=LEFT)
        self.place(group)
        tr_targets = [m.get_center() for m in tr_row]
        te_targets = [m.get_center() for m in te_row]
        with self.narrate(
            "The fix is to stop letting a model mark its own work. "
            "Before fitting anything, hold back part of your data as a test set, and do not let any model see it. "
            "Fit each candidate model on the rest, the training set. "
            "Then compare the models on the test set they were never shown. "
            "The model with the smallest test error is the one worth using, even if it did not have the smallest "
            "training error."
        ) as t:
            self.play(FadeIn(all_name), LaggedStart(*[FadeIn(b, scale=0.8) for b in boxes], lag_ratio=0.05),
                      run_time=1.0)
            t.wait_until("Before fitting")
            moving = VGroup(*[b.copy() for b in test])
            self.play(*[m.animate.move_to(p).set_fill(th.BAD, 0.7) for m, p in zip(moving, te_targets)],
                      FadeIn(te_name), FadeIn(steps[0]), run_time=1.2)
            t.wait_until("Fit each")
            moving2 = VGroup(*[b.copy() for b in train])
            self.play(*[m.animate.move_to(p).set_fill(self.colors[1], 0.7) for m, p in zip(moving2, tr_targets)],
                      FadeIn(tr_name), FadeIn(steps[1]), run_time=1.2)
            t.wait_until("Then compare")
            self.play(FadeIn(steps[2]), Indicate(moving, color=th.BAD), run_time=1.0)

    def trade_off(self):
        self.slide("trade-off", "Too simple, too complex", book_section="s-the-idea")
        ax = kit.axes([0.5, 10.5, 1], [0, 105, 20], width=8.0, height=4.0, x_numbers=DEGREES,
                      y_numbers=[0, 20, 40, 60, 80, 100], x_label=r"\text{flexibility (polynomial degree)}",
                      y_label=r"\text{mean squared error}")

        def path(vals, color):
            pts = [ax.c2p(d, v) for d, v in zip(DEGREES, vals)]
            return VGroup(VMobject(color=color, stroke_width=th.STROKE_CURVE).set_points_smoothly(pts),
                          VGroup(*[Dot(p, radius=0.06, color=color) for p in pts]))

        tr = path(TRAIN, self.colors[1])
        te = path(TEST, self.color)
        best = int(np.argmin(TEST))
        # Stop the marker short of the y-axis title, which sits above the top-left corner.
        mark = kit.vline(ax, DEGREES[best], float(TEST[best]) + 22, color=th.INK_4)
        k_tr = kit.label("training error", size=th.SIZE_LABEL, color=self.colors[1]).next_to(ax.c2p(10, TRAIN[-1]),
                                                                                             DOWN, buff=0.15)
        k_te = kit.label("test error", size=th.SIZE_LABEL, color=self.color).next_to(ax.c2p(10, TEST[-1]), UP,
                                                                                     buff=0.15)
        left_tag = kit.label("misses the pattern", size=th.SIZE_LABEL, color=th.INK_3)
        right_tag = kit.label("chases the noise", size=th.SIZE_LABEL, color=th.INK_3)
        best_tag = kit.label("the model you want", size=th.SIZE_LABEL, color=th.INK_2, weight=SEMIBOLD)
        notes = VGroup(left_tag, best_tag, right_tag).arrange(RIGHT, buff=0.55)
        plot = VGroup(ax, tr, te, mark, k_tr, k_te)
        cap = kit.prose(r"Average over 4000 simulated classes of 20, with a curved true pattern.", size=th.SIZE_LABEL,
                        color=th.INK_3, width=None)
        col = VGroup(plot, notes, cap).arrange(DOWN, buff=0.22)
        self.place(col)
        with self.narrate(
            "Put in words, the whole chapter is a trade-off. "
            "Fit polynomials of more and more flexibility, and the training error falls every time. "
            "The test error falls at first, while extra flexibility captures a real pattern. "
            "A model that is too simple misses that pattern, and no amount of fitting recovers it. "
            "Past a point the test error turns back up, because a model that is too complex chases the noise. "
            "The model you want sits between the two, and you can only find it by measuring error on data the "
            "model never saw."
        ) as t:
            self.play(Create(ax), FadeIn(cap), run_time=1.0)
            t.wait_until("Fit polynomials")
            self.play(Create(tr[0]), FadeIn(tr[1]), FadeIn(k_tr), run_time=1.6)
            t.wait_until("The test error falls")
            self.play(Create(te[0]), FadeIn(te[1]), FadeIn(k_te), run_time=1.8)
            t.wait_until("A model that is too simple")
            self.play(FadeIn(left_tag), run_time=0.6)
            t.wait_until("Past a point")
            self.play(FadeIn(right_tag), run_time=0.6)
            t.wait_until("The model you want")
            self.play(Create(mark), FadeIn(best_tag), run_time=0.8)

    def r_squared(self):
        self.slide("r-squared", "R² never goes down", book_section="s-the-idea")
        vals = junk_r2()
        ax = kit.axes([0.4, 5.6, 1], [0.8, 0.95, 0.05], width=7.4, height=3.6, y_numbers=[0.8, 0.85, 0.9, 0.95],
                      decimals=2)
        labels = VGroup(*[kit.prose(t_, size=th.SIZE_LABEL - 2, color=th.INK_3, width=None)
                          .next_to(ax.c2p(i + 1, 0.8), DOWN, buff=0.18)
                          for i, t_ in enumerate(["hours", "+1 junk", "+2", "+3", "+4"])])
        bars = VGroup()
        for i, (r2, adj) in enumerate(vals):
            x = i + 1
            for j, (v, col) in enumerate([(r2, self.colors[1]), (adj, self.color)]):
                h = (v - 0.8) * ax.y_axis.get_unit_size()
                rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.32, height=max(h, 0.01), fill_color=col,
                                 fill_opacity=0.45, stroke_color=col, stroke_width=2)
                rect.move_to(ax.c2p(x - 0.18 + 0.36 * j, 0.8), aligned_edge=DOWN)
                bars.add(rect)
        key = kit.legend([(r"R^2", self.colors[1]), (r"\text{adjusted } R^2", self.color)])
        key.next_to(ax.c2p(5.6, 0.95), DL, buff=0.1)
        plot = VGroup(ax, labels, bars, key)
        side = VGroup(
            kit.prose(r"12 students. Each \emph{junk} predictor is pure random noise.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=4.4),
            kit.prose(rf"$R^2$: ${vals[0][0]:.3f} \to {vals[-1][0]:.3f}$. It can always set a useless coefficient "
                      r"to shave a sliver off the error.", size=th.SIZE_SMALL, color=self.colors[1], width=4.4),
            kit.prose(rf"Adjusted $R^2$: ${vals[0][1]:.3f} \to {vals[-1][1]:.3f}$. It charges for every predictor.",
                      size=th.SIZE_SMALL, color=self.color, width=4.4),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.6)
        self.place(row)
        with self.narrate(
            "Comparing models by R squared runs into a smaller version of the same trap. "
            "Start with hours studied, then add predictors that are pure random noise, one at a time. "
            "R squared creeps up every time. "
            "The fitting procedure is always free to give a useless predictor a tiny coefficient that improves "
            "the fit by a sliver. "
            "Adjusted R squared charges a penalty for every predictor, so it falls when an added one does not earn "
            "its place. "
            "It is a first, rough correction for the problem a test set solves properly."
        ) as t:
            self.play(Create(ax), FadeIn(labels), FadeIn(side[0]), FadeIn(key), run_time=1.0)
            t.wait_until("R squared creeps")
            self.play(LaggedStart(*[GrowFromEdge(bars[2 * i], DOWN) for i in range(5)], lag_ratio=0.3),
                      FadeIn(side[1]), run_time=2.0)
            t.wait_until("Adjusted R squared")
            self.play(LaggedStart(*[GrowFromEdge(bars[2 * i + 1], DOWN) for i in range(5)], lag_ratio=0.3),
                      FadeIn(side[2]), run_time=2.0)

    def formulas(self):
        self.slide("formulas", "Three numbers for a model's fit", book_section="s-the-formulas-you-need")
        f1 = kit.formula(r"\text{MSE} = \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat y_i)^2", size=th.SIZE_MATH_SMALL)
        f2 = kit.formula(r"R^2 = 1 - \frac{\text{RSS}}{\text{TSS}}", size=th.SIZE_MATH_SMALL)
        f3 = kit.formula(r"R^2_{\text{adj}} = 1 - (1 - R^2)\,\frac{n - 1}{n - p - 1}", size=th.SIZE_MATH_SMALL)
        n1 = kit.prose(r"On training data: training error. On a held-out test set: test error.", size=th.SIZE_SMALL,
                       color=th.INK_3, width=6.0)
        n2 = kit.prose(r"$\text{RSS} = \sum_i (y_i - \hat y_i)^2$ is left after fitting; $\text{TSS} = \sum_i (y_i - "
                       r"\bar y)^2$ is there before.", size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        n3 = kit.prose(r"$p$ predictors. The factor grows with $p$, so $R^2_{\text{adj}}$ can fall while $R^2$ rises.",
                       size=th.SIZE_SMALL, color=th.INK_3, width=6.0)
        rows = VGroup(*[VGroup(f, nt).arrange(RIGHT, buff=0.6) for f, nt in ((f1, n1), (f2, n2), (f3, n3))])
        rows.arrange(DOWN, buff=0.55, aligned_edge=LEFT)
        x_note = max(r_[0].get_right()[0] for r_ in rows) + 0.6
        for r_ in rows:
            r_[1].shift(RIGHT * (x_note - r_[1].get_left()[0]))
        self.place(rows)
        with self.narrate(
            "Three formulas carry this tier. "
            "The mean squared error is the average squared gap between what happened and what the model "
            "predicted. "
            "Compute it on the training data for a training error, or on a test set for a test error. "
            "R squared compares a model's leftover error, the residual sum of squares, with the total variation "
            "before fitting anything. "
            "Adjusted R squared multiplies the unexplained part by n minus 1 over n minus p minus 1, which grows "
            "with the number of predictors p."
        ) as t:
            t.wait_until("The mean squared")
            self.play(Write(f1), run_time=1.2)
            t.wait_until("Compute it")
            self.play(FadeIn(n1), run_time=0.6)
            t.wait_until("R squared compares")
            self.play(Write(f2), FadeIn(n2), run_time=1.2)
            t.wait_until("Adjusted R squared")
            self.play(Write(f3), FadeIn(n3), run_time=1.4)

    def worked_example(self):
        self.slide("worked-example", "Does coffee earn its place?", book_section="s-a-worked-example")
        given = kit.prose(r"$n = 10$ students. Model A: study hours ($p = 1$), $R^2 = 0.72$. Model B: hours and cups "
                          r"of coffee ($p = 2$), $R^2 = 0.75$.", size=th.SIZE_SMALL, width=12.4)
        d = kit.Derivation(
            [
                r"R^2_{\text{adj,A}} &= 1 - (1 - 0.72)\,\tfrac{10 - 1}{10 - 1 - 1} = 1 - 0.28 \times \tfrac{9}{8}",
                r"&= 1 - 0.315 = 0.685",
                r"R^2_{\text{adj,B}} &= 1 - (1 - 0.75)\,\tfrac{10 - 1}{10 - 2 - 1} = 1 - 0.25 \times \tfrac{9}{7}",
                r"&= 1 - 0.321 = 0.679",
            ],
            size=th.SIZE_MATH_SMALL,
            buff=0.35,
        )
        tags = VGroup(*[kit.label(f"Step {i}", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
                        for i in (1, 2)])
        tags[0].next_to(d.lines[0], LEFT, buff=0.5)
        tags[1].next_to(d.lines[2], LEFT, buff=0.5)
        tags[1].align_to(tags[0], LEFT)
        col = VGroup(given, VGroup(tags, d)).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Here is the worked example. "
            "A researcher has data on 10 students. "
            "Model A predicts the mark from study hours alone and has R squared 0.72. "
            "Model B adds cups of coffee before the exam, and R squared rises to 0.75. "
            "Step one, model A: one minus 0.28, times 9 over 8. "
            "That is one minus 0.315, which is 0.685. "
            "Step two, model B, with two predictors: one minus 0.25, times 9 over 7. "
            "That is one minus 0.321, which is 0.679."
        ) as t:
            t.wait_until("A researcher has")
            self.play(FadeIn(given), run_time=0.8)
            t.wait_until("Step one")
            self.play(d.show(0), FadeIn(tags[0]), run_time=1.0)
            t.wait_until("That is one minus 0.315")
            self.play(d.show(1), run_time=0.8)
            t.wait_until("Step two")
            self.play(d.show(2), FadeIn(tags[1]), run_time=1.0)
            t.wait_until("That is one minus 0.321")
            self.play(d.show(3), run_time=0.8)

    def coffee(self):
        self.slide("compare", "R² rose, adjusted R² fell", book_section="s-a-worked-example")
        data = [("Model A", 0.72, 0.685), ("Model B", 0.75, 0.679)]
        ax = kit.axes([0, 2.4, 1], [0.6, 0.8, 0.05], width=5.6, height=3.6, y_numbers=[0.6, 0.65, 0.7, 0.75, 0.8],
                      decimals=2)
        bars, tags, names = VGroup(), VGroup(), VGroup()
        for i, (name, r2, adj) in enumerate(data):
            for j, (v, col) in enumerate([(r2, self.colors[1]), (adj, self.color)]):
                x = 0.7 + 1.1 * i + 0.4 * j - 0.2
                rect = Rectangle(width=ax.x_axis.get_unit_size() * 0.34, height=(v - 0.6) * ax.y_axis.get_unit_size(),
                                 fill_color=col, fill_opacity=0.45, stroke_color=col, stroke_width=2)
                rect.move_to(ax.c2p(x, 0.6), aligned_edge=DOWN)
                bars.add(rect)
                tags.add(kit.math_label(f"{v:.3f}".rstrip("0") if j == 0 else f"{v:.3f}", size=th.SIZE_LABEL - 2,
                                        color=col).next_to(rect, UP, buff=0.08))
            names.add(kit.label(name, size=th.SIZE_LABEL, color=th.INK_3).next_to(ax.c2p(0.7 + 1.1 * i, 0.6), DOWN,
                                                                                 buff=0.2))
        key = kit.legend([(r"R^2", self.colors[1]), (r"\text{adjusted } R^2", self.color)])
        plot = VGroup(ax, bars, tags, names)
        side = VGroup(
            key,
            kit.prose(r"$R^2$ rose from $0.72$ to $0.75$. Adjusted $R^2$ fell from $0.685$ to $0.679$.",
                      size=th.SIZE_SMALL, color=th.INK_2, width=5.4),
            kit.prose(r"With only 10 students, the gain is too small to pay for an extra predictor. A researcher "
                      r"who looked only at $R^2$ would have kept the coffee.", size=th.SIZE_SMALL, color=th.INK_2,
                      width=5.4),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(plot, side).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Compare the two. "
            "R squared rose from 0.72 to 0.75 when coffee was added, which looks like an improvement. "
            "Adjusted R squared fell slightly, from 0.685 to 0.679. "
            "With only 10 students, the correction judges the improvement too small to be worth the extra "
            "predictor. "
            "The coffee is not earning its place, and a researcher who looked only at R squared would have kept "
            "it."
        ) as t:
            self.play(Create(ax), FadeIn(names), FadeIn(key), run_time=0.9)
            t.wait_until("R squared rose")
            self.play(GrowFromEdge(bars[0], DOWN), GrowFromEdge(bars[2], DOWN), FadeIn(tags[0]), FadeIn(tags[2]),
                      run_time=1.0)
            t.wait_until("Adjusted R squared fell")
            self.play(GrowFromEdge(bars[1], DOWN), GrowFromEdge(bars[3], DOWN), FadeIn(tags[1]), FadeIn(tags[3]),
                      FadeIn(side[1]), run_time=1.0)
            t.wait_until("With only 10")
            self.play(FadeIn(side[2]), run_time=0.8)

    def mistakes(self):
        self.slide("mistakes", "Common mistakes", book_section="s-common-mistakes")
        items = kit.bullets(
            [
                r"Judging a model only by its fit to the data that built it. Zero training error signals overfitting.",
                r"Adding a predictor because $R^2$ went up. It rises, or stays put, every time.",
                r"Testing on the rows used to fit. That rewards flexibility, not accuracy.",
                r"Treating a small data set as safe. Fewer points constrain a flexible model less.",
                r"Reading a high adjusted $R^2$ as proof the model is right, real, or causal.",
            ],
            size=th.SIZE_SMALL,
            width=12.4,
            marker_color=th.BAD,
            buff=0.32,
        )
        self.place(items, "top-left")
        with self.narrate(
            "Five mistakes come up again and again. "
            "The first is judging a model only by how well it fits the data used to build it. "
            "The second is adding a predictor because R squared went up, when R squared goes up for any "
            "predictor at all. "
            "The third is testing a model on the same rows used to fit it, which rewards flexibility rather than "
            "accuracy. "
            "The fourth is treating a small data set as safe: overfitting is worse with less data. "
            "And the fifth is reading a high adjusted R squared as proof that a relationship is real, causal, or "
            "stable."
        ) as t:
            for i, cue in enumerate(["The first is", "The second is", "The third is", "The fourth is",
                                     "And the fifth"]):
                t.wait_until(cue)
                self.play(FadeIn(items[i], shift=RIGHT * 0.15), run_time=0.6)
