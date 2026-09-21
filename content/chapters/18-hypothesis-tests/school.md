---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 9"
  - "Weiss ch. 9"
questions:
  - q: "A school has run the same exam for years, and the average score is always 68 with a standard deviation of 12. A tutor claims a new study method raises scores, so 36 students use it and average 72.5. What are the null and alternative hypotheses, and why is 72.5 alone not enough to accept the claim?"
    a: "The null hypothesis is that the method makes no difference, $H_0: \\mu = 68$. The alternative is that it raises the average, $H_1: \\mu > 68$. A sample of 36 students, chosen at random from a population where nothing changed, would not average exactly 68 either. Some random samples average above 68 and some below, purely by the luck of who got picked. You need to know whether a gap of 4.5 marks is bigger than that ordinary luck would produce before you can credit the method."
  - q: "In the worked example, the test statistic came out to $z = 2.25$ and the p-value was about 0.012. Explain in one sentence what that 0.012 means, without using the word 'probability the method works'."
    a: "It means that if the method truly made no difference, a random sample of 36 students would average 4.5 marks or more above 68 only about 1.2% of the time, purely by chance. It says nothing directly about the chance that the method works; it says how surprising this particular result would be under the assumption that it does not."
  - q: "A different study finds a p-value of 0.31 for a new tutoring method and concludes the method definitely does not work. What is wrong with that conclusion?"
    a: "A p-value of 0.31 means the data is not surprising under the null hypothesis, so there is not enough evidence to reject it. That is not the same as evidence that the null hypothesis is true. The study might have used too few students to detect a real but modest improvement, which is a Type II error waiting to happen. 'Not enough evidence to reject' and 'proved there is no effect' are different claims."
  - q: "Two classes are compared: Class A ($n_1 = 40$, mean 74, known $\\sigma_1 = 10$) taught with method X, and Class B ($n_2 = 40$, mean 70, known $\\sigma_2 = 11$) taught the usual way. Compute the test statistic for the difference of means."
    a: "Use $z = (\\bar x_1 - \\bar x_2) / \\sqrt{\\sigma_1^2/n_1 + \\sigma_2^2/n_2} = (74 - 70) / \\sqrt{100/40 + 121/40} = 4 / \\sqrt{5.525} = 4 / 2.35 \\approx 1.70$. At the usual 5% two-tailed cutoff of 1.96, this does not clear the bar, so the difference is not judged statistically significant, even though 4 marks looks like a real gap on paper."
---

Suppose the average score on your school's end-of-year maths exam has sat at
68 marks for as long as anyone has records, with a standard deviation of 12
marks. A tutor claims a new study method raises scores, and 36 students try
it. Their average comes out to 72.5. That is 4.5 marks higher than the usual
68. Is the method working, or would 36 randomly chosen students sometimes
average 72.5 anyway, by chance alone? Answering that question honestly is
what this chapter is about.

## The idea

Start by writing down the boring possibility on purpose. The **null
hypothesis**, $H_0$, is the claim that nothing has changed: the new method's
students are really drawn from the same population as everyone else, with a
true average of 68. The **alternative hypothesis**, $H_1$, is the claim you
actually suspect: the method raises the average above 68.

You always test the null hypothesis, not the alternative, and the reason is
a matter of what you can calculate. If the method truly does nothing, you
know exactly how the sample mean of 36 students should behave: it wobbles
around 68 with a spread you can compute. You have no equivalent starting
point for "the method works," because that claim does not say by how much.
So the strategy is indirect: assume the boring answer, work out how unlikely
your data would be under that assumption, and use that to argue against it.

### Two ways to be wrong

Whatever rule you use to decide, two kinds of mistake are possible, and they
are different mistakes.

A **Type I error** is rejecting $H_0$ when it is actually true: concluding
the method works when it does nothing. The chance of this happening is
called the **level of significance**, written $\alpha$, and you choose it
before looking at the data. The usual choice is $\alpha = 0.05$, meaning you
accept a 5% risk of crediting a useless method.

A **Type II error** is failing to reject $H_0$ when it is actually false:
concluding the method does nothing when it genuinely helps. Its probability
is written $\beta$.

|  | $H_0$ is actually true | $H_0$ is actually false |
|---|---|---|
| **You reject $H_0$** | Type I error (probability $\alpha$) | Correct decision |
| **You do not reject $H_0$** | Correct decision | Type II error (probability $\beta$) |

You cannot drive both errors to zero at once with a fixed sample size.
Making the test stricter (a smaller $\alpha$) protects against Type I errors
and makes Type II errors more likely, because you are now demanding more
convincing evidence before you will believe the method works.

### The test statistic and the critical region

To turn "how unlikely is 72.5" into a number, standardise it the way you
standardise any sample mean: subtract what the null hypothesis predicts and
divide by the standard error. The result is a **test statistic**, and under
$H_0$ it follows the standard normal distribution.

The **critical region** is the set of test statistic values extreme enough
to reject $H_0$. Because $H_1$ says the mean is *higher* than 68, only large
positive values of the test statistic count as evidence for it. This is a
**one-tailed test**: the critical region sits in one tail of the normal
curve. If $H_1$ had instead said "the method changes the average, in either
direction," you would split the 5% risk across both tails and run a
**two-tailed test**, rejecting for test statistics that are extreme in
either direction.

### The p-value, read correctly

The **p-value** is the probability, calculated assuming $H_0$ is true, of
getting a test statistic at least as extreme as the one you observed. It is
a measure of how surprising your data is under the boring assumption, not a
verdict on the boring assumption itself.

Write down the reading that this chapter refuses: the p-value is **not**
"the probability that the null hypothesis is true," and it is **not** "the
probability the result is due to chance." Both of those describe the truth
of $H_0$ itself, which the calculation never touches, because the
calculation starts by assuming $H_0$ and never lets go of that assumption.
A p-value of 0.012 says that a truly ineffective method would rarely produce
data this good. It does not say how likely the method is to be truly
effective.

## The formulas you need

The **null and alternative hypotheses**, for a claim about a population mean
$\mu$ against a known reference value $\mu_0$:

$$H_0: \mu = \mu_0 \qquad H_1: \mu > \mu_0 \ \text{(or}\ <, \ \text{or}\ \neq\text{)}$$

The **test statistic for a single mean**, where $\bar x$ is your sample
mean, $\mu_0$ is the value $H_0$ claims, $\sigma$ is the population standard
deviation, and $n$ is the sample size:

$$z = \frac{\bar x - \mu_0}{\sigma / \sqrt{n}}$$

The **test statistic for the difference of two means**, comparing two
independent samples with means $\bar x_1, \bar x_2$, known standard
deviations $\sigma_1, \sigma_2$, and sizes $n_1, n_2$:

$$z = \frac{\bar x_1 - \bar x_2}{\sqrt{\sigma_1^2/n_1 + \sigma_2^2/n_2}}$$

The **p-value for a one-tailed test**, where $Z$ is a standard normal
random variable and $z_{\text{obs}}$ is the test statistic you computed:

$$p = P(Z \ge z_{\text{obs}})$$

The **decision rule**: reject $H_0$ if $p < \alpha$, and do not reject it
otherwise.

## A worked example

**Part 1: one mean.** The school's exam has averaged $\mu_0 = 68$ with
$\sigma = 12$ for years. The tutor's 36 students average $\bar x = 72.5$.
Test at $\alpha = 0.05$ whether the method raises scores.

**Step 1.** State the hypotheses: $H_0: \mu = 68$, $H_1: \mu > 68$.

**Step 2.** Compute the test statistic.

$$z = \frac{72.5 - 68}{12/\sqrt{36}} = \frac{4.5}{2.0} = 2.25$$

**Step 3.** Compare against the critical value. For a one-tailed test at
$\alpha = 0.05$, the critical value is $z_{0.05} = 1.645$. Since
$2.25 > 1.645$, the result falls in the critical region.

**Step 4.** Read off the p-value from a standard normal table:
$p = P(Z \ge 2.25) \approx 0.0122$. Since $0.0122 < 0.05$, you reject $H_0$
by the p-value route too, and the two routes always agree.

**Step 5.** State the conclusion. If the method genuinely did nothing, a
random sample of 36 students would average 4.5 marks or more above 68 only
about 1.2% of the time. That is unlikely enough, at the 5% standard the
school set in advance, to conclude the method is associated with higher
scores.

**Part 2: two means.** Suppose instead you compare two classes directly:
Class A ($n_1 = 36$, $\bar x_1 = 72.5$, $\sigma_1 = 12$) used the method, and
Class B ($n_2 = 36$, $\bar x_2 = 69.0$, $\sigma_2 = 11$) did not.

$$z = \frac{72.5 - 69.0}{\sqrt{144/36 + 121/36}} = \frac{3.5}{\sqrt{7.36}} = \frac{3.5}{2.71} \approx 1.29$$

For a two-tailed test at $\alpha = 0.05$, the critical value is 1.96. Since
$1.29 < 1.96$, this comparison does not clear the bar: the difference
between the two classes is small enough that it is plausible under $H_0$,
even though Class A did average higher.

## Common mistakes

- **Reading the p-value as the probability the null hypothesis is true.**
  It is the probability of data this extreme, calculated by assuming the
  null hypothesis, not a probability attached to the hypothesis itself.
- **Choosing a one-tailed test after seeing which way the data leans.**
  Whether $H_1$ says "greater than" or "not equal to" has to be decided
  before you compute the test statistic, not adjusted afterward to make the
  result significant.
- **Treating "do not reject $H_0$" as "$H_0$ is proven true."** A p-value of
  0.31 means the data is not surprising under $H_0$. It does not rule out a
  real effect that a small sample was too weak to detect.
- **Mixing up Type I and Type II errors.** A Type I error rejects a method
  that does nothing. A Type II error clears a method that actually works.
  They are not the same mistake and they do not have the same probability.
- **Forgetting that $\alpha$ is chosen before the data arrives.** Picking a
  significance level after seeing how close the p-value came defeats the
  purpose of setting a standard in advance.

## Stepping up

This tier assumed you know the population standard deviation $\sigma$
exactly, which real studies almost never do, and it stated the critical
value 1.645 without explaining where a number like that comes from. The
undergraduate tier replaces $\sigma$ with the sample standard deviation $s$
and shows why that swap forces you from the normal distribution to the
$t$-distribution. It also gives a name and a formula to the question this
chapter only gestured at with Type II errors: power, the chance your test
actually catches a real effect, and how large a sample you need to catch one
of a given size.
