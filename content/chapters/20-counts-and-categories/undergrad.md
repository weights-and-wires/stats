---
tier: undergrad
minutes: 18
sources:
  - "Wackerly §14.1–14.4"
  - "Weiss ch. 13"
questions:
  - q: "Why does the covariance matrix of the standardised count vector have rank k-1 rather than k?"
    a: "The counts $O_1,\\dots,O_k$ always sum to $n$, so knowing any $k-1$ of them determines the last one exactly. That linear constraint collapses one dimension out of the limiting normal distribution, so its covariance matrix is a rank-$(k-1)$ projection rather than a full-rank matrix. A quadratic form built from a normal vector with a rank-$(k-1)$ covariance projector is exactly what produces $k-1$ degrees of freedom in the chi-square limit."
  - q: "You test whether exam scores follow a Poisson distribution, grouping them into 6 score bands and estimating the Poisson rate from the sample. How many degrees of freedom does the test have?"
    a: "Start from the number of categories, 6, subtract 1 for the constraint that the counts sum to $n$, and subtract 1 more for each parameter estimated from the data. One parameter, the Poisson rate, was estimated, so the degrees of freedom is $6 - 1 - 1 = 4$."
  - q: "A study samples 50 patients from each of three hospitals and records which of two outcomes each patient had. Is this a test of independence or a test of homogeneity, and does the arithmetic differ from a test of independence?"
    a: "It is a test of homogeneity, because the sample sizes for the three hospitals were fixed by the design rather than arising from one pool of patients cross-classified afterward. The chi-square arithmetic, expected counts from $R_iC_j/n$ and the same summed statistic, is identical to a test of independence. Only the sampling story, and therefore the hypothesis being tested, changes: homogeneity asks whether three populations share the same distribution across outcomes, rather than whether two labels on one population are related."
  - q: "Why does a Pearson residual larger than about 2 in absolute value flag a cell worth a closer look?"
    a: "The Pearson residual $(O_i - E_i)/\\sqrt{E_i}$ is the same standardised gap that gets squared and summed to build the chi-square statistic, and under the null hypothesis it behaves roughly like a standard normal variable. A value beyond about 2 is the kind of deviation a standard normal produces only about 5% of the time, so a residual that large points to the specific cell driving the overall statistic rather than a diffuse disagreement spread evenly across the table."
---

The school tier gave you a rule: measure the gap between observed and
expected counts, square it, divide by the expected count, add the results,
and compare the total to a chi-square distribution. Neither the shape of
that recipe nor the reason it lands on a chi-square distribution was
explained. This tier does both, by treating a table of counts as a random
vector rather than a list of numbers you happen to have collected.

## What you already know

- A random variable's sum of squares of independent standard normal terms,
  $\sum_{j=1}^{m} Z_j^2$, has a chi-square distribution with $m$ degrees of
  freedom.
- The central limit theorem extends to random vectors: a standardised sum of
  i.i.d. random vectors converges in distribution to a multivariate normal.
- $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$ and
  $\operatorname{Cov}(aX, bY) = ab\operatorname{Cov}(X,Y)$.
- A maximum likelihood estimator is found by maximising $\ell(\theta \mid x)$
  over $\theta$.
- Two events $A$ and $B$ are independent when $P(A \cap B) = P(A)P(B)$.

## The multinomial model

A **multinomial experiment** repeats $n$ independent trials, each landing in
exactly one of $k$ categories, with category $i$ having probability $p_i$ and
$\sum_{i=1}^{k} p_i = 1$. Write $O_i$ for the number of trials landing in
category $i$. Each $O_i$ alone is binomial with parameters $n$ and $p_i$, so

$$\mathbb{E}[O_i] = np_i, \qquad \operatorname{Var}(O_i) = np_i(1-p_i)$$

and any two counts move against each other, because a trial that lands in
category $i$ cannot also land in category $j$:

$$\operatorname{Cov}(O_i, O_j) = -np_ip_j, \qquad i \neq j$$

## Why Pearson's statistic is asymptotically chi-square

Fix $k$ and let $n \to \infty$. By the multivariate central limit theorem,

$$\frac{O - np}{\sqrt n} \xrightarrow{d} N(0, \Sigma), \qquad
\Sigma = \operatorname{diag}(p) - pp^\top$$

Standardise each coordinate by its own standard deviation under the null
hypothesis, forming $Y_i = (O_i - np_i)/\sqrt{np_i}$. Writing
$\sqrt p = (\sqrt{p_1},\dots,\sqrt{p_k})^\top$, a unit vector because the
$p_i$ sum to 1, the standardised vector converges to

$$Y \xrightarrow{d} N(0, M), \qquad M = I - \sqrt p \sqrt p^\top$$

The matrix $M$ is a projection: $M^2 = M$, because $\sqrt p^\top \sqrt p = 1$
makes the cross terms collapse. A projection's rank equals its trace, and
$\operatorname{tr}(M) = k - \operatorname{tr}(\sqrt p \sqrt p^\top) = k - 1$.
Pearson's statistic is exactly the squared length of this vector,

$$X^2 = \sum_{i=1}^{k} \frac{(O_i - np_i)^2}{np_i} = \lVert Y \rVert^2$$

and the squared length of a normal vector whose covariance is a rank-$m$
projection has a chi-square distribution with $m$ degrees of freedom. With
$M$ of rank $k-1$, that gives $X^2 \xrightarrow{d} \chi^2_{k-1}$. Nothing in
this argument used a specific distribution for individual observations; it
used only that counts are a sum of many independent category indicators.

## Degrees of freedom: categories minus one minus parameters estimated

The $k-1$ above assumed every $p_i$ was stated in advance. When the null
hypothesis names a family of distributions rather than one distribution, and
$m$ parameters of that family are estimated from the same data used to build
the table, each estimated parameter removes one further degree of freedom:

$$df = k - 1 - m$$

Suppose you want to check whether the number of typos per page in a
manuscript follows a Poisson distribution, without knowing the rate $\lambda$
in advance. You estimate $\hat\lambda = \bar x$ from the data, group the page
counts into $k = 5$ categories (0, 1, 2, 3, or 4-or-more typos), and compute
expected counts using $\hat\lambda$ in place of $\lambda$. One parameter was
estimated, so the test runs on $\chi^2_{5-1-1} = \chi^2_3$ rather than
$\chi^2_4$. This formula holds when the parameter is estimated by maximum
likelihood on the grouped, categorical counts themselves; estimating it from
the raw, ungrouped data before grouping can shift the limiting distribution,
a subtlety the postgraduate tier returns to.

## Tests of independence and homogeneity

Two different sampling designs produce a table that looks identical on the
page, and it matters which one you have.

In a **test of independence**, you draw one sample and record two categorical
labels on each unit, such as stream and gender on the same 180 students. Only
the grand total $n$ is fixed by the design; both sets of margins, row and
column, are random. The null hypothesis is that the two labels are
independent.

In a **test of homogeneity**, you draw a separate sample from each of several
populations, such as 50 patients from each of three hospitals, and record one
categorical outcome on each unit. Here the row (or column) totals are fixed
by the sampling design, not random. The null hypothesis is that every
population shares the same distribution across the outcome categories.

The arithmetic is identical in both cases: expected counts from
$E_{ij} = R_iC_j/n$, degrees of freedom $(r-1)(c-1)$, and the same $X^2$
formula. What differs is the sampling model behind the table, which is why
the same computation supports two differently worded conclusions.

## Fisher's exact test for small tables

When one or more expected counts fall below about 5, the chi-square
approximation is unreliable regardless of how large $X^2$ comes out. For a
$2 \times 2$ table, **Fisher's exact test** sidesteps the approximation
entirely: conditioning on both sets of margins, the count in any one cell
follows a hypergeometric distribution, and the exact test sums hypergeometric
probabilities over every table at least as extreme as the one observed,
holding both margins fixed. It needs no large-sample argument and no
minimum-count rule, at the cost of being harder to compute by hand for larger
tables. The postgraduate tier derives why conditioning on the margins
produces exactly the hypergeometric distribution.

## Residuals from a chi-square test

A single statistic $X^2$ says whether a table disagrees with a hypothesis,
not which cell is responsible. The **Pearson residual**

$$r_i = \frac{O_i - E_i}{\sqrt{E_i}}$$

is the standardised gap for one category before it gets squared, and it
behaves approximately like a standard normal variable under the null
hypothesis. Scanning the residuals across a table after a significant $X^2$
points to the specific cells driving the result, rather than treating the
disagreement as spread evenly across every category.

## Assumptions and when they fail

- **Independent trials.** The multinomial model assumes each observation is
  independent of the others. Matched or repeated-measures data, such as the
  same patients assessed before and after treatment, breaks independence and
  needs a paired method such as McNemar's test rather than the chi-square
  test built here.
- **The right sampling design named correctly.** Treating a homogeneity
  design as a test of independence, or the reverse, does not change the
  arithmetic, but it changes what conclusion the p-value is entitled to
  support.
- **Expected counts large enough.** The asymptotic argument above needs $n$
  large relative to $k$ so that every $E_i$ is comfortably above the
  rule-of-thumb minimum of 5. Sparse tables, where many categories have small
  expected counts, need Fisher's exact test or a permutation-based
  alternative instead.
- **Degrees of freedom accounted for correctly.** Omitting the correction for
  estimated parameters inflates the degrees of freedom, which makes the test
  too conservative and understates how unusual the observed table really is.
- **Categories mutually exclusive and exhaustive.** An observation that could
  land in two boxes, or a real category left off the table, violates the
  multinomial model the whole derivation rests on.

## A worked example

The same stream-and-gender table from the school tier, checked with
`scipy.stats`, which also reports the residuals that identify the driving
cell.

```python
import numpy as np
from scipy.stats import chi2_contingency

table = np.array([[40, 20], [30, 35], [20, 35]])
chi2, p, dof, expected = chi2_contingency(table, correction=False)
residuals = (table - expected) / np.sqrt(expected)

print(f"chi2={chi2:.2f}, dof={dof}, p={p:.4f}")
print(residuals)
```

This reproduces $X^2 \approx 11.14$ on $dof = 2$. For 2 degrees of freedom,
the chi-square survival function has the closed form
$P(\chi^2_2 > x) = e^{-x/2}$, giving
$p = e^{-11.14/2} \approx 0.0038$. The residuals matrix shows the Science row
carrying the largest standardised gaps, around $\pm 1.8$, which is the cell
pattern doing most of the work in the overall statistic.

## Stepping up

This tier treated Pearson's statistic as a recipe justified by a limiting
argument, and treated Fisher's exact test and the choice between $X^2$ and
other measures of disagreement as separate tools rather than instances of
one theory. The postgraduate tier unifies them: it shows $X^2$ is the score
test for the multinomial model, introduces the likelihood ratio statistic
$G^2$ as its asymptotic twin, derives exactly why conditioning on a table's
margins produces the hypergeometric distribution behind Fisher's test, and
places the whole apparatus inside log-linear models, which extend this
chapter's two-way tables to any number of categorical variables at once.
