---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §10.1–10.6, §10.8"
  - "Weiss ch. 9–10"
questions:
  - q: "Define the size of a test and explain why 'level $\\alpha$' and 'size $\\alpha$' are not quite the same thing."
    a: "The size of a test is $\\sup_{\\theta \\in \\Theta_0} P_\\theta(\\text{reject } H_0)$, the worst-case Type I error rate over every parameter value the null hypothesis allows. A test has level $\\alpha$ if its size is no larger than $\\alpha$; the size is the exact worst-case rate, and the level is any upper bound you are willing to claim for it. For a simple null they usually coincide, but for a composite null the size can sit below the stated level, in which case the test is more conservative than it needs to be."
  - q: "A study finds a mean difference of 0.3 points on a 100-point scale, with $n = 50{,}000$ per group, and $p < 0.0001$. Explain why this result can be significant and unimportant at the same time."
    a: "The standard error of a difference of means shrinks as the sample size grows, roughly as $1/\\sqrt{n}$. With 50,000 per group, the standard error is tiny enough that even a difference of 0.3 points, which nobody would care about on a 100-point scale, is many standard errors from zero. Statistical significance only says the effect is unlikely to be exactly zero; it says nothing about whether an effect of that size matters for any decision. A large $n$ makes a near-zero true effect detectable without making it consequential."
  - q: "Derive the sample size needed to detect a one-sided difference of $\\delta$ from $\\mu_0$ with power $1-\\beta$ at level $\\alpha$, using a known $\\sigma$."
    a: "You reject when $\\bar X > \\mu_0 + z_\\alpha \\sigma/\\sqrt{n}$. Power at the alternative $\\mu_0 + \\delta$ is $P(\\bar X > \\mu_0 + z_\\alpha \\sigma/\\sqrt n \\mid \\mu = \\mu_0 + \\delta) = P(Z > z_\\alpha - \\delta\\sqrt n/\\sigma)$. Setting this equal to $1 - \\beta$ requires $z_\\alpha - \\delta \\sqrt n /\\sigma = -z_\\beta$, which solves to $n = \\sigma^2(z_\\alpha + z_\\beta)^2/\\delta^2$. Larger $\\sigma$ or a smaller target effect $\\delta$ both inflate the required sample size, and both enter through a square."
  - q: "Show algebraically that a two-sided level-$\\alpha$ $t$-test of $H_0: \\mu = \\mu_0$ rejects exactly when $\\mu_0$ falls outside the $(1-\\alpha)$ confidence interval for $\\mu$."
    a: "The test rejects when $|\\bar x - \\mu_0| / (s/\\sqrt n) > t_{n-1,\\alpha/2}$, which rearranges to $|\\bar x - \\mu_0| > t_{n-1,\\alpha/2}\\, s/\\sqrt n$. That is exactly the statement that $\\mu_0$ lies more than the interval's half-width from $\\bar x$, which is the statement that $\\mu_0 \\notin (\\bar x - t_{n-1,\\alpha/2}\\,s/\\sqrt n,\\ \\bar x + t_{n-1,\\alpha/2}\\,s/\\sqrt n)$, the $(1-\\alpha)$ confidence interval. The same algebra runs in both directions, so the equivalence is exact, not approximate."
---

The school tier gave you a rule: standardise the sample mean, compare it to
a cutoff, and reject if it clears the cutoff. It stated the standard error
$\sigma/\sqrt n$ without deriving it and left the critical value 1.645
unexplained. This tier builds the test from the sampling distribution up,
which turns those numbers into consequences of a definition rather than
facts to memorise.

It also removes an assumption the school tier could not afford to mention:
that you know $\sigma$ exactly. You almost never do. Replacing it with the
sample standard deviation $s$ changes the sampling distribution of the test
statistic, and tracking that change is most of this tier's work.

## What you already know

- A random sample $X_1,\dots,X_n$ is i.i.d. from a distribution with mean
  $\mu$ and variance $\sigma^2$, and $\bar X$ has mean $\mu$ and variance
  $\sigma^2/n$.
- By the central limit theorem, $\bar X$ is approximately normal for large
  $n$, whatever the shape of the population, provided $\sigma^2 < \infty$.
- The standard error of $\bar X$ is $\sigma/\sqrt n$, estimated by
  $s/\sqrt n$ when $\sigma$ is unknown.
- A $(1-\alpha)$ confidence interval for $\mu$ has the form
  $\bar X \pm z_{\alpha/2}\, \sigma/\sqrt n$, or with $t_{n-1,\alpha/2}$ and
  $s$ in place of $z_{\alpha/2}$ and $\sigma$.
- $\operatorname{Var}(\bar X_1 - \bar X_2) = \sigma_1^2/n_1 + \sigma_2^2/n_2$
  for independent samples.

## A test as a decision rule

A hypothesis test is a rule that partitions the sample space $\mathcal{X}$
into a **rejection region** $R$ and its complement. You observe $x$, and you
reject $H_0$ exactly when $x \in R$.

The **size** of the test is $\alpha = P_{\theta_0}(X \in R)$ when $H_0$ is
simple, the exact probability of rejecting when the null is true. The
**level** is any value you are willing to claim as an upper bound on that
probability; for a composite null it is $\sup_{\theta \in \Theta_0}
P_\theta(X \in R)$, and choosing $R$ so this supremum equals a target
$\alpha$ is the design problem.

For the one-sample $z$ test of $H_0: \mu = \mu_0$ against $H_1: \mu > \mu_0$,
the rejection region is derived, not assumed:

$$R = \left\{ x : \frac{\bar x - \mu_0}{\sigma/\sqrt n} > z_\alpha \right\}$$

because under $H_0$, $(\bar X - \mu_0)/(\sigma/\sqrt n)$ is exactly standard
normal, so $P_{\mu_0}(X \in R) = P(Z > z_\alpha) = \alpha$ by the definition
of $z_\alpha$. The critical value the school tier quoted is the value that
makes the size come out to $\alpha$, nothing more.

## Power as a function of the alternative

The **power function** $\beta(\mu) = P_\mu(X \in R)$ reports the rejection
probability at every value of $\mu$, not only at $\mu_0$. At $\mu = \mu_0$
it equals the size, $\alpha$. At any $\mu > \mu_0$ it is the test's chance
of catching that specific alternative, and $1 - \beta(\mu)$ at that point is
the Type II error rate against it.

For the one-sided $z$ test, substitute the true mean $\mu = \mu_0 + \delta$
into the rejection event:

$$\beta(\mu_0 + \delta) = P\left(Z > z_\alpha - \frac{\delta\sqrt n}{\sigma}\right)$$

Three facts fall out of this formula directly. Power increases as $\delta$
grows, because a larger true effect is easier to distinguish from zero.
Power increases with $n$, because the standard error shrinks. Power
decreases as $\sigma$ grows, because more population noise buries the same
signal. Plotted against $\delta$, this traces the **power curve**: flat near
$\alpha$ for $\delta$ close to zero, rising smoothly toward one as $\delta$
grows.

```demo
{ "id": "power-and-p", "caption": "Slide the effect size, alpha, and n, and watch the null and alternative curves separate, or fail to." }
```

## The $t$-test: one mean, and two

Once $\sigma$ is unknown, the standardised statistic
$(\bar X - \mu_0)/(s/\sqrt n)$ is no longer standard normal, because the
random denominator adds its own variability. Under $H_0$, for normally
distributed data, it follows a $t$-distribution with $n-1$ degrees of
freedom, written $T$. The rejection region for the **one-sample $t$-test**
is the $z$-test region with $\sigma$ replaced by $s$ and $z_\alpha$ replaced
by $t_{n-1,\alpha}$:

$$R = \left\{ x : \frac{\bar x - \mu_0}{s/\sqrt n} > t_{n-1,\alpha} \right\}$$

For two independent samples with a common unknown variance, the **pooled
two-sample $t$-test** estimates that shared variance from both samples,

$$s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}, \qquad
T = \frac{\bar X_1 - \bar X_2}{s_p\sqrt{1/n_1 + 1/n_2}} \sim t_{n_1+n_2-2}$$

When the two population variances cannot be assumed equal, Welch's
correction uses the unpooled standard error
$\sqrt{s_1^2/n_1 + s_2^2/n_2}$ with an approximated, generally fractional,
degrees of freedom.

When the two samples are not independent but **paired**, such as the same
students measured before and after a course, work with the differences
$D_i = X_i - Y_i$ directly. The **paired $t$-test** is a one-sample test on
$\bar D$ against $H_0: \mu_D = 0$:

$$T = \frac{\bar D}{s_D/\sqrt n} \sim t_{n-1}$$

Pairing removes the between-subject variability that an unpaired test would
have to absorb into its standard error, which is why a paired design
detects a smaller true effect at the same sample size.

## Sample size for a required power

Design questions run the power calculation backward: given a target power
$1-\beta$ at a specific alternative $\delta$, and a level $\alpha$, solve
for $n$. The symbol $\beta$ appears here in two roles. With an argument,
$\beta(\mu)$ is the power function; alone, $\beta$ is the Type II error rate
at the named alternative, so $\beta = 1 - \beta(\mu_0+\delta)$. Setting
$\beta(\mu_0+\delta) = 1-\beta$ in the power formula above gives

$$n = \frac{\sigma^2(z_\alpha + z_\beta)^2}{\delta^2}$$

for a one-sided test with known $\sigma$. The two-sided and unknown-variance
versions replace $z_\alpha$ with $z_{\alpha/2}$ and iterate once with a
$t$ quantile in place of the normal one, since the degrees of freedom depend
on the $n$ you are solving for. The formula's shape is the important part:
required sample size scales with $\sigma^2$, inversely with $\delta^2$, and
only through the sum $z_\alpha + z_\beta$ with your chosen error rates.
Halving the effect size you want to detect quadruples the sample size.

## The duality with confidence intervals

A two-sided level-$\alpha$ test and a $(1-\alpha)$ confidence interval are
the same calculation read two ways. The $t$-test rejects
$H_0: \mu = \mu_0$ exactly when

$$\left|\frac{\bar x - \mu_0}{s/\sqrt n}\right| > t_{n-1,\alpha/2}
\quad\Longleftrightarrow\quad
\mu_0 \notin \left(\bar x - t_{n-1,\alpha/2}\frac{s}{\sqrt n},\ \bar x + t_{n-1,\alpha/2}\frac{s}{\sqrt n}\right)$$

The right-hand set is the confidence interval you built two chapters ago.
Testing every possible $\mu_0$ against your data and collecting the ones
you fail to reject produces exactly that interval. Nothing about a
confidence interval is a separate idea from a test; it is a test's
non-rejected region, read off directly.

## The $p$-value, precisely

Define the $p$-value as the smallest level at which you would reject $H_0$
with the data in hand: $p = \inf\{\alpha : x \in R_\alpha\}$, ranging over
the nested family of rejection regions as $\alpha$ shrinks. Equivalently,
for the one-sided $z$-test, $p = P_{\mu_0}(Z \ge z_{\text{obs}})$, the tail
probability beyond your observed statistic.

Under a continuous null distribution, the $p$-value has a clean and useful
property: $P$, viewed as a random variable before the data is collected, is
distributed $\text{Uniform}(0,1)$. This follows from the probability
integral transform: if $T$ has continuous distribution function $F_0$ under
$H_0$, then $P = 1 - F_0(T)$ satisfies $P(P \le u) = P(1 - F_0(T) \le u) =
P(F_0(T) \ge 1-u) = u$. That is exactly why "reject when $p < \alpha$" has
size $\alpha$: the event $\{P < \alpha\}$ has probability $\alpha$ under
$H_0$ by construction.

## Statistical against practical significance

A test answers "is the effect exactly zero," not "is the effect worth
acting on." Because the standard error of most estimators shrinks like
$1/\sqrt n$, a large enough sample makes almost any non-zero true effect,
however small, eventually cross a significance threshold. A drug that
shifts an outcome by an amount nobody would notice clinically can produce
$p < 0.001$ if the trial enrols enough patients, and a genuinely useful
effect can fail to reach significance in a study too small to see it.

Reporting a $p$-value alongside the estimated effect size and its
confidence interval, rather than the $p$-value alone, is what lets a reader
tell these cases apart. The interval shows the range of effects the data is
consistent with; the $p$-value alone cannot.

## Assumptions and when they fail

- **Independence.** Every test statistic here assumes independent
  observations. Repeated measurements on the same subject, treated as
  independent, understate the true standard error and inflate the apparent
  significance; pairing or a dedicated repeated-measures method is the fix.
- **Normality, or a large enough $n$.** The exact $t$-distribution requires
  normally distributed data. For non-normal data, the central limit theorem
  still makes the $z$ and $t$ tests approximately valid once $n$ is large
  enough, roughly a few dozen observations for mild skew, more for heavy
  tails.
- **Equal variances, for the pooled two-sample test.** Pooling
  $s_1^2$ and $s_2^2$ into one estimate is only sound when the two
  populations share a variance. With unequal variances and unequal sample
  sizes, the pooled test's actual size can drift well away from its
  claimed $\alpha$; Welch's test is the standard replacement.
- **A pre-specified alternative and level.** The size guarantee is a
  statement about the rejection region you fixed before seeing the data.
  Choosing a one-sided alternative, or a smaller $\alpha$, after seeing
  which one makes the result significant breaks the guarantee entirely.
- **Randomisation for a paired design.** A paired test is only valid
  inference about a *causal* difference when the order or condition
  applied to each pair member was randomised; without that, $D_i$ can
  differ for reasons unrelated to the treatment.

## A worked example

A physiotherapy clinic tests whether a new stretching routine changes
flexibility, measured in centimetres of forward reach, using 10 patients
measured before and after four weeks. The paired differences (after minus
before) are:

$$2.1,\ 1.4,\ 3.0,\ 0.8,\ 1.9,\ 2.4,\ -0.3,\ 1.6,\ 2.0,\ 1.1$$

**Step 1.** Compute the mean difference: $\bar d = 16.0/10 = 1.60$ cm.

**Step 2.** Compute the sample standard deviation of the differences:
summing $(d_i - 1.60)^2$ across the 10 values gives 8.34, so
$s_D = \sqrt{8.34/9} = \sqrt{0.927} \approx 0.963$.

**Step 3.** Compute the test statistic against $H_0: \mu_D = 0$:

$$t = \frac{1.60}{0.963/\sqrt{10}} = \frac{1.60}{0.305} \approx 5.25$$

**Step 4.** Compare to $t_{9,0.025} = 2.262$ for a two-sided test at
$\alpha = 0.05$. Since $5.25 \gg 2.262$, reject $H_0$; the two-sided
$p$-value is under 0.001.

**Step 5.** Read the result. The routine is associated with a mean gain of
1.6 cm of forward reach, and that gain is far larger than the paired
before-after noise would produce by chance. Whether 1.6 cm matters
clinically is a separate judgement the test does not make.

## Stepping up

This tier treated a test as a rejection region built from a known sampling
distribution, and power as a curve you compute for one problem at a time.
The postgraduate tier replaces the rejection region with a general test
function $\phi: \mathcal{X} \to [0,1]$, which can randomise, and shows why
discrete sample spaces sometimes need that randomisation to hit an exact
$\alpha$ at all. It also gives the $p$-value a formal life as a random
variable, including what happens to its uniform distribution when the null
distribution is not continuous, and names the actual disagreement between
Fisher and Neyman over what a $p$-value is evidence for.
