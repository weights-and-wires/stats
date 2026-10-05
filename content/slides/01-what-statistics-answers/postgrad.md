---
title: What statistics answers
subtitle: Statistical models, identifiability, exchangeability, and two views of a population
notes: |
  Welcome. The undergraduate picture, a population as a distribution F and a parameter as a functional of it, carries you a long way. Today we replace it with the formal one, and the payoff is a set of questions the working picture cannot even ask: whether an inference problem is well posed, what an estimator is a function of, and what the i.i.d. assumption is standing in for.
---

# Introduction

Three questions the working picture cannot ask.

Note:
We open with the questions, recall the measure-theoretic tools, and lay out the route.

### Why formalise {#why-formalise book=s-the-statistical-model video=statistical-model}

- Can *any* procedure distinguish these two states of the world?
- What object is an estimator a function of, and why is its output random?
- What is the i.i.d. assumption standing in for when you sample people from a list?

> [!QUESTION] Isn't this rigour for its own sake?
> No. Each question decides whether an analysis can succeed at all, before any data arrive.

Note:
Put the three questions up and leave them there for a moment. In applied work they appear as: can these two effects ever be separated, why does my estimator's standard error mean anything, and is it reasonable to treat these customers as independent? Each has a precise answer once the objects are defined. Here is what we assume you bring.

### What you already know {#what-you-already-know book=s-what-you-already-know}

- A probability space $(\Omega, \mathcal{F}, P)$; a random variable is a measurable map $X : \Omega \to \mathbb{R}$ with law $P \circ X^{-1}$
- For an i.i.d. sample with finite second moment, $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$
- $\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$
- Two measures that agree on a generating $\pi$-system are equal

Note:
These are the undergraduate results plus the basic measure theory. The last bullet is the tool we use to show that a product measure is unique. If anyone is shaky on push-forward laws, the one sentence to remember is that a random variable carries the probability on Omega over to a distribution on the real line. Here is the route.

### Roadmap {#roadmap}

The session moves from objects to their limits:

1. **The statistical model:** families of measures, product structure, identifiability
2. **Exchangeability:** de Finetti's theorem and what i.i.d. means
3. **Two views of a finite population:** design-based against model-based
4. **Where the conditions bite:** misspecification and hidden assumptions
5. **Summary**

Note:
The first section defines the objects and gives the first impossibility result. The second explains the i.i.d. assumption as a consequence of symmetry. The third confronts survey practice, where the population is finite and the randomness comes from you. The fourth is about what goes wrong even when the mathematics is right.

# The statistical model

A family of probability measures, and the first condition on it.

Note:
We define a model, see independence as a property of a measure, classify models by size, and then ask when a model's parameter can be learned at all.

## Models and estimators

### A family of measures {#family-of-measures book=s-the-statistical-model video=statistical-model}

Fix a measurable space $(\mathcal{X}, \mathcal{A})$ for the data:

$$\mathcal{P} = \{P_\theta : \theta \in \Theta\}$$

```mermaid
flowchart LR
  T["θ ∈ Θ"] --> P["Law P_θ on the data space"]
  P --> X["Data X"]
  X --> E["Estimator θ̂(X), measurable"]
```

An estimator of $g(\theta)$ is a measurable map $\hat\theta : \mathcal{X} \to \mathbb{R}^d$ that does not depend on $\theta$.

Note:
The data X is a random element of the data space whose law is some member of the family; inference means saying which one. Stress the role of measurability: it is the condition that makes theta hat of X a random variable with a law under every P theta. Every later claim about bias, coverage, or consistency is a claim about that law. Next, where independence lives in this picture.

### Independence is a product measure {#product-measure book=s-the-statistical-model video=product-measure}

For an i.i.d. sample of size $n$ from $F_\theta$ on $\mathbb{R}$:

$$\mathcal{X} = \mathbb{R}^n, \qquad P_\theta = F_\theta^{\otimes n}$$

- The joint law is the $n$-fold product of the one-observation law
- The product structure *is* the independence assumption

> [!QUESTION] Why state independence as a measure rather than in words?
> Because then you can check it, perturb it, and replace it, as exchangeability will.

Note:
Picture n equals 2: each coordinate has the same marginal, and the joint density at each point is the product of the marginal densities. Stress that this turns a sentence about observations into a property of one measure. When we weaken independence later, we will weaken exactly this product structure. Limit theorems need the infinite version, which takes a theorem.

### The infinite sample exists {#infinite-product book=d-building-the-i-i-d-model-as-a-measure}

- On $\mathbb{R}^{\mathbb{N}}$ with the product $\sigma$-field, the laws $F^{\otimes n}$ are consistent
- Kolmogorov's extension theorem gives a unique $F^{\otimes\mathbb{N}}$ with these marginals; the coordinates are i.i.d. $F$
- Events such as $\{\bar X_n \to \mu\}$ are countable combinations of cylinder sets, so they are measurable

> [!TIP]
> For products of probability measures, Ionescu-Tulcea builds the infinite product on any measurable space.

Note:
This is what "let X one, X two, and so on be i.i.d. F" means: the canonical coordinate process on sequence space. Kolmogorov needs the Polish structure of the real line for general consistent families; for a product, Ionescu-Tulcea removes that need. Stress the second consequence: almost-sure statements about limits are statements about measurable events, so they have probabilities. Next, how models differ in size.

### Three sizes of model {#model-kinds book=s-the-statistical-model video=model-kinds}

The following table compares the three sizes:

| Kind | Parameter space | Example |
|---|---|---|
| Parametric | $\Theta \subseteq \mathbb{R}^k$, finite $k$ | Normal location family |
| Nonparametric | Infinite-dimensional | All $F$ with finite second moment |
| Semiparametric | $\theta = (\beta, \eta)$ | Location $\beta$ with an unknown shape $\eta$ |

In a semiparametric model, $\beta$ is finite-dimensional and of interest; $\eta$ is an infinite-dimensional nuisance.

Note:
Nonparametric does not mean no model; it means the parameter space is infinite-dimensional. We will return to the conditions that define it, because they are easy to leave unstated. Semiparametric models are the workhorse of modern econometrics and causal inference: a regression coefficient with an unknown error distribution is the standard example. Now the first condition any model must meet.

## Identifiability

### Identifiability comes first {#identifiability book=s-the-statistical-model video=identifiability}

$$\theta_1 \neq \theta_2 \implies P_{\theta_1} \neq P_{\theta_2}$$

- If $P_{\theta_1} = P_{\theta_2}$, then $P_{\theta_1}(\hat\theta \in A) = P_{\theta_2}(\hat\theta \in A)$ for every estimator and every event $A$
- No procedure behaves differently under the two, at any sample size

> [!QUESTION] Can more data rescue an unidentified model?
> No. The data's law is the only channel to $\theta$, and it is the same under both values.

Note:
Identifiability says the map from theta to P theta is injective. The argument is one line: if two parameters induce the same measure, every event has the same probability under both, so every estimator has the same law under both. Stress that this is a defect of the model, not of the sample size. Here is the standard example.

### The label-switching mixture {#mixture book=s-the-statistical-model video=mixture}

$\frac{1}{2}N(\mu_1, 1) + \frac{1}{2}N(\mu_2, 1)$ with $(\mu_1, \mu_2) = (-1, 2)$ or $(2, -1)$:

```mermaid
xychart-beta
  title "Same density for both labellings"
  x-axis "x" ["-3", "-2.5", "-2", "-1.5", "-1", "-0.5", "0", "0.5", "1", "1.5", "2", "2.5", "3", "3.5", "4"]
  y-axis "Density" 0 --> 0.25
  line [0.027, 0.065, 0.121, 0.176, 0.202, 0.185, 0.148, 0.13, 0.148, 0.185, 0.202, 0.176, 0.121, 0.065, 0.027]
```

Restricting to $\mu_1 \le \mu_2$ restores identifiability: a relabelling, not new information.

Note:
Swap the two means and the components trade places, but the density, plotted here, does not change at all. Two distinct parameter points, mirror images across the diagonal, give one law. This matters in practice: clustering and latent-class models all have this symmetry, and MCMC samplers for them visibly jump between labellings. The restriction fixes the model without adding information. Identifiability is necessary for consistency, as the next slide makes precise.

### Necessary for consistency {#necessary-for-consistency book=d-identifiability-is-necessary-for-consistency-and-far-from-sufficient-for-uniform-accuracy}

**Lemma.** If $T_n \xrightarrow{p} g(\theta)$ under every $F_\theta^{\otimes\mathbb{N}}$, then $F_{\theta_1} = F_{\theta_2}$ implies $g(\theta_1) = g(\theta_2)$.

- Proof: equal one-observation laws give equal sequence laws; one law cannot send $T_n$ to two constants
- In $X \sim N(\theta_1 + \theta_2, 1)$, $\theta$ is unidentified, yet $\theta_1 + \theta_2$ is identified and $\bar X$ estimates it consistently

> [!QUESTION] Is identifiability enough, then?
> Far from it, as the next theorem shows.

Note:
So a functional is consistently estimable only if it is constant on each set of parameters giving the same law. The sum example is a useful reminder that a model can be unidentified while the quantity you care about is fine. Stress the transition: identifiability is necessary, and the converse fails badly, even for the simplest functional there is, the mean.

### Bahadur and Savage: no uniform accuracy {#bahadur-savage book=d-identifiability-is-necessary-for-consistency-and-far-from-sufficient-for-uniform-accuracy}

Let $\mathcal{P}_1$ be all distributions on $\mathbb{R}$ with a finite mean. For every $n$, every measurable $T_n$, and every $c > 0$:

$$\sup_{F \in \mathcal{P}_1} P_F\big(|T_n - \mu(F)| \ge c\big) = 1$$

- Proof idea: mix $F$ with mass $\epsilon = \eta/n$ at a far point; the $n$-fold laws stay within $\eta$ in total variation, but the mean moves by $2c$
- The mean is identified, and $\bar X_n$ is consistent at every $F$

Note:
Read the theorem carefully: at every sample size, some distribution in the model makes any estimator miss by c almost surely. The construction is a small contamination far out in the tail, too rare to show up in n draws but big enough to drag the mean. The product total variation lemma, which bounds the distance between products by the sum of the coordinate distances, does the work. The obvious question follows.

### What rescues the mean {#what-rescues-the-mean book=d-identifiability-is-necessary-for-consistency-and-far-from-sufficient-for-uniform-accuracy}

On $\{F : \operatorname{Var}_F(X) \le \sigma_0^2\}$, Chebyshev gives

$$\sup_F P_F\big(|\bar X_n - \mu(F)| \ge c\big) \le \frac{\sigma_0^2}{nc^2}$$

- Uniform consistency returns, and so do honest intervals
- The contaminated alternatives had variance at least $4c^2(1-\epsilon)/\epsilon$, unbounded as $\epsilon \to 0$

> [!QUESTION] So how do everyday intervals for a mean work?
> They smuggle in a bound like this one, often as an assumption of normality.

Note:
The counterexample pins down the missing condition: the contaminations have exploding variance. Bound the variance and Chebyshev gives a uniform bound. The same argument shows that a confidence interval valid over all finite-mean distributions must be, with high probability, longer than any length you name. Stress the lesson for practice: every usable interval for a mean rests on a tail condition, stated or not. Next, the i.i.d. assumption itself.

# Exchangeability

What the i.i.d. assumption is standing in for.

Note:
Independence is a strong thing to assume about people you chose from a list. A weaker symmetry turns out to be nearly as strong, and it explains where i.i.d. models come from.

### Exchangeable sequences {#exchangeable book=s-exchangeability-and-what-i-i-d-is-standing-in-for video=exchangeability}

$X_1, X_2, \dots$ is **exchangeable** when for every $n$ and every permutation $\pi$ of $\{1,\dots,n\}$:

$$(X_1,\dots,X_n) \stackrel{d}{=} (X_{\pi(1)},\dots,X_{\pi(n)})$$

- The labels carry no information
- For binary data, a sequence's probability depends only on its number of ones

> [!QUESTION] Isn't that the same as i.i.d.?
> No. Mixtures of i.i.d. laws are exchangeable but dependent: seeing many ones raises the chance of the next one.

Note:
Exchangeability says that if you cannot tell observations apart except by their values, your beliefs about them must be invariant under shuffling. That is far easier to defend than independence. Use the example in the answer: an urn whose bias is unknown. Each draw tells you about the bias, so the draws are dependent, yet any order of the same draws is equally likely. De Finetti's theorem says that is the only way exchangeability can arise.

### De Finetti's theorem {#de-finetti book=s-exchangeability-and-what-i-i-d-is-standing-in-for video=de-finetti}

For an infinite exchangeable $\{0,1\}$-valued sequence there is a unique $\pi$ on $[0,1]$ with

$$P(X_1 = x_1,\dots,X_n = x_n) = \int_0^1 \theta^{s}(1-\theta)^{n-s}\,\pi(d\theta), \qquad s = \sum_i x_i$$

- Martingale proof idea: $\bar X_n$ converges almost surely; its limit is the mixing variable $\theta$
- Conditional on that limit, the sequence is i.i.d. Bernoulli

Note:
Read the formula as a two-stage story: draw theta from pi, then flip i.i.d. coins with bias theta. Stress the structural consequence: an i.i.d. model with a prior is not an extra assumption layered on exchangeability; it is what exchangeability means for an infinite sequence. Hewitt and Savage extend this beyond binary data. The next slide draws the two stages.

### The representation as a story {#de-finetti-story book=s-exchangeability-and-what-i-i-d-is-standing-in-for}

```mermaid
flowchart LR
  P["Mixing law π on 0 to 1"] --> T["Draw θ once"]
  T --> B["X₁, X₂, … i.i.d. Bernoulli θ"]
  B --> E["Exchangeable sequence"]
  E -->|"limit of x̄ₙ"| T
```

The prior is the law of the long-run frequency.

> [!KEY]
> Assuming exchangeability is equivalent to assuming a parametric model plus a prior.

Note:
The arrow back from the sequence to theta is the heart of the proof: the running frequency converges, and its limit is the theta that was drawn. So pi is not a subjective add-on; it is the law of a limit you could observe with enough data. Bayesians read this as a justification for priors; frequentists read it as a justification for i.i.d. models conditional on theta. A second proof gives a finite-sample bound.

### A proof through urns {#proof-through-urns book=d-de-finetti-s-theorem-proved-through-urns}

- Given $S_N = s$, exchangeability makes $X_{1:n}$ a draw without replacement from an urn of $s$ ones and $N - s$ zeros
- With and without replacement differ in total variation by at most $n(n-1)/(2N)$
- With replacement gives i.i.d. Bernoulli$(S_N/N)$; Helly's theorem passes to a limit $\pi$
- Moments $\int \theta^k\,\pi(d\theta)$ fix $\pi$ by Weierstrass, so it is unique

Note:
This proof uses only counting and compactness. Conditioning on the total of the first N terms turns the sequence into an urn. Drawing with replacement gives a binomial mixture, and the gap between the two draws is bounded by the chance of a repeated label, a birthday bound. Let N grow, extract a weakly convergent subsequence of the laws of S N over N, and the representation holds. The bound has a practical reading, on the next slide.

### Finite sequences {#finite-sequences book=d-de-finetti-s-theorem-proved-through-urns}

- Binary $X_1,\dots,X_n$ extending to exchangeable length $N$: within $O(n/N)$ of an i.i.d. mixture
- On a general state space the right order is $n^2/N$
- Without an extension it can fail: draw twice, without replacement, from an urn holding one 0 and one 1

> [!QUESTION] Does de Finetti apply to my survey of a finite population?
> Approximately, when the sample is a small share of a larger exchangeable population.

Note:
Diaconis and Freedman sharpened the urn bound to linear order for binary sequences, and showed the quadratic order cannot be improved in general. The counterexample is worth doing aloud: both draws equal one has probability zero, and both equal zero has probability zero. A mixture would need pi to sit at zero and at one at once, which is impossible. So the theorem genuinely needs the infinite, or at least much longer, sequence. That finiteness leads into survey sampling.

# Two views of a finite population

Where the randomness comes from, and what licenses the inference.

Note:
The i.i.d. model hides a tension that survey statisticians live with: are the population values random, or is only your selection random?

### Design-based inference {#design-based book=s-two-views-of-a-finite-population video=design-based}

Population values $y_1,\dots,y_N$ are fixed constants. Randomness lives in the inclusion indicators $I_i$, with $\pi_i = P(I_i = 1)$:

$$\hat T = \sum_{i=1}^{N} \frac{I_i\,y_i}{\pi_i}$$

- $\mathbb{E}[\hat T] = \sum_i y_i = T$ by linearity, with no assumption about the $y_i$
- The inference is justified by the randomisation you performed

Note:
This is the Horvitz-Thompson estimator: weight each included value by one over its inclusion probability. Unbiasedness is one line, because the expectation of I i is pi i. Stress the philosophical point: nothing is assumed about the population values at all. The licence is the randomisation you carried out. The model-based view starts from the other end.

### Design-based against model-based {#two-views book=s-two-views-of-a-finite-population video=two-views}

```mermaid
flowchart TD
  D["Design-based: y fixed, inclusion random"] --> A{"Simple random sample, large frame?"}
  M["Model-based: y drawn from superpopulation F"] --> A
  A -->|Yes| G["The two agree"]
  A -->|"Informative design or extrapolation"| X["They part company"]
```

A design is **informative** when inclusion depends on the response even after conditioning on the model's covariates.

Note:
In the model-based view the values are realisations from a superpopulation F, and the target is a functional of F. Under simple random sampling from a large frame the two answers coincide. They split when inclusion depends on the response, for example when satisfied customers are likelier to respond, and when you ask about units outside the frame. Design-based inference says nothing about a population you did not enumerate; model-based inference will, and its licence is the model. Basu's parable sharpens the tension.

### Basu's elephants {#basus-elephants book=d-the-horvitz-thompson-estimator-and-a-famous-failure}

A circus has 40 elephants; the owner knows which one is typical. Design: pick it with probability 0.95, each other with $0.05/39$.

- Typical one drawn: $\hat T = y/0.95 \approx 1.05y$, about one elephant for a herd of 40
- Another drawn: $\hat T = 780\,y_j$
- Unbiased over the design, absurd in every realisation

> [!QUESTION] Isn't design-unbiasedness enough?
> No. It averages over samples you did not draw and ignores what you know about the $y_i$.

Note:
This version keeps the structure of Basu's 1971 parable with different numbers. One over 0.95 is about 1.05, so the typical draw estimates one elephant's weight for forty. Any other elephant is weighted by 39 over 0.05, which is 780. The expectation is exactly right and every single estimate is ridiculous. The Sen-Yates-Grundy form says the variance vanishes when inclusion probabilities are proportional to the values, which is why size-proportional designs use auxiliary information. Next, failures that survive even correct mathematics.

# Where the conditions bite

The formal apparatus makes failures precise; it does not remove them.

Note:
Everything so far conditioned on the model containing the truth and on the stated symmetries holding. Here is what happens when they do not.

### Misspecification {#misspecification book=s-where-the-conditions-bite video=misspecification}

Suppose the true law $P \notin \mathcal{P}$.

- The MLE converges to $\theta^\star$ minimising $\operatorname{KL}(P \,\|\, P_\theta)$: a well-defined limit, not the parameter you named
- Fisher-information standard errors are then wrong in either direction; the sandwich estimator repairs them

> [!QUESTION] What is my estimate estimating, then?
> The member of your model closest to the truth in Kullback-Leibler divergence.

> [!WARNING]
> A correct calculation inside a wrong model is still wrong.

Note:
Picture skewed data fitted with a normal location family. Each member of the family sits at some KL divergence from the truth, and the MLE heads for the closest one. That limit can be meaningful, a best approximation, but it is not what the model's parameter claimed to be. The model-based standard errors assume the model is right; the sandwich form uses the empirical variance of the score instead. Three more conditions bite.

### Symmetry and size are assumptions {#symmetry-and-size book=s-where-the-conditions-bite video=conditions}

- **Exchangeability is a belief, not a fact.** Time, space, and network structure break it; shuffle a trending series and the trend vanishes
- **Nonparametric is not assumption-free.** Finite variance fails under heavy tails; continuity fails for rounded data
- Infinite-dimensional models make conditions easier to leave unstated, not less necessary

> [!QUESTION] Is my nonparametric test safe from assumptions?
> No. It assumes the conditions that define its $\mathcal{P}$.

Note:
Invoking de Finetti needs the symmetry, and the symmetry is usually the point in doubt. If order carries information, as in a time series, the data are not exchangeable. On nonparametric models, the Bahadur-Savage theorem was the warning: the class of all finite-mean distributions is too big for any useful inference. Every result carries the conditions that define its class. One last, more technical, condition.

### Measurability can bite {#measurability book=s-where-the-conditions-bite}

- The supremum of an uncountable family of measurable functions need not be measurable
- Such suprema are everywhere: $\sup_f |\mathbb{P}_n f - P f|$ in empirical process theory
- The fix: outer expectations and separability conditions, not waving the problem away

Note:
This one rarely bites applied work directly, but it shapes the theory you rely on. Uniform laws of large numbers and the theory behind generalisation bounds take a supremum over a class of functions. When that class is uncountable, the supremum can fail to be a random variable, and the textbooks handle it with outer measure. Stress that the formalism exists to catch exactly this kind of gap. Let's summarise.

# Summary

What to keep, and where the next chapter goes.

Note:
Four closing slides: the key ideas, the results to remember, a decision guide, and the next chapter.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A statistical model is a family $\{P_\theta\}$; i.i.d. is a product measure
- Identifiability comes first, and is far from sufficient: the mean admits no uniform accuracy without a tail bound
- Exchangeability of an infinite binary sequence means i.i.d. given a mixing parameter
- Design-based and model-based inference agree until the design is informative or you extrapolate

Note:
Read these as the answers to the three opening questions. Whether a problem is well posed: identifiability and tail conditions. What an estimator is: a measurable map with a law under each P theta. What i.i.d. stands in for: exchangeability, through de Finetti. The fourth bullet is the survey statistician's version of the same questions. Here are the results on one page.

### Results to remember {#results-to-remember book=s-the-statistical-model}

The following table collects the session's main results:

| Result | Statement | Needs |
|---|---|---|
| Identifiability | $\theta_1 \neq \theta_2 \implies P_{\theta_1} \neq P_{\theta_2}$ | Precedes consistency |
| Bahadur-Savage | $\sup_{F} P_F(\lvert T_n - \mu(F)\rvert \ge c) = 1$ | All finite-mean $F$ |
| De Finetti | $\int \theta^s(1-\theta)^{n-s}\,\pi(d\theta)$ | Infinite exchangeable binary |
| Horvitz-Thompson | $\mathbb{E}\big[\sum_i I_i y_i/\pi_i\big] = T$ | All $\pi_i > 0$ |
| Misspecified MLE | $\to \arg\min_\theta \operatorname{KL}(P \,\|\, P_\theta)$ | Regularity |

Note:
This is the slide to keep. Each row pairs a statement with the condition that makes it true, which is the habit this tier is trying to build. The Horvitz-Thompson row needs every inclusion probability positive, otherwise some units can never contribute and the total is not estimable. Next, a guide to which framework fits a problem.

### Which framework when {#which-framework-when}

Ask where the randomness comes from:

```mermaid
flowchart TD
  Q1{"Did you randomise selection from a full frame?"} -->|Yes| Q2{"Is the question about units in the frame?"}
  Q2 -->|Yes| D["Design-based inference"]
  Q2 -->|No| M["Model-based: state the superpopulation"]
  Q1 -->|No| Q3{"Can you defend exchangeability?"}
  Q3 -->|Yes| B["i.i.d. model given θ"]
  Q3 -->|No| S["Model the dependence: time, space, network"]
```

Note:
Use this when a new dataset arrives. If you randomised from a frame and ask about that frame, design-based inference needs no model. If you extrapolate, you need a superpopulation model and should say so. With no randomisation at all, the i.i.d. model needs exchangeability as its defence, and when the data have structure, model the structure. One last slide.

### What's next {#whats-next book=s-stepping-up}

- A sample is useful once you compress it into a few numbers
- **Summarising one variable** asks which numbers are worth keeping
- Its tool is contamination, $(1-\epsilon)F + \epsilon\delta_x$: the device behind the Bahadur-Savage proof

Note:
The next chapter asks which few summaries a sample deserves and what each one hides. Its main tool will look familiar: mix a small point mass into F and ask how far each summary moves. Today that contamination broke every estimator of the mean; next time it measures exactly how much each summary can withstand. Thank the room and open the floor.
