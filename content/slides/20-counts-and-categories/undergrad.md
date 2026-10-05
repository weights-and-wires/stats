---
title: Counts and categories
subtitle: Why Pearson's statistic is chi-square, and what breaks it
notes: |
  The school tier handed you a recipe: square the gaps, divide by the
  expected counts, add, and compare with a chi-square table. Today we earn
  that recipe. By the end you will know why the sum lands on a chi-square
  curve, where each degree of freedom goes, and what to do when the recipe's
  assumptions fail.
---

# Introduction

A recipe that needs a reason.

Note:
We recall the recipe, list the two facts that explain it, and lay out the
route from the multinomial model to the tools for small and paired tables.

### A recipe without a reason {#recipe video=recipe book=s-what-you-already-know}

The school tier's recipe for a table of counts:

$$X^2 = \sum_{i=1}^{k} \frac{(O_i - E_i)^2}{E_i}$$

- Compare with $\chi^2_{k-1}$, or $\chi^2_{(r-1)(c-1)}$ for a two-way table
- It never said **why** this sum is chi-square
- Or why the degrees of freedom are what they are

> [!QUESTION] Why should I care, if the recipe works?
> Because you need to know when it stops working: small counts, estimated parameters, paired data.

Note:
Most analysts run this test from a library call and never ask why the
reference distribution is chi-square. That is fine until the data stray from
the textbook: a sparse table, a fitted distribution, the same customers
measured twice. Knowing the derivation tells you which of those break the
test. Two facts you already have carry the whole argument.

### What you already know {#already-know book=s-what-you-already-know}

- $\sum_{j=1}^{m} Z_j^2 \sim \chi^2_m$ for independent standard normal $Z_j$
- The central limit theorem holds for random vectors: standardised sums
  tend to a multivariate normal
- $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$ and
  $\operatorname{Cov}(aX, bY) = ab\operatorname{Cov}(X,Y)$
- Independent events: $P(A \cap B) = P(A)P(B)$

> [!KEY]
> Plan: show $X^2$ is a squared length of a vector that is close to normal.

Note:
The first fact defines the chi-square family as a sum of squared standard
normals. The second, from the large-samples chapter, says sums of
independent vectors become multivariate normal. Put them together and the
plan writes itself: show that Pearson's statistic is the squared length of
an approximately normal vector, and count its dimensions. Here is the route.

### Roadmap {#roadmap}

The chapter climbs from the model to the tools that patch its weak spots.

```mermaid
flowchart LR
  A["Multinomial model"] --> B["Limit: X² → χ²"]
  B --> C["Degrees of freedom"]
  C --> D["Designs and small tables"]
  D --> E["Reading the result"]
  E --> F["Summary"]
```

Note:
First the model: a table of counts as a random vector. Then the limit
theorem, which explains the chi-square shape and the minus one. Then each
estimated parameter's cost. Then the two sampling designs, Fisher's exact
test, and paired data. We finish with residuals and the full worked example.
Start with the model.

# The multinomial model

A table of counts is a random vector.

Note:
Everything in this chapter rests on one distribution. Once you have its
means and covariances, the limit theorem is a short step.

### The multinomial experiment {#multinomial video=multinomial book=s-the-multinomial-model}

- $n$ independent trials
- Each lands in exactly one of $k$ categories
- Category $i$ has probability $p_i$, with $\sum_i p_i = 1$
- $O_i$: number of trials in category $i$

```mermaid
flowchart LR
  T["One trial"] --> C1["Box 1, prob p₁"]
  T --> C2["Box 2, prob p₂"]
  T --> C3["Box k, prob pₖ"]
```

Note:
Each trial is one person, one roll, one transaction, landing in exactly one
box. Repeat that independently n times and count what lands where. The
vector of counts is multinomial. A die rolled 60 times is the example with
six equal boxes; the stream survey is six boxes formed from two labels. Now
the moments.

### Means, variances, covariances {#moments book=s-the-multinomial-model}

Each $O_i$ alone is binomial with parameters $n$ and $p_i$:

$$\mathbb{E}[O_i] = np_i, \qquad \operatorname{Var}(O_i) = np_i(1-p_i)$$

But the counts are not independent:

$$\operatorname{Cov}(O_i, O_j) = -np_ip_j, \qquad i \neq j$$

> [!QUESTION] Why is the covariance negative?
> A trial that lands in box i can't land in box j. One more in one box means one fewer somewhere else.

Note:
Looking at one box at a time, a trial either lands in it or not, so each
count is binomial. The catch is the shared total. If box one gets an extra
trial, some other box loses it. That forces negative covariance between
every pair. This dependence is the reason the degrees of freedom end up one
short of the number of boxes. Let's see its size.

### How strong is the pull? {#negative-covariance video=negative-covariance book=s-the-multinomial-model}

Sort $n = 60$ trials into $k = 3$ equally likely boxes.

| Quantity | Value |
|---|---|
| $\operatorname{Var}(O_1) = 60 \cdot \tfrac13 \cdot \tfrac23$ | 13.33 |
| $\operatorname{Cov}(O_1, O_2) = -60 \cdot \tfrac19$ | $-6.67$ |
| Correlation | $-0.5$ |

- The fixed total ties the counts together
- That one linear constraint will cost one degree of freedom

Note:
Simulate this and the scatter of the first count against the second tilts
downwards. A correlation of minus a half is not small. The point to
stress: the counts always add to n, so the vector of counts lives on a
hyperplane. Keep that picture; it is exactly where the minus one comes from.
Now the limit theorem.

# Why Pearson's statistic is chi-square

From the multivariate central limit theorem to $\chi^2_{k-1}$.

Note:
This is the heart of the chapter. Four steps: a normal limit, a
standardisation, a projection, and a squared length.

## The limit

### Step 1: a normal limit {#clt-limit video=standardise book=s-why-pearson-s-statistic-is-asymptotically-chi-square}

The counts are a sum of $n$ independent category indicators.

Fix $k$, let $n \to \infty$:

$$\frac{O - np}{\sqrt n} \xrightarrow{d} N(0, \Sigma), \qquad
\Sigma = \operatorname{diag}(p) - pp^\top$$

- $\Sigma$ collects the variances and covariances from the last section
- $\Sigma$ is singular: its rows sum to zero

Note:
Write each trial as an indicator vector with a single one in the box it
lands in. The count vector is the sum of n such independent vectors, so the
multivariate central limit theorem applies directly. The covariance matrix
is the one we computed: p i times one minus p i on the diagonal, minus p i
p j off it. Its rows sum to zero, which is the fixed total again.

### Step 2: standardise each count {#standardise video=standardise book=s-why-pearson-s-statistic-is-asymptotically-chi-square}

Divide by each count's null standard deviation scale $\sqrt{np_i}$:

$$Y_i = \frac{O_i - np_i}{\sqrt{np_i}}$$

With $\sqrt p = (\sqrt{p_1}, \dots, \sqrt{p_k})^\top$, a unit vector:

$$Y \xrightarrow{d} N(0, M), \qquad M = I - \sqrt p\, \sqrt p^\top$$

Note:
Dividing coordinate i by root n p i rescales the covariance: diag p becomes
the identity, and p p transpose becomes root p times root p transpose.
Stress that root p is a unit vector because the p i add to one. That single
fact turns M into something very special, as the next slide shows.

### Step 3: M is a projection {#projection book=s-why-pearson-s-statistic-is-asymptotically-chi-square}

$$M^2 = I - 2\sqrt p\sqrt p^\top + \sqrt p\,(\sqrt p^\top \sqrt p)\,\sqrt p^\top = M$$

$$\operatorname{rank}(M) = \operatorname{tr}(M) = k - \operatorname{tr}(\sqrt p\sqrt p^\top) = k - 1$$

- $M$ projects onto the hyperplane orthogonal to $\sqrt p$
- One direction is lost: the fixed total

> [!QUESTION] Why does the rank equal the trace?
> A projection's eigenvalues are 0 or 1, so its trace counts the ones.

Note:
Expand M squared; the middle factor root p transpose root p is one, so the
cross terms collapse and M squared equals M. A projection has eigenvalues
zero and one, so its rank is its trace, and the trace is k minus one. M
removes exactly one direction, root p, and that direction is the constraint
that the counts add to n.

### Step 4: a squared length {#squared-length video=squared-length book=s-why-pearson-s-statistic-is-asymptotically-chi-square}

$$X^2 = \sum_{i=1}^{k} \frac{(O_i - np_i)^2}{np_i} = \lVert Y \rVert^2$$

```mermaid
flowchart LR
  A["Y ≈ N(0, M)"] --> B["M: rank k − 1 projection"]
  B --> C["Y lives in k − 1 dimensions"]
  C --> D["‖Y‖² ≈ sum of k − 1 squared N(0,1)"]
  D --> E["X² → χ² with k − 1 df"]
```

Note:
Pearson's statistic is exactly the squared length of Y. A normal vector with
a rank k minus one projection as covariance is a standard normal living in a
k minus one dimensional subspace. Its squared length is a sum of k minus one
independent squared standard normals, which is chi-square with k minus one
degrees of freedom. The continuous mapping theorem carries the limit through
the squaring.

### What the argument used, and didn't {#what-it-used book=s-why-pearson-s-statistic-is-asymptotically-chi-square}

- **Used:** independent trials, each in exactly one box
- **Used:** $k$ fixed while $n$ grows
- **Not used:** a distribution for individual observations
- The rule "every $E_i \ge 5$" stands in for "$n$ large enough"

> [!QUESTION] Where did normality of the data come in?
> It didn't. Counts are sums of indicators; the central limit theorem does the rest.

> [!QUESTION] Does it cover the two-way table?
> Yes; the next subsection counts its degrees of freedom.

Note:
This slide is the payoff for the derivation. Every assumption you need to
check is on it. Independence of trials is the one that paired data break.
Fixed k with growing n is the one sparse tables break. And the minimum
expected count rule is a practical stand-in for the limit having kicked in.
Next, what happens when the null doesn't fully specify the p i.

## Degrees of freedom

### Each estimated parameter costs one {#estimated-parameters video=estimated-parameters book=s-degrees-of-freedom-categories-minus-one-minus-parameters-estimated}

When the null names a family and you estimate $m$ of its parameters from the
same counts:

$$df = k - 1 - m$$

- One for the fixed total
- One more per estimated parameter
- The two-way table: $rc - 1 - (r-1) - (c-1) = (r-1)(c-1)$

Note:
The k minus one assumed every p i was stated in advance. Often the null is
a family, such as Poisson, with an unknown parameter. Fitting it pulls the
expected counts towards the data, so the statistic is smaller than it would
otherwise be, and each fitted parameter removes one degree of freedom. The
independence test is this rule in disguise: estimating the row and column
margins uses r minus one plus c minus one parameters.

### Example: typos per page {#typos book=s-degrees-of-freedom-categories-minus-one-minus-parameters-estimated}

Is the number of typos per page Poisson? Rate unknown; estimate
$\hat\lambda$. Cells: 0, 1, 2, 3, 4 or more, so $k = 5$, $m = 1$.

```mermaid
xychart-beta
  title "Reference curves: χ² with 3 df (right) and 4 df (wrong)"
  x-axis "x" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
  y-axis "Density" 0 --> 0.25
  line [0, 0.242, 0.208, 0.154, 0.108, 0.073, 0.049, 0.032, 0.021, 0.013, 0.009, 0.005, 0.003, 0.002, 0.001]
  line [0, 0.152, 0.184, 0.167, 0.135, 0.103, 0.075, 0.053, 0.037, 0.025, 0.017, 0.011, 0.007, 0.005, 0.003]
```

Use $\chi^2_3$, 5% cutoff 7.81, not $\chi^2_4$, cutoff 9.49.

Note:
Five cells, one fixed total, one estimated rate: three degrees of freedom.
Using four shifts the curve right and raises the cutoff from 7.81 to 9.49,
so the test misses real departures from Poisson. That is the conservative
error the assumptions slide warns about. One subtlety deserves its own
question.

### Which estimator? {#which-estimator book=d-goodness-of-fit-with-an-estimated-rate-in-full}

The rule $df = k - 1 - m$ needs the parameter fitted by maximum likelihood
**on the grouped counts**.

- Common shortcut: $\hat\lambda = \bar x$ from the raw, ungrouped data
- That can shift the limiting distribution
- The postgraduate tier gives the exact result

> [!QUESTION] Does this change conclusions in practice?
> Rarely. For a Poisson fit to 200 days of machine breakdowns, the true p-value lies between 0.13 and 0.23, and the verdict holds either way. Near 0.05, check.

Note:
Most people estimate the Poisson rate from the raw mean and then group. That
is a different estimator from maximum likelihood on the grouped cells, and
the limit theorem we proved doesn't cover it exactly. The true reference
distribution sits between the two chi-square curves on the last slide. When
the p-value is far from 0.05 it rarely matters; near the boundary, check.
Next, the design that produced the table.

# Designs and small tables

Same arithmetic, different stories; and what to do when counts are small.

Note:
Two tables can look identical on the page and come from different designs.
Then we handle tables too small for the limit theorem, and data that break
independence.

## Two designs

### Independence or homogeneity? {#two-designs video=two-designs book=s-tests-of-independence-and-homogeneity}

The same table can come from two designs.

| | Independence | Homogeneity |
|---|---|---|
| Sampling | One sample, two labels each | One sample per population |
| Fixed by design | Grand total $n$ | Row totals |
| Example | Stream and gender, 180 students | 50 patients from each of 3 hospitals |
| Null | The labels are independent | Populations share one distribution |

Note:
In the stream survey, 180 students were drawn and both labels recorded, so
both margins are random. In the hospital study, the designer fixed 50
patients per hospital, so the row totals are not data. The null hypotheses
differ: two labels unrelated, versus three populations with the same outcome
distribution. Yet the arithmetic is identical. Why?

### Why the arithmetic agrees {#why-same book=d-two-sampling-designs-one-likelihood}

The multinomial likelihood factorises:

$$P(\text{table}) = P(R_1, \dots, R_r) \prod_{i=1}^{r} P(O_{i1}, \dots, O_{ic} \mid R_i)$$

- The second factor is the homogeneity likelihood
- The first involves only the row probabilities, free under both hypotheses
- It cancels in the likelihood ratio, so both designs give the same test

> [!QUESTION] So does the design matter at all?
> Yes, for the conclusion. It decides whether the p-value speaks about association or about populations.

Note:
Split each cell probability into the row probability times the conditional
column probability. The likelihood splits the same way. The row factor has
the same maximum under the null and the alternative, so it drops out. What
is left is the homogeneity likelihood ratio. So the fitted counts and the
statistic agree, but the sentence you write in the report must match the
design. Now, when the design breaks independence.

### Paired data break the model {#paired book=d-two-sampling-designs-one-likelihood}

100 patients, symptom before and after treatment.

| | After: yes | After: no |
|---|---|---|
| Before: yes | 40 | 15 |
| Before: no | 5 | 40 |

- Wrong: treat as two samples of 100, giving $X^2 = 2.0$, $p = 0.157$
- Right, McNemar: use only the 20 who changed
- $(15-5)^2/(15+5) = 5.0$ on 1 df, $p = 0.025$

Note:
The tempting analysis lines up 55 symptomatic before and 45 after as if they
were different people. They aren't; each patient appears twice. The 80 who
didn't change say nothing about change. Under the null, each of the 20
changers is equally likely to have moved either way, so 15 against 5 is the
evidence. Pairing removes patient-to-patient variation, which is why the
correct test is also the more powerful one here.

## Small tables

### Fisher's exact test {#fisher-exact video=fisher-exact book=s-fisher-s-exact-test-for-small-tables}

When expected counts fall below about 5, drop the approximation.

- For a $2 \times 2$ table, condition on **both** margins
- One cell then determines the table
- Under the null, that cell is **hypergeometric**
- Sum the probabilities of every table at least as extreme as the observed one

> [!QUESTION] Why not always use the exact test?
> For larger tables it is harder to compute by hand, and with large counts it agrees with $X^2$ anyway.

Note:
Fisher's idea is to avoid the large-sample argument completely. Hold the row
totals and column totals fixed. In a two-by-two table, once you know one
cell, the margins force the other three. Under the null, that cell's
distribution is exact and known: hypergeometric. No minimum count rule
applies. Let's compute one.

### A pilot study, by hand {#pilot book=d-fisher-s-exact-test-by-hand}

Treatment 4 of 5 recover; placebo 1 of 6. Let $A$ be treatment recoveries.

$$P(A = a) = \frac{\binom{5}{a}\binom{6}{5-a}}{\binom{11}{5}}, \qquad \binom{11}{5} = 462$$

```mermaid
xychart-beta
  title "Hypergeometric null for A"
  x-axis "a" [0, 1, 2, 3, 4, 5]
  y-axis "P(A = a)" 0 --> 0.45
  bar [0.013, 0.162, 0.433, 0.325, 0.065, 0.002]
```

Note:
Under the null, the 5 recoveries would have happened whatever the group, and
randomisation decides only which 5 of the 11 patients got the treatment.
The count of recoveries in the treatment group is then hypergeometric. The
numerators are 6, 75, 200, 150, 30, and 1, adding to 462. The observed
value, 4, sits in the right tail. How far?

### Exact against approximate {#fisher-vs-pearson book=d-fisher-s-exact-test-by-hand}

| Method | p-value |
|---|---|
| Fisher, one-sided, $P(A \ge 4) = 31/462$ | 0.067 |
| Fisher, two-sided, $a \in \{0, 4, 5\}$ | 0.080 |
| Pearson $X^2 = 4.41$ on 1 df | 0.036 |
| Pearson with Yates' correction | 0.136 |

Expected counts run from 2.27 to 3.27, all below 5.

> [!WARNING]
> Pearson claims evidence the exact calculation doesn't support.

Note:
This is the slide to remember when someone runs a chi-square test on a tiny
pilot. Pearson's approximation says significant at 5%. The exact answer
says not. Yates' correction overcorrects the other way, as it usually does.
With counts this small, report the exact test. Next, how to read a table
once a test has spoken.

# Reading the result

Residuals, the full worked example, and the assumptions checklist.

Note:
A single statistic says whether a table disagrees with the null. This
section shows how to find where, and lists what must hold for any of it to
be valid.

### Pearson residuals {#residuals video=residuals book=s-residuals-from-a-chi-square-test}

$$r_i = \frac{O_i - E_i}{\sqrt{E_i}}, \qquad X^2 = \sum_i r_i^2$$

- One cell's standardised gap, before squaring
- Under the null, roughly standard normal
- $|r_i| > 2$ flags a cell worth a closer look
- The die from the school tier: residuals from $-1.26$ to $1.58$; no face stands out

> [!QUESTION] Why 2 as the threshold?
> A standard normal goes beyond 2 only about 5% of the time.

Note:
After a significant result, the first question in any meeting is which cells
drove it. The residuals answer that. They are the coordinates of the vector
Y from the derivation, so each is roughly standard normal under the null.
For the die, which wasn't significant, no residual comes near 2, which is
consistent. Now the stream table.

### The stream table, checked {#worked-example video=worked-example book=s-a-worked-example}

```python
table = np.array([[40, 20], [30, 35], [20, 35]])
chi2, p, dof, expected = chi2_contingency(table, correction=False)
residuals = (table - expected) / np.sqrt(expected)
```

- $X^2 \approx 11.14$ on $dof = 2$
- For 2 df, $P(\chi^2_2 > x) = e^{-x/2}$
- $p = e^{-11.14/2} \approx 0.0038$

Note:
The library reproduces the school tier's hand calculation. With two degrees
of freedom the chi-square tail has a closed form, e to the minus x over 2,
so you can check the p-value on a phone calculator: e to the minus 5.57 is
about 0.0038. Pass correction equals False, or scipy applies Yates'
correction to two-by-two tables. Now the residuals.

### Where the disagreement lives {#stream-residuals book=s-a-worked-example}

The residuals for the stream table:

| Stream | Boys | Girls |
|---|---|---|
| Science | $+1.83$ | $-1.83$ |
| Commerce | $-0.44$ | $+0.44$ |
| Arts | $-1.43$ | $+1.43$ |

- Science carries the largest gaps, then Arts
- Commerce hardly contributes
- Squares add back to $X^2$: $2(1.83^2 + 0.44^2 + 1.43^2) \approx 11.14$

Note:
No single residual passes 2, yet the total is significant. That happens:
the disagreement is spread over a consistent pattern, boys towards Science,
girls towards Arts, rather than one wild cell. Report the pattern, not only
the p-value. Finally, the assumptions you must check before any of this is
valid.

### Assumptions, and when they fail {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

| Assumption | When it fails | Use instead |
|---|---|---|
| Independent trials | Paired or repeated measures | McNemar's test |
| Design named correctly | Wrong conclusion worded | Match the null to the design |
| Expected counts large | Sparse table | Fisher's exact or permutation test |
| df corrected | Estimated parameters ignored | $k - 1 - m$ |
| Boxes exclusive, exhaustive | A unit fits two boxes | Redefine categories |

Note:
Read this table as a checklist. Each row maps to a step in the derivation:
independence fed the central limit theorem, large counts let the limit kick
in, and the degrees of freedom came from counting constraints. Forgetting
the parameter correction makes the test too conservative. With that, let's
summarise.

# Summary

What to keep, and where it leads.

Note:
Key ideas, the formulas, a decision guide for choosing the test, and the
next chapter's question.

### Key ideas {#key-ideas}

- A table of counts is a multinomial random vector
- The fixed total makes the counts negatively correlated
- Standardised counts tend to a normal vector with a rank $k-1$ projection covariance
- $X^2$ is its squared length, so $X^2 \to \chi^2_{k-1}$
- Each estimated parameter costs one more degree of freedom
- Small or paired tables need exact or paired tests

Note:
The whole chapter is one chain of reasoning. Multinomial counts, a normal
limit, a projection that loses one dimension, a squared length. Everything
else, the degrees of freedom rules and the warnings, follows from which
links in that chain hold. Here are the formulas.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Multinomial moments | $np_i$, $np_i(1-p_i)$, $-np_ip_j$ |
| Pearson's statistic | $\sum_i (O_i - E_i)^2/E_i$ |
| Goodness of fit df | $k - 1 - m$ |
| Two-way table | $E_{ij} = R_iC_j/n$, df $(r-1)(c-1)$ |
| Pearson residual | $(O_i - E_i)/\sqrt{E_i}$ |
| Fisher, $2 \times 2$ | $\binom{R_1}{a}\binom{R_2}{C_1 - a} / \binom{n}{C_1}$ |

Note:
Six lines cover the chapter. The Fisher line is the general form of the
pilot-study formula: row totals R one and R two, first column total C one.
Keep the residual formula close; it is what turns a verdict into an
explanation. Now a guide to choosing.

### Which tool when {#which-tool}

Start from the design, then check the counts.

```mermaid
flowchart TD
  A["Table of counts"] --> B{"Same units measured twice?"}
  B -->|Yes| C["McNemar's test"]
  B -->|No| D{"Every expected count ≥ 5?"}
  D -->|No, 2 × 2| E["Fisher's exact test"]
  D -->|Yes| F["Pearson X², df = k − 1 − m or (r − 1)(c − 1)"]
  F --> G["Read the residuals"]
```

Note:
Ask first whether the units are paired; if so, the multinomial model is the
wrong model. Then check the expected counts. Small two-by-two tables go to
Fisher. Otherwise Pearson, with the degrees of freedom adjusted for any
fitted parameters, followed by the residuals. One last slide.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Postgraduate tier: $X^2$ is the score test; $G^2$ is its likelihood ratio twin
- Log-linear models extend two-way tables to many variables
- **Next chapter:** every test so far has been one test
- Running many tests at once breaks the guarantee each one gives alone

> [!QUESTION] I tested residuals in every cell. Is that many tests?
> Yes. Scanning many residuals against 2 invites false alarms, which is the next chapter's problem.

Note:
The postgraduate tier shows this chapter's tools are one theory: score
test, likelihood ratio, and conditioning. The next chapter takes up a
problem we brushed against with residuals: look at enough cells and
something will cross 2 by chance. Thank the room and open for questions.
