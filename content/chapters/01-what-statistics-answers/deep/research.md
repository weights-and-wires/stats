---
tier: research
minutes: 27
sources:
  - title: "Meng (2018), Statistical paradises and paradoxes in big data (I)"
    url: "https://doi.org/10.1214/18-AOAS1161SF"
  - title: "Elliott and Valliant (2017), Inference for nonprobability samples"
    url: "https://doi.org/10.1214/16-STS598"
  - title: "Chen, Li, and Wu (2020), Doubly robust inference with non-probability survey samples"
    url: "https://arxiv.org/abs/1805.06432"
  - title: "Angelopoulos, Bates, Fannjiang, Jordan, and Zrnic (2023), Prediction-powered inference"
    url: "https://arxiv.org/abs/2301.09633"
  - title: "Shimodaira (2000), Improving predictive inference under covariate shift by weighting the log-likelihood function"
    url: "https://doi.org/10.1016/S0378-3758(00)00115-4"
  - title: "Lipton, Wang, and Smola (2018), Detecting and correcting for label shift with black box predictors"
    url: "https://arxiv.org/abs/1802.03916"
  - title: "Rogan and Gladen (1978), Estimating prevalence from the results of a screening test"
    url: "https://pubmed.ncbi.nlm.nih.gov/623091/"
  - title: "Miller (2024), Adding error bars to evals"
    url: "https://arxiv.org/abs/2411.00640"
  - title: "Little, West, Boonstra, and Hu (2020), Measures of the degree of departure from ignorable sample selection"
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7750890/"
  - title: "Zrnic and Candès (2024), Active statistical inference"
    url: "https://arxiv.org/abs/2403.03208"
  - title: "Li and Ding (2017), General forms of finite population central limit theorems with applications to causal inference"
    url: "https://arxiv.org/abs/1610.04821"
---

## Meng's identity, derived and put to work

The core tier quoted the data defect decomposition. Its proof is three lines,
and the proof is the reason it matters, because it is an identity rather than
a bound.

Index a finite population by $j = 1,\dots,N$ with values $Y_j$, and let $R_j \in
\{0, 1\}$ record whether unit $j$ is in your data, by any mechanism at all. Let
$n = \sum_j R_j$ and $f = n/N$. Let $J$ be uniform on $\{1,\dots,N\}$, and write
$\mathbb{E}_J$, $\operatorname{Cov}_J$, and $\rho_{R,Y}$ for moments over the
population index, with divisor $N$. Then

$$\bar Y_n - \bar Y_N = \frac{\mathbb{E}_J[RY]}{\mathbb{E}_J[R]} - \mathbb{E}_J[Y] = \frac{\operatorname{Cov}_J(R, Y)}{\mathbb{E}_J[R]} = \rho_{R,Y}\cdot\sqrt{\frac{1-f}{f}}\cdot\sigma_Y$$

using $\mathbb{E}_J[R] = f$ and $\sigma_R = \sqrt{f(1-f)}$. The identity needs
only $0 < n < N$, with $\sigma_Y$ and the correlation computed with divisor $N$.
Nothing is random yet and nothing is approximated. The three factors are data quality,
data quantity, and problem difficulty.

Randomness enters through $R$. For a fixed $n$, or conditionally on $n$ when the
mechanism lets $n$ vary, the mean squared error over the
selection mechanism is $\mathbb{E}_R[\rho_{R,Y}^2]\,(1-f)\sigma_Y^2/f$. Under
simple random sampling, matching this against the finite population variance
$(\sigma_Y^2/n)(N-n)/(N-1)$ gives $\mathbb{E}_R[\rho_{R,Y}^2] = 1/(N-1)$
exactly. A random sample has a defect correlation of order $N^{-1/2}$, and that
is the only scale at which $\sqrt{n}$ asymptotics describe the error. Equating
the biased design's mean squared error with that of a simple random sample of
size $n_{\text{eff}} \ll N$ gives the effective sample size

$$n_{\text{eff}} \approx \frac{f}{1-f}\cdot\frac{1}{\mathbb{E}_R[\rho_{R,Y}^2]}$$

**A worked instance.** A platform surveys $n = 500{,}000$ of its $N = 50$
million users about a yes-or-no behaviour, so $f = 0.01$ and $\sigma_Y \le
0.5$. Suppose opting in is very slightly associated with the answer:
$\rho_{R,Y} = 0.002$. The error is $0.002 \times \sqrt{99} \times 0.5 \approx
0.0099$, about one percentage point. The nominal standard error,
$\sqrt{0.25/500{,}000} \approx 0.07$ points, understates it by a factor of 14,
which is approximately the ratio of $0.002$ to the random-sample scale
$N^{-1/2} \approx 0.00014$. The two differ by the factor $\sqrt{1-f}$. The effective sample size is $(0.01/0.99)/0.002^2
\approx 2{,}525$. Half a million responses are worth about 2,500 random ones.
Hold $n$ and $\rho_{R,Y}$ fixed and let $N$ grow, and the error grows like
$\sqrt{N}$. Meng calls this the law of large populations.

## Bounds that need no model

Before bringing in assumptions, it pays to know what the data say without any.

**Worst-case bounds for non-response.** Let $Y \in [0, 1]$, let $r$ be the
response rate, and let $m_1$ be the respondents' mean. The population mean is
$\mu = r m_1 + (1-r) m_0$, where $m_0$ is the non-respondents' mean, about
which the data say nothing beyond $m_0 \in [0,1]$. So

$$\mu \in \big[\, r m_1,\; r m_1 + (1 - r) \,\big]$$

These are Manski's worst-case bounds. They are sharp, since each endpoint is
attained by some $m_0$, and their width $1 - r$ does not shrink with $n$. With
$r = 0.3$ and $m_1 = 0.7$, the population mean lies anywhere in $[0.21, 0.91]$.

**Bounds from an auxiliary variable.** Suppose a variable $Z$ is known for the
whole population, so $\rho_{R,Z} = a$ is computable, and an external study
supplies $\kappa = \rho_{Y,Z}$. The $3 \times 3$ correlation matrix of
$(R, Y, Z)$ must be positive semidefinite. Its determinant condition
$1 + 2a\kappa\rho - a^2 - \kappa^2 - \rho^2 \ge 0$ solves to

$$\rho_{R,Y} \in \Big[\, a\kappa - \sqrt{(1-a^2)(1-\kappa^2)},\; a\kappa + \sqrt{(1-a^2)(1-\kappa^2)} \,\Big]$$

With $a = 0.05$ and a strong proxy, $\kappa = 0.9$, the interval is
$[-0.39, 0.48]$. Even with $\kappa = 0.99$ it is $[-0.091, 0.190]$. Compare this
with the worked instance, where a defect correlation of 0.002 already cost a
factor of 14. The positive-semidefinite condition is necessary, not sufficient:
a binary $R$ with $f = 0.01$ adds constraints of its own, so the sharp interval
may be narrower, but only the correlation structure is used here, and even this
interval is far too wide to help. Model-free reasoning cannot certify a defect correlation at the
scale that matters, so every practical method adds an assumption. The standard
one is missingness at random given $Z$, $R \perp Y \mid Z$, which is untestable
from the selected data.

## Anchored estimators: doubly robust and prediction-powered

Two estimator families dominate the practical literature, and both combine a
large, cheap, biased dataset with a small anchor of known provenance.

**Doubly robust estimation.** Chen, Li, and Wu take a non-probability sample $A$
with $(X, Y)$ and a probability sample $B$ with $X$ and design weights $d_i$.
Fit a propensity $\tilde\pi(x)$ for membership of $A$ and an outcome model
$m(x)$, and estimate the mean by

$$\hat\mu_{\mathrm{DR}} = \frac{1}{N}\sum_{i \in A}\frac{y_i - m(x_i)}{\tilde\pi(x_i)} + \frac{1}{N}\sum_{i \in B} d_i\, m(x_i)$$

At the population level, with $\pi(x) = P(R = 1 \mid X = x)$ and $\mu(x) =
\mathbb{E}[Y \mid X = x]$, iterated expectations and $R \perp Y \mid X$ give
the bias

$$\mathbb{E}\left[\frac{R\,(Y - m(X))}{\tilde\pi(X)} + m(X) - Y\right] = \mathbb{E}\left[\left(\frac{\pi(X)}{\tilde\pi(X)} - 1\right)\big(\mu(X) - m(X)\big)\right]$$

which vanishes if either model is right. The identity needs positivity:
$\tilde\pi(x)$ must stay bounded away from zero, relative to the sampling
fraction of $A$, wherever $X$ has mass. When both models are estimated, the bias
is a product of two errors. If each nuisance estimate converges faster than
$n^{-1/4}$, where $n$ is the smaller of the two sample sizes used to fit them, and the fits are arranged so that they do not reuse the data they
are evaluated on, the product is $o(n^{-1/2})$ and the estimator keeps its
$\sqrt{n}$ rate. That product structure is the technique to
take away. It recurs in causal inference and in double machine learning, and it
is the reason flexible estimators of nuisance functions can still give valid
intervals.

**Prediction-powered inference.** Take $n$ labelled pairs $(X_i, Y_i)$ and
$N$ unlabelled $\tilde X_j$, all drawn from one distribution, and a predictor
$f$ trained on other data. The estimator of $\theta = \mathbb{E}[Y]$ is

$$\hat\theta_{\mathrm{PP}} = \frac{1}{N}\sum_{j=1}^{N} f(\tilde X_j) - \frac{1}{n}\sum_{i=1}^{n}\big(f(X_i) - Y_i\big)$$

It is unbiased for any $f$, since the second average corrects the first by the
predictor's mean error. The two samples are independent, so

$$\operatorname{Var}(\hat\theta_{\mathrm{PP}}) = \frac{\operatorname{Var}(f(X))}{N} + \frac{\operatorname{Var}(Y - f(X))}{n}$$

With $n = 500$, $N = 50{,}000$, $\operatorname{Var}(Y) = 0.25$,
$\operatorname{Var}(f(X)) = 0.16$, and residual variance 0.09, the variance is
$3.2 \times 10^{-6} + 1.8 \times 10^{-4} \approx 1.83 \times 10^{-4}$. The
standard error falls from 0.0224 to 0.0135, the value of about 1,365 labels.
The classical object is the survey sampler's difference estimator,
$\sum_{U} m(x_j) + \sum_{i \in s}(y_i - m(x_i))/\pi_i$, with a population
register playing the unlabelled set. It became prediction-powered inference
when the register became a pool of unlabelled data and the working model
became a neural network. Its guarantee still rests on this chapter's
assumption: the labelled sample must be a random sample from the population
the unlabelled data represent.

## Evaluation and shift, worked through

**A benchmark is a clustered sample.** Model $A$ and model $B$ answer the same
$n = 400$ items with accuracies near 70%, so each per-item score has variance
about $0.21$. If the two models' per-item correctness has correlation 0.6, the
paired difference has standard error
$\sqrt{(0.21 + 0.21 - 2 \times 0.6 \times 0.21)/400} \approx 0.020$, against
$0.032$ unpaired. If the items come in reading passages of $m = 5$ with
intraclass correlation 0.3, the design effect from the undergraduate tier's
deeper section is $1 + 4 \times 0.3 = 2.2$, and every standard error grows by
$\sqrt{2.2} \approx 1.48$, which assumes the paired differences share the
scores' intraclass correlation. Pairing shrinks the standard error by a factor
of about 1.6 and clustering inflates it by about 1.5. With these numbers the two
nearly cancel: a report that ignored both would give 0.032 against a correct
$0.020 \times 1.48 \approx 0.030$, right by accident. Change either correlation
and the accident disappears, which is why Miller's recommendations amount to
computing this design-based standard error rather than hoping for a
cancellation.

**Covariate shift is unequal-probability sampling.** Under covariate shift the
training law $P$ and the target law $Q$ share $Y \mid X$ and differ in $X$.
Then $\mathbb{E}_Q[\ell] = \mathbb{E}_P[w(X)\,\ell]$ with $w = dQ_X/dP_X$, which
is Shimodaira's importance weighting and, term for term, a Horvitz-Thompson
estimator with inclusion probabilities proportional to $1/w$. Kish's effective
sample size for weights, $n_{\text{eff}} = (\sum_i w_i)^2/\sum_i w_i^2 =
n/(1 + \mathrm{CV}_w^2)$, measures the cost. Weights of 1 on half the sample and
3 on the other half give $n_{\text{eff}} = 0.8n$.

**Label shift is a screening-test correction.** Under label shift the law of
$X \mid Y$ is shared and the class prevalences differ. With a fixed classifier,
the target distribution of predicted labels is $\nu = Cq$, where $C_{ij} =
P_{\text{source}}(\hat y = i \mid y = j)$ and $q$ holds the target prevalences,
so $\hat q = C^{-1}\hat\nu$. That is Lipton, Wang, and Smola's black box shift
estimator. In the binary case it is the Rogan-Gladen correction from
epidemiology, with sensitivity $\mathrm{Se}$ and specificity $\mathrm{Sp}$:

$$p = \frac{p_{\text{obs}} + \mathrm{Sp} - 1}{\mathrm{Se} + \mathrm{Sp} - 1}$$

The correction needs $\mathrm{Se} + \mathrm{Sp} > 1$, a classifier better than
chance, and an estimate outside $[0, 1]$ is truncated to the nearest end. A
classifier with $\mathrm{Se} = 0.9$ and $\mathrm{Sp} = 0.8$ that flags 35% of a target
population implies a prevalence of $0.15/0.7 \approx 0.214$.

## A map of the literature

The following lines of work each settled one piece of the question this chapter
asks.

- **Non-probability samples as a survey problem.** Elliott and Valliant (2017)
  organise the options into quasi-randomisation, which estimates pseudo
  inclusion probabilities, and superpopulation modelling. Chen, Li, and Wu
  (2020) give the doubly robust estimator above, with asymptotic theory for
  propensity scores estimated from both samples.
- **Quantifying the damage.** Meng (2018) gives the exact identity and the law
  of large populations. Bradley and colleagues (2021) measure the defect on
  vaccine uptake against an administrative benchmark.
- **Combining a small anchor with a large model.** Angelopoulos and colleagues
  (2023) give prediction-powered intervals for means, quantiles, and regression
  coefficients with no assumption on the predictor.
- **Shift between training and deployment.** Shimodaira (2000) introduces
  importance-weighted likelihood under covariate shift. Lipton, Wang, and Smola
  (2018) give consistent label shift estimation from a black box classifier.
- **Evaluation as sampling.** Miller (2024) sets out clustered and paired
  standard errors for benchmark scores.

## Open problems at a finer grain

**Sensitivity analysis on the defect correlation's own scale.** The identity
makes $\rho_{R,Y}$ the whole problem, and the positive-semidefinite bounds show
that auxiliary data alone confine it only to a wide interval. Little, West,
Boonstra, and Hu, in
[Measures of the degree of departure from ignorable sample selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC7750890/)
(2020), index the departure by a parameter $\phi \in [0, 1]$ in a normal
proxy pattern-mixture model, using only population means of auxiliary
variables, and report the implied bias at $\phi = 0$, $0.5$, and $1$. What that
line leaves open is calibration: which values of the sensitivity parameter are
plausible for a given collection mechanism, and how large a probability anchor
is needed to rule out a given $|\rho_{R,Y}|$ on the $N^{-1/2}$ scale where the
error bites.

**Anchors chosen by an unknown rule.** Prediction-powered inference assumes the
labelled set is a random draw from the same law as the unlabelled set. Zrnic
and Candès, in [Active statistical inference](https://arxiv.org/abs/2403.03208)
(2024), keep validity when labels are chosen by a known, model-driven sampling
rule, by weighting the correction term by the inverse of the known labelling
probability. The open case is a labelling rule that is unknown or only
estimated, as when labels come from a different period or from annotators who
chose what to label. Weighting by an estimated rule costs a Kish-type loss and
adds the estimation error of the rule itself, and how to trade that against the
predictor's gain is not settled.

**What a benchmark is a sample of.** A standard error for a benchmark score, as
in [Miller's framework](https://arxiv.org/abs/2411.00640), needs a
super-population of items, and a random-effects model over items and item
clusters makes that precise. Whether the resulting estimand, the expected score
over the item-generating process, is identifiable from one fixed benchmark, and
how contamination enters as an $R_j$ that depends on the item, are open
modelling questions with direct consequences for how leaderboards report
uncertainty.

**Asymptotics when selection is not a design.** Li and Ding, in
[General forms of finite population central limit theorems](https://arxiv.org/abs/1610.04821)
(2017), give central limit theorems for simple random sampling under general
conditions, including a sampling fraction bounded away from 0 and 1.
Administrative and platform data often have such a fraction with a selection
mechanism that is not a design at all. The identity shows the error is then
driven by $\rho_{R,Y}$ rather than by $n$, and the right sequence of asymptotic
experiments for inference in that regime has no agreed formulation.

## Further reading

- Meng, [Statistical paradises and paradoxes in big data (I)](https://doi.org/10.1214/18-AOAS1161SF)
  (2018). The source of the identity, the effective sample size, and the law of
  large populations, applied to the 2016 US election polls.
- Elliott and Valliant, [Inference for nonprobability samples](https://doi.org/10.1214/16-STS598)
  (2017). A survey of quasi-randomisation and superpopulation approaches, with
  the assumptions each one needs.
- Chen, Li, and Wu, [Doubly robust inference with non-probability survey samples](https://arxiv.org/abs/1805.06432)
  (2020). The estimator in the anchored section, with its asymptotic theory and
  a Pew Research Center application.
- Angelopoulos and colleagues, [Prediction-powered inference](https://arxiv.org/abs/2301.09633)
  (2023). Valid intervals from a small labelled set and a large predicted set,
  for means and beyond.
- Lipton, Wang, and Smola, [Detecting and correcting for label shift with black box predictors](https://arxiv.org/abs/1802.03916)
  (2018). The confusion-matrix inversion above, with consistency results and
  tests for shift.
- Shimodaira, [Improving predictive inference under covariate shift](<https://doi.org/10.1016/S0378-3758(00)00115-4>)
  (2000). The importance-weighting paper that the covariate shift literature
  starts from.
