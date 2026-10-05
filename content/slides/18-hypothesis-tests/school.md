---
title: Hypothesis tests
subtitle: When is a difference big enough to believe?
notes: |
  Today's question sounds simple: when is a difference big enough to believe?
  By the end you'll have a five-step recipe for answering it, and you'll know
  the two misreadings of a p-value that trip up reports, dashboards, and
  newspapers alike.
---

# Introduction

A tutor, a class of 36, and a 4.5-mark gap.

Note:
We start with one story and stay with it all session. Every idea today gets
tested on the same exam, the same tutor, and the same 36 students.

### Is it the method, or is it luck? {#hook book=s-the-idea video=is-it-luck}

- The school's maths exam has averaged **68 marks** for years, spread $\sigma = 12$
- A tutor claims a study method raises scores
- 36 students try it and average **72.5**
- Even with no effect, 36 random students wouldn't average exactly 68

> [!KEY]
> The question isn't "is 72.5 bigger than 68?" It is "is 72.5 bigger than luck alone would produce?"

Note:
Put the numbers on the board and leave them there: 68, 12, 36, 72.5. Ask the
room whether they'd credit the tutor. Most people say yes, because 72.5 is
bigger. Then point out that any group of 36 averages something other than 68
by the luck of who got picked. You see the same thing at work whenever an A/B
test, a sales region, or a drug trial shows a gap. Our job is to decide when a
gap is more than luck.

### What you already know {#already-know book=s-the-idea}

- A sample mean $\bar x$ wobbles from sample to sample
- Its typical wobble is the standard error, $\sigma/\sqrt n$
- A confidence interval describes **how big** a gap is
- A test asks a different question: **is there a gap at all?**

> [!QUESTION] Why not stop at a confidence interval?
> An interval estimates the size. A test makes a yes-or-no call against a stated "no effect" claim. The two connect, and later tiers show how.

Note:
Remind them of the last few chapters. They know the sample mean wobbles, and
they know the standard error measures that wobble. With 36 students and a
spread of 12, the standard error is 12 over 6, which is 2 marks. Hold on to
that 2; it does all the work today. The confidence interval told us how big an
effect is. Today we build a tool for a different decision: is there an effect
to speak of?

### Roadmap {#roadmap}

The session runs in three parts:

1. **The idea:** two hypotheses and two ways to be wrong
2. **The test, step by step:** test statistic, critical region, p-value, a worked example, and how to read the result honestly
3. **Summary:** the recipe and the formulas

Note:
Here is the route. First the logic, which is the part people skip and later
regret. Then the arithmetic, which is short. Then the ways people misread the
answer, which is where most real damage happens. We finish with a one-page
recipe you can take back to your desk.

# The idea

Assume the boring answer, then see whether the data embarrass it.

Note:
This section is all logic and almost no arithmetic. If the logic lands, the
formulas later feel obvious in hindsight.

## Two hypotheses

### Write down the boring possibility {#hypotheses book=s-the-idea video=boring-answer}

- **Null hypothesis** $H_0$: nothing changed, the true average is still 68
- **Alternative** $H_1$: the method raises the average

$$H_0: \mu = 68 \qquad H_1: \mu > 68$$

> [!QUESTION] Why test the null and not the claim I care about?
> The null names one exact value, so you can calculate with it. "The method works" doesn't say by how much.

Note:
Stress that the null is chosen on purpose to be boring. It is the claim that
nothing happened. The reason we test it is practical: if nothing changed, we
know exactly how the average of 36 students behaves. The alternative only says
"higher", with no number attached, so there's nothing to calculate from. The
strategy is indirect, a bit like proof by contradiction: assume the boring
answer and see how badly the data clash with it.

### What "nothing changed" predicts {#null-picture book=s-the-idea}

If $H_0$ is true, $\bar x$ wobbles around 68 with standard error 2.

```mermaid
xychart-beta
  title "Averages of 36 students if nothing changed"
  x-axis "Class average" [62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76]
  y-axis "Density" 0 --> 0.22
  line [0.002, 0.009, 0.027, 0.065, 0.121, 0.176, 0.199, 0.176, 0.121, 0.065, 0.027, 0.009, 0.002, 0.000, 0.000]
```

Note:
This is the world of the null hypothesis. Under it, class averages pile up
around 68 and spread by about 2 marks either way. Point at 72.5 on the axis:
it sits out in the right tail, where the curve is nearly flat on the floor.
That visual impression is what the rest of the session turns into a number.
The next question is: how far into the tail does a result have to be before we
act?

## Two ways to be wrong

### Type I and Type II errors {#two-errors book=s-the-idea video=two-errors}

Any decision rule can go wrong in two different ways:

|  | $H_0$ true | $H_0$ false |
|---|---|---|
| **Reject $H_0$** | Type I error, probability $\alpha$ | Correct |
| **Don't reject** | Correct | Type II error, probability $\beta$ |

- **Type I:** credit a method that does nothing
- **Type II:** miss a method that works

Note:
Walk the table cell by cell. A Type I error is a false alarm: you credit a
useless method. Its probability is alpha, the significance level, and you
choose it before seeing data, usually 5 per cent. A Type II error is a miss:
the method works and you fail to notice. Its probability is beta. In business
terms, Type I is shipping a feature that does nothing; Type II is killing one
that helps.

### You can't shrink both at once {#trade-off book=d-what-a-type-ii-error-costs-in-numbers video=trade-off}

Suppose the method truly adds 4 marks (true mean 72). At $\alpha = 0.05$, reject when $\bar x > 71.29$.

```mermaid
xychart-beta
  title "Null (68) and a real effect (72)"
  x-axis "Class average" [64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76]
  y-axis "Density" 0 --> 0.22
  line [0.027, 0.065, 0.121, 0.176, 0.199, 0.176, 0.121, 0.065, 0.027, 0.009, 0.002, 0.000, 0.000]
  line [0.000, 0.000, 0.002, 0.009, 0.027, 0.065, 0.121, 0.176, 0.199, 0.176, 0.121, 0.065, 0.027]
```

Note:
Two curves: the null centred on 68, and a world where the method adds 4 marks,
centred on 72. The cut-off at 71.29 slices both. The bit of the null curve past
the line is the 5 per cent false-alarm risk. The bit of the real-effect curve
below the line is the miss rate, about 36 per cent. The chance of catching the
effect, about 64 per cent, is called power. Move the line right to cut false
alarms and you miss more real effects. The next slide puts numbers on that.

### What moves the miss rate {#power-numbers book=d-what-a-type-ii-error-costs-in-numbers}

Power is the chance of catching a real effect, $1 - \beta$:

| $\alpha$ | $n$ | True mean | Power |
|---|---|---|---|
| 0.05 | 36 | 72 | 0.64 |
| 0.01 | 36 | 72 | 0.37 |
| 0.05 | 36 | 70 | 0.26 |
| 0.05 | 144 | 70 | 0.64 |

> [!QUESTION] How do I get both errors down?
> Collect more data. A larger sample separates the two curves.

Note:
Read the rows in pairs. Going from 5 per cent to 1 per cent cuts false alarms
but drops power from 64 to 37 per cent. A smaller true effect, 2 marks instead
of 4, drops power to 26 per cent: three studies in four would miss it. The only
lever that helps both errors is sample size: 144 students bring power back to
64 per cent for the 2-mark effect. This is why well-run studies choose their
sample size before they start.

# The test, step by step

Turn "how far into the tail" into one number.

Note:
Next, the arithmetic. There are only three pieces: a test statistic, a critical
region, and a p-value. Each one is a small step from what you already know.

## Test statistic and critical region

### Standardise the gap {#test-statistic book=s-the-formulas-you-need video=critical-region}

Subtract what $H_0$ predicts and divide by the standard error:

$$z = \frac{\bar x - \mu_0}{\sigma / \sqrt n}$$

- $\mu_0$ is the value $H_0$ claims, here 68
- Under $H_0$, $z$ follows the standard normal curve
- $z$ measures the gap in units of chance wobble

Note:
This is the same standardising you did for z-scores, applied to a sample mean.
The top is the gap between what you saw and what the null predicts. The bottom
is how much averages wobble by chance. The result is a gap measured in
standard errors. Because it follows the standard normal curve under the null,
one table of the normal curve serves every test of this kind. The next slide
shows why the bottom line matters so much.

### Why divide by the standard error? {#why-se book=d-why-divide-by-the-standard-error}

The same 4.5-mark gap, with $\sigma = 12$, means very different things at different sample sizes:

| Students $n$ | Standard error | $z$ | One-tailed p-value |
|---|---|---|---|
| 4 | 6.0 | 0.75 | 0.23 |
| 36 | 2.0 | 2.25 | 0.012 |
| 400 | 0.6 | 7.5 | about $3 \times 10^{-14}$ |

> [!QUESTION] Why $\sqrt n$ and not $n$?
> Averaging cancels noise slowly. To halve the standard error you need four times the students.

Note:
The gap is identical in every row. With 4 students, a 4.5-mark gap turns up by
luck almost a quarter of the time. With 400, essentially never. "Surprising"
only has meaning on the scale of chance wobble, and the standard error is that
scale. The square root comes from variances adding: the variance of an average
is sigma squared over n, so the standard deviation is sigma over root n.

### One tail or two? {#tails book=s-the-idea}

The **critical region** holds the $z$ values extreme enough to reject $H_0$.

```mermaid
flowchart TD
  A["What does H₁ say?"] --> B["μ > 68: one tail"]
  A --> C["μ ≠ 68: two tails"]
  B --> D["Reject if z > 1.645"]
  C --> E["Reject if z > 1.96 or z < −1.96"]
```

> [!WARNING]
> Pick the tail before you see the data.

Note:
The alternative decides where the critical region sits. Our tutor claims
scores go up, so only large positive z counts: a one-tailed test, cut-off 1.645
at 5 per cent. If the claim were "the method changes scores, either way", you'd
split the 5 per cent into 2.5 per cent per tail and use 1.96. Choosing the tail
after peeking at the data quietly doubles your false-alarm rate, so the
choice is part of the plan, made in advance.

## The p-value

### How surprising is the data? {#p-value book=s-the-idea video=p-value}

The **p-value** is the chance, assuming $H_0$, of a $z$ at least as extreme as the one observed: $p = P(Z \ge z_{\text{obs}})$.

- Reject $H_0$ when $p < \alpha$
- **Not** the probability that $H_0$ is true
- **Not** the probability the result is "due to chance"

> [!QUESTION] Why can't it be the chance the method does nothing?
> The calculation assumes $H_0$ from its first line. It can't measure how likely that assumption is.

Note:
The p-value is the tail area beyond your test statistic on the normal curve.
Small area means your data would be rare if the null were true. Reject when p
is below alpha; this route and the critical-value route always agree. Then
slow down on the two wrong readings. Both describe the truth of the null
itself, and the calculation never touches that, because it assumes the null
throughout. A p-value of 0.012 says a useless method would rarely produce
data this good, not how likely the method is to be useful. A few slides on,
we return to this with numbers.

## Worked example

### The tutor's class: steps 1 to 3 {#worked-1 book=s-a-worked-example video=worked-one-mean}

Test at $\alpha = 0.05$ with $\mu_0 = 68$, $\sigma = 12$, $n = 36$, $\bar x = 72.5$.

1. Hypotheses: $H_0: \mu = 68$, $H_1: \mu > 68$
2. Test statistic:

$$z = \frac{72.5 - 68}{12/\sqrt{36}} = \frac{4.5}{2.0} = 2.25$$

3. One-tailed critical value is 1.645, and $2.25 > 1.645$

Note:
Work it live. Step one, the hypotheses, written before any arithmetic. Step
two, the standard error is 12 over 6, which is 2, so z is 4.5 over 2, which is
2.25. Step three, compare with the one-tailed cut-off of 1.645. We are past
it, so the result is in the critical region. Before moving on, ask the room
what they expect the p-value to be: bigger or smaller than 0.05?

### The tutor's class: steps 4 and 5 {#worked-2 book=s-a-worked-example video=worked-one-mean}

4. p-value: $P(Z \ge 2.25) \approx 0.0122$, and $0.0122 < 0.05$
5. Conclusion: reject $H_0$

> [!KEY]
> If the method did nothing, 36 students would average 4.5 marks or more above 68 only about 1.2% of the time.

> [!QUESTION] Does this prove the method causes higher scores?
> It shows the gain is unlikely to be luck. Whether the method caused it depends on how students were chosen.

Note:
The p-value is about 0.012, below 0.05, so both routes say reject. Read the
conclusion aloud in its careful form: under no effect, a result this good
happens about 1.2 per cent of the time. Then handle the causation question.
If the 36 students volunteered, keen students may have done better anyway.
The test rules out luck, not every other explanation.

### Comparing two classes {#two-means book=s-a-worked-example video=worked-two-means}

Class A used the method ($n_1 = 36$, $\bar x_1 = 72.5$, $\sigma_1 = 12$). Class B didn't ($n_2 = 36$, $\bar x_2 = 69.0$, $\sigma_2 = 11$).

$$z = \frac{\bar x_1 - \bar x_2}{\sqrt{\sigma_1^2/n_1 + \sigma_2^2/n_2}} = \frac{3.5}{\sqrt{7.36}} = \frac{3.5}{2.71} \approx 1.29$$

- Two-tailed at 5%: cut-off 1.96, and $1.29 < 1.96$
- Don't reject $H_0$: a 3.5-mark gap is plausible by chance

> [!QUESTION] Why add variances and not standard errors?
> Noise from two independent averages combines through variances. Adding standard errors overstates the noise.

Note:
Same recipe, two groups. The standard error of a difference uses both
variances, 144 over 36 plus 121 over 36, which gives about 2.71. The gap of
3.5 marks is only 1.29 standard errors, short of 1.96, so we don't reject.
Class A did average higher. The test says that gap is the size luck produces
between two ordinary classes. Notice how the conclusion changed from the
one-class test: the gap is smaller, the comparison class carries its own
noise, and the test is two-tailed.

## Reading results honestly

### Five common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Reading the p-value as the chance $H_0$ is true
- Choosing a one-tailed test after seeing the data
- Treating "don't reject" as "$H_0$ proven true"
- Mixing up Type I and Type II errors
- Choosing $\alpha$ after seeing the p-value

> [!QUESTION] A study got p = 0.31. Does the method not work?
> Not proven. A small study can miss a real effect: that is a Type II error.

Note:
Go through these quickly; each one is a misuse of something we built today.
Spend a moment on the third. "Not enough evidence to reject" is a statement
about the study as much as the method. Recall the power table: with a real
2-mark gain, three studies in four would miss it. Absence of evidence is not
evidence of absence, unless the study had the power to see the effect.

### Why "p < 0.05" isn't "95% sure" {#not-95 book=d-reading-a-p-value-in-the-wild}

A field tests 1,000 ideas: 100 real, at $\alpha = 0.05$ and power 0.8. Its 125 significant results split as follows:

```mermaid
pie title "125 significant results"
  "Real effects found" : 80
  "False alarms" : 45
```

36% of the "discoveries" are false alarms.

Note:
Here are the numbers promised earlier. The 100 real effects produce about 80
significant results. The 900 dead ends produce about 45 by chance, at 5 per
cent each. So 45 of 125 significant findings, 36 per cent, are false alarms.
The p-value controls how often a true null gets rejected. It can't tell you
how often a rejected null was true; that needs the share of real effects,
which is the Bayesian chapter's territory.

### Significant isn't the same as important {#significant-important book=d-reading-a-p-value-in-the-wild}

- National study: 10,000 students, $\sigma = 12$, gain of 0.3 marks
- Standard error $12/\sqrt{10000} = 0.12$, so $z = 2.5$, two-tailed $p \approx 0.012$
- The effect is real and too small for any teacher to notice

> [!TIP]
> Always ask for the size of the effect, not only its p-value. And treat 0.049 and 0.051 as the same evidence.

Note:
Large samples make tiny effects significant. A 0.3-mark gain is 2.5 standard
errors from zero with 10,000 students, so it passes the test,
yet no teacher would notice it. Flip it round: an important effect can go
undetected in a small study. And the 5 per cent line is a convention for a
yes-or-no decision. Two studies at 0.049 and 0.051 found nearly identical
results.

# Summary

The recipe, the formulas, and what comes next.

Note:
Let's pull it together into something you can use on Monday.

### Key ideas {#key-ideas video=where-next}

- The null is the boring claim you can calculate with
- Type I error: reject a true null, at rate $\alpha$ chosen in advance
- Type II error: miss a real effect; power is $1 - \beta$
- Standardise the gap, then reject when $p < \alpha$
- The p-value is **not** the probability that $H_0$ is true

Note:
Five lines to keep. If you remember only one, make it the last: the p-value
measures how surprising the data are under the null, not how likely the null
is. Everything else on this slide is machinery in service of that one idea.

### The recipe and its formulas {#recipe book=s-the-formulas-you-need}

```mermaid
flowchart LR
  A["State H₀ and H₁"] --> B["Choose α"]
  B --> C["Compute z"]
  C --> D["Find p-value"]
  D --> E{"p < α?"}
  E -->|yes| F["Reject H₀"]
  E -->|no| G["Don't reject H₀"]
```

$$z = \frac{\bar x - \mu_0}{\sigma/\sqrt n} \qquad z = \frac{\bar x_1 - \bar x_2}{\sqrt{\sigma_1^2/n_1 + \sigma_2^2/n_2}}$$

Note:
This is the whole procedure on one line. Notice that choosing alpha and the
tail happens before you compute anything. One formula for a single mean
against a reference value, one for two independent groups. Critical values to
remember: 1.645 for one tail and 1.96 for two, both at 5 per cent.

### What's next {#whats-next book=s-stepping-up}

- Real studies rarely know $\sigma$: the undergraduate tier swaps in $s$ and the $t$-distribution
- Power gets a formula, and so does the sample size you need
- Next chapter: any rule that rejects 5% of the time under the null is a valid test. **Which one should you use?**

Note:
Two loose ends. We assumed sigma was known, which it almost never is, and we
used 1.645 without saying where it comes from. The next tier fixes both. And
the next chapter asks a sharper question: many rules have a 5 per cent false
alarm rate, so which one catches real effects most often? Questions before we
stop?
