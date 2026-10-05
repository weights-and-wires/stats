---
title: The Bayesian account, with densities
subtitle: What changes when the parameter itself has a distribution?
notes: |
  The school tier updated beliefs over three candidate values with a table. Today we let the parameter take any value, turn the sum into an integral, and find the prior-and-data pairs where that integral never has to be computed at all.
---

# Introduction

From a table of candidates to a density over every value.

Note:
This section frames the session: a problem from work, what the audience brings with them, and the route through conjugate families, summaries, and the places the method breaks.

### A problem from work {#hook}

- A call centre wants $\theta$: the chance a customer rates a call satisfactory
- Past centres suggest $\theta$ is usually around 0.75
- This centre: 34 satisfactory out of 40 sampled calls
- The raw rate, 0.85, ignores everything you knew before

How do you combine 40 calls with years of experience, and say how sure you are?

Note:
Start with a question that sounds like a dashboard request. You have a small sample and a lot of background knowledge, and the sample proportion alone throws the background away. The Bayesian answer combines the two and returns a whole distribution for theta, from which you can read a best guess and a range. We'll solve this exact problem in the conjugate section. First, what the audience already has.

### What you already know {#already-know book=s-what-you-already-know}

- Bayes' theorem for events: $P(A \mid B) = P(B \mid A)P(A)/P(B)$
- The likelihood of an i.i.d. sample: $L(\theta \mid x) = \prod_{i} f(x_i \mid \theta)$
- Beta, gamma, and normal densities, with their means and variances
- Linearity of expectation, and $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$
- From the school tier: posterior = likelihood × prior, rescaled

Note:
Check these off quickly. Bayes' theorem and the likelihood are the two ingredients. The named densities matter because the trick of this tier is recognising a posterior as one of them. The school tier's table is the same idea with a sum; we're replacing the sum by an integral. Next, the roadmap.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["Bayes for a density"] --> B["Conjugate families"]
  B --> C["Point and interval summaries"]
  C --> D["How much the prior matters"]
  D --> E["Summary"]
```

Note:
Four content sections. We restate Bayes' theorem for a continuous parameter. We find three pairs where the update is arithmetic. We decide which single number to report and what a credible interval promises. Then we ask how much the prior matters, and where the whole machinery fails. The chapter's question stays the same as the school tier: what changes when the parameter itself has a distribution?

# Bayes' theorem for a density

The sum over candidates becomes an integral.

Note:
This short section restates Bayes' theorem for a parameter that can take any value, and introduces the habit that makes the rest of the session work: ignoring the normalising constant.

### From three candidates to every value {#continuous video=continuous book=s-bayes-theorem-for-a-continuous-parameter}

- The school tier allowed $\theta \in \{0.3, 0.5, 0.7\}$
- Real parameters live in $[0,1]$, $\mathbb{R}$, or $(0,\infty)$
- Replace the list of prior probabilities by a **prior density** $\pi(\theta)$
- Replace the sum in the denominator by an integral

> [!QUESTION] Is this a different rule, or the same one?
> The same rule. Only the bookkeeping changes from a table to a function.

Note:
Make the continuity explicit. The table had three rows; a density has a row for every value of theta. Nothing about the logic of multiply and rescale changes. Next, the formula.

### The posterior density {#posterior-density video=posterior-density book=s-bayes-theorem-for-a-continuous-parameter}

$$\pi(\theta \mid x) = \frac{L(\theta \mid x)\,\pi(\theta)}{m(x)}, \qquad m(x) = \int_\Theta L(\theta \mid x)\,\pi(\theta)\,d\theta$$

$$\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)$$

- $m(x)$, the **marginal likelihood**, doesn't depend on $\theta$
- Find the posterior by recognising the right side as a named kernel

> [!QUESTION] Do I ever need $m(x)$?
> Yes, for prediction and model comparison. For the posterior's shape, no.

Note:
The first line is Bayes' theorem with an integral in place of the sum. The second line is how everyone uses it: drop m of x, because it's constant in theta, and read the posterior off the shape of likelihood times prior. If the shape is a beta kernel, the posterior is a beta, and the constant takes care of itself. The marginal likelihood comes back when you predict the next observation. Next, the pairs where this recognition always works.

# Conjugate families

Three pairs where the update is arithmetic on parameters.

Note:
Conjugacy is what makes Bayesian updating practical by hand. This section derives the beta-binomial pair, solves the call-centre problem, and then states the normal-normal and gamma-Poisson pairs, finishing with a hospital league table.

## Beta-binomial

### Conjugacy, and the beta-binomial pair {#beta-binomial video=beta-binomial book=s-conjugate-families}

A prior is **conjugate** to a likelihood when the posterior is in the prior's family.

With $\theta \sim \text{Beta}(a,b)$ and $X \mid \theta \sim \text{Binomial}(n,\theta)$:

$$\pi(\theta \mid x) \propto \theta^x(1-\theta)^{n-x} \cdot \theta^{a-1}(1-\theta)^{b-1} = \theta^{a+x-1}(1-\theta)^{b+n-x-1}$$

$$\theta \mid x \sim \text{Beta}(a+x,\ b+n-x)$$

Note:
Do the derivation live; it's one line. Multiply the binomial likelihood, dropping the binomial coefficient, by the beta density, dropping its constant. Add exponents. What's left is a beta kernel with parameters a plus x and b plus n minus x. No integral was computed. Next, what a and b mean.

### The prior as pseudo-counts {#pseudo-counts book=s-conjugate-families}

- $a$ acts like prior successes; $b$ like prior failures
- The update adds observed successes $x$ to $a$ and failures $n-x$ to $b$
- $a + b$ is the prior's **effective sample size**
- Prior mean $a/(a+b)$; posterior mean $(a+x)/(a+b+n)$

> [!QUESTION] How do I choose $a$ and $b$ at work?
> Match a mean and a strength: mean 0.75 worth 20 calls gives $\text{Beta}(15, 5)$.

Note:
This reading is the most useful idea in the tier for practitioners. A beta prior is equivalent to having seen a+b earlier trials, a of them successes. That makes the prior easy to elicit: ask an expert for a typical value and how many observations their experience is worth. It also makes the prior easy to criticise: a prior worth 1,000 calls will swamp a sample of 40. Next, the worked example.

### Worked example: the call centre {#call-centre video=worked-example book=s-a-worked-example}

Prior $\text{Beta}(15,5)$, data 34 of 40: posterior $\text{Beta}(49, 11)$.

```mermaid
xychart-beta
  title "Beta(15, 5) prior and Beta(49, 11) posterior"
  x-axis "θ" [0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95]
  y-axis "Density" 0 --> 8.5
  line [0.55, 1.17, 2.1, 3.19, 4.05, 4.09, 3.02, 1.33, 0.18]
  line [0, 0.01, 0.09, 0.67, 2.96, 7.03, 7.27, 1.96, 0.03]
```

The taller, narrower curve is the posterior.

Note:
Apply the update: 15 plus 34 is 49, and 5 plus 6 is 11. The picture shows the prior, wide and centred near 0.75, and the posterior, taller and shifted right toward the data. Stress the narrowing: 40 calls added to 20 pseudo-calls give a much tighter belief. Next, the numbers we report.

### Reading the call-centre posterior {#call-centre-numbers book=s-a-worked-example}

$$\mathbb{E}[\theta \mid x] = \frac{49}{60} \approx 0.817 = \tfrac{20}{60}(0.75) + \tfrac{40}{60}(0.85)$$

- 95% equal-tailed credible interval: about $(0.71, 0.90)$
- Posterior mean sits between the prior mean 0.75 and the sample rate 0.85
- The data get weight $40/60$ because 40 calls outweigh 20 pseudo-calls

> [!QUESTION] Is shrinking 0.85 to 0.817 honest, or are we fudging the data?
> It's the stated prior doing its job. Report it, and show the result under a weaker prior too.

Note:
The posterior mean is a weighted average, and the weights are sample sizes: 20 for the prior, 40 for the data. So the answer moves two thirds of the way from 0.75 toward 0.85. The credible interval comes from the beta quantiles, which a single scipy call returns. Expect the fudging objection; the answer is transparency and a sensitivity check. Next, try it yourself.

### Try it: watch the posterior move {#demo book=s-point-estimates-from-the-posterior}

```demo
{ "id": "bayes-updater", "caption": "Feed binomial data to a beta prior and watch the posterior distribution sharpen and shift with each added observation." }
```

Try a strong prior, then a weak one, with the same data.

Note:
Hand the controls to the audience if you can. Start with a strong prior and add data one observation at a time; the posterior barely moves at first. Repeat with a weak prior; it follows the data almost immediately. This is the pseudo-count story made visible. Next, the other two conjugate pairs.

## Normal-normal and gamma-Poisson

### Normal-normal, known variance {#normal-normal video=normal-normal book=s-conjugate-families}

$\theta \sim N(\mu_0,\tau_0^2)$ and $\bar X \mid \theta \sim N(\theta,\sigma^2/n)$ give $\theta \mid \bar x \sim N(\mu_n, \tau_n^2)$:

$$\mu_n = \frac{\mu_0/\tau_0^2 + n\bar x/\sigma^2}{1/\tau_0^2 + n/\sigma^2}, \qquad \frac{1}{\tau_n^2} = \frac{1}{\tau_0^2} + \frac{n}{\sigma^2}$$

With $n_0 = \sigma^2/\tau_0^2$, the prior acts like $n_0$ earlier observations:

$$\mu_n = \frac{n_0\mu_0 + n\bar x}{n_0 + n}, \qquad \tau_n^2 = \frac{\sigma^2}{n_0+n}$$

Note:
The first line is the posterior; the derivation completes the square in the exponent. Precision, one over variance, is the currency: precisions add, and the posterior mean is a precision-weighted average of the prior mean and the sample mean. The second line says the same thing in pseudo-data language: a normal prior is worth n nought observations at mu nought, the counterpart of a plus b for the beta. Next, counts.

### Gamma-Poisson {#gamma-poisson video=gamma-poisson book=s-conjugate-families}

$\theta \sim \text{Gamma}(a,b)$ and $X_1,\dots,X_n \mid \theta$ i.i.d. $\text{Poisson}(\theta)$, with $s = \sum_i x_i$:

$$\pi(\theta \mid x) \propto \theta^s e^{-n\theta} \cdot \theta^{a-1}e^{-b\theta} = \theta^{a+s-1}e^{-(b+n)\theta}$$

- Posterior: $\text{Gamma}(a+s,\ b+n)$
- $a$ behaves like a prior total count, $b$ like a prior number of periods
- With exposure $e$ in place of $n$: $\text{Gamma}(a+y,\ b+e)$

Note:
Same move, third time. The Poisson likelihood contributes theta to the power s and e to the minus n theta; the gamma prior contributes matching terms. Add exponents and read off a gamma. The pseudo-data reading again: a is a prior count, b a prior number of observation periods. With an exposure such as patient-days, replace n by the exposure. Next, that exposure version at work.

### At work: ranking hospitals {#hospitals book=d-an-extended-example-ranking-hospitals-by-infection-rate}

Rate per 1,000 patient-days. Prior $\text{Gamma}(6,3)$; posterior $\text{Gamma}(6+y_i,\ 3+e_i)$.

| Hospital | $e_i$ | $y_i$ | Raw rate | Posterior mean |
|---|---|---|---|---|
| A | 0.8 | 0 | 0.00 | 1.58 |
| B | 2.5 | 9 | 3.60 | 2.73 |
| C | 6.0 | 10 | 1.67 | 1.78 |
| D | 12.0 | 36 | 3.00 | 2.80 |
| E | 20.0 | 38 | 1.90 | 1.91 |

Note:
Each hospital's posterior mean is a weighted average of its raw rate and 2.0, with weight e over 3 plus e on its own data. Read the table in two passes: first the raw rate column, where B looks worst; then the posterior column, where D does. Stated as a probability, D's true rate exceeds 2.5 with probability 0.75, against 0.60 for B. Next, what the shrinkage changed.

### What shrinkage changed in the league table {#hospitals-lessons book=d-an-extended-example-ranking-hospitals-by-infection-rate}

- **The ranking flips:** B's 3.6 rests on 2,500 patient-days; D's 3.0 rests on 12,000
- **A perfect record isn't proof:** zero infections at $e = 0.8$ has marginal probability about 0.24
- **The prior's influence is visible:** weights $w_i = e_i/(3+e_i)$ run from 0.21 to 0.87

> [!QUESTION] Isn't penalising small hospitals unfair?
> Shrinkage doesn't penalise; it discounts noise. The top of a raw league table is disproportionately there by luck.

Note:
Three lessons. The worst raw rate came from the smallest sample, and shrinkage pulls it almost halfway back. Hospital A's zero is unremarkable for so little exposure, so its posterior mean stays at 1.58, not zero. And the weights make the prior's role auditable hospital by hospital. This is the same shrinkage idea that the postgraduate tier turns into the James-Stein estimator. Next, choosing one number from a posterior.

# Point and interval summaries

A posterior is a distribution; a report needs a number and a range.

Note:
This section decides which single number to report, proves why the posterior mean is the answer under squared error, and compares the credible interval with last chapter's confidence interval, including a coverage check.

### Which single number? It depends on the loss {#three-summaries video=three-summaries book=s-point-estimates-from-the-posterior}

```mermaid
flowchart LR
  L["What does a miss cost?"] --> S["Squared error"] --> M["Posterior mean"]
  L --> A["Absolute error"] --> D["Posterior median"]
  L --> Z["0-1 loss, narrow window"] --> O["Posterior mode"]
  L --> K["Asymmetric costs k₁, k₂"] --> Q["Quantile k₁/(k₁+k₂)"]
```

Call centre, $\text{Beta}(49,11)$: mean 0.817, median 0.820, mode 0.828.

Note:
The posterior doesn't choose a number for you; the cost of being wrong does. Squared error gives the mean, absolute error the median, and zero-one loss in the limit of a narrow window gives the mode. For a symmetric posterior they coincide. The call-centre posterior is skewed left, so the three differ slightly, with the mean pulled furthest into the tail. The asymmetric case is the practical one, as the next slides show.

### Why squared error gives the mean {#posterior-mean video=posterior-mean book=s-point-estimates-from-the-posterior}

For any constant $c$:

$$\mathbb{E}[(\theta - c)^2 \mid x] = \operatorname{Var}(\theta \mid x) + (\mathbb{E}[\theta \mid x] - c)^2$$

- The variance term doesn't involve $c$
- The second term is zero exactly at $c = \mathbb{E}[\theta \mid x]$
- So the posterior mean minimises posterior expected squared error

Note:
This is the bias-variance split applied to the posterior. Add and subtract the posterior mean inside the square; the cross term vanishes. What remains is a variance you can't change and a squared distance you can make zero. The median proof differentiates the expected absolute error and finds the point where the posterior distribution function equals one half. Next, the asymmetric version.

### When over and under cost differently {#asymmetric book=d-proving-which-loss-each-summary-minimises}

Under-estimate costs $k_1$ per unit; over-estimate costs $k_2$. The Bayes estimate solves:

$$F(c \mid x) = \frac{k_1}{k_1 + k_2}$$

- A pharmacy losing 3 times more from running out than from over-ordering
- Stocks to the 75% posterior quantile of demand, not the mean
- The median is the symmetric case, $k_1 = k_2$

> [!QUESTION] When would I report the median rather than the mean?
> When the posterior is skewed or heavy-tailed: one extreme value moves the mean far more.

Note:
This is the slide that convinces practitioners decision theory matters. The derivative of expected loss is k2 times F of c minus k1 times one minus F of c; set it to zero and you get a quantile. Stocking to the mean of demand is wrong whenever running out costs more than surplus. Next, intervals.

### Credible intervals and confidence intervals {#credible-vs-confidence video=credible-vs-confidence book=s-credible-intervals-against-confidence-intervals}

$$\text{Credible:}\quad P(L(x) \le \theta \le U(x) \mid x) = 1 - \alpha$$

$$\text{Confidence:}\quad P_\theta(L(X) \le \theta \le U(X)) = 1-\alpha \ \text{ for every fixed } \theta$$

- Credible: $\theta$ random, data fixed; a statement about this interval
- Confidence: data random, $\theta$ fixed; a statement about the procedure
- Outside special flat-prior cases, the two are numerically different

Note:
Put the two definitions side by side and point at what the probability is over. The credible interval conditions on the data you saw. The confidence interval averages over data you might have seen, for each fixed theta. They answer different questions, so it's no surprise that they usually give different numbers. Next, what happens if you ask a frequentist question of a credible interval.

### A frequentist check of a credible interval {#coverage book=d-computing-a-posterior-on-a-grid-and-checking-its-coverage}

Uniform prior, $n = 20$: how often does the 95% credible interval contain a fixed $\theta$?

```mermaid
xychart-beta
  title "Coverage of the 95% credible interval, n = 20"
  x-axis "True θ" [0.5, 0.1, 0.05, 0.01]
  y-axis "Coverage" 0.7 --> 1
  bar [0.959, 0.957, 0.925, 0.818]
```

Averaged over the uniform prior, coverage is exactly 0.95.

Note:
Hold theta fixed, repeat the experiment, and count. Near the middle, coverage is close to 95 percent. Near the boundary it falls badly, to 82 percent at theta equal to 0.01. Yet averaged over theta drawn from the prior, coverage is exactly 95 percent. A credible interval is calibrated on average over the prior; a confidence interval at every fixed theta. Next, how much the prior matters.

# How much the prior matters

Its influence, its limits, and the places the method breaks.

Note:
The last content section quantifies how fast the prior fades, introduces improper priors, and then breaks the method on purpose, with numbers, so the audience knows what to check.

## The prior fades

### Prior weight falls like $1/n$ {#prior-fades video=prior-fades book=s-how-much-the-prior-matters-as-n-grows}

$$\mu_n = \frac{n_0}{n_0 + n}\,\mu_0 + \frac{n}{n_0+n}\,\bar x$$

```mermaid
xychart-beta
  title "Prior weight when n₀ = 4"
  x-axis "Sample size n" [0, 1, 2, 4, 8, 16, 32, 64]
  y-axis "Weight on μ₀" 0 --> 1
  line [1, 0.8, 0.667, 0.5, 0.333, 0.2, 0.111, 0.059]
```

Note:
This is the normal-normal posterior mean written with weights. With a prior worth four observations, the prior gets half the weight at n equal to 4 and about 6 percent at 64. The weight is order one over n, so the posterior mean tends to x bar whatever mu nought was, and the posterior variance shrinks at rate one over n, matching the frequentist standard error. For small samples the prior earns its keep. Next, priors that aren't distributions at all.

### Improper priors {#improper video=improper book=s-improper-priors}

A prior is **improper** when $\int_\Theta \pi(\theta)\,d\theta$ diverges: $\pi(\theta) \propto 1$ on $\mathbb{R}$, or $\pi(\sigma) \propto 1/\sigma$.

- It can still give a **proper posterior**, if $m(x)$ is finite
- Normal-normal with $\pi(\theta) \propto 1$: posterior $N(\bar x, \sigma^2/n)$
- That matches the MLE's sampling distribution, for a location parameter only

> [!QUESTION] Is a flat prior the "no opinion" prior?
> No. Uniform on a defect rate says $P(\theta > 0.5) = 0.5$, and flat in $\theta$ isn't flat in log-odds.

Note:
Improper priors are common shorthand for "no strong opinion". They're legitimate as long as the posterior integrates, which has to be checked for each model. The flat prior on a normal mean reproduces the frequentist answer exactly, which is reassuring but special. And flatness isn't neutrality: a prior can't be flat in every parameterisation at once. Next, what breaks.

## What breaks

### Assumptions and when they fail {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Conjugacy is a convenience:** most likelihoods have none; then MCMC
- **Improper priors need checking:** propriety is a property of the pair
- **Conditional independence:** $\prod_i f(x_i \mid \theta)$ needs i.i.d. given $\theta$
- **The prior is a real input:** small samples need a sensitivity check
- **Credible intervals are conditional on the prior:** two analysts can differ

Note:
Five cautions from the tier. The first two are about mathematics: no closed form means numerical approximation, and an improper prior can give no posterior at all. The third is about the data: the product form needs conditional independence. The last two are about the prior's influence, which is real in small samples. The next two slides put numbers on these failures.

### A prior that fights the data {#prior-conflict book=d-four-failures-each-with-numbers}

$\sigma = 1$, $n = 4$, prior centred at 0 with scale 1, observed $\bar x = 5$: ten standard errors away.

| Prior | Posterior mean | 95% interval |
|---|---|---|
| $N(0, 1)$ | 4.00 | $(3.12, 4.88)$ |
| Cauchy$(0, 1)$ | 4.90 | $(3.91, 5.89)$ |

- The normal prior's interval excludes $\bar x$ itself
- The heavy-tailed prior yields when data conflict; with $\bar x = 1$ both give 0.80

Note:
A normal prior can't tell agreement from conflict, because its tails fall so fast that a value ten standard deviations out looks impossible. The conjugate posterior lands at 4, excludes the sample mean, and is narrower than either source even though they flatly disagree. A Cauchy prior with the same centre and scale yields to the data, and when data agree with it, it behaves almost the same. The Cauchy result comes from a grid computation, not a conjugate formula. Next, two more failures.

### Two more failures, with numbers {#more-failures book=d-four-failures-each-with-numbers}

- **Haldane's prior,** $\text{Beta}(0,0)$, with 0 successes in 10: $\int_0 \theta^{-1}\,d\theta$ diverges, so no posterior exists
- **Correlated responses,** $\rho = 0.1$, $n = 40$: $\operatorname{Var}(\bar X)$ is 4.9 times the i.i.d. value
- An i.i.d. posterior is then about $\sqrt{4.9} \approx 2.2$ times too narrow
- The data carry the information of about 8 independent responses

> [!WARNING]
> Bayesian updating is exact for the model you give it. It can't notice the model is wrong.

Note:
Haldane's prior gives a proper beta posterior for any count strictly between 0 and n, but not for zero successes, so whether an improper prior works depends on the data you happened to see. Clustered survey data are the everyday failure: forty responses from a few streets behave like eight, and the posterior is overconfident by a factor of about two. Next, the summary.

# Summary

What to keep, which formula for which data, and where this leads.

Note:
Four slides: the ideas, the conjugate formulas in one table, a decision guide, and the step up to decision theory and the next chapter.

### Key ideas {#key-ideas video=where-next}

- $\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)$; recognise the kernel
- Conjugate priors turn updating into adding pseudo-data to data
- The posterior mean is a weighted average of prior and data
- Which point estimate depends on the loss: mean, median, mode, quantile
- Credible intervals are conditional on the data and the prior
- The prior's weight falls like $1/n$; in small samples, check sensitivity

Note:
Read these as the arc of the session. One proportionality and a kernel do most of the work. Conjugacy is pseudo-data. Point estimates come from losses, and intervals from the posterior. The prior matters most when data are scarce, which is exactly when it's most useful and most dangerous. Next, the formulas.

### Conjugate pairs to remember {#formulas book=s-conjugate-families}

| Data model | Prior | Posterior |
|---|---|---|
| $\text{Binomial}(n,\theta)$ | $\text{Beta}(a,b)$ | $\text{Beta}(a+x,\ b+n-x)$ |
| $N(\theta,\sigma^2)$, $\sigma^2$ known | $N(\mu_0,\tau_0^2)$ | $N(\mu_n,\tau_n^2)$, precisions add |
| $\text{Poisson}(\theta)$, $n$ periods | $\text{Gamma}(a,b)$ | $\text{Gamma}(a+s,\ b+n)$ |

$$\mu_n = \frac{n_0\mu_0 + n\bar x}{n_0+n}, \qquad n_0 = \frac{\sigma^2}{\tau_0^2}$$

Note:
One table carries the tier's algebra. In each row, the posterior parameters are prior parameters plus a summary of the data. The normal row's mean is the pseudo-data average below the table. If you remember that each prior is worth some number of earlier observations, you can reconstruct every row. Next, which tool when.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  Q["What kind of data?"] --> B["Successes in n trials"] --> BB["Beta prior, beta posterior"]
  Q --> N["Normal mean, σ known"] --> NN["Normal prior, normal posterior"]
  Q --> P["Counts per period"] --> GP["Gamma prior, gamma posterior"]
  Q --> O["Anything else"] --> G["Grid with 1 to 3 parameters, else MCMC"]
```

Then choose the summary from the loss, and run a prior sensitivity check.

Note:
Use this as a checklist at work. Identify the data model; if it matches a conjugate pair, the update is arithmetic. If not, a grid works for one to three parameters, and beyond that the next tool is Markov chain Monte Carlo, which the research tier covers. Whatever route you take, pick the reported number from the cost of errors, and show how the answer moves under other priors.

### What's next {#whats-next video=where-next book=s-stepping-up}

- **Next tier:** the Bayes estimator as a minimiser of expected loss, in general
- Admissibility: when is an estimator never beaten?
- The Stein phenomenon: $\bar X$ is inadmissible for three or more means
- **Next chapter:** estimation answers "how much"; hypothesis tests ask "is anything there at all?"

> [!QUESTION] Do Bayesians and frequentists ever agree?
> In large regular samples, yes: the postgraduate tier shows the intervals converge.

Note:
The postgraduate tier takes the loss-function idea from today and makes it the foundation: what does it mean for an estimator to be good, and why does shrinking toward a common value beat the sample mean in three or more dimensions? The hospital table was a preview. The next chapter changes the question from how big an effect is to whether there is one at all. Close by inviting questions.
