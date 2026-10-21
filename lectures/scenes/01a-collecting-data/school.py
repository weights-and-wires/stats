"""Chapter 01a, school tier: collecting data.

Teaches from content/chapters/01a-collecting-data/school.md (level-dedicated
chapter, school only). Numbers (checked with python):
P(chosen) = n/N = 40/800 = 0.05 = 1 in 20; k = N/n = 800/40 = 20; systematic
sample with start 13 ends at 13 + 39 * 20 = 793; proportional allocation
n_h = 40 * N_h/N = 12, 10, 10, 8 for N_h = 240, 200, 200, 160; weights
N_h/N = 0.30, 0.25, 0.25, 0.20; stratum proportions 9/12 = 0.75, 6/10 = 0.60,
4/10 = 0.40, 2/8 = 0.25; p-hat = 0.30(0.75) + 0.25(0.60) + 0.25(0.40) +
0.20(0.25) = 0.225 + 0.15 + 0.10 + 0.05 = 0.525; 0.525 * 800 = 420 riders;
plain sample proportion 21/40 = 0.525; bus-stop proportion 34/40 = 0.85; gap
0.85 - 0.525 = 0.325. Random-number row 58273 91046 30815 72290 read in
threes gives 582, 739, 104, 630, 815 (above 800, skipped), 722.
The two curves on the errors slide are illustrative only (no numbers shown).
"""

from manim import *
from scipy import stats

import kit
from kit import theme as th

N_POP, N_SAMPLE = 800, 40
COLS, ROWS = 40, 20  # one row of the grid is one section of 40 students
STRATA = [("Class 9", 240, 12), ("Class 10", 200, 10), ("Class 11", 200, 10), ("Class 12", 160, 8)]


def student_grid(gap=0.24, radius=0.07, color=th.INK_4, opacity=0.5):
    """800 dots, 40 per row; student i (0-based) sits at row i // 40."""
    dots = VGroup()
    for i in range(N_POP):
        r, c = divmod(i, COLS)
        d = Dot(
            [(c - (COLS - 1) / 2) * gap, ((ROWS - 1) / 2 - r) * gap, 0],
            radius=radius,
            color=color,
        )
        d.set_fill(color, opacity=opacity)
        dots.add(d)
    return dots


def picks(grid, idxs, color, boost=1.8):
    """Larger, solid dots laid over the chosen students of a placed grid."""
    rad = grid[0].width / 2 * boost
    return VGroup(*[Dot(grid[i].get_center(), radius=rad, color=color) for i in idxs])


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide(
            narration=(
                "Collecting data. Which people do you ask, and how do you ask them, "
                "so that the answers mean something?"
            )
        )
        self.where_data()
        self.census_sample()
        self.random_sample()
        self.systematic()
        self.strata_clusters()
        self.no_chance()
        self.errors()
        self.experiment()
        self.estimate_riders()
        self.bus_stop_bias()
        self.closing_slide(
            [
                r"No formula repairs badly collected data.",
                r"Draw the sample by chance.",
                r"A bigger sample fixes sampling error only.",
                r"To claim cause, run an experiment.",
            ],
            narration=(
                "No formula can repair data that was collected badly. "
                "Use chance to draw the sample: simple random, systematic, stratified, or cluster. "
                "A bigger sample shrinks sampling error, but it fixes none of the non-sampling errors. "
                "And to claim cause and effect, assign the treatment by chance in an experiment. "
                "The next chapter organises the pile of answers into tables and charts."
            ),
            stepping_up=(
                r"The undergraduate chapters measure how precise each design is, and turn random "
                r"assignment and blocking into analysis of variance."
            ),
            book_section="s-stepping-up",
        )

    # --------------------------------------------------------------------

    def where_data(self):
        self.slide("where-data", "Where data comes from", book_section="s-the-idea")
        w = 6.0
        primary = kit.callout("definition", "Data you collect yourself, for your own question.", self.tier,
                              title="Primary data", width=w, size=th.SIZE_LABEL)
        secondary = kit.callout("definition", "Data someone else collected: a school register, the Census of India, "
                                "an NSSO survey.", self.tier, title="Secondary data", width=w, size=th.SIZE_LABEL)
        leading = kit.callout("warning", "“Wouldn’t a school bus make your mornings easier?”", self.tier,
                              title="A leading question", width=w, size=th.SIZE_LABEL)
        fair = kit.callout("assumption", "“Would you use a school bus? Yes / No / Not sure”", self.tier,
                           title="A fair question", width=w, size=th.SIZE_LABEL)
        pilot = kit.prose(r"Try the questions on a few people first: a \textbf{pilot survey}.",
                          size=th.SIZE_SMALL, color=th.INK_3, width=12.4)
        top = VGroup(primary, secondary).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        mid = VGroup(leading, fair).arrange(RIGHT, buff=0.5, aligned_edge=UP)
        col = VGroup(top, mid, pilot).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        self.place(col)
        with self.narrate(
            "Your school's principal wants to know how many of the 800 students would use a bus service. "
            "Data you collect yourself is primary data. "
            "Data someone else collected is secondary data, such as a school register, the Census of India, "
            "or a National Sample Survey Office survey. "
            "Check how it was collected before you trust it. "
            "When you ask questions, keep each one short and fair. "
            "“Wouldn't a school bus make your mornings easier?” leads the reader. "
            "“Would you use a school bus?” does not. "
            "Try your questions on a few people first, in a pilot survey."
        ) as t:
            t.wait_until("Data you collect")
            self.play(FadeIn(primary, shift=UP * 0.1), run_time=0.7)
            t.wait_until("Data someone else")
            self.play(FadeIn(secondary, shift=UP * 0.1), run_time=0.7)
            t.wait_until("leads the reader")
            self.play(FadeIn(leading, shift=UP * 0.1), run_time=0.7)
            t.wait_until("does not")
            self.play(FadeIn(fair, shift=UP * 0.1), run_time=0.7)
            t.wait_until("Try your questions")
            self.play(FadeIn(pilot), run_time=0.7)

    def census_sample(self):
        self.slide("census-or-sample", "Census or sample", book_section="s-the-idea")
        grid = student_grid()
        cap = kit.label("The sampling frame: the school register of 800 names", size=th.SIZE_LABEL, color=th.INK_3)
        f = kit.formula(r"P(\text{chosen}) = \frac{n}{N} = \frac{40}{800} = \frac{1}{20}",
                        size=th.SIZE_MATH_SMALL)
        tag_a = kit.pill("Census: all 800", self.color, filled=False)
        tag_b = kit.pill("Sample: 40", self.color)
        capline = VGroup(cap, tag_a).arrange(RIGHT, buff=0.6)
        col = VGroup(grid, capline).arrange(DOWN, buff=0.3)
        full = VGroup(col, f).arrange(DOWN, buff=0.4)
        self.place(full)
        rng = kit.rng(1801)
        chosen = sorted(rng.choice(N_POP, N_SAMPLE, replace=False).tolist())
        census = picks(grid, range(N_POP), self.color, boost=1.0)
        census.set_opacity(0.85)
        sample = picks(grid, chosen, self.color, boost=1.9)
        tag_b.move_to(tag_a)
        with self.narrate(
            "You could ask all 800 students. That is a census. "
            "Or you could ask 40. That is a sample survey. "
            "A sample is cheaper and faster, and it can be more accurate. "
            "To draw one you need a sampling frame, a list of the population. "
            "Here it is the school register of 800 names. "
            "In a simple random sample, every student has the same chance of being chosen: "
            "40 out of 800, which is one in 20."
        ) as t:
            self.play(FadeIn(grid), FadeIn(cap), run_time=1.0)
            t.wait_until("You could ask all")
            self.play(FadeIn(census, lag_ratio=0.0), FadeIn(tag_a), run_time=1.0)
            t.wait_until("Or you could ask 40")
            self.play(FadeOut(census), FadeOut(tag_a), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in sample], lag_ratio=0.04), FadeIn(tag_b),
                      run_time=1.6)
            t.wait_until("In a simple random")
            self.play(Write(f), run_time=1.4)

    def random_sample(self):
        self.slide("random-sample", "Simple random sampling", book_section="s-the-idea")
        row = kit.label("58273  91046  30815  72290", size=th.SIZE_HEADING + 4, color=th.INK, font=th.MONO)
        row_cap = kit.label("One row of a random-number table, read in threes", size=th.SIZE_LABEL, color=th.INK_3)
        head = VGroup(row, row_cap).arrange(DOWN, buff=0.3)
        picked = [("582", True), ("739", True), ("104", True), ("630", True), ("815", False), ("722", True)]
        chips = VGroup()
        for text, ok in picked:
            color = self.color if ok else th.BAD
            pill = kit.pill(text, color, size=th.SIZE_BODY, filled=ok)
            note = kit.label("take" if ok else "above 800: skip", size=th.SIZE_LABEL, color=color)
            chips.add(VGroup(pill, note).arrange(DOWN, buff=0.18))
        chips.arrange(RIGHT, buff=0.45, aligned_edge=UP)
        rule = kit.prose(r"Skip $000$, anything above $800$, and repeats.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=None)
        col = VGroup(head, chips, rule).arrange(DOWN, buff=0.7)
        self.place(col)
        with self.narrate(
            "A simple random sample gives every possible group of 40 students the same chance. "
            "Give each student a three-digit number, up to 800. "
            "Then read groups of three digits from a random-number table. "
            "From this row you take 582, 739, 104, and 630. "
            "Next, 815 is above 800, so you skip it. "
            "Then 722 is fine. "
            "Skip any group of zeros, anything above 800, and any repeat."
        ) as t:
            self.play(FadeIn(head, shift=UP * 0.1), run_time=1.0)
            t.wait_until("From this row")
            for i in range(4):
                self.play(FadeIn(chips[i], shift=UP * 0.15), run_time=0.5)
            t.wait_until("Next, 815")
            self.play(FadeIn(chips[4], shift=UP * 0.15), run_time=0.6)
            t.wait_until("Then 722")
            self.play(FadeIn(chips[5], shift=UP * 0.15), run_time=0.6)
            t.wait_until("Skip any group")
            self.play(FadeIn(rule), run_time=0.7)

    def systematic(self):
        self.slide("systematic", "Systematic sampling", book_section="s-the-idea")
        grid = student_grid()
        f = kit.formula(r"k = \frac{N}{n} = \frac{800}{40} = 20", size=th.SIZE_MATH_SMALL)
        g = kit.prose(r"Start at 13, then every 20th: 13, 33, 53, $\dots$, 793.", size=th.SIZE_SMALL,
                      color=th.INK_2, width=None)
        warn = kit.prose(r"Danger: a list whose pattern repeats every $k$ names.", size=th.SIZE_LABEL + 2,
                         color=th.BAD, width=None)
        below = VGroup(f, g).arrange(RIGHT, buff=0.9)
        full = VGroup(grid, below, warn).arrange(DOWN, buff=0.35)
        self.place(full)
        idxs = [12 + 20 * j for j in range(N_SAMPLE)]
        assert idxs[-1] == 792
        hits = picks(grid, idxs, self.color, boost=1.9)
        with self.narrate(
            "Systematic sampling is quicker by hand. "
            "Divide the population by the sample size to get the interval k. "
            "Here 800 over 40 is 20. "
            "Pick a random start between 1 and 20, say 13. "
            "Then take every 20th student: 13, 33, 53, and so on up to 793. "
            "Watch out if the list repeats in a pattern that matches k."
        ) as t:
            self.play(FadeIn(grid), run_time=0.9)
            t.wait_until("Divide the population")
            self.play(Write(f), run_time=1.4)
            t.wait_until("Pick a random start")
            self.play(FadeIn(hits[0], scale=0.4), run_time=0.5)
            t.wait_until("Then take every")
            self.play(FadeIn(g), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in hits[1:]], lag_ratio=0.05), run_time=2.2)
            t.wait_until("Watch out")
            self.play(FadeIn(warn), run_time=0.7)

    def strata_clusters(self):
        self.slide("strata-and-clusters", "Strata or clusters", book_section="s-the-idea")
        gs = dict(gap=0.15, radius=0.045)
        left = student_grid(**gs)
        right = student_grid(**gs)
        h1 = kit.label("Stratified: some of every group", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        h2 = kit.label("Cluster: all of some groups", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD)
        f = kit.formula(r"n_h = n \times \frac{N_h}{N}", size=th.SIZE_MATH_SMALL)
        alloc = kit.prose(r"Classes 9 to 12: $12,\ 10,\ 10,\ 8$ students.", size=th.SIZE_SMALL, color=th.INK_2,
                          width=None)
        clus = kit.prose(r"Two sections out of twenty.", size=th.SIZE_SMALL, color=th.INK_2, width=None)
        c1 = VGroup(h1, left).arrange(DOWN, buff=0.3)
        c2 = VGroup(h2, right).arrange(DOWN, buff=0.3)
        row = VGroup(c1, c2).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        foot = VGroup(f, alloc, clus).arrange(RIGHT, buff=0.6)
        self.place(VGroup(row, foot).arrange(DOWN, buff=0.4))
        # Class boundaries are section boundaries: 6, 5, 5, 4 rows of 40.
        rng = kit.rng(1802)
        bounds = [0, 240, 440, 640, 800]
        strat_colors = [self.colors[0], self.colors[1], self.colors[2], self.colors[3]]
        bands = VGroup()
        strat_dots = VGroup()
        for s, (name, size, take) in enumerate(STRATA):
            lo, hi = bounds[s], bounds[s + 1]
            rows_here = (hi - lo) // COLS
            top_y = left[lo].get_center()[1] + 0.075
            bot_y = left[hi - 1].get_center()[1] - 0.075
            band = Rectangle(width=left.width + 0.1, height=top_y - bot_y, stroke_width=0,
                             fill_color=strat_colors[s], fill_opacity=0.14)
            band.move_to([left.get_center()[0], (top_y + bot_y) / 2, 0])
            bands.add(band)
            ids = (lo + rng.choice(hi - lo, take, replace=False)).tolist()
            strat_dots.add(picks(left, ids, strat_colors[s], boost=2.0))
        sections = sorted(rng.choice(ROWS, 2, replace=False).tolist())
        cl_ids = [r * COLS + c for r in sections for c in range(COLS)]
        cl_dots = picks(right, cl_ids, self.colors[1], boost=1.3)
        with self.narrate(
            "Stratified sampling splits the population into groups, called strata, whose members are alike. "
            "Here the strata are classes 9 to 12. "
            "Then it draws a simple random sample from every stratum. "
            "With proportional allocation, each class supplies the same share of the sample "
            "that it has of the school. "
            "That gives 12, 10, 10, and 8 students. "
            "Cluster sampling picks a few whole groups at random, such as 2 sections out of 20, "
            "and surveys everyone in them. "
            "Stratified takes some members of every group. Cluster takes every member of some groups."
        ) as t:
            self.play(FadeIn(left), FadeIn(h1), run_time=0.8)
            t.wait_until("Here the strata")
            self.play(FadeIn(bands), run_time=1.0)
            t.wait_until("Then it draws")
            self.play(LaggedStart(*[FadeIn(g, lag_ratio=0.1) for g in strat_dots], lag_ratio=0.35), run_time=2.0)
            t.wait_until("With proportional")
            self.play(Write(f), run_time=1.0)
            t.wait_until("That gives")
            self.play(FadeIn(alloc), run_time=0.7)
            t.wait_until("Cluster sampling picks")
            self.play(FadeIn(right), FadeIn(h2), run_time=0.8)
            self.play(FadeIn(cl_dots, lag_ratio=0.02), FadeIn(clus), run_time=1.6)

    def no_chance(self):
        self.slide("no-chance", "Methods with no chance in them", book_section="s-the-idea")
        items = kit.bullets(
            [
                r"\textbf{Convenience:} whoever is easy to reach.",
                r"\textbf{Quota:} a fixed number per group, but the interviewer picks who.",
                r"\textbf{Voluntary response:} people decide whether to answer.",
            ],
            size=th.SIZE_SMALL, width=6.4, marker_color=th.BAD, buff=0.4,
        )
        grid = student_grid(gap=0.17, radius=0.05)
        cap = kit.label("All 40 asked at one spot", size=th.SIZE_LABEL, color=th.BAD)
        note = kit.prose("Nothing tells you how large the tilt is.", size=th.SIZE_SMALL, color=th.INK_3, width=6.4)
        left = VGroup(items, note).arrange(DOWN, buff=0.7, aligned_edge=LEFT)
        right = VGroup(grid, cap).arrange(DOWN, buff=0.3)
        row = VGroup(left, right).arrange(RIGHT, buff=0.8)
        self.place(row)
        ids = [r * COLS + c for r in range(4) for c in range(10)]
        hits = picks(grid, ids, th.BAD, boost=1.9)
        with self.narrate(
            "Some methods use no chance at all. "
            "Convenience sampling asks whoever is easy to reach. "
            "Quota sampling fills a fixed number per group, but lets the interviewer choose who. "
            "In a voluntary response sample, people decide for themselves whether to answer. "
            "None of these uses chance, so the sample tilts towards people who are handy, willing, or angry. "
            "And nothing tells you how large the tilt is."
        ) as t:
            self.play(FadeIn(grid), run_time=0.8)
            t.wait_until("Convenience sampling")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in hits], lag_ratio=0.03), FadeIn(cap),
                      run_time=1.2)
            t.wait_until("Quota sampling")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("In a voluntary")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.6)
            t.wait_until("And nothing tells")
            self.play(FadeIn(note), run_time=0.7)

    def errors(self):
        self.slide("errors", "Two kinds of error", book_section="s-the-idea")
        h1 = kit.label("Sampling error: chance alone", size=th.SIZE_LABEL + 2, color=self.color, weight=SEMIBOLD)
        ax = kit.axes([-4, 4, 1], [0, 1.2, 0.4], width=5.4, height=2.6, show_y_axis=False, x_numbers=[])
        wide = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 1.2), color=th.INK_4, fill_opacity=0.0)
        narrow = kit.density(ax, lambda x: stats.norm.pdf(x, 0, 0.5), color=self.color, fill_opacity=0.18)
        key = kit.legend([(r"\text{small sample}", th.INK_4), (r"\text{large sample}", self.color)])
        key.next_to(ax, DOWN, buff=0.25)
        plot = VGroup(ax, wide, narrow, key)
        sub1 = kit.prose("Shrinks as the sample grows. A census has none.", size=th.SIZE_SMALL, color=th.INK_3,
                         width=5.6)
        c1 = VGroup(h1, plot, sub1).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        h2 = kit.label("Non-sampling errors: how the data was collected", size=th.SIZE_LABEL + 2, color=th.BAD,
                       weight=SEMIBOLD)
        items = kit.bullets(
            [
                r"\textbf{Undercoverage:} the frame misses part of the population.",
                r"\textbf{Non-response:} chosen people do not answer.",
                r"\textbf{Response bias:} people answer untruthfully.",
                r"\textbf{Wording:} the question pushes one answer.",
            ],
            size=th.SIZE_SMALL, width=6.2, marker_color=th.BAD, buff=0.3,
        )
        sub2 = kit.prose(r"A census can have them too. A bigger sample fixes none of them.", size=th.SIZE_SMALL,
                         color=th.BAD, width=6.2)
        c2 = VGroup(h2, items, sub2).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        row = VGroup(c1, c2).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        self.place(row)
        with self.narrate(
            "Sampling error is the gap between sample and population that comes from chance alone. "
            "It shrinks as the sample grows, and a census has none. "
            "Non-sampling errors come from how the data was collected, and a census can have them too. "
            "Undercoverage: the list misses part of the population. "
            "Non-response: chosen people do not answer. "
            "Response bias: people answer untruthfully. "
            "Wording: the question pushes people towards one answer. "
            "A bigger sample fixes none of them."
        ) as t:
            self.play(FadeIn(h1), Create(ax), Create(wide.curve), run_time=1.0)
            t.wait_until("It shrinks")
            self.play(FadeIn(narrow), FadeIn(key), run_time=1.2)
            self.play(FadeIn(sub1), run_time=0.6)
            t.wait_until("Non-sampling errors come")
            self.play(FadeIn(h2), run_time=0.6)
            t.wait_until("Undercoverage")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Non-response")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Response bias")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Wording")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("A bigger sample fixes")
            self.play(FadeIn(sub2), run_time=0.7)

    def experiment(self):
        self.slide("experiment", "Watching or intervening", book_section="s-the-idea")
        rng = kit.rng(1803)
        n = 12
        order = rng.permutation(n)
        drill = set(order[:6].tolist())
        dots = VGroup(*[Dot(radius=0.17, color=th.INK_4) for _ in range(n)])
        dots.arrange(RIGHT, buff=0.1)
        slot_a = VGroup(*[Dot(radius=0.17, color=self.color) for _ in range(6)]).arrange(RIGHT, buff=0.1)
        slot_b = VGroup(*[Dot(radius=0.17, color=self.colors[1]) for _ in range(6)]).arrange(RIGHT, buff=0.1)
        lab_a = kit.label("Drill", size=th.SIZE_LABEL, color=self.color, weight=SEMIBOLD)
        lab_b = kit.label("No drill (control)", size=th.SIZE_LABEL, color=self.colors[1], weight=SEMIBOLD)
        coin = kit.prose(r"A coin toss decides who gets the drill.", size=th.SIZE_SMALL, color=th.INK_3, width=5.6)
        obs = kit.callout("warning", "Students who chose the drill may also be more motivated: a confounder.",
                          self.tier, title="Watching", width=5.8, size=th.SIZE_LABEL)
        ga = VGroup(lab_a, slot_a).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        gb = VGroup(lab_b, slot_b).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        groups = VGroup(ga, gb).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        left = VGroup(obs, coin, groups).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        items = kit.bullets(
            [
                "Control group",
                "Random assignment",
                "Replication",
                "Placebo and blinding",
                "Blocking",
                "Matched pairs",
            ],
            size=th.SIZE_BODY, width=5.0, marker_color=self.color, buff=0.3,
        )
        head = kit.label("An experiment uses", size=th.SIZE_LABEL + 2, color=self.color, weight=SEMIBOLD)
        right = VGroup(head, items).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        row = VGroup(left, right).arrange(RIGHT, buff=0.9, aligned_edge=UP)
        self.place(row)
        # Place the groups where they will end up, hidden until the toss.
        slot_pos = [m.get_center() for m in list(slot_a) + list(slot_b)]
        for d, pos in zip(dots, slot_pos):
            d.move_to(pos)  # students start in the slots, ungrouped
        targets = {}
        a_i = b_i = 0
        for i in range(n):
            if i in drill:
                targets[i] = slot_a[a_i].get_center()
                a_i += 1
            else:
                targets[i] = slot_b[b_i].get_center()
                b_i += 1
        for i, d in enumerate(dots):
            if i in drill:
                d.target_color = self.color
            else:
                d.target_color = self.colors[1]
        self.remove(slot_a, slot_b)
        slot_a.set_opacity(0)
        slot_b.set_opacity(0)
        with self.narrate(
            "An observational study records what people already do. "
            "An experiment assigns a treatment and measures the response. "
            "Take a daily maths drill. Compare students who chose it with those who did not, "
            "and the drill is mixed up with motivation. That is a confounder. "
            "In an experiment, chance decides who gets the drill, so the groups are alike on average. "
            "An experiment uses a control group to compare against. "
            "Random assignment. "
            "Replication, with enough students per group. "
            "A placebo and blinding, so the marker does not know who was in which group. "
            "Blocking, which randomises within similar groups, such as class 9 and class 10. "
            "And matched pairs, with a coin toss inside each pair."
        ) as t:
            self.play(FadeIn(head), run_time=0.6)
            t.wait_until("An experiment assigns")
            t.wait_until("Take a daily")
            self.play(FadeIn(obs, shift=DOWN * 0.1), run_time=0.8)
            t.wait_until("In an experiment, chance")
            self.play(FadeIn(coin), FadeIn(lab_a), FadeIn(lab_b), FadeIn(dots), run_time=0.7)
            self.play(
                *[d.animate.move_to(targets[i]).set_color(d.target_color) for i, d in enumerate(dots)],
                run_time=1.8,
            )
            t.wait_until("An experiment uses a control")
            self.play(FadeIn(items[0], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Random assignment.")
            self.play(FadeIn(items[1], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Replication,")
            self.play(FadeIn(items[2], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("A placebo and")
            self.play(FadeIn(items[3], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("Blocking,")
            self.play(FadeIn(items[4], shift=RIGHT * 0.15), run_time=0.5)
            t.wait_until("And matched pairs")
            self.play(FadeIn(items[5], shift=RIGHT * 0.15), run_time=0.5)

    def estimate_riders(self):
        self.slide("estimate-riders", "The stratified estimate", book_section="s-a-worked-example")
        rows = [
            ["Class 9", "240", "0.30", "12", "9", "0.75"],
            ["Class 10", "200", "0.25", "10", "6", "0.60"],
            ["Class 11", "200", "0.25", "10", "4", "0.40"],
            ["Class 12", "160", "0.20", "8", "2", "0.25"],
        ]
        tab = kit.table(rows, header=["", "$N_h$", "$N_h/N$", "$n_h$", r"$\text{yes}$", r"$\hat p_h$"],
                        align=["l", "r", "r", "r", "r", "r"], size=th.SIZE_SMALL)
        f = kit.formula(
            r"\hat p = 0.30(0.75) + 0.25(0.60) + 0.25(0.40) + 0.20(0.25) = 0.525",
            size=th.SIZE_MATH_SMALL,
        )
        riders = kit.formula(r"0.525 \times 800 = 420 \text{ riders}", size=th.SIZE_MATH_SMALL, color=self.color)
        same = kit.prose(r"The plain sample proportion is the same: $21/40 = 0.525$.", size=th.SIZE_SMALL,
                         color=th.INK_3, width=None)
        col = VGroup(tab, f, VGroup(riders, same).arrange(RIGHT, buff=0.8)).arrange(DOWN, buff=0.5)
        self.place(col)
        with self.narrate(
            "Back to the bus survey. "
            "Class 9 has 240 students, classes 10 and 11 have 200 each, and class 12 has 160. "
            "With a sample of 40, proportional allocation takes 12, 10, 10, and 8. "
            "In the four classes, 9 of 12, 6 of 10, 4 of 10, and 2 of 8 say they would use the bus. "
            "Weight each class's proportion by its share of the school. "
            "The estimate is 0.525. "
            "That predicts 420 riders out of 800. "
            "Under proportional allocation this equals the plain sample proportion, 21 out of 40."
        ) as t:
            self.play(FadeIn(tab.rules), FadeIn(VGroup(*tab.cells[0])), run_time=0.8)
            t.wait_until("Class 9 has")
            self.play(FadeIn(VGroup(*[tab.cells[i + 1][j] for i in range(4) for j in (0, 1, 2)])), run_time=1.0)
            t.wait_until("With a sample")
            self.play(FadeIn(VGroup(*[tab.cells[i + 1][3] for i in range(4)])), run_time=0.8)
            t.wait_until("In the four classes")
            self.play(FadeIn(VGroup(*[tab.cells[i + 1][j] for i in range(4) for j in (4, 5)])), run_time=1.2)
            t.wait_until("Weight each")
            self.play(Write(f), run_time=1.8)
            t.wait_until("That predicts")
            self.play(Write(riders), run_time=1.0)
            t.wait_until("Under proportional")
            self.play(FadeIn(same), run_time=0.7)

    def bus_stop_bias(self):
        self.slide("bus-stop-bias", "Bias that size cannot fix", book_section="s-a-worked-example")
        base_y = -2.6
        scale = 4.0  # height of a proportion of 1.0
        x_fair, x_stop = -2.2, 2.2
        base = Line([-4.2, base_y, 0], [4.2, base_y, 0], color=th.INK_3, stroke_width=th.STROKE_AXIS)
        fair = Rectangle(width=1.8, height=0.525 * scale, fill_color=self.color, fill_opacity=0.85, stroke_width=0)
        fair.move_to([x_fair, base_y + fair.height / 2, 0])
        stop = Rectangle(width=1.8, height=0.85 * scale, fill_color=th.BAD, fill_opacity=0.85, stroke_width=0)
        stop.move_to([x_stop, base_y + stop.height / 2, 0])
        v1 = kit.math_label("0.525", size=th.SIZE_LABEL, color=self.color).next_to(fair, UP, buff=0.12)
        v2 = kit.math_label("0.85", size=th.SIZE_LABEL, color=th.BAD).next_to(stop, UP, buff=0.12)
        n1 = kit.label("Stratified sample", size=th.SIZE_LABEL, color=th.INK_3).next_to(fair, DOWN, buff=0.15)
        n2 = kit.label("Bus-stop sample", size=th.SIZE_LABEL, color=th.INK_3).next_to(stop, DOWN, buff=0.15)
        ref = DashedLine([x_fair + 0.9, base_y + 0.525 * scale, 0], [x_stop + 1.3, base_y + 0.525 * scale, 0],
                         color=th.INK_4, stroke_width=th.STROKE_HAIRLINE)
        brace = Brace(Line([0, base_y + 0.525 * scale, 0], [0, base_y + 0.85 * scale, 0]), RIGHT, color=th.INK_4)
        brace.move_to([x_stop + 1.55, base_y + 0.6875 * scale, 0])
        gap = kit.math_label("0.325", size=th.SIZE_LABEL, color=th.BAD).next_to(brace, RIGHT, buff=0.15)
        chart = VGroup(base, fair, stop, v1, v2, n1, n2, ref, brace, gap)
        txt = kit.prose(
            r"34 of 40 at the bus stop say yes. A gap of $0.325$ is far too large to be chance: it is "
            r"\textbf{bias}. Asking 400 students there would not shrink it.",
            size=th.SIZE_SMALL, color=th.INK_2, width=5.4,
        )
        ans = kit.prose(r"About 420 students, roughly half the school, would use the bus, give or take the "
                        r"sampling error.", size=th.SIZE_SMALL, color=self.color, width=5.4)
        right = VGroup(txt, ans).arrange(DOWN, buff=0.6, aligned_edge=LEFT)
        row = VGroup(chart, right).arrange(RIGHT, buff=0.7)
        self.place(row)
        with self.narrate(
            "Now ask at the bus stop. "
            "There, 34 of 40 students say yes, a proportion of 0.85. "
            "The fair estimate was 0.525. "
            "The gap is 0.325. "
            "That is far too large to be chance. It is bias. "
            "Asking 400 students at the bus stop would not shrink it. "
            "So expect about 420 riders, roughly half the school, give or take the sampling error."
        ) as t:
            self.play(Create(base), FadeIn(fair, shift=UP * 0.2), FadeIn(v1), FadeIn(n1), run_time=1.0)
            t.wait_until("There, 34")
            self.play(FadeIn(stop, shift=UP * 0.2), FadeIn(v2), FadeIn(n2), run_time=1.0)
            t.wait_until("The gap is")
            self.play(Create(ref), GrowFromCenter(brace), FadeIn(gap), run_time=1.0)
            t.wait_until("That is far too large")
            self.play(FadeIn(txt), run_time=0.8)
            t.wait_until("So expect")
            self.play(FadeIn(ans), run_time=0.8)
