---
title: The standard families, rebuilt
subtitle: Every named distribution from the experiment that produces it
notes: |
  Welcome back. The school tier handed you the binomial, the Poisson, and the
  normal as formulas to accept. Today we rebuild each family from the random
  experiment behind it, add the families that tier had no room for, and
  connect them into one map. The goal is that you never need to memorise a
  pmf again, because you can rebuild it in two lines.
---

# Introduction

From formulas you memorise to formulas you can rebuild.

Note:
We start with why rebuilding matters, check the tools you bring from the
previous chapter, and lay out the map of families we will build today.

### Why rebuild the formulas? {#why-rebuild video=from-experiments book=s-what-you-already-know}

- **Sales:** how many calls until the first sale?
- **Quality control:** how many defects in a sample from a lot?
- **Help desk:** how long until the third call?
- Each answer is a named family: the law of one experiment

> [!QUESTION] Can't I look up the pmf when I need it?
> You can look up a formula, not which one applies. The experiment names the family; its assumptions say when it breaks.

Note:
Open with questions the audience has met at work. Each of them has a
standard answer, but the danger is reaching for the wrong family because
the formula looks familiar. If you know the experiment that generates a
family, you know when it applies, and, more usefully, when it does not.
That is the theme of the talk: each formula is a consequence of a story.
Next, the four tools from earlier chapters that do all the work.

### The tools you already have {#tools book=s-what-you-already-know}

- **Independence:** the joint pmf or density of $X_1,\dots,X_n$ factors into a product
- **Linearity:** $\mathbb{E}[aX+bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$, dependent or not
- **Variance of a sum:** $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$ for independent $X, Y$
- **MGFs:** $M_X(t) = \mathbb{E}[e^{tX}]$ determines the distribution, and the MGF of an independent sum is the product

> [!KEY] Linearity needs no independence. Variances and MGFs of sums do.

Note:
These four facts derive almost every result today, so make sure the room
is comfortable with them. Stress the asymmetry in the callout. Linearity of
expectation holds for any random variables, which is why some means survive
dependence. The variance rule and the MGF product rule both need
independence. We will see that distinction matter twice, for the binomial
and for the hypergeometric. Here is the map of where we are going.

### The map of families {#roadmap}

The route: Bernoulli trials, the Poisson limit, continuous families, then the links and where they break.

```mermaid
flowchart LR
  B[Bernoulli trial] --> Bin[Binomial]
  B --> G[Geometric]
  G --> NB[Negative binomial]
  Bin --> H["Hypergeometric: no replacement"]
  Bin --> P["Poisson: limit"]
  G --> E["Exponential: continuous wait"]
  E --> Ga[Gamma]
  U[Uniform] --> Be[Beta]
  N[Normal] --> N2[Sums of normals]
```

Note:
This is the roadmap. Everything on the left grows out of one yes-or-no
trial: count successes and you get the binomial, wait for a success and you
get the geometric, wait for several and you get the negative binomial.
Changing the sampling gives the hypergeometric, and taking a limit gives
the Poisson. Then we move to continuous time, where the waiting time is
exponential and sums of waits are gamma. We finish with how the families
connect and where each one breaks.

# Counting and waiting in Bernoulli trials

Note:
Everything in this section is built from a single yes-or-no trial. We
count successes first, then turn the question around and count trials.

## The binomial

### One trial, then a sum of trials {#bernoulli-binomial video=bernoulli-binomial book=s-bernoulli-trials-binomial-geometric-negative-binomial}

A **Bernoulli trial** $Y$ has $P(Y=1) = p$, $P(Y=0) = 1-p$, and $M_Y(t) = (1-p) + pe^t$.

Let $X = \sum_{i=1}^n Y_i$ for independent Bernoulli($p$) trials. Choosing which $k$ trials succeed gives

$$P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}, \qquad M_X(t) = \left[(1-p)+pe^t\right]^n$$

- $\mathbb{E}[X] = \sum_i \mathbb{E}[Y_i] = np$, by linearity alone
- $\operatorname{Var}(X) = \sum_i \operatorname{Var}(Y_i) = np(1-p)$, by independence

Note:
The Bernoulli MGF comes straight from the definition of expectation over
two outcomes. The binomial is the sum of n independent copies. The pmf is a
counting argument: each arrangement of k successes has the same
probability, and there are n choose k arrangements. Then read the two
moments carefully. The mean uses only linearity. The variance and the MGF
product both use independence. Keep that split in mind for the next slide.

### What each binomial result needs {#binomial-needs book=s-bernoulli-trials-binomial-geometric-negative-binomial}

| Result | Needs identical $p$ | Needs independence |
|---|---|---|
| $\mathbb{E}[X] = np$ | Yes | No |
| $\operatorname{Var}(X) = np(1-p)$ | Yes | Yes |
| pmf $\binom{n}{k}p^k(1-p)^{n-k}$ | Yes | Yes |

> [!QUESTION] If my trials are correlated, which numbers can I still trust?
> The mean. Positive correlation, such as a machine drifting through a run, inflates the variance above $np(1-p)$, and the pmf no longer applies.

Note:
This table is the practical payoff of the derivation. At work, trials are
rarely perfectly independent: survey respondents in the same household,
defects in the same production run. The mean np survives any dependence,
because linearity does not care. The variance and the pmf do not. If
defects cluster, you will see more extreme counts than the binomial
predicts. Next we keep the same trials and ask a different question.

## The geometric

### A new question: how long until the first success? {#geometric-question video=geometric-nb book=s-bernoulli-trials-binomial-geometric-negative-binomial}

- **Binomial:** fix the number of trials $n$; count the successes
- **Geometric:** fix the number of successes at 1; count the trials
- Same setup: independent trials, two outcomes, constant $p$

Examples:

- Sales calls until the first sale
- Items inspected until the first defective one
- Coin flips until the first head

Note:
Same trials, flipped question. With the binomial, the number of trials is
fixed and the number of successes is random. With the geometric, the number
of successes is fixed at one and the number of trials is random. Ask the
audience for examples from their own work; anything phrased as "how many
attempts until" fits. Let's derive the pmf.

### Deriving the geometric pmf {#geometric-pmf book=s-bernoulli-trials-binomial-geometric-negative-binomial}

Let $X$ be the trial on which the first success occurs. The event $X = k$ is one exact sequence:

```mermaid
flowchart LR
  F1["Trial 1: fail, 1 − p"] --> F2["… fail, 1 − p"] --> F3["Trial k − 1: fail, 1 − p"] --> S["Trial k: success, p"]
```

Independence turns "and" into multiplication:

$$P(X=k) = (1-p)^{k-1}p, \qquad k = 1, 2, \dots$$

Note:
There is only one way for the first success to land on trial k: every
earlier trial fails and trial k succeeds. No counting of arrangements is
needed, unlike the binomial. Multiply k minus one failure probabilities by
one success probability and you have the pmf. The support starts at one,
because we count the successful trial itself. Some books count failures
before the first success instead, which shifts everything by one, so check
the convention before you use software. Let's put numbers in.

### Worked example: the first sale {#geometric-example book=s-bernoulli-trials-binomial-geometric-negative-binomial}

Each call makes a sale with $p = 0.2$, independently. $X \sim \text{Geometric}(0.2)$.

First sale on the 4th call (F, F, F, S):

$$P(X=4) = (0.8)^3(0.2) = 0.512 \times 0.2 = 0.1024$$

First sale within 3 calls:

$$P(X \le 3) = 0.2 + 0.16 + 0.128 = 0.488$$

- Expected calls to the first sale: $\mathbb{E}[X] = 1/p = 5$

Note:
The salesperson needs three failures and then a success for the fourth-call
event, about a ten percent chance. For within three calls, add the first
three terms, or use the complement: one minus zero point eight cubed, which
is also zero point four eight eight. The expected wait of one over p is the
most intuitive formula in the chapter: a one-in-five chance means five
calls on average. Next, the shape and the moments.

### Shape and moments of the geometric {#geometric-shape book=s-bernoulli-trials-binomial-geometric-negative-binomial}

```mermaid
xychart-beta
  title "Geometric with p = 0.3"
  x-axis "Trial of first success k" [1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "P(X = k)" 0 --> 0.35
  bar [0.300, 0.210, 0.147, 0.103, 0.072, 0.050, 0.035, 0.025]
```

$$\mathbb{E}[X] = \frac1p, \qquad \operatorname{Var}(X) = \frac{1-p}{p^2}$$

> [!QUESTION] Does a long run of failures make success "due"?
> No. The geometric is memoryless: $P(X > s+t \mid X > s) = (1-p)^t = P(X > t)$.

Note:
Each bar is the previous one times one minus p, so the pmf decays
geometrically, which gives the family its name. The most likely value is
always one. The mean follows from summing the geometric series, and the
variance from differentiating it twice. The question on the slide is the
gambler's fallacy. Ten tails in a row do not make a head more likely: the
geometric is memoryless, and it is the only distribution on the positive
integers with that property. Next, waiting for more than one success.

## The negative binomial

### Waiting for the r-th success {#nb-story video=geometric-nb book=s-bernoulli-trials-binomial-geometric-negative-binomial}

After each success, the remaining trials are a fresh copy of the same experiment.

```mermaid
flowchart LR
  S0[Start] -->|"Y₁ ~ Geometric"| S1[1st success]
  S1 -->|"Y₂ ~ Geometric"| S2[2nd success]
  S2 -->|"…"| Sr["r-th success"]
```

So $X = Y_1 + \dots + Y_r$, a sum of $r$ independent geometrics:

$$\mathbb{E}[X] = \frac{r}{p}, \qquad \operatorname{Var}(X) = \frac{r(1-p)}{p^2}$$

Note:
Generalise the question: how many trials until the r-th success? The trick
is to split the wait into r gaps. Because trials are independent, the wait
after each success starts afresh, so each gap is a geometric and the gaps
are independent. The mean and variance then follow with no new work: add r
copies of the geometric's mean and, by independence, r copies of its
variance. The pmf takes one more step.

### Deriving the negative binomial pmf {#nb-pmf book=s-bernoulli-trials-binomial-geometric-negative-binomial}

$X = k$ needs two things:

- Trial $k$ is a success: probability $p$
- Exactly $r-1$ successes among the first $k-1$ trials: a binomial event, $\binom{k-1}{r-1}p^{r-1}(1-p)^{k-r}$

$$P(X=k) = \binom{k-1}{r-1}p^r(1-p)^{k-r}, \qquad k = r, r+1, \dots$$

> [!TIP] Setting $r = 1$ gives back the geometric. The geometric is the negative binomial with $r = 1$.

Note:
The last trial must be the r-th success, which has probability p. Before
it, the first k minus one trials must hold exactly r minus one successes in
any order, and that is a binomial probability. Multiply the two. Check the
support: you need at least r trials to see r successes. And confirm the
special case: with r equal to one the binomial coefficient is one and you
recover the geometric pmf. Now the numbers.

### Worked example: the third defective part {#nb-example book=s-bernoulli-trials-binomial-geometric-negative-binomial}

Defect rate $p = 0.1$. Inspect until the 3rd defective item: $X \sim \text{NB}(3, 0.1)$.

$$P(X=10) = \binom{9}{2}(0.1)^3(0.9)^7 = 36 \times 0.001 \times 0.4783 \approx 0.0172$$

- $\mathbb{E}[X] = 3/0.1 = 30$ items
- $\operatorname{Var}(X) = 3(0.9)/0.01 = 270$, so the standard deviation is $\sqrt{270} \approx 16.4$ items

> [!QUESTION] Why is the spread so large?
> Each of the three gaps has standard deviation $\sqrt{0.9}/0.1 \approx 9.5$. Rare events give long, variable waits.

Note:
The chance that the third defect turns up on exactly the tenth item is
under two percent, because ten is well short of the typical wait. On
average you inspect thirty items, but the standard deviation is about
sixteen, so waits of fifteen or fifty items are both ordinary. If you plan
inspection capacity from the mean alone, you will be surprised often. Next,
a table to tell these three families apart.

### Binomial, geometric, or negative binomial? {#compare-trials book=s-bernoulli-trials-binomial-geometric-negative-binomial}

| Family | What is fixed | What is random | Mean |
|---|---|---|---|
| Binomial($n, p$) | Trials $n$ | Successes | $np$ |
| Geometric($p$) | Successes $= 1$ | Trials | $1/p$ |
| NB($r, p$) | Successes $= r$ | Trials | $r/p$ |

> [!KEY] Ask one question: is the number of trials fixed, or the number of successes?

Note:
This is the most common point of confusion in this part of the course, so
leave the table up for a moment. All three families use the same
independent trials. They differ only in what you fix in advance and what
you let vary. If the plan says "test twenty items", it is binomial. If it
says "keep going until we find one", geometric. "Until we find three",
negative binomial. Next, what happens when the trials stop being
independent.

## Sampling without replacement

### The hypergeometric {#hypergeometric video=hypergeometric book=s-sampling-without-replacement-the-hypergeometric}

A lot of $N$ items holds $K$ successes. Draw $n$ without replacement; $X$ counts successes.

$$P(X=k) = \frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$$

- Favourable ways over total ways, nothing more
- A bag of 3 red and 2 blue, draw 2: $P(X=2) = 3/10 = 0.30$
- The binomial with $p = 0.6$ says $0.36$: wrong, because draw 2 no longer has $p = 0.6$

Note:
Acceptance sampling draws items from a finite lot and does not put them
back. Each draw changes the make-up of what is left, so the trials are
neither independent nor identically distributed, and the binomial is the
wrong model. The hypergeometric pmf is a direct count of favourable
selections over all selections. The small bag shows how large the error
can be when the lot is small. Next, the surprising part: the mean does not
change.

### Same mean, smaller variance {#hyper-moments book=s-sampling-without-replacement-the-hypergeometric}

- Each single draw, viewed alone, succeeds with probability $K/N$ by symmetry
- Linearity, which ignores dependence: $\mathbb{E}[X] = nK/N$

$$\operatorname{Var}(X) = n\frac{K}{N}\left(1-\frac{K}{N}\right)\frac{N-n}{N-1}$$

- Bag example: mean $1.2$ both ways; variance $0.36$ against the binomial's $0.48$

> [!QUESTION] Why does the variance shrink?
> Draws are negatively correlated: a success now makes one later less likely. As $n/N \to 0$ the correction tends to 1 and the binomial returns.

Note:
Here linearity pays off. Before you know any other draw, each draw has the
same chance K over N of being a success, so the expected count is n K over
N, the binomial mean, despite the dependence. The variance is where
dependence shows. The finite population correction, N minus n over N minus
one, is below one, so the hypergeometric is less variable. If you draw the
entire lot, the correction is zero, because there is no randomness left.
Now we leave fixed trials and push the binomial to a limit.

# The Poisson as a limit

Note:
The Poisson is not a separate invention. It is what the binomial becomes
when trials are many and successes are rare. This section proves it and
measures how good the approximation is.

### Deriving the Poisson from the binomial {#poisson-limit video=poisson-limit book=s-a-limit-of-binomials-the-poisson}

Let $n \to \infty$, $p \to 0$, with $np = \lambda$ fixed. Substitute $p = \lambda/n$:

$$P(X=k) = \frac{n!}{k!\,(n-k)!}\left(\frac{\lambda}{n}\right)^k\left(1-\frac{\lambda}{n}\right)^{n-k} \;\longrightarrow\; \frac{\lambda^k e^{-\lambda}}{k!}$$

- $n!/[(n-k)!\,n^k]$ is $k$ factors $(n-i)/n$, each tending to 1
- $(1-\lambda/n)^{n-k} \to e^{-\lambda}$, the limit that defines $e$
- Mean $np \to \lambda$; variance $np(1-p) \to \lambda$

$$M_X(t) = \sum_{k=0}^{\infty} e^{tk}\frac{\lambda^k e^{-\lambda}}{k!} = \exp\{\lambda(e^t-1)\}$$

Note:
Walk through the limit in three pieces. Group the n's with the factorial
ratio; that ratio is a product of k terms, each tending to one. The term
one minus lambda over n, to the n minus k, tends to e to the minus lambda,
the same limit you meet in continuous compounding. What survives is the
Poisson pmf. The mean and variance follow the same limit, and both equal
lambda because one minus p tends to one. The MGF confirms it in one line.
How large must n be?

### How good is the approximation? {#poisson-accuracy book=d-an-extended-example-with-code}

```mermaid
xychart-beta
  title "Binomial n = 20, p = 0.2 (bars) vs Poisson λ = 4 (line)"
  x-axis "k" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "Probability" 0 --> 0.25
  bar [0.012, 0.058, 0.137, 0.205, 0.218, 0.175, 0.109, 0.055, 0.022, 0.007, 0.002]
  line [0.018, 0.073, 0.147, 0.195, 0.195, 0.156, 0.104, 0.060, 0.030, 0.013, 0.005]
```

Total variation distance with $np = 4$: 0.056 at $p = 0.2$, 0.0051 at $p = 0.02$, 0.0005 at $p = 0.002$.

> [!QUESTION] So is a large $n$ enough?
> No. The error scales with $p$, not $1/n$. Coin tosses never become Poisson.

Note:
At n twenty and p zero point two the fit is visibly rough: the binomial is
narrower, because its variance is n p times one minus p, which is three
point two, not four. Hold n p at four and shrink p by ten, and the total
variation distance falls by about ten each time. So the rule of thumb is
about p, not n: the approximation is good when p is small and n p is
moderate. Next, continuous waiting times.

# Continuous families

Note:
We move from counting trials to measuring time and proportions. The
exponential is the continuous version of the geometric, the gamma is the
continuous negative binomial, and the beta lives on the unit interval.

## Waiting in continuous time

### The exponential has no memory {#exponential video=exponential book=s-continuous-families}

Density $f(x) = \lambda e^{-\lambda x}$ for $x \ge 0$, with $\mathbb{E}[X] = 1/\lambda$, $\operatorname{Var}(X) = 1/\lambda^2$, survival $P(X > x) = e^{-\lambda x}$.

$$P(X>s+t \mid X>s) = \frac{e^{-\lambda(s+t)}}{e^{-\lambda s}} = e^{-\lambda t} = P(X>t)$$

- With $\lambda = 0.5$, $s = 2$, $t = 1.5$: both sides equal $e^{-0.75} \approx 0.4724$

> [!QUESTION] Is that realistic for a machine?
> Only if it does not age. A brand-new and a year-old component are equally likely to fail in the next minute. Parts that wear out need a hazard that rises with age, such as the Weibull.

Note:
The proof is one line once you have the survival function: the ratio of
two exponentials is another exponential. The interpretation is the part to
stress. Memorylessness means a constant hazard: the risk of failing in the
next instant never changes with age. That fits radioactive decay and
random shocks; it does not fit brake pads. When someone fits an exponential
to lifetimes, ask whether the failure mechanism really ignores age. Next,
adding exponential waits.

### Gamma: the wait for the α-th event {#gamma video=gamma-beta book=s-continuous-families}

One Exponential($\lambda$) has $M(t) = \lambda/(\lambda-t)$ for $t < \lambda$. Add $\alpha$ independent copies:

$$M(t) = \left(\frac{\lambda}{\lambda-t}\right)^\alpha \;\Rightarrow\; \text{Gamma}(\alpha, \lambda), \quad \mathbb{E}[X] = \frac{\alpha}{\lambda}, \quad \operatorname{Var}(X) = \frac{\alpha}{\lambda^2}$$

```mermaid
xychart-beta
  title "Gamma densities, rate λ = 0.5: shape α = 1, 2, 3"
  x-axis "t" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "Density" 0 --> 0.5
  line [0.500, 0.303, 0.184, 0.112, 0.068, 0.041, 0.025, 0.015, 0.009, 0.006, 0.003]
  line [0.000, 0.152, 0.184, 0.167, 0.135, 0.103, 0.075, 0.053, 0.037, 0.025, 0.017]
  line [0.000, 0.038, 0.092, 0.126, 0.135, 0.128, 0.112, 0.092, 0.073, 0.056, 0.042]
```

Note:
This is the negative binomial argument in continuous time. The wait for
the alpha-th event is the sum of alpha independent exponential gaps, so its
MGF is the product of alpha copies, which identifies it as a gamma. The
mean and variance are alpha copies of the exponential's. The chart shows
the shapes: alpha one is the exponential itself, decaying from the start;
larger alpha pushes the peak right and makes it more symmetric. A help
desk taking twelve calls an hour waits, on average, fifteen minutes for the
third call.

### Beta: a family on the unit interval {#beta video=gamma-beta book=s-continuous-families}

$$f(x) = \frac{x^{\alpha-1}(1-x)^{\beta-1}}{B(\alpha,\beta)}, \qquad \mathbb{E}[X] = \frac{\alpha}{\alpha+\beta}, \qquad \operatorname{Var}(X) = \frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$$

```mermaid
xychart-beta
  title "Beta densities: (1, 1), (2, 5), (3, 3)"
  x-axis "x" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "Density" 0 --> 2.6
  line [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  line [0, 1.968, 2.458, 2.161, 1.555, 0.938, 0.461, 0.170, 0.038, 0.003, 0]
  line [0, 0.243, 0.768, 1.323, 1.728, 1.875, 1.728, 1.323, 0.768, 0.243, 0]
```

> [!QUESTION] Where does a beta show up at work?
> Anywhere you model a proportion: a conversion rate, a defect rate. It is the standard prior for a probability.

Note:
The beta lives on zero to one, which makes it the natural model for an
unknown proportion. The Beta function in the denominator exists only to
make the density integrate to one. The mean comes from a ratio of two Beta
functions and the recursion Gamma of alpha plus one equals alpha Gamma of
alpha. On the chart, shapes one and one give the flat uniform, two and five
lean left with mean two sevenths, and three and three are symmetric about
one half.

### Uniform and normal: two families by construction {#uniform-normal book=s-continuous-families}

**Uniform** on $[a,b]$: $f(x) = 1/(b-a)$, $\mathbb{E}[X] = (a+b)/2$, $\operatorname{Var}(X) = (b-a)^2/12$.

**Normal** with mean $\mu$ and variance $\sigma^2$:

$$f(x) = \frac{1}{\sqrt{2\pi}\,\sigma}\exp\left\{-\frac{(x-\mu)^2}{2\sigma^2}\right\}, \qquad M(t) = \exp\left\{\mu t + \frac{\sigma^2t^2}{2}\right\}$$

> [!QUESTION] Where does the $\sqrt{2\pi}$ come from?
> Square the integral $\int e^{-x^2/2}\,dx$ and switch to polar coordinates; it equals $\sqrt{2\pi}$.

Note:
These two are stated by construction rather than derived from a process.
The uniform's moments are direct integrals. The normal's mean and variance
are its parameters, and its MGF is the tool we need on the next section's
first slide. The square-root of two pi is a nice aside if someone asks:
squaring the Gaussian integral turns it into a double integral that polar
coordinates evaluate exactly. Now we connect the families.

# How the families relate, and when they fail

Note:
A catalogue of formulas is hard to remember. A map of how the families
connect is easy. This section draws that map, then lists where each
family's assumptions break.

### Five links between families {#family-links video=how-relate book=s-how-the-families-relate}

```mermaid
flowchart LR
  Bin[Binomial] -->|"n → ∞, np = λ"| P[Poisson]
  Ga["Gamma k/2, 1/2"] -->|"same law"| C["Chi-square, k df"]
  Be["Beta 1, 1"] -->|"same law"| U["Uniform 0, 1"]
  G[Geometric] -->|"continuous-time limit"| E[Exponential]
  N1[Normal] -->|"independent sum"| N2[Normal]
```

- Geometric and exponential: the only memoryless laws on their supports

Note:
Five links stitch the catalogue together. We derived the binomial to
Poisson limit. Chi-square with k degrees of freedom is exactly a gamma with
shape k over two and rate one half; take that as a fact to use, with the
proof in Wackerly section four point six and in this chapter's Going deeper section. Beta with
both shapes one is the uniform, by substitution. The geometric, rescaled
into continuous time, becomes the exponential. The last link, sums of
normals, needs its own slide.

### Independent normals add to a normal {#normal-sums video=normal-sums book=s-how-the-families-relate}

For independent $X \sim N(\mu_1,\sigma_1^2)$ and $Y \sim N(\mu_2,\sigma_2^2)$, independence factors the MGF:

$$M_{aX+bY}(t) = M_X(at)\,M_Y(bt) = \exp\left\{(a\mu_1+b\mu_2)t + \frac{(a^2\sigma_1^2+b^2\sigma_2^2)t^2}{2}\right\}$$

- That is the MGF of $N(a\mu_1+b\mu_2,\ a^2\sigma_1^2+b^2\sigma_2^2)$, and an MGF determines its law

> [!QUESTION] What if $X$ and $Y$ are dependent?
> The factoring step fails. The sum stays normal if $X$ and $Y$ are jointly normal, but dependent normals without joint normality need not sum to a normal.

Note:
The proof is three moves: independence factors the expectation, the
product of two normal MGFs is again a normal MGF, and uniqueness finishes
it. The question is the one a sharp audience always asks. Each variable
being normal on its own is not enough once they are dependent. Joint
normality is the condition, and the next chapter, on several variables at
once, makes it precise.

### Assumptions and how they break {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

| Family | Assumes | Breaks when | Instead |
|---|---|---|---|
| Binomial | Independence, constant $p$ | Big share of a lot | Hypergeometric |
| Poisson | Constant rate, independence | Events cluster | Negative binomial |
| Exponential | Constant hazard | Ageing parts | Weibull |

> [!QUESTION] My counts have variance above their mean. What now?
> Overdispersion. Claims with mean 0.5, variance 0.8: $P(X \ge 3)$ is 0.014 under Poisson, 0.040 under a negative binomial.

Note:
Every family is a set of assumptions, and the right column is what to
reach for when one fails. The overdispersion example is worth a minute
because it costs money. If insurance claim rates vary between policies,
counts are more spread out than Poisson, and a Poisson fit badly
underestimates how many policies have three or more claims. Letting the
rate itself follow a gamma gives the negative binomial, which matches both
mean and variance. Next, a numerical check of the chapter's claims.

### Worked example: check the claims numerically {#worked video=worked book=s-a-worked-example}

The following code checks the Poisson limit and memorylessness.

```python
import numpy as np
from scipy import stats

n, p, k = 200, 0.02, 3
print(stats.binom.pmf(k, n, p), stats.poisson.pmf(k, mu=n * p))  # 0.1963, 0.1954

lam, s, t = 0.5, 2.0, 1.5
lhs = stats.expon.sf(s + t, scale=1 / lam) / stats.expon.sf(s, scale=1 / lam)
print(lhs, stats.expon.sf(t, scale=1 / lam))  # both 0.4724
```

> [!WARNING] SciPy's `expon` takes `scale` $= 1/\lambda$, not the rate.

Note:
Two checks close the technical part. With n two hundred and p zero point
zero two, the binomial probability of exactly three is about zero point one
nine six three and the Poisson with mean four gives zero point one nine
five four, nearly identical. For the exponential with rate one half, the
conditional and unconditional survival probabilities agree at about zero
point four seven two four. Stress the warning: passing the rate as the
scale is the most common bug in this kind of code.

# Summary

Note:
Let's collect the families, the formulas, and a guide for choosing among
them, and then look at what the postgraduate tier and the next chapter add.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Each named family is the law of a named experiment
- Count successes in fixed trials: **binomial**; count trials to a fixed number of successes: **geometric**, **negative binomial**
- Sample without replacement: **hypergeometric**, with the same mean and a smaller variance
- Push a binomial to large $n$, small $p$: **Poisson**
- Wait in continuous time: **exponential**, and sums of waits are **gamma**
- Independent normals add to a normal

Note:
If the audience keeps one slide, it is this one. Every family came from a
story, and every story gave its formula through the same few tools:
independence, linearity, and moment generating functions. Point out the
parallels: geometric and exponential are the discrete and continuous
single waits; negative binomial and gamma are the discrete and continuous
sums of waits. Next, the formulas in one place.

### Formulas to remember: counts {#formulas book=s-bernoulli-trials-binomial-geometric-negative-binomial}

The following table collects the discrete families.

| Family | pmf | Mean; variance |
|---|---|---|
| Binomial | $\binom{n}{k}p^k(1-p)^{n-k}$ | $np;\ np(1-p)$ |
| Geometric | $(1-p)^{k-1}p$ | $1/p;\ (1-p)/p^2$ |
| Neg. binomial | $\binom{k-1}{r-1}p^r(1-p)^{k-r}$ | $r/p;\ r(1-p)/p^2$ |
| Hypergeometric | $\binom{K}{k}\binom{N-K}{n-k}/\binom{N}{n}$ | $nK/N;\ n\frac{K}{N}(1-\frac{K}{N})\frac{N-n}{N-1}$ |
| Poisson | $\lambda^k e^{-\lambda}/k!$ | $\lambda;\ \lambda$ |

Note:
This is the reference table for counts. You do not need to memorise it,
and that is the point of today: each row can be rebuilt from its story in
a couple of lines. The geometric row is the negative binomial row with r
equal to one. The hypergeometric row is the binomial row with p replaced
by K over N and the variance shrunk by the finite population correction.
The Poisson row is the binomial row in the limit. Next, the continuous
families.

### Formulas to remember: measurements {#formulas-continuous book=s-continuous-families}

The following table collects the continuous families.

| Family | Density | Mean; variance |
|---|---|---|
| Uniform$(a, b)$ | $1/(b-a)$ | $(a+b)/2;\ (b-a)^2/12$ |
| Exponential | $\lambda e^{-\lambda x}$ | $1/\lambda;\ 1/\lambda^2$ |
| Gamma | sum of $\alpha$ exponentials | $\alpha/\lambda;\ \alpha/\lambda^2$ |
| Beta | $x^{\alpha-1}(1-x)^{\beta-1}/B(\alpha,\beta)$ | $\frac{\alpha}{\alpha+\beta};\ \frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$ |
| Normal | $\frac{1}{\sqrt{2\pi}\sigma}e^{-(x-\mu)^2/2\sigma^2}$ | $\mu;\ \sigma^2$ |

Note:
The same parallels hold here. The exponential row is the gamma row with
alpha equal to one, in the same way that the geometric is the negative binomial with r
equal to one. The uniform is the beta with both shapes equal to one.
Seeing those collapses halves what there is to remember. Next, how to
choose among all of them.

### Which family when? {#which-family book=s-assumptions-and-when-they-fail}

```mermaid
flowchart TD
  Q{Count or measurement?} -->|Count| T{What is fixed?}
  T -->|"Trials n, with replacement"| Bin[Binomial]
  T -->|"Trials n, no replacement"| H[Hypergeometric]
  T -->|"Successes r"| NB["Geometric if r = 1, else negative binomial"]
  T -->|"A span, rate λ"| P[Poisson]
  Q -->|Measurement| M{What kind?}
  M -->|"Wait for events"| E["Exponential or gamma"]
  M -->|"Proportion in 0 to 1"| B[Beta]
  M -->|"Many small errors"| N[Normal]
```

Note:
Here is the decision in one picture. For counts, ask what is fixed: a
number of trials, a number of successes, or a span with a rate. For
measurements, ask what is being measured: a waiting time, a proportion, or
a quantity built from many small errors. After choosing, check the
assumptions table from earlier before trusting the answer.

### What comes next {#whats-next book=s-stepping-up}

- Each family needed its own argument: counting, a limit, a proof
- **Postgraduate tier:** binomial, Poisson, normal, gamma, and beta share one template, the exponential family
- **Next chapter:** every family here describes one variable alone; real questions involve several at once

> [!QUESTION] Does every family fit that template?
> No. The uniform refuses to, and the postgraduate tier shows what that refusal costs.

Note:
Two directions from here. Upward: the postgraduate tier shows that most of
today's families share one algebraic form, so their means and variances
come from differentiating a single function instead of separate
arguments. Outward: the next chapter, several variables at once, deals
with joint distributions, which we needed today to state the condition for
sums of dependent normals. Thank you; questions are welcome.
