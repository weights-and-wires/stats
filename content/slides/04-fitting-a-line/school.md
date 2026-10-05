---
title: Fitting a line
subtitle: Given one measurement, what is your best guess at the other?
notes: |
  Today's question is one you meet at work all the time: you have one number
  and you need a defensible guess at another number that doesn't exist yet.
  By the end of this session you'll be able to draw that guess as a straight
  line, compute it by hand, and say where it stops being trustworthy.
---

# Introduction

One number in hand, another number wanted.

Note:
Let's start with the problem, not the formula. I want you to recognise this
situation from your own work before we name any tools.

### The teacher's question {#the-question video=the-question book=s-the-idea}

- A teacher has each student's weekly study hours and last test mark
- The real question: a student studies **6 hours** next week, what mark should they expect?
- Same shape at work: entrance score to first-year grade, weight to dose, ad spend to sales

> [!KEY]
> The goal is a rule that turns one measurement into a best guess at the other.

Note:
Fifty pairs of numbers don't answer the teacher's question on their own. What
the teacher wants is a number to act on for one particular student. Ask the
room for an example from their own job where they predict one quantity from
another, and you'll get plenty. Keep the study-hours story in mind, because
every slide today uses it.

### What correlation already told you {#what-you-know}

- Correlation $r$ says whether two quantities move together, and how tightly
- It's a single number between $-1$ and $1$
- It never hands you a predicted mark for 6 hours of study

> [!QUESTION] If $r$ is close to 1, isn't that enough?
> No. $r$ tells you the dots hug a line. It doesn't tell you which line, so you can't read off a prediction.

Note:
Last chapter gave us correlation, and it's a useful number, but it's a
summary, not a rule. Knowing that hours and marks are strongly related doesn't
tell you what to expect from 6 hours. This chapter turns that relationship
into a working rule: a straight line you can apply to any hours value. Here's
the plan for getting there.

### Roadmap {#roadmap}

1. **Drawing the line:** what slope and intercept mean, and the least squares rule
2. **A worked example:** eight students, by hand, from sums to a fitted line
3. **Where the line breaks:** extrapolation, misreadings, and residual patterns
4. **Summary:** what to remember and what comes next

Note:
We build the idea first, with pictures and no arithmetic. Then we do one full
example by hand so every formula has a number attached. Then we spend real
time on how people misuse a fitted line, because that's where the mistakes at
work happen. Let's start with what a line is.

# Drawing the line

From a cloud of dots to one straight rule.

Note:
In this section we decide what "best line" means. By the end you'll be able
to state the least squares rule in one sentence.

## The idea

### A line is two numbers {#slope-intercept video=a-line book=s-the-idea}

$$y = a + bx$$

- **Slope** $b$: extra marks the line predicts for one extra hour of study
- **Intercept** $a$: the mark the line predicts at zero hours
- Choosing a line means choosing $a$ and $b$

> [!QUESTION] Does the intercept mean anything if nobody studied zero hours?
> It's a well-defined point on the line. Read it as a real student's mark only if zero hours is inside your data.

Note:
Picture the dots climbing from lower left to upper right. Any straight edge
you lay across them is fixed by two numbers: where it crosses the vertical
axis and how steeply it climbs. So the whole problem of finding the best line
is the problem of finding two numbers. The intercept question comes up every
time, so answer it before someone asks. Next, how do we choose among all the
possible lines?

### Many lines, one rule {#least-squares-rule video=least-squares book=s-the-idea}

```mermaid
flowchart LR
  A["Pick a candidate line"] --> B["Measure each vertical gap"]
  B --> C["Square each gap"]
  C --> D["Add the squares"]
  D --> E["Keep the line with the smallest total"]
```

This rule is called **least squares**.

Note:
Infinitely many lines pass near the dots, so we need a rule to pick one. The
least squares rule is plain enough to say out loud: for any candidate line,
measure the vertical gap to every dot, square each gap, and add them up. The
best line is the one that makes that total as small as possible. Stress
"vertical": we're predicting marks, so the error we care about is in marks.
Why square, though? That's the next slide.

### Why square the gaps? {#why-square book=s-the-idea}

- Squares are never negative, so gaps above and below can't cancel
- One big gap costs more than several small ones

```demo
{ "id": "least-squares-line", "caption": "Drag the points and watch the fitted line, the residuals, and R² move with them." }
```

> [!QUESTION] Why not add the plain distances?
> That's a sensible rule too, but it has no neat formula and can have many equally good lines.

Note:
Two reasons for squaring. First, without squaring, a dot three marks above
the line and one three marks below would cancel to zero, and a terrible line
could score perfectly. Second, squaring punishes a big miss heavily, so the
line prefers to pass reasonably close to everyone rather than exactly through
a few. Drag a point far away in the demo and watch the line chase it. That
sensitivity to far-off points comes back later as a warning.

## Two lines, not one

### Predicting the other way {#two-lines video=two-lines book=s-the-idea}

- Marks from hours: minimise **vertical** gaps, slope $b_{yx}$
- Hours from marks: minimise **horizontal** gaps, slope $b_{xy}$
- These are different lines, linked by

$$b_{yx}\,b_{xy} = r^2$$

> [!QUESTION] Which line do I use?
> The one whose left-hand side is what you're predicting. Use the marks-on-hours line only to predict marks.

Note:
Here's a surprise for most people. If you flip the question and predict hours
from marks, you minimise horizontal gaps instead, and you get a different
line. The two slopes multiply to r squared, so they agree only when every dot
sits exactly on one line, where r squared is 1. As the scatter widens the two
lines spread apart. With the idea in place, let's attach formulas and numbers.

# A worked example

Eight students, from raw numbers to a fitted line.

Note:
We do one complete example by hand. Every formula gets a number, so
nothing stays abstract.

## The formulas

### Two sums do all the work {#formulas video=formulas book=s-the-formulas-you-need}

$$S_{xx} = \sum_{i=1}^n (x_i - \bar x)^2, \qquad S_{xy} = \sum_{i=1}^n (x_i - \bar x)(y_i - \bar y)$$

$$b = \frac{S_{xy}}{S_{xx}}, \qquad a = \bar y - b\bar x$$

- Prediction: $\hat y = a + bx$
- Residual: actual minus predicted, $y - \hat y$

> [!KEY]
> Because $a = \bar y - b\bar x$, the line always passes through the point of means $(\bar x, \bar y)$.

Note:
You met these sums in the correlation chapter, so this is familiar
machinery. S x x measures how spread out the hours are. S x y measures how
hours and marks move together. The slope is their ratio, and the intercept is
chosen to force the line through the average student. That last fact is worth
stressing: predict at the average hours and you always get the average mark.

## Eight students

### The data, and steps 1 and 2 {#eight-students video=worked-sums book=s-a-worked-example}

| Hours $x$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| Marks $y$ | 50 | 55 | 59 | 64 | 66 | 70 | 72 | 78 |

**Step 1, the means.** $\sum x_i = 44$ and $\sum y_i = 514$, so

$$\bar x = 5.5, \qquad \bar y = 64.25$$

**Step 2, the sums.** From the deviations, $S_{xx} = 42$ and $S_{xy} = 158$.

Note:
Eight students report weekly hours and marks out of 100. Step one is the
means: 44 over 8 is 5.5 hours, and 514 over 8 is 64.25 marks. Step two is the
two sums. Subtract the mean from every hours value and every mark, multiply
and square, and add across all eight students. You get 42 and 158. If you're
presenting with a whiteboard, do two rows of the deviation table live.

### Step 3, the fitted line {#fitted-line video=worked-fit book=s-a-worked-example}

$$b = \frac{158}{42} \approx 3.76, \qquad a = 64.25 - 3.76 \times 5.5 \approx 43.57$$

```mermaid
xychart-beta
  title "Marks (bars) and the line 43.57 + 3.76x"
  x-axis "Hours" [2, 3, 4, 5, 6, 7, 8, 9]
  y-axis "Marks" 40 --> 80
  bar [50, 55, 59, 64, 66, 70, 72, 78]
  line [51.09, 54.85, 58.61, 62.37, 66.13, 69.89, 73.65, 77.41]
```

Note:
The slope is 158 over 42, about 3.76 marks per extra hour. The intercept is
64.25 minus 3.76 times 5.5, about 43.57. So the fitted line is 43.57 plus 3.76
x. In the chart the bars are the real marks and the line is the prediction.
The line tracks the bars closely, but it doesn't touch every one. Those small
misses are the residuals, and they're next.

### Step 4, the residuals {#residuals book=s-a-worked-example}

```mermaid
xychart-beta
  title "Residual = actual mark minus predicted mark"
  x-axis "Hours" [2, 3, 4, 5, 6, 7, 8, 9]
  y-axis "Residual" -2 --> 2
  bar [-1.09, 0.15, 0.39, 1.63, -0.13, 0.11, -1.65, 0.59]
```

- Student 8: predicted $43.57 + 3.76 \times 9 \approx 77.41$, actual 78, residual $0.59$
- Positive means above the line; the eight residuals add to zero

> [!QUESTION] At 5.5 hours the line predicts exactly 64.25. Coincidence?
> No. The intercept formula forces the line through $(\bar x, \bar y)$.

Note:
For student 8, the line predicts 77.41 and the student scored 78, so the
line under-predicted by a little over half a mark. Do the same for everyone
and you get this chart. The residuals sit above and below zero with no student
far out on their own, which is what a good fit looks like. They add to zero,
which follows from the line passing through the point of means. Next, one
number for the whole fit.

### Step 5, how much the line explains {#r-squared video=worked-fit book=s-a-worked-example}

With $S_{yy} = \sum_i (y_i - \bar y)^2 = 601.5$:

$$R^2 = \frac{S_{xy}^2}{S_{xx}\,S_{yy}} = \frac{24{,}964}{25{,}263} \approx 0.988$$

- About 3.76 more marks per extra hour, in this group
- The line accounts for about 98.8% of the spread in marks

> [!QUESTION] So 98.8% of students are predicted exactly?
> No. $R^2$ is the share of variation explained. Every student still has a residual, and a fresh student's could be larger.

Note:
R squared sits between 0 and 1. Near 1, the line explains almost all the
up-and-down variation in marks. Near 0, hours barely explain the spread and
the variation comes from somewhere else. Here it's 0.988. Be careful how you
say it: it doesn't guarantee that a student who studies 6.5 hours scores
exactly 68. With the example done, let's look at how people misuse a line.

# Where the line breaks

A fitted line is easy to compute and easy to misread.

Note:
This is the section to slow down on. Each slide is a mistake that real
reports make, and each one has a quick check.

### The trap of extrapolation {#extrapolation video=extrapolation book=s-common-mistakes}

- The line was fitted on 2 to 9 hours a week
- At 20 hours it predicts $43.57 + 3.76 \times 20 \approx 119$ marks, out of 100
- Nothing in the data says the straight climb continues past 9 hours

> [!WARNING]
> Trust the line only across the range of $x$ you measured. Outside it, the relationship can flatten, bend, or reverse.

Note:
Here's the most common misuse. The line is a summary of the pattern between
2 and 9 hours, nothing more. Push it to 20 hours and it predicts about 119
marks on a test marked out of 100, which is impossible. Real relationships
flatten as they approach a ceiling. At work, the same trap appears whenever
someone forecasts far beyond the conditions the data came from.

### Two misreadings of a good fit {#misreadings video=mistakes book=s-common-mistakes}

- **Slope is not strength.** Measure hours in minutes and $b$ shrinks by a factor of 60; the fit is unchanged
- **Fit is not cause.** Motivated students may both study more and score higher

```mermaid
flowchart TD
  M["Motivation"] --> H["Hours studied"]
  M --> K["Marks"]
  H -->|"cause?"| K
```

Note:
Two more mistakes. First, the slope depends on units, so a big slope doesn't
mean a strong relationship; R squared and r measure strength. Second, a high R
squared says hours and marks move together in this sample. It doesn't say
studying caused the marks. Motivation could drive both, as the diagram shows.
A third mistake, using the wrong line for the wrong direction, we covered
with the two lines.

### Read the residuals, not only R² {#residual-shapes book=d-reading-residuals}

Fit a line to $(1,1), (2,4), (3,9), (4,16), (5,25)$, which lie on $y = x^2$.

```mermaid
xychart-beta
  title "Residuals of a line fitted to a curve"
  x-axis "x" [1, 2, 3, 4, 5]
  y-axis "Residual" -3 --> 3
  bar [2, -1, -2, -1, 2]
```

- $R^2 \approx 0.96$, yet the residuals form a U: the data curve

Note:
R squared says how much variation the line explains, not whether a line was
the right shape. These five points lie exactly on y equals x squared, and the
straight line still gets R squared of about 0.96. The residuals give it away:
positive at both ends, negative in the middle. A curve, a funnel, or one point
far from the rest all mean the line needs a second look. Draw the residuals
every time.

### Regression to the mean {#regression-to-the-mean book=d-regression-to-the-mean-in-real-life}

- Galton: children of very tall parents were tall, but less extreme
- With $r = 0.5$ and equal spreads, a father 10 cm above average has a son predicted 5 cm above
- Clinic: mean 140, recall readings above 160 (group mean 167), $r = 0.7$
- Retest predicted at $140 + 0.7 \times 27 \approx 159$, with no treatment

> [!QUESTION] So a treatment given in between looks effective?
> Yes. Trials need an untreated comparison group selected the same way.

Note:
This is the least intuitive fact about a fitted line. Whenever r is less than
1 in size, predictions are pulled back towards the average. It works in both
directions, sons from fathers and fathers from sons, so it isn't a force
squeezing the population. It fools people whenever they select on an extreme
value: the clinic, the star player's second season, the praised student's
next week. The undergraduate tier proves why it happens.

# Summary

What to keep, and where it leads.

Note:
Let's pull it together: the ideas, the formulas, a quick decision guide, and
what the next chapter does with all this.

### Key ideas {#key-ideas book=s-stepping-up}

- A line $\hat y = a + bx$ turns one measurement into a best guess
- Least squares picks the line with the smallest total squared vertical gap
- The line passes through $(\bar x, \bar y)$
- Residual = actual minus predicted; $R^2$ = share of variation explained
- Predicting $x$ from $y$ needs the other line
- Don't extrapolate, and don't read fit as cause

Note:
Six ideas to leave with. If someone remembers only one, make it the rule
itself: smallest total squared vertical gap. Everything else, the formulas,
the point of means, and R squared, follows from that rule. The warnings
matter as much as the formulas, because a correctly computed line can still
be misused.

### Formulas to remember {#formulas-to-remember book=s-the-formulas-you-need}

$$b = \frac{S_{xy}}{S_{xx}}, \qquad a = \bar y - b\bar x, \qquad \hat y = a + bx$$

$$R^2 = \frac{S_{xy}^2}{S_{xx}\,S_{yy}}, \qquad b_{yx}\,b_{xy} = r^2$$

- Worked example: $\hat y = 43.57 + 3.76x$, $R^2 \approx 0.988$

Note:
These five formulas cover everything we computed. Slope from the two sums,
intercept through the means, prediction from the line, R squared from three
sums, and the link between the two regression lines. Keep the worked example
next to them as a check: if your arithmetic on the eight students doesn't give
3.76 and 0.988, something slipped.

### Which line, which number? {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> P["Predict y from x"]
  Q --> R["Predict x from y"]
  Q --> S["How well the line fits"]
  P --> P1["Line of y on x, inside the measured range"]
  R --> R1["Line of x on y"]
  S --> S1["R² plus a residual plot"]
```

Note:
Here's the decision guide. Start from what you're predicting, and pick the
line built for that direction. If the question is how good the fit is, report
R squared and look at the residuals together, because R squared alone can't
spot a curve. And whichever line you use, stay inside the range of x you
measured.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- A fitted line is a guess
- Calling a guess good means saying how it would behave on data you haven't seen
- That needs a language for uncertainty: **probability as a measure**, the next chapter
- The undergraduate tier derives $a$ and $b$ and adds a random error to every student

Note:
We treated the eight marks as fixed numbers. But a ninth student who studied
the same hours would score a little differently, and we have no way yet to
say how differently. Doing that needs probability, which is where the next
chapter starts. If you want the derivations behind today's formulas, the
undergraduate tier builds them with calculus and a model for the noise.
