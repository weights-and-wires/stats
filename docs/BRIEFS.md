# Chapter briefs

What each tier of each chapter covers, so the authors of the original twenty-eight chapters do not overlap,
contradict each other, or leave a hole between two chapters.

A brief is a floor, not a ceiling. It names the material the tier owes the
reader and the source sections it comes from. How you arrange it, and what you
add, is yours, as long as `docs/CONTENT_CONTRACT.md` is satisfied and the
`Stepping up` paragraph hands the reader to the tier above.

The front matter for each chapter is in `docs/THREAD.md`, and it is copied
verbatim.

The **research** tier of every chapter draws first on the four link-verified
notes in `docs/research/`, and only then on its own searching. Every paper it
names carries a working link that the author has verified.

---

## 04-fitting-a-line

Demo: `least-squares-line`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 2`, `Weiss ch. 14`). Prediction as the goal: given $x$,
  guess $y$. The line $y = a + bx$ and what the two numbers mean. Least squares
  stated as minimising the total squared vertical gap, with the formulas
  $b = \sum(x-\bar x)(y-\bar y) / \sum(x-\bar x)^2$ and $a = \bar y - b\bar x$.
  The two regression lines, $y$ on $x$ and $x$ on $y$, why they differ, and that
  $b_{yx}b_{xy} = r^2$. Residuals. $R^2$ as the fraction of variation explained.
  Extrapolation as the standard trap. Worked example: about eight paired
  values, the sums shown in a table, the line computed, one prediction made,
  and one residual read off.
- **undergrad** (`Wackerly §11.1–11.4`, `Weiss ch. 14–15`). Derive the normal
  equations by differentiating the sum of squares and setting the derivatives
  to zero. The model $Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$ with
  $\varepsilon_i$ independent, mean zero, constant variance $\sigma^2$. Show
  $\hat\beta_1$ is unbiased and derive $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$.
  The residual sum of squares, $\hat\sigma^2 = \text{RSS}/(n-2)$, and why $n-2$.
  The decomposition $\text{SST} = \text{SSR} + \text{SSE}$ and $R^2$ from it.
  Regression to the mean derived: the predicted $z$-score is $r$ times the
  observed $z$-score, so predictions shrink towards the mean whenever $|r| < 1$.
- **postgrad** (`Casella & Berger §11.3`, `Marden §12.1`). Least squares as
  orthogonal projection onto the column space of $X$: $\hat\beta = (X^\top X)^{-1}X^\top y$,
  the hat matrix $H = X(X^\top X)^{-1}X^\top$ as the projection, and residuals
  living in the orthogonal complement. The geometry is the proof: the normal
  equations say the residual is orthogonal to every column. Conditional
  expectation $\mathbb{E}[Y \mid X]$ as the $L^2$-optimal predictor, with the
  linear fit as the best predictor *within the linear class*. Best linear
  unbiased prediction and the projection view of $R^2$ as a squared cosine.
  Leverage $h_{ii}$ and influence.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/bayes-decisions-and-shrinkage.md`). Least squares in the
  proportional regime where $p/n \to \gamma$, minimum-norm interpolation, and
  benign overfitting. Errors-in-variables and the attenuation it causes. In
  machine learning: linear probes on representations, scaling-law fits as
  regression on log-log axes and how fragile those fits are, and linear
  regression as the analytically tractable model where deep-learning phenomena
  get proved.

---

## 05-probability-as-measure

Demo: `dice-and-frequencies`, once, in `school.md`.

- **school** (`12.pdf ch. 4`, `Weiss ch. 4`). Random experiments, outcomes,
  sample space, events. Equally likely outcomes and counting. The three rules:
  probabilities lie in $[0,1]$, the sample space has probability one, and
  disjoint events add. Complement, union, and the addition rule with the
  overlap subtracted. Relative frequency settling down as you repeat an
  experiment, which the demo shows. Worked example: two dice, the sample space
  written out, several event probabilities computed.
- **undergrad** (`Wackerly §2.3–2.9`, `Weiss ch. 4`). The axioms stated
  properly, including countable additivity, and every basic result derived from
  them: $P(A^c) = 1 - P(A)$, monotonicity, inclusion-exclusion for three
  events, Boole's inequality. Sample-point and event-composition methods.
  Counting: permutations, combinations, and the multiplication principle, with
  the birthday problem as the worked example. Continuity of probability along
  monotone sequences of events.
- **postgrad** (`Casella & Berger §1.1–1.2`, `Marden §1.2`). The measure-theoretic
  construction: $\sigma$-fields, measurable spaces, and why you cannot assign a
  length to every subset of $[0,1]$ — state the Vitali non-measurable set
  argument in outline. Carathéodory extension from a field to a $\sigma$-field,
  and the uniqueness given by the $\pi$-$\lambda$ theorem. Lebesgue measure.
  Borel-Cantelli, both halves, with the independence condition on the second.
  Kolmogorov's zero-one law. What a random variable is as a measurable map and
  what the induced law is.
- **research** (`docs/research/theoretical-frontiers.md`). Game-theoretic
  probability and Ville's inequality as the foundation under e-values and
  confidence sequences, and why a betting interpretation gives anytime-valid
  guarantees that the measure-theoretic frequentist one does not. Imprecise
  probability and credal sets. In machine learning: a language model as a
  probability measure over token sequences, what normalisation over an infinite
  string space requires, and how sampling temperature reshapes a measure.

---

## 06-conditioning-and-bayes

Demo: `bayes-updater`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 4`, `Weiss ch. 4`). Conditional probability as
  restricting the sample space, $P(A \mid B) = P(A \cap B)/P(B)$. The
  multiplication rule. Independence, and the difference between independent and
  mutually exclusive, which students routinely conflate. The law of total
  probability with a tree diagram. Bayes' theorem stated and applied to a
  medical test with a low base rate, worked with real numbers so the reader
  sees a 99% accurate test give a positive predictive value near 50%. This
  example is the point of the tier.
- **undergrad** (`Wackerly §2.7–2.10`, `Weiss ch. 4`). Conditional probability
  as a probability measure in its own right, so every earlier result holds
  inside it. Pairwise versus mutual independence, with a counterexample. The
  law of total probability for a countable partition. Bayes' rule with prior,
  likelihood, and posterior named. Odds form of Bayes and the likelihood ratio
  as the multiplier on the odds. The prosecutor's fallacy as a confusion of
  $P(E \mid H)$ with $P(H \mid E)$. Conditional independence and why it neither
  implies nor is implied by marginal independence, with Simpson's paradox as
  the worked case.
- **postgrad** (`Casella & Berger §1.3, §4.4`, `Marden ch. 6`). Conditional
  expectation defined as a Radon-Nikodym derivative: $\mathbb{E}[X \mid \mathcal{G}]$
  is the $\mathcal{G}$-measurable random variable satisfying the defining
  integral identity, unique up to null sets. The tower property, and
  conditional variance with the decomposition
  $\operatorname{Var}(Y) = \mathbb{E}[\operatorname{Var}(Y \mid X)] + \operatorname{Var}(\mathbb{E}[Y \mid X])$.
  Regular conditional distributions and when they exist. Conditioning on a
  measure-zero event and the Borel-Kolmogorov paradox, worked, because it shows
  that "condition on $X = x$" is not well defined without naming the limit.
- **research** (`docs/research/bayes-decisions-and-shrinkage.md`,
  `docs/research/statistics-in-llms.md`). Bayesian computation as the live
  constraint: Hamiltonian Monte Carlo, variational inference and its bias,
  simulation-based inference. In machine learning: in-context learning
  described as implicit Bayesian inference, and the evidence for and against
  that reading; posterior sampling for exploration; and the chain rule
  $p(x_{1:n}) = \prod_t p(x_t \mid x_{<t})$ as the identity a language model is
  built on.

---

## 07-random-variables

- **school** (`12.pdf ch. 4`, `Weiss ch. 5`). A random variable as a number
  attached to each outcome. Discrete random variables and the probability mass
  function, with the two conditions it satisfies. The cumulative distribution
  function as a running total, drawn as a step function. Continuous random
  variables, the density, and the central fact that a single point has
  probability zero so area under the curve is what carries probability. Worked
  example: the pmf and cdf of the sum of two dice, tabulated and plotted.
- **undergrad** (`Wackerly §3.1–3.2, §4.1–4.3`, `Weiss ch. 5–6`). The formal
  definition as a function on the sample space. Properties of a cdf: non-decreasing,
  right-continuous, with limits 0 and 1, and that these characterise a
  distribution. Recovering the pmf from the cdf by jumps and the density by
  differentiation. Mixed distributions, with a concrete example such as a
  censored measurement. The probability integral transform $F(X) \sim U(0,1)$
  and its inverse as the basis of simulation. Functions of a random variable by
  the cdf method.
- **postgrad** (`Casella & Berger §1.4–1.6`, `Marden §1.3–1.6`). A random
  variable as a measurable map $X : \Omega \to \mathbb{R}$, and the induced law
  $P_X = P \circ X^{-1}$ as a measure on the Borel sets. The Lebesgue
  decomposition of a distribution into absolutely continuous, discrete, and
  singular continuous parts, with the Cantor distribution as the example
  showing the third part is not a technicality. Densities as Radon-Nikodym
  derivatives with respect to a dominating measure, which unifies pmf and pdf
  into one object. Distributions with no density at all. Skorokhod
  representation.
- **research** (`docs/research/theoretical-frontiers.md`). Distributions on
  spaces that are not $\mathbb{R}^d$: manifolds, function spaces, discrete
  structures, and why constructing a usable density there is hard. Optimal
  transport as a way to compare distributions with different supports. In
  machine learning: the change-of-variables formula behind normalising flows,
  the reparameterisation trick as a transformation of a random variable, and
  the awkwardness of gradients through discrete random variables.

---

## 08-expectation-and-moments

- **school** (`12.pdf ch. 4`, `Weiss ch. 5`). Expectation as a long-run average
  and as a weighted sum, $\mathbb{E}[X] = \sum x p(x)$. Expectation of a
  function of a random variable. Linearity. Variance as
  $\mathbb{E}[X^2] - (\mathbb{E}[X])^2$ and the standard deviation as its root.
  The effect of shifting and scaling. A fair game and expected winnings as the
  worked example, with a lottery whose expectation is negative.
- **undergrad** (`Wackerly §3.3, §3.9, §3.11, §4.9–4.10`). Expectation for
  discrete and continuous cases, and existence requiring $\mathbb{E}|X| < \infty$.
  The law of the unconscious statistician. Moments and central moments.
  Moment generating functions: the derivative property, uniqueness, and the
  behaviour under sums of independent variables, with the normal and the Poisson
  worked. Markov's inequality, then Chebyshev's from it, then Jensen's for
  convex functions. Cauchy as the example where the mean does not exist, with
  the integral shown to diverge.
- **postgrad** (`Casella & Berger §2.2–2.3`, `Marden §2.1–2.5`). Expectation as
  the Lebesgue integral $\int X \, dP$, built from simple functions, which makes
  discrete and continuous one definition. Monotone convergence, Fatou, and
  dominated convergence, with what each licenses. $L^p$ spaces, Hölder and
  Minkowski, and the nesting of $L^p$ on a probability space. Uniform
  integrability as the condition for convergence of expectations. Moment
  generating functions can fail to exist, so characteristic functions are the
  right tool, with Lévy's continuity theorem stated. The moment problem: moments
  need not determine a distribution, with the lognormal counterexample.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/statistics-in-llms.md`). Concentration inequalities as the
  modern successor to Chebyshev: sub-Gaussian and sub-exponential tails,
  Bernstein, and matrix concentration. Heavy-tailed estimation and
  median-of-means. In machine learning: gradient noise and the variance of
  stochastic estimators, control variates and baselines in policy-gradient
  methods, and the gradient noise scale that predicts a useful batch size.

---

## 09-the-standard-families

Demo: `distribution-explorer`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 5–6`, `Weiss ch. 5–6`). The Bernoulli trial and the
  binomial distribution: the formula, its mean $np$ and variance $np(1-p)$, and
  the conditions it needs. The Poisson distribution as a model for counts in a
  fixed interval, with mean and variance both $\lambda$, and the binomial
  approximation when $n$ is large and $p$ small. The normal distribution: its
  shape, the 68-95-99.7 rule, standardising to $Z$, and reading a table. The
  worked example computes one binomial probability and one normal probability
  by standardising.
- **undergrad** (`Wackerly §3.4–3.8, §4.4–4.7`). Derive each family from its
  generating story: Bernoulli trials give binomial, geometric, and negative
  binomial; sampling without replacement gives hypergeometric; a limit of
  binomials gives Poisson. Continuous: uniform, exponential and its memoryless
  property proved, gamma as a sum of exponentials, beta on $[0,1]$, and normal.
  Means, variances, and moment generating functions for each. The relationships:
  binomial to Poisson, gamma to chi-square, beta to uniform, sums of normals,
  and exponential to geometric.
- **postgrad** (`Casella & Berger §3.4`, `Marden ch. 5`). The exponential family
  $f(x \mid \theta) = h(x)\exp\{\eta(\theta)^\top T(x) - A(\theta)\}$, with
  natural parameter, sufficient statistic, and log-partition function. Prove
  that derivatives of $A$ give the cumulants of $T$, so the mean and variance
  drop out by differentiation. Curved versus full families. Location-scale
  families and their group structure. Why exponential families are the setting
  where sufficiency, completeness, conjugacy, and generalised linear models all
  become tractable at once. Which common families are not exponential, and why
  the uniform on $[0,\theta]$ is not.
- **research** (`docs/research/bayes-decisions-and-shrinkage.md`). Where the
  standard families stop: heavy-tailed and power-law data, mixtures, and
  distributions defined by a simulator rather than a formula. Energy-based
  models and the normalising constant problem. In machine learning: the softmax
  as an exponential family over tokens, the Gumbel-max trick, mixture-of-experts
  gating as a categorical distribution, and diffusion models as a chain of
  Gaussian transitions.

---

## 10-several-variables-at-once

- **school** (`12.pdf ch. 4`, `Weiss ch. 4–5`). Two random variables at once,
  with a joint probability table. Reading the marginal distributions off the
  row and column totals. Conditional distributions from a row of the table.
  Independence as the product rule, checked on the table. Expectation of a sum,
  and that it always adds regardless of independence. Worked example: a small
  two-way table, all margins and one conditional computed.
- **undergrad** (`Wackerly §5.2–5.8, §5.11, §6.2–6.4, §6.7`). Joint pmf and
  joint density, marginals by summing or integrating out, conditional
  distributions and conditional expectation. Independence as factorisation of
  the joint into marginals, with the support condition that catches people out.
  $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$ under independence.
  Transformations: the cdf method, the change-of-variables formula with a
  Jacobian, and the moment generating function method for sums. Order
  statistics, with the density of the maximum and the minimum derived. The
  iterated expectation and variance decomposition formulas.
- **postgrad** (`Casella & Berger §4.1–4.3, §4.6`, `Marden ch. 3, ch. 7`).
  Product measures and Fubini-Tonelli. The multivariate normal defined by its
  characteristic function or as an affine image of standard normals, so that
  singular covariance is included. Its properties: affine images stay normal,
  marginals are normal, zero covariance gives independence, and the conditional
  distribution is normal with mean linear in the conditioning variable. The
  spectral decomposition and whitening. Independence of $\bar X$ and $S^2$ in
  the normal case, proved by the orthogonal-transformation argument, which the
  next chapter needs. Jacobians for multivariate transformations, with the
  polar or Box-Muller change of variables worked.
- **research** (`docs/research/theoretical-frontiers.md`). Estimating
  high-dimensional covariance and precision matrices, graphical models, and
  sparsity. Copulas and dependence modelling beyond the Gaussian. In machine
  learning: attention as a learned conditional distribution over positions,
  joint modelling of sequences by factorisation, and why the autoregressive
  factorisation is a choice rather than a necessity.

---

## 11-sampling-distributions

Demo: `clt-sampler`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 7`, `Weiss ch. 7`). Parameter against statistic,
  restated now that random variables exist. The idea that a statistic has a
  distribution of its own, built by imagining every possible sample. The
  sampling distribution of $\bar X$: centred at $\mu$, with standard deviation
  $\sigma/\sqrt{n}$, and normal in shape when the population is normal. The
  names of the three derived distributions, chi-square, $t$, and $F$, and what
  each is used for. Worked example: compute the mean and standard error of
  $\bar X$ for a stated population and sample size, and find one probability.
- **undergrad** (`Wackerly §7.1–7.2`, `Weiss ch. 7`). Derive the mean and
  variance of $\bar X$ for an i.i.d. sample. For a normal population, show
  $\bar X \sim N(\mu, \sigma^2/n)$ using moment generating functions. State and
  use the independence of $\bar X$ and $S^2$. Derive
  $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ and explain the lost degree of freedom.
  Define $t$ as a normal over the root of an independent chi-square over its
  degrees of freedom, and $F$ as a ratio of two scaled chi-squares. Why $t$ has
  heavier tails than the normal and converges to it. Relationships:
  $t^2_{\nu} = F_{1,\nu}$.
- **postgrad** (`Casella & Berger §5.3`, `Marden §7.4–7.5`). Cochran's theorem
  and the decomposition of a normal sum of squares into independent chi-squares
  by orthogonal projection onto complementary subspaces, which is where the
  degrees of freedom actually come from. Derive the $t$ and $F$ densities by
  transformation. Non-central chi-square, $t$, and $F$, and their role in power
  calculations. The sampling distribution of order statistics. Why exactness
  here is special to the normal family, and what survives without it.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/statistics-in-llms.md`). Finite-sample distributions for
  statistics with no closed form, and when to reach for a bootstrap or an
  Edgeworth expansion instead. High-dimensional corrections when $p$ grows with
  $n$. In machine learning: the sampling distribution of a benchmark score,
  variance across seeds and prompts, and why a leaderboard difference needs a
  standard error before it means anything.

---

## 12-large-samples

Demos: `lln-running-mean` in `school.md`, and `clt-sampler` in `undergrad.md`
if it earns its place there. At most one per tier.

- **school** (`12.pdf ch. 7`, `Weiss ch. 7`). The law of large numbers stated
  in words: averages settle down. The central limit theorem stated in words and
  in symbols: for large $n$, $\bar X$ is approximately
  $N(\mu, \sigma^2/n)$ whatever the population looks like, provided the
  population has a finite mean and variance. Rules of thumb for how large $n$
  needs to be, and the honest caveat that the rule depends on skewness. The
  normal approximation to the binomial with the continuity correction. Worked
  example: a normal approximation computed for a skewed population.
- **undergrad** (`Wackerly §7.3–7.5`, `Weiss ch. 7`). Convergence in
  probability and convergence in distribution, defined and distinguished, with
  an example separating them. The weak law of large numbers proved from
  Chebyshev. The central limit theorem stated with its conditions and proved by
  the moment generating function or characteristic function argument, expanding
  to second order. Slutsky's theorem, and how it licenses replacing $\sigma$ by
  $S$. The delta method: if $\sqrt{n}(\hat\theta - \theta) \to N(0, \sigma^2)$
  then $\sqrt{n}(g(\hat\theta) - g(\theta)) \to N(0, g'(\theta)^2\sigma^2)$,
  with a variance-stabilising transformation worked.
- **postgrad** (`Casella & Berger §5.5`, `Marden ch. 8–9`). Modes of
  convergence: almost sure, in probability, in $L^p$, in distribution, with the
  implications between them and counterexamples for the ones that fail.
  Kolmogorov's strong law. The Lindeberg-Feller central limit theorem, with the
  Lindeberg condition explained as ruling out a single term dominating.
  Continuous mapping. The second-order delta method when $g'(\theta) = 0$.
  Berry-Esseen giving a rate $O(n^{-1/2})$. Where the central limit theorem
  fails: infinite variance and stable laws.
- **research** (`docs/research/theoretical-frontiers.md`). High-dimensional
  central limit theorems over rectangles and the Chernozhukov, Chetverikov, and
  Kato programme. Time-uniform and anytime-valid limit theory. Stein's method
  as a way to get rates. In machine learning: why averaging across evaluation
  items gives approximately normal scores, bootstrap alternatives when it does
  not, and the appearance of concentration arguments in generalisation bounds.

---

## 13-what-makes-an-estimator-good

- **school** (`12.pdf ch. 8`, `Weiss ch. 8`). What an estimator is, in plain
  words, with several competing estimators of the same thing so the question is
  real: the sample mean against the sample median for a symmetric population.
  Unbiasedness explained with a picture of repeated sampling. Precision as
  spread. The trade-off named, without the algebra. The method of moments as a
  recipe, with one worked example.
- **undergrad** (`Wackerly §8.1–8.4, §9.1–9.3, §9.6`). Bias, variance, and mean
  squared error, with the decomposition derived. Relative efficiency as a ratio
  of mean squared errors. Consistency defined and checked by showing the mean
  squared error goes to zero. Standard error, and estimated standard error.
  Why $S^2$ divides by $n-1$, revisited as an unbiasedness calculation. The
  method of moments in general, with the gamma distribution worked. An example
  where a biased estimator beats the unbiased one on mean squared error, so the
  trade-off is concrete rather than rhetorical.
- **postgrad** (`Casella & Berger §7.3, §10.1`, `Marden §11.1–11.3, ch. 20`).
  Estimation as a decision problem: loss function, risk function
  $R(\theta, \hat\theta) = \mathbb{E}_\theta[L(\theta, \hat\theta)]$, and the
  fact that risk functions cross so there is generally no uniformly best
  estimator. Restricting the class, by unbiasedness or equivariance, or
  summarising the risk, by Bayes risk or maximax, as the two escapes.
  Admissibility and dominance. Minimaxity. Asymptotic efficiency and the
  concept of a superefficient estimator, with Hodges' example. Consistency does
  not imply anything about finite samples.
- **research** (`docs/research/bayes-decisions-and-shrinkage.md`,
  `docs/research/theoretical-frontiers.md`). Minimax rates over function
  classes and how lower bounds get proved by reduction to testing. Estimation
  under computational and privacy constraints, where the optimal estimator is
  not computable. In machine learning: the bias-variance story in
  overparameterised models and why the classical picture needed amending, and
  estimator choice inside training loops.

---

## 14-likelihood

Demo: `likelihood-curve`, once, in `undergrad.md`.

- **school** (`12.pdf ch. 8`, `Weiss ch. 8`). The likelihood idea in words:
  which value of the unknown would have made what you saw most probable. A
  coin with an unknown bias, with the likelihood of a specific sequence
  computed for several candidate values and tabulated, so the maximum is
  visible before any calculus. Then the calculus for the binomial case, giving
  $\hat p = x/n$. One more example, the Poisson, giving $\hat\lambda = \bar x$.
  Why you maximise the logarithm instead.
- **undergrad** (`Wackerly §9.7–9.8`, `Weiss ch. 8`). The likelihood function
  as a function of the parameter with the data fixed, which is the sentence
  that has to be said twice. Log-likelihood, score $\ell'(\theta)$, and solving
  the score equation. Worked cases: normal with both parameters, exponential,
  and the uniform on $[0,\theta]$ where calculus fails and the maximum sits on
  the boundary at $X_{(n)}$. Invariance of the maximum likelihood estimator
  under reparameterisation. Fisher information
  $I(\theta) = -\mathbb{E}[\ell''(\theta)]$, and the asymptotic result
  $\sqrt{n}(\hat\theta - \theta) \to N(0, 1/I(\theta))$ stated with its
  regularity conditions. Standard errors from the observed information.
- **postgrad** (`Casella & Berger §7.2, §10.1`, `Marden ch. 13–14`). The score
  has mean zero and variance $I(\theta)$, derived by differentiating the
  identity $\int f = 1$ twice and justifying the interchange. The information
  equality. Consistency of the maximum likelihood estimator by the
  Kullback-Leibler argument: the expected log-likelihood is maximised at the
  truth because $\operatorname{KL} \ge 0$. Asymptotic normality by Taylor
  expansion of the score, with the regularity conditions named and the role of
  each one. Where the conditions fail: boundary parameters, non-identifiable
  models, infinite-dimensional parameters, and the Neyman-Scott problem where
  the number of parameters grows with $n$. Misspecification and the sandwich
  variance.
- **research** (`docs/research/statistics-in-llms.md`,
  `docs/research/theoretical-frontiers.md`). Likelihood in high dimensions and
  when the asymptotics break. Composite and quasi-likelihood. In machine
  learning: next-token cross-entropy *is* maximum likelihood under an
  autoregressive factorisation, what that view explains, and where it misleads
  — the gap between likelihood and generation quality, exposure bias, and why
  perplexity and human preference come apart.

---

## 15-sufficiency-and-data-reduction

- **school** (`12.pdf ch. 8`, `Weiss ch. 8`). Kept short and concrete. The idea
  that for some questions a total is as good as the whole list: to estimate a
  coin's bias you need the number of heads and the number of tosses, and the
  order of the tosses tells you nothing. Show this by writing out the
  probability of a specific sequence and observing that it depends on the data
  only through the count. Sufficiency named. The word "statistic" reinforced.
  One more example, the Poisson total. This tier can run near the lower word
  limit.
- **undergrad** (`Wackerly §9.4–9.5`). Sufficiency defined by the conditional
  distribution of the sample given the statistic not depending on $\theta$. The
  factorisation theorem, stated and used, with the binomial, Poisson, normal,
  and uniform cases. Minimal sufficiency. The Rao-Blackwell theorem: conditioning
  an unbiased estimator on a sufficient statistic never increases its variance,
  with the proof from the conditional variance decomposition. Minimum-variance
  unbiased estimation.
- **postgrad** (`Casella & Berger §6.2, §7.3`, `Marden §13.3–13.5, §19.3–19.5`).
  Sufficiency as a $\sigma$-field statement. The factorisation theorem proved in
  the dominated case. Minimal sufficiency by the likelihood-ratio
  characterisation. Ancillarity and Basu's theorem, with the standard
  application showing $\bar X$ and $S^2$ independent for the normal without
  computing anything. Completeness, and Lehmann-Scheffé giving the unique
  minimum-variance unbiased estimator. Completeness of exponential families.
  The Cramér-Rao lower bound derived from Cauchy-Schwarz applied to the
  covariance of the estimator with the score, with the regularity conditions and
  the uniform distribution as the counterexample where it fails. The likelihood
  principle, and the tension between it and frequentist procedures.
- **research** (`docs/research/statistics-in-llms.md`). Sufficiency without a
  parametric model, and approximate sufficiency. The information bottleneck.
  In machine learning: learned representations as approximate sufficient
  statistics, KV-cache compression as lossy data reduction with a measurable
  cost, and sketching under memory constraints.

---

## 16-confidence-intervals

Demo: `confidence-coverage`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 8`, `Weiss ch. 8`). What an interval estimate is and
  why you want one. The interval $\bar x \pm z_{\alpha/2}\sigma/\sqrt{n}$, with
  every symbol named, and the 95% case computed. The correct reading of "95%
  confidence": in repeated sampling, 95% of intervals built this way contain
  the parameter. State plainly the reading that is wrong, that there is a 95%
  chance the parameter lies in this particular interval, and say why. The $t$
  interval when $\sigma$ is unknown. Interval for a proportion. Sample size for
  a required width. Worked example computing one interval end to end.
- **undergrad** (`Wackerly §8.5–8.9`, `Weiss ch. 8–9`). Pivotal quantities and
  the general recipe: find a function of data and parameter whose distribution
  is free of the parameter, then invert a probability statement about it.
  Applied to the normal mean with known and unknown variance, to a proportion
  by the large-sample argument, and to $\sigma^2$ via the chi-square pivot,
  noting the interval is asymmetric. The duality between intervals and tests.
  Coverage as a frequency property of the procedure. One-sided intervals.
  Where the large-sample proportion interval fails, with the Wilson interval as
  the repair.
- **postgrad** (`Casella & Berger §9.1–9.3`, `Marden §11.2`). Confidence sets as
  inverted acceptance regions, and the general correspondence between a family
  of level-$\alpha$ tests and a $1-\alpha$ confidence set. Exact versus
  asymptotic coverage, and the oscillating coverage of the Wald interval for a
  binomial proportion. Optimality: uniformly most accurate sets from uniformly
  most powerful tests. Pivots from group structure in location-scale families.
  Credible sets contrasted with confidence sets, and the fact that they answer
  different questions. Fiducial inference as the idea that refuses to die, and
  confidence distributions.
- **research** (`docs/research/theoretical-frontiers.md`). Confidence sequences
  and anytime-valid intervals that stay valid under optional stopping.
  Conformal prediction for distribution-free predictive intervals, and the
  distinction between a confidence interval for a parameter and a prediction
  interval for an observation. Post-selection inference, where an interval
  computed after model selection loses its coverage. In machine learning:
  uncertainty intervals on model outputs, conformal abstention, and calibrated
  confidence.

---

## 17-the-bayesian-account

Demo: `bayes-updater`, once, in `undergrad.md`.

- **school** (`12.pdf ch. 8`, `Weiss ch. 4`). Kept concrete. The idea that
  before seeing data you have some belief about the unknown, and data updates
  it. Prior, likelihood, posterior, named and shown on a coin example with a
  handful of candidate bias values so the arithmetic is a table rather than an
  integral. The posterior mean as a compromise between the prior and the data,
  with the weight moving to the data as $n$ grows. A credible interval read off
  the table. The contrast with the confidence interval stated in one careful
  paragraph.
- **undergrad** (`Wackerly §16.1–16.3`, `Weiss ch. 8`). Bayes' theorem for a
  continuous parameter, with the marginal likelihood as the normalising
  constant. Conjugate pairs worked: beta-binomial, normal-normal with the
  posterior mean as a precision-weighted average, and gamma-Poisson. The
  posterior mean, median, and mode as different point estimates, and which loss
  each minimises. Credible intervals, and the difference from confidence
  intervals stated precisely. The influence of the prior shrinking as $n$ grows,
  shown on the normal-normal case. Improper priors and when they still give a
  proper posterior.
- **postgrad** (`Casella & Berger §7.2.3, §7.3.4`, `Marden §11.6, ch. 20`).
  Bayes estimators as minimisers of posterior expected loss, and the
  correspondence between loss function and posterior summary. Bayes risk, and
  the theorem that a unique Bayes estimator is admissible. The complete class
  theorem in outline. The Stein phenomenon: the sample mean is inadmissible
  under squared error in dimension three and above, with the James-Stein
  estimator and an explanation of why shrinkage pays that goes beyond "it
  shrinks". Empirical Bayes. Bernstein-von Mises, giving the asymptotic
  agreement of Bayesian and frequentist intervals, and the conditions where it
  fails. Objective and reference priors, and Jeffreys' prior derived from the
  information.
- **research** (`docs/research/bayes-decisions-and-shrinkage.md`). Bayesian
  computation, variational bias, and simulation-based inference. Generalised
  and Gibbs posteriors under misspecification. PAC-Bayes bounds and their link
  to generalisation. In machine learning: Bayesian deep learning, deep
  ensembles and last-layer Laplace approximations, calibration after
  preference-tuning, and in-context learning read as implicit Bayesian
  inference.

---

## 18-hypothesis-tests

Demo: `power-and-p`, once, in `school.md` or `undergrad.md`.

- **school** (`12.pdf ch. 9`, `Weiss ch. 9`). The logic of a test told as a
  story: assume nothing is going on, see how surprising the data would be, and
  decide. Null and alternative hypotheses, and why the null is the one you try
  to reject. Type I and Type II errors in a two-by-two table. Level of
  significance. Test statistic and critical region. One-tailed and two-tailed
  tests. The $z$ test for a single mean and for the difference of two means,
  both worked with numbers. The $p$-value defined and read correctly, with the
  wrong reading, "the probability the null is true", named and refused.
- **undergrad** (`Wackerly §10.1–10.6, §10.8`, `Weiss ch. 9–10`). A test as a
  decision rule with a rejection region. Size and level. Power as a function of
  the alternative, with a power curve drawn and described. The $t$ test for one
  and two means, paired and unpaired, with the assumptions of each. Sample size
  for a required power. The exact duality with confidence intervals, shown by
  construction. The $p$-value as the smallest level at which you would reject,
  and its uniform distribution under a continuous null. Statistical against
  practical significance, and why a large $n$ makes any non-zero effect
  significant.
- **postgrad** (`Casella & Berger §8.1–8.3`, `Marden §15.1–15.3`). A test as a
  function $\phi : \mathcal{X} \to [0,1]$, with randomised tests and why they
  are needed for exact size in discrete problems. The power function
  $\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$ as the single object that
  describes a test. Unbiased tests, similar tests, and invariant tests as ways
  of restricting the class. $p$-values as random variables, with the
  super-uniformity that holds in discrete problems. Where the fixed-$\alpha$
  framework and the evidential reading of a $p$-value genuinely conflict, and
  what Fisher and Neyman actually disagreed about.
- **research** (`docs/research/causality-and-experiments.md`,
  `docs/research/statistics-in-llms.md`). E-values and the betting view of
  evidence, and what they fix about optional stopping. The 2019 arguments to
  retire statistical significance and what changed. In machine learning:
  significance testing of benchmark differences, watermark detection as a
  hypothesis test with a null of unwatermarked text, and membership inference as
  a test.

---

## 19-optimal-tests

Demo: `power-and-p`, once, in `postgrad.md`, only if it earns its place.

- **school** (`12.pdf ch. 9`). Kept short and intuitive, near the lower word
  limit. Two different tests of the same hypothesis, and the observation that
  at the same error rate one catches more real effects than the other. Power
  introduced as the thing being compared. The likelihood ratio described in
  words as "how much more probable is the data under one story than the other".
  No proofs. One worked comparison with numbers.
- **undergrad** (`Wackerly §10.10–10.11`). The Neyman-Pearson lemma for a
  simple null against a simple alternative, stated and proved by the direct
  argument on the rejection region. The likelihood ratio test in general, with
  $\lambda = \sup_{\Theta_0} L / \sup_{\Theta} L$, and $-2\log\lambda$
  approximately chi-square with degrees of freedom equal to the difference in
  dimension. Worked cases: normal mean, normal variance. Monotone likelihood
  ratio and uniformly most powerful one-sided tests, with the exponential
  family as the setting where this works.
- **postgrad** (`Casella & Berger §8.3`, `Marden ch. 21–22`). Neyman-Pearson
  with randomisation, giving existence and essential uniqueness of the most
  powerful test at exact size. Karlin-Rubin for one-sided hypotheses under
  monotone likelihood ratio. The non-existence of a uniformly most powerful
  test for two-sided alternatives, and unbiasedness as the restriction that
  restores one. Invariance and uniformly most powerful invariant tests. The
  asymptotic trio: likelihood ratio, Wald, and score, their common chi-square
  limit, their disagreement in finite samples, and which is invariant to
  reparameterisation. Wilks' theorem with its conditions, and the boundary case
  where it fails.
- **research** (`docs/research/theoretical-frontiers.md`). Optimality under
  computational constraints. Minimax testing and detection boundaries. E-values
  and growth-rate-optimal betting as a replacement for the Neyman-Pearson
  criterion under optional stopping. In machine learning: likelihood-ratio
  statistics in membership inference and contamination detection, and
  out-of-distribution detection as a testing problem.

---

## 20-counts-and-categories

- **school** (`12.pdf ch. 9`, `Weiss ch. 13`). Data as counts in categories.
  The chi-square statistic $\sum (O - E)^2 / E$ with observed and expected
  counts named. Goodness of fit against a stated distribution. The test of
  independence in a two-way table, with the expected count formula
  $R_i C_j / n$ and the degrees of freedom $(r-1)(c-1)$ explained by counting
  what is free. The worked example does one full independence test on a
  three-by-two table. The rule that expected counts should be at least five.
- **undergrad** (`Wackerly §14.1–14.4`, `Weiss ch. 13`). The multinomial model.
  Derive why Pearson's statistic is approximately chi-square by the multivariate
  central limit theorem, at least in outline. Degrees of freedom as categories
  minus one minus parameters estimated. Goodness of fit with estimated
  parameters. Tests of independence and homogeneity, which share arithmetic and
  differ in sampling design, a distinction worth making carefully. Fisher's
  exact test for small tables. Residuals from a chi-square test as a diagnostic.
- **postgrad** (`Casella & Berger §10.3`, `Marden §16.1, ch. 17`). Pearson's
  statistic as a score test, and the likelihood ratio statistic $G^2$ as its
  asymptotic equivalent, with the difference between them at finite $n$. The
  multinomial as an exponential family and the geometry of the simplex.
  Conditional inference: the hypergeometric distribution arising by conditioning
  on the margins, which is what makes Fisher's exact test exact, and the debate
  about whether conditioning on the margins is right. Log-linear models for
  contingency tables. Where the chi-square approximation fails: sparse tables,
  and large tables with many small expected counts.
- **research** (`docs/research/causality-and-experiments.md`). Inference for
  sparse contingency tables and high-dimensional categorical data. Randomisation
  and permutation tests as the exact alternative. In machine learning:
  goodness-of-fit testing for generative models over discrete outputs,
  calibration tests binned into categories, and confusion matrices as
  contingency tables with the corresponding tests.

---

## 21-many-tests-at-once

Demo: `multiple-testing`, once, in `undergrad.md`.

- **school** (`Weiss ch. 9`). Concrete and short. If a test rejects wrongly 5%
  of the time, then twenty independent tests of true nulls will produce about
  one false alarm, and the arithmetic $1 - 0.95^{20} \approx 0.64$ is the whole
  lesson. The jelly-bean problem told plainly. The Bonferroni fix as dividing
  the level by the number of tests. Why testing many things and reporting the
  one that worked is not honest. Worked example with the arithmetic above.
- **undergrad** (`Weiss ch. 9`, `Wackerly §10.6`). The family-wise error rate
  defined. Bonferroni, and its validity by Boole's inequality with no
  independence assumption. Šidák under independence. Holm's step-down
  procedure, and why it dominates Bonferroni. The false discovery rate as a
  different target, with the Benjamini-Hochberg procedure stated as an
  algorithm and applied to a list of $p$-values by hand. When you want
  family-wise error and when you want false discovery rate. $p$-hacking, the
  garden of forking paths, and preregistration.
- **postgrad** (`Marden ch. 16`). The Benjamini-Hochberg proof sketch, and its
  validity under independence and under positive regression dependence, with
  Benjamini-Yekutieli for arbitrary dependence and the $\log m$ price it pays.
  The false discovery rate as an empirical Bayes quantity, following Efron:
  the local false discovery rate and the two-groups model. Storey's estimate of
  the null proportion $\pi_0$. Selective inference: conditioning on the
  selection event, and the polyhedral lemma for the lasso. The knockoff filter
  as finite-sample false discovery rate control.
- **research** (`docs/research/causality-and-experiments.md`,
  `docs/research/statistics-in-llms.md`). E-value based false discovery rate
  control and its robustness to dependence. Online multiple testing with alpha
  investing. The replication crisis: what was measured, what was tried, and
  what the evidence says about what worked. In machine learning: leaderboard
  overfitting and the winner's curse in model selection, repeated evaluation
  against a fixed test set, and adaptive data analysis.

---

## 22-the-linear-model

Demo: `least-squares-line`, once, in `undergrad.md`.

- **school** (`12.pdf ch. 10`, `Weiss ch. 15–16`). Regression with more than
  one predictor, described rather than derived. Analysis of variance as the
  one-way case: several groups, the question of whether their means differ, the
  decomposition of total variation into between-group and within-group parts,
  the ANOVA table with its sums of squares, degrees of freedom, mean squares,
  and $F$ ratio. The assumptions listed. Worked example: a complete one-way
  ANOVA table for three small groups, computed and read.
- **undergrad** (`Wackerly §11.5–11.14`, `Weiss ch. 15–16`). The model in
  matrix form $\mathbf{y} = X\boldsymbol\beta + \boldsymbol\varepsilon$ with
  the assumptions on $\boldsymbol\varepsilon$. The normal equations and
  $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top \mathbf{y}$. Unbiasedness and
  $\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2 (X^\top X)^{-1}$. The
  Gauss-Markov theorem stated, with what "best linear unbiased" does and does
  not claim. $t$ tests on individual coefficients and $F$ tests on groups of
  them, with the general linear hypothesis. ANOVA shown to be regression on
  indicator variables, so the $F$ test is the same test. Confidence intervals
  for a mean response and prediction intervals for a new observation, and why
  they differ. Diagnostics: residual plots, leverage, Cook's distance.
- **postgrad** (`Casella & Berger §11.3, ch. 12`, `Marden ch. 12`). Least
  squares as projection onto $\operatorname{col}(X)$, with $H$ idempotent and
  symmetric. The distribution theory: $\hat{\boldsymbol\beta}$ normal,
  $\text{RSS}/\sigma^2$ chi-square, and the two independent, all from Cochran's
  theorem applied to complementary projections. The general linear hypothesis
  $H_0 : C\boldsymbol\beta = \mathbf{d}$ and the $F$ statistic as a ratio of
  projections onto nested subspaces. Rank deficiency, generalised inverses, and
  estimability. Generalised least squares under a known covariance.
  Gauss-Markov proved, and what it costs relative to maximum likelihood under
  non-normal errors.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/bayes-decisions-and-shrinkage.md`). Regression when $p$ is
  comparable to or larger than $n$: minimum-norm interpolation, ridgeless
  limits, and the proportional asymptotics that describe them. Robust and
  heteroskedasticity-consistent standard errors. In machine learning: the
  linear model as the setting where generalisation phenomena get proved, linear
  probes, and the final layer of a network as a regression.

---

## 23-generalised-linear-models

- **school** (`12.pdf ch. 9`, `Weiss ch. 13`). Approachable and short, near the
  lower word limit. When the thing you are predicting is a yes or a no, a
  straight line gives predictions outside zero and one, which is a problem you
  can see on a plot. The idea of modelling the odds instead, and the logistic
  curve as the result. Odds and log-odds explained with numbers. Reading a
  fitted logistic coefficient as a multiplier on the odds. Counts and the
  Poisson case named. Worked example: convert probabilities to odds and
  log-odds, then read one fitted model's prediction.
- **undergrad** (`Wackerly §11.x regression background`, plus GLM material).
  The three components of a generalised linear model: a response distribution
  from an exponential family, a linear predictor $\eta = \mathbf{x}^\top\boldsymbol\beta$,
  and a link function $g$ with $g(\mu) = \eta$. Logistic regression derived, with
  the log-likelihood, the score, and the interpretation of coefficients as
  log-odds ratios. Poisson regression with the log link, and the offset for
  exposure. The canonical link and why it makes the score tidy. Fitting by
  iteratively reweighted least squares, described as Newton's method on the
  log-likelihood. Deviance as the generalised residual sum of squares.
  Overdispersion and quasi-likelihood.
- **postgrad** (`Casella & Berger §3.4`, `Marden ch. 12`). The exponential
  dispersion family and the mean-variance relationship
  $\operatorname{Var}(Y) = a(\phi)V(\mu)$ that it forces. Canonical links and
  the concavity of the log-likelihood that follows, giving a unique maximum.
  Fisher scoring equals iteratively reweighted least squares, shown. Asymptotic
  inference: Wald, score, and likelihood ratio in the generalised linear model,
  and deviance differences as likelihood ratio statistics. Separation in
  logistic regression sending the maximum likelihood estimate to infinity, with
  Firth's penalised likelihood as the repair. Quasi-likelihood and generalised
  estimating equations as inference without a full likelihood.
- **research** (`docs/research/statistics-in-llms.md`,
  `docs/research/bayes-decisions-and-shrinkage.md`). Generalised linear models
  in high dimensions, and the proportional-regime corrections to maximum
  likelihood for logistic regression. In machine learning: the softmax layer as
  multinomial logistic regression, cross-entropy as the deviance, calibration
  of predicted probabilities and why modern networks are miscalibrated, and
  temperature scaling as a one-parameter recalibration.

---

## 24-resampling-and-rank-methods

Demo: `bootstrap-resampler`, once, in `school.md` or `undergrad.md`.

- **school** (`Weiss ch. 9 background`). Concrete and short. The idea of a
  permutation test told as a physical procedure: if the labels do not matter,
  shuffle them and see how often you get a difference as big as the one you
  observed. Worked with a tiny dataset where the reader can count the
  arrangements. The bootstrap told as "sample from your sample" and used to get
  a spread for a median, which has no simple formula. No distribution
  assumptions anywhere, which is the point.
- **undergrad** (`Weiss ch. 9–10`, `Marden ch. 17`). The permutation test in
  general, with exactness under the null of exchangeability, and the
  randomisation distribution. The Wilcoxon rank-sum and signed-rank tests, with
  what they actually test and their efficiency relative to the $t$ test. The
  nonparametric bootstrap: the plug-in principle, resampling with replacement,
  the bootstrap standard error, and percentile and basic intervals. Where the
  bootstrap fails, with the maximum of a uniform sample as the standard
  example. The number of resamples needed and why it is a computation choice
  rather than a statistical one.
- **postgrad** (`Marden ch. 17`, `Casella & Berger §10.1.4`). The bootstrap as
  substituting $\mathbb{P}_n$ for $P$ in a functional, with consistency
  following from Hadamard differentiability and the functional delta method.
  Edgeworth expansions and the second-order accuracy of the studentised
  bootstrap, which is why bootstrap-$t$ and BCa beat the percentile method.
  Failure conditions: non-smooth functionals, extremes, and dependent data,
  with the block bootstrap as the repair. Randomisation tests as exact
  conditional tests. Asymptotic relative efficiency of rank tests, and the
  result that the Wilcoxon test's efficiency relative to the $t$ test never
  falls below 0.864.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/causality-and-experiments.md`). Conformal prediction as the
  modern distribution-free framework, resting on exchangeability exactly as
  permutation tests do. Bootstrap in high dimensions and the Chernozhukov,
  Chetverikov, and Kato multiplier bootstrap. In machine learning: bootstrap
  confidence intervals on evaluation metrics, permutation tests for feature
  importance, and resampling for uncertainty when no likelihood is available.

---

## 25-model-selection-and-regularisation

Demo: `bias-variance`, once, in `undergrad.md`.

- **school** (`Weiss ch. 15`). Short and picture-led. Fitting a wiggly curve
  through every point and why that is worse than a straight line, shown with a
  plot description and a story about memorising past exam papers. Training
  error against error on new data. Holding data back to test. Adjusted $R^2$
  named as a first correction. The trade-off stated in words: too simple misses
  the pattern, too complex chases the noise.
- **undergrad** (`Weiss ch. 15`, `Wackerly §11.x`). Bias, variance, and
  irreducible error, with the decomposition of expected prediction error.
  Training error is biased downwards as an estimate of test error, and why. The
  validation set, $k$-fold cross-validation, and leave-one-out with its
  closed form for linear models. AIC and BIC stated with their penalties
  $2k$ and $k\log n$, and what each is trying to do, one estimating prediction
  error and one approximating a Bayes factor. Ridge regression with its closed
  form and the bias it accepts for variance. The lasso and why the $\ell_1$
  penalty produces exact zeros, explained geometrically.
- **postgrad** (`Marden ch. 16`, `Casella & Berger §7.3.3`). AIC derived as an
  estimate of expected Kullback-Leibler divergence, and BIC as a Laplace
  approximation to the marginal likelihood, so their disagreement is a
  difference of target rather than a difference of penalty. Consistency against
  efficiency in model selection, and the theorem that no procedure is both.
  Cross-validation theory and its failure modes, including selection bias when
  the same folds pick and evaluate. Ridge as a Bayes estimator under a normal
  prior. Lasso theory: the restricted eigenvalue condition, the oracle
  inequality with rate $\sqrt{s\log p / n}$, and why inference after the lasso
  needs debiasing. Double descent and benign overfitting.
- **research** (`docs/research/bayes-decisions-and-shrinkage.md`,
  `docs/research/theoretical-frontiers.md`). Benign overfitting and the
  conditions on the spectrum that make interpolation harmless. Implicit
  regularisation of gradient descent. Post-selection inference. In machine
  learning: scaling laws as an empirical model-selection theory, weight decay,
  early stopping as regularisation, and low-rank adaptation as a constrained
  parameterisation.

---

## 26-causal-questions

- **school** (general). Correlation against causation, revisited with the tools
  the reader now has. The confounder explained with a concrete three-variable
  example the reader can hold in mind. Why a randomised experiment settles the
  question: randomisation makes the two groups alike in every respect,
  measured and unmeasured, on average. Control groups, blinding, and the
  placebo. Observational studies and what they can and cannot support.
  Simpson's paradox with a worked two-way table where the direction reverses.
- **undergrad** (`docs/research/causality-and-experiments.md` for framing,
  plus standard material). Potential outcomes $Y(1)$ and $Y(0)$, the individual
  treatment effect, and the fundamental problem that you observe one of them.
  The average treatment effect. Randomisation giving
  $\mathbb{E}[Y(1) - Y(0)] = \mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]$.
  Confounding stated as dependence between treatment and potential outcomes.
  Ignorability and the propensity score. Adjustment by stratification and by
  regression, and why adjusting for a collider makes things worse. Blocking and
  factorial designs.
- **postgrad** (`docs/research/causality-and-experiments.md`). Structural causal
  models, directed acyclic graphs, and the do-operator. $d$-separation. The
  backdoor and frontdoor criteria, each stated and applied. Instrumental
  variables and the local average treatment effect with its four assumptions.
  Difference-in-differences and regression discontinuity as identification
  strategies with their own assumptions. The relation between the potential
  outcomes and graphical frameworks: consistency, positivity, and where the two
  languages say the same thing in different words. Sensitivity analysis for
  unmeasured confounding.
- **research** (`docs/research/causality-and-experiments.md`). Double and
  debiased machine learning, Neyman orthogonality, and cross-fitting.
  Heterogeneous treatment effects and policy learning. Interference and network
  effects. In machine learning: activation patching and causal mediation in
  interpretability, ablation as intervention, and the question of what it means
  to say a model "uses" a feature.

---

## 27-data-in-time

- **school** (`12.pdf ch. 11–13`). Time series as observations in order. The
  four components: trend, seasonal, cyclical, and irregular. Moving averages
  for smoothing, and fitting a linear trend by least squares. Index numbers:
  what a price index is, Laspeyres and Paasche, and the consumer price index as
  the worked example. Statistical quality control: variation with an assignable
  cause against chance variation, the $\bar X$ and $R$ control charts with
  three-sigma limits, and reading an out-of-control signal. The worked example
  builds one control chart from a small table of subgroup means.
- **undergrad** (standard time series material). Why independence fails and
  what it costs: the variance of a mean under positive autocorrelation and the
  effective sample size. Stationarity, weak and strict. The autocorrelation
  function and the correlogram. Autoregressive and moving average models, with
  AR(1) worked, including its autocorrelation $\rho_k = \phi^k$ and the
  stationarity condition $|\phi| < 1$. Differencing to remove a trend. Spurious
  regression between two independent random walks, which is the practical
  warning of the tier. Exponential smoothing and forecasting with intervals
  that widen.
- **postgrad** (standard time series theory). Stationary processes in the
  $L^2$ sense, the spectral representation, and the Wold decomposition.
  Ergodic theorems as the replacement for the law of large numbers under
  dependence. Central limit theorems for mixing sequences and the long-run
  variance, with Newey-West as the estimator. Unit roots, cointegration, and
  the non-standard limiting distributions that follow. Sequential analysis:
  Wald's sequential probability ratio test and its optimality, and CUSUM for
  changepoint detection.
- **research** (`docs/research/theoretical-frontiers.md`,
  `docs/research/causality-and-experiments.md`). Anytime-valid inference,
  confidence sequences, and e-processes as the modern account of "testing while
  the data keeps arriving", which is what a control chart was reaching for.
  Changepoint detection with guarantees. Conformal prediction under distribution
  shift and for time series. In machine learning: monitoring a deployed model,
  sequential A/B testing with continuous monitoring, and drift detection.

---

## 28-statistics-inside-language-models

This chapter closes the book, so it names earlier chapters by title and shows
where each one went. Draw on `docs/research/statistics-in-llms.md` throughout,
and on the other three notes where they fit.

- **school**. Written for a student who has read the school tier of this book
  and has used a chatbot. What "predicting the next word" means, with a
  concrete sentence and a probability over candidate next words. That training
  is choosing the parameters that make the real text most probable, which is
  the likelihood idea from chapter 14. That sampling from the prediction is
  drawing from a distribution, which is chapter 7. That a benchmark score is an
  average over a sample of questions and therefore carries a standard error,
  which is chapters 1 and 11. No machine learning background assumed, and no
  linear algebra.
- **undergrad**. Cross-entropy training as maximum likelihood under the
  autoregressive factorisation $p(x_{1:T}) = \prod_t p(x_t \mid x_{<t})$, made
  explicit. Perplexity as exponentiated average negative log-likelihood.
  Temperature and top-$p$ sampling as reshaping a distribution. Scaling laws as
  a regression fit on log-log axes, with the estimation questions that raises.
  Calibration of predicted probabilities and the reliability diagram. Benchmark
  scores as estimates, with paired comparison and standard errors.
- **postgrad**. The softmax layer as a multinomial exponential family.
  Preference learning: the Bradley-Terry model for pairwise comparisons, its
  likelihood, and the reward model as its fitted parameter; direct preference
  optimisation as the same objective reparameterised. Importance sampling and
  variance reduction in policy-gradient estimators. Speculative decoding as an
  exact rejection-sampling identity. Conformal prediction applied to generated
  outputs. Watermark detection as a hypothesis test with a specified null.
- **research**. The open problems, drawn from `docs/research/statistics-in-llms.md`,
  with links. Where classical statistical theory has no answer for these
  models, and where it has one that the field has not adopted. Close the book:
  say what the reader now has and what the reader should read next.
