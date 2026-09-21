# Bayesian statistics, decision theory, and shrinkage

This note surveys eight active research areas at the intersection of Bayesian
inference, statistical decision theory, and high-dimensional estimation. Each
section names the open question, points you to specific papers, and describes
the mental model researchers use when they work in that area.

## Modern Bayesian computation

### The open question

Exact posterior sampling scales poorly with model size, and the approximations
that do scale — variational inference, normalizing flows, simulation-based
inference — trade exactness for speed in ways that are hard to audit. The open
problem is less "which algorithm is fastest" and more "how do you know when an
approximation has failed silently." A variational posterior can look smooth
and confident while missing the bulk of the true posterior mass, and a neural
density estimator trained on simulator draws can generalize poorly outside the
region it was trained on. You need diagnostics that catch these failures
without access to ground truth.

### Work to read

- Matthew D. Hoffman and Andrew Gelman (2014), "The No-U-Turn Sampler:
  Adaptively Setting Path Lengths in Hamiltonian Monte Carlo," *Journal of
  Machine Learning Research* 15(47):1593-1623. [JMLR](https://jmlr.org/papers/v15/hoffman14a.html)
- Michael Betancourt (2017), "A Conceptual Introduction to Hamiltonian Monte
  Carlo." [arXiv:1701.02434](https://arxiv.org/abs/1701.02434)
- David M. Blei, Alp Kucukelbir, and Jon D. McAuliffe (2017), "Variational
  Inference: A Review for Statisticians," *Journal of the American Statistical
  Association* 112(518). [arXiv:1601.00670](https://arxiv.org/abs/1601.00670)
- Yuling Yao, Aki Vehtari, Daniel Simpson, and Andrew Gelman (2018), "Yes, but
  Did It Work? Evaluating Variational Inference," *ICML 2018*.
  [arXiv:1802.02538](https://arxiv.org/abs/1802.02538)
- George Papamakarios, Eric Nalisnick, Danilo Jimenez Rezende, Shakir Mohamed,
  and Balaji Lakshminarayanan (2021), "Normalizing Flows for Probabilistic
  Modeling and Inference," *Journal of Machine Learning Research* 22(57).
  [arXiv:1912.02762](https://arxiv.org/abs/1912.02762)
- Kyle Cranmer, Johann Brehmer, and Gilles Louppe (2020), "The Frontier of
  Simulation-Based Inference," *PNAS* 117(48):30055-30062.
  [arXiv:1911.01429](https://arxiv.org/abs/1911.01429)

### How researchers think about it

You choose a sampler by matching its geometry to the target. Hamiltonian
Monte Carlo (HMC) uses gradient information to propose distant, low-rejection
moves, and the No-U-Turn Sampler (NUTS) removes the need to hand-tune a
trajectory length by detecting when a trajectory starts to double back on
itself. Both work well when the posterior is smooth and finite-dimensional,
which is why Stan and PyMC default to them. When the posterior lives over a
simulator's parameters and you can only draw samples rather than evaluate a
likelihood, you turn to simulation-based inference (SBI): you train a neural
conditional density estimator — normalizing flows are the standard choice —
to approximate the posterior or likelihood ratio directly from
simulator draws, then amortize that cost across many datasets.

Variational inference (VI) reframes inference as optimization: pick a
tractable family, and minimize a KL divergence to the true posterior. That
divergence choice under-penalizes missing modes, which is why VI habitually
underestimates posterior variance. You treat a VI fit as a starting hypothesis
rather than a finished answer, and check it with importance-sampling
diagnostics such as Pareto-smoothed importance sampling, which flag when the
variational family is too far from the truth to correct by reweighting. The
common thread across HMC, VI, and SBI is that none of them is trustworthy
without a diagnostic step built into the workflow, not bolted on afterward.

## Prior choice and objective Bayes

### The open question

There is no prior that is simultaneously uninformative, proper, and
well-behaved across every parameterization and every quantity you might want
to report. Reference priors formalize "let the data dominate" for a specific
parameter of interest, but a prior optimized for one parameter can behave
badly for another in the same model. Weakly informative priors sidestep the
formalism by encoding only qualitative scientific knowledge, which raises a
different question: how do you check that a prior is doing what you think it
does, before you have seen the data it will be combined with?

### Work to read

- James O. Berger, José M. Bernardo, and Dongchu Sun (2015), "Overall
  Objective Priors," *Bayesian Analysis* 10(1):189-221.
  [arXiv:1504.02689](https://arxiv.org/abs/1504.02689)
- Andrew Gelman, Aleks Jakulin, Maria Grazia Pittau, and Yu-Sung Su (2008), "A
  Weakly Informative Default Prior Distribution for Logistic and Other
  Regression Models," *Annals of Applied Statistics* 2(4).
  [arXiv:0901.4011](https://arxiv.org/abs/0901.4011)
- Sean Talts, Michael Betancourt, Daniel Simpson, Aki Vehtari, and Andrew
  Gelman (2018), "Validating Bayesian Inference Algorithms with
  Simulation-Based Calibration." [arXiv:1804.06788](https://arxiv.org/abs/1804.06788)
- Andrew Gelman, Aki Vehtari, Daniel Simpson, Charles C. Margossian, Bob
  Carpenter, Yuling Yao, Lauren Kennedy, Jonah Gabry, Paul-Christian Bürkner,
  and Martin Modrák (2020), "Bayesian Workflow."
  [arXiv:2011.01808](https://arxiv.org/abs/2011.01808)

### How researchers think about it

You treat the prior as one more modeling choice to test, not as a philosophical
commitment to make once and forget. The prior-predictive check runs the
generative model forward from the prior, before touching the data, and asks
whether the simulated observations look plausible on the scale of the
problem. If the prior predicts blood pressures of ten thousand or stock
returns of a million percent, you tighten it, regardless of whether it is
mathematically "noninformative." Simulation-based calibration extends the same
idea to computation: you simulate parameters from the prior, simulate data
from those parameters, run your inference algorithm, and check that the
resulting posteriors are calibrated on average. A failure indicates a bug or
approximation error in the sampler, not the model.

Bayesian workflow packages the prior, the model, and the diagnostics into an
iterative loop: build a simple model, check it with prior- and
posterior-predictive checks, fit a more complex model, compare, and repeat.
Reference priors remain useful as defaults and as a way to calibrate weakly
informative choices against a formal objective standard, but you rarely use
them as the final word in an applied model — you use them as one anchor point
in that iterative loop.

## Generalised and robust Bayes

### The open question

Standard Bayesian updating assumes the model is correctly specified, and it
degrades in specific, sometimes severe ways when that assumption fails: the
posterior can concentrate confidently on the wrong answer, or refuse to
concentrate at all as more data arrives. Generalized Bayes replaces the
likelihood with a loss function, but that raises a new problem — how much
weight the loss term should get relative to the prior — and there is no
consensus rule for setting it. On the deep-learning side, PAC-Bayes bounds
promise a distribution-free explanation for why heavily overparameterized
classifiers still generalize, but the gap between a bound that is provably
correct and a bound that is numerically informative remains wide for most
network architectures.

### Work to read

- Pier Giovanni Bissiri, Chris C. Holmes, and Stephen G. Walker (2016), "A
  General Framework for Updating Belief Distributions," *Journal of the Royal
  Statistical Society Series B* 78(5):1103-1130.
  [arXiv:1306.6430](https://arxiv.org/abs/1306.6430)
- Peter Grünwald and Thijs van Ommen (2017), "Inconsistency of Bayesian
  Inference for Misspecified Linear Models, and a Proposal for Repairing It,"
  *Bayesian Analysis* 12(4):1069-1103.
  [arXiv:1412.3730](https://arxiv.org/abs/1412.3730)
- Jeffrey W. Miller and David B. Dunson (2018), "Robust Bayesian Inference via
  Coarsening," *Journal of the American Statistical Association*.
  [arXiv:1506.06101](https://arxiv.org/abs/1506.06101)
- Gintare Karolina Dziugaite and Daniel M. Roy (2017), "Computing Nonvacuous
  Generalization Bounds for Deep (Stochastic) Neural Networks with Many More
  Parameters than Training Data," *UAI 2017*.
  [arXiv:1703.11008](https://arxiv.org/abs/1703.11008)
- Pierre Alquier (2024), "User-Friendly Introduction to PAC-Bayes Bounds,"
  *Foundations and Trends in Machine Learning* 17(2):174-303.
  [arXiv:2110.11216](https://arxiv.org/abs/2110.11216)

### How researchers think about it

You start from the observation that Bayes' rule is a special case of a more
general decision-theoretic update: replace the negative log-likelihood with
any loss function tied to the parameter of interest, and you get a Gibbs
posterior that is still a coherent belief distribution, in the sense that it
is the unique update minimizing an expected-loss-plus-KL-divergence objective.
This generalization is useful precisely when the likelihood is wrong, or
inconvenient, or replaced by a robust loss on purpose.

The catch is a free "learning rate" parameter that rescales the loss before it
enters the update. Set it to one and you recover ordinary Bayes, which can be
inconsistent under misspecification — the posterior keeps moving toward
larger and more complex models as data accumulates instead of settling down.
Set it too small and the prior never lets go. The SafeBayes approach tunes
this rate by minimizing a sequential (prequential) prediction error on held-out
predictions, which turns prior-likelihood balance into an empirical question
rather than a philosophical one.

PAC-Bayes bounds work by putting a "posterior" over hypotheses (often network
weights) and bounding population risk by empirical risk plus a KL-divergence
penalty to a reference "prior" over hypotheses. The bound is non-vacuous
exactly when you can find weight distributions that are both accurate and
close to the reference in KL — which experimentally lines up with flat
regions of the loss landscape. You use these bounds less as a certificate
and more as an objective: optimizing a PAC-Bayes bound directly, rather than
training and hoping it applies afterward, is what actually produces
tight, informative bounds.

## Decision theory today

### The open question

Classical decision theory tells you the sample mean is inadmissible in three
or more dimensions — a fact that still surprises people meeting it for the
first time. The open question sixty years later is how far that phenomenon
generalizes, and how to operationalize it: when you have thousands or millions
of simultaneous estimation or testing problems, what is the right amount of
information to borrow across them, and what does "control the error rate"
even mean at that scale.

### Work to read

- Willard James and Charles Stein (1961), "Estimation with Quadratic Loss,"
  *Proceedings of the Fourth Berkeley Symposium on Mathematical Statistics and
  Probability* 1:361-379. [Project Euclid](https://projecteuclid.org/proceedings/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Fourth-Berkeley-Symposium-on-Mathematical-Statistics-and/Chapter/Estimation-with-Quadratic-Loss/bsmsp/1200512173)
- Bradley Efron and Carl Morris (1975), "Data Analysis Using Stein's Estimator
  and Its Generalizations," *Journal of the American Statistical Association*
  70(350):311-319. [DOI: 10.1080/01621459.1975.10479864](https://doi.org/10.1080/01621459.1975.10479864)
- Yoav Benjamini and Yosef Hochberg (1995), "Controlling the False Discovery
  Rate: A Practical and Powerful Approach to Multiple Testing," *Journal of
  the Royal Statistical Society Series B* 57(1):289-300.
  [DOI: 10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)
- Bradley Efron (2007), "Size, Power and False Discovery Rates," *Annals of
  Statistics* 35(4):1351-1377.
  [arXiv:0710.2245](https://arxiv.org/abs/0710.2245)

### How researchers think about it

You picture the Stein phenomenon as information pooling: when you estimate
many means at once, each individual estimate is noisy, but the collection of
estimates carries information about how spread out the true means probably
are. Shrinking each estimate toward a common target — usually the grand mean
— trades a small amount of bias for a larger reduction in variance, and for
three or more simultaneous parameters under squared-error loss, that trade
strictly reduces total risk everywhere. The sample mean is admissible for one
or two parameters and inadmissible for three or more; that dimension
threshold is the surprising part, and it holds regardless of whether the true
means are actually related.

Empirical Bayes gives you a way to choose the shrinkage amount from the data
itself, instead of from a genuine prior belief: you estimate the population
distribution of the parameters as if it were a prior, then shrink toward it.
This is the machinery behind the false discovery rate. Instead of asking "is
this specific test significant," you model the whole collection of test
statistics as a mixture of a null and non-null component, estimate that
mixture from the data, and control the expected proportion of false positives
among your rejections. You think of local fdr and Benjamini-Hochberg's
tail-area FDR as two views of the same two-group empirical Bayes model, one
using an estimated posterior probability of nullity, the other using a
step-up procedure on ordered p-values that achieves a comparable guarantee
without explicitly forming the mixture.

## Sparsity and high-dimensional estimation

### The open question

When the number of predictors exceeds the number of observations, ordinary
least squares does not exist and something else has to fill in the gap. The
lasso and its Bayesian analogues (spike-and-slab priors, the horseshoe) all
assume most coefficients are zero or nearly so, and the open questions are how
weak that sparsity assumption can be while the estimator still recovers the
truth at a near-optimal rate, and how you attach a valid confidence interval
or p-value to a coefficient that was selected by the same procedure you are
now trying to test.

### Work to read

- Peter J. Bickel, Ya'acov Ritov, and Alexandre B. Tsybakov (2009),
  "Simultaneous Analysis of Lasso and Dantzig Selector," *Annals of
  Statistics* 37(4):1705-1732.
  [arXiv:0801.1095](https://arxiv.org/abs/0801.1095)
- Cun-Hui Zhang and Stephanie S. Zhang (2014), "Confidence Intervals for
  Low-Dimensional Parameters in High-Dimensional Linear Models," *Journal of
  the Royal Statistical Society Series B* 76(1):217-242.
  [DOI: 10.1111/rssb.12026](https://doi.org/10.1111/rssb.12026)
- Sara van de Geer, Peter Bühlmann, Ya'acov Ritov, and Ruben Dezeure (2014),
  "On Asymptotically Optimal Confidence Regions and Tests for High-Dimensional
  Models," *Annals of Statistics* 42(3):1166-1202.
  [arXiv:1303.0518](https://arxiv.org/abs/1303.0518)
- Carlos M. Carvalho, Nicholas G. Polson, and James G. Scott (2010), "The
  Horseshoe Estimator for Sparse Signals," *Biometrika* 97(2):465-480.
  [Biometrika](https://academic.oup.com/biomet/article/97/2/465/219397)
- Ismaël Castillo and Aad van der Vaart (2012), "Needles and Straw in a
  Haystack: Posterior Concentration for Possibly Sparse Sequences," *Annals of
  Statistics* 40(4):2069-2101.
  [arXiv:1211.1197](https://arxiv.org/abs/1211.1197)
- Garvesh Raskutti, Martin J. Wainwright, and Bin Yu (2011), "Minimax Rates of
  Estimation for High-Dimensional Linear Regression over ℓq-Balls," *IEEE
  Transactions on Information Theory* 57(10):6976-6994.
  [arXiv:0910.2042](https://arxiv.org/abs/0910.2042)

### How researchers think about it

You justify the lasso's good behavior through a restricted eigenvalue
condition: the design matrix does not need to be well-conditioned overall, it
only needs to behave well on the small set of directions where sparse vectors
live. Under that condition, the lasso achieves an oracle inequality — its
prediction error is within a log-factor of what you would get if an oracle
told you in advance which coefficients were nonzero. You treat the tuning
parameter as controlling a bias-variance trade-off directly: larger penalties
shrink more coefficients to exactly zero at the cost of bias on the ones that
survive.

That same shrinkage is what breaks classical inference: a coefficient the
lasso set to zero has no standard error, and one it kept is biased toward
zero. The debiased (desparsified) lasso repairs this by adding back a
correction term built from a relaxed inverse of the design's Gram matrix,
which yields an estimator that is asymptotically normal around the true
coefficient even though the original lasso estimator was not. You use this
whenever you need a p-value or a confidence interval on an individual
coefficient in a high-dimensional model, rather than only a good prediction.

On the Bayesian side, you get the same qualitative behavior — an
automatically applied, data-driven amount of sparsity — from priors rather
than from an explicit penalty. Spike-and-slab priors put a point mass (or a
narrow spike) at zero mixed with a diffuse slab for real effects, and their
posteriors provably contract at the minimax rate once you calibrate the
mixing weight correctly. The horseshoe prior achieves a similar effect without
an explicit point mass, using flat, heavy tails that leave large signals
essentially unshrunk while its infinite spike at zero crushes noise
coefficients toward exactly zero in the posterior mean. You choose between the
lasso, spike-and-slab, and horseshoe based on whether you want a point
estimate, a full posterior, or exact zeros in the output.

## Benign overfitting, double descent, and interpolation

### The open question

Classical statistics predicts that a model complex enough to fit its training
data exactly should generalize badly. Modern overparameterized models —
kernel machines and neural networks with more parameters than data points —
frequently interpolate the training set and still generalize well. The open
question is which mathematical property of the interpolating solution, not
of the model class in the abstract, makes this benign rather than
catastrophic, and how far that property extends beyond the almost-linear
models where it is best understood.

### Work to read

- Mikhail Belkin, Daniel Hsu, Siyuan Ma, and Soumik Mandal (2019),
  "Reconciling Modern Machine-Learning Practice and the Classical
  Bias-Variance Trade-Off," *PNAS* 116(32):15849-15854.
  [arXiv:1812.11118](https://arxiv.org/abs/1812.11118)
- Peter L. Bartlett, Philip M. Long, Gábor Lugosi, and Alexander Tsigler
  (2020), "Benign Overfitting in Linear Regression," *PNAS*
  117(48):30063-30070. [arXiv:1906.11300](https://arxiv.org/abs/1906.11300)
- Trevor Hastie, Andrea Montanari, Saharon Rosset, and Ryan J. Tibshirani
  (2022), "Surprises in High-Dimensional Ridgeless Least Squares
  Interpolation," *Annals of Statistics* 50(2):949-986.
  [arXiv:1903.08560](https://arxiv.org/abs/1903.08560)
- Daniel Soudry, Elad Hoffer, Mor Shpigel Nacson, Suriya Gunasekar, and Nathan
  Srebro (2018), "The Implicit Bias of Gradient Descent on Separable Data,"
  *Journal of Machine Learning Research* 19(70).
  [arXiv:1710.10345](https://arxiv.org/abs/1710.10345)
- Suriya Gunasekar, Jason Lee, Daniel Soudry, and Nathan Srebro (2018),
  "Characterizing Implicit Bias in Terms of Optimization Geometry," *ICML
  2018*. [arXiv:1802.08246](https://arxiv.org/abs/1802.08246)

### How researchers think about it

You picture test error as a function of model capacity that rises near the
interpolation threshold — where the model has barely enough parameters to fit
the training data exactly and does so by fitting noise — and then falls again
as capacity grows further, producing the double-descent curve. Past that
threshold, an interpolating model has many equally-fitting solutions
available, and which one you land on depends on the geometry of your
optimizer and your parameterization, not only on the loss function.

For linear and kernel-based interpolators, benign overfitting has a concrete
signature: it happens when the data covariance has a large number of
directions carrying very little variance, so noise gets spread across many
harmless directions instead of concentrating on a few damaging ones, while a
smaller number of high-variance directions carry the signal cleanly. You
formalize this with an effective-rank condition on the covariance rather than
with a raw parameter count, which is why "more parameters is better" is the
wrong summary — the right summary is about the geometry of the feature
covariance relative to the sample size.

Implicit regularization explains why gradient descent finds a specific
interpolating solution instead of an arbitrary one. In separable
classification, gradient descent on logistic loss converges in direction to
the max-margin classifier even with no explicit regularization term, because
the loss keeps pushing weights to grow in the margin-maximizing direction long
after training error hits zero. You generalize this by treating the optimizer
itself — its step geometry, whether it is gradient descent, mirror descent, or
a matrix factorization — as implicitly selecting a norm to minimize among the
interpolating solutions, which turns "why did training find this solution"
into a question about optimization geometry rather than about the loss
function alone.

## Uncertainty quantification for neural networks

### The open question

A network's softmax output is not a calibrated probability, and the gap
between what a network reports and how often it is actually correct widens
under distribution shift, which is exactly when you need the uncertainty
estimate the most. The open question is how to get calibrated,
well-behaved uncertainty out of a network without paying for a full Bayesian
treatment of every weight, and how much of that uncertainty survives when the
test inputs no longer resemble the training distribution.

### Work to read

- Balaji Lakshminarayanan, Alexander Pritzel, and Charles Blundell (2017),
  "Simple and Scalable Predictive Uncertainty Estimation Using Deep
  Ensembles," *NeurIPS 2017*.
  [arXiv:1612.01474](https://arxiv.org/abs/1612.01474)
- Chuan Guo, Geoff Pleiss, Yu Sun, and Kilian Q. Weinberger (2017), "On
  Calibration of Modern Neural Networks," *ICML 2017*.
  [arXiv:1706.04599](https://arxiv.org/abs/1706.04599)
- Agustinus Kristiadi, Matthias Hein, and Philipp Hennig (2020), "Being
  Bayesian, Even Just a Bit, Fixes Overconfidence in ReLU Networks," *ICML
  2020*. [arXiv:2002.10118](https://arxiv.org/abs/2002.10118)
- Yaniv Ovadia, Emily Fertig, Jie Ren, Zachary Nado, D. Sculley, Sebastian
  Nowozin, Joshua V. Dillon, Balaji Lakshminarayanan, and Jasper Snoek (2019),
  "Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty
  Under Dataset Shift," *NeurIPS 2019*.
  [arXiv:1906.02530](https://arxiv.org/abs/1906.02530)

### How researchers think about it

You separate two failure modes that get conflated under "uncertainty": a
network can be miscalibrated on in-distribution data (its 90% confidence
predictions are correct less than 90% of the time), and it can be
overconfident on out-of-distribution data it should recognize as unfamiliar.
Temperature scaling — dividing the logits by a single learned constant —
fixes a large share of in-distribution miscalibration cheaply, because
network capacity and optimization tend to distort confidence in a way that a
single scalar correction largely undoes.

Deep ensembles address the harder, epistemic side: you train several networks
from different random initializations and treat the spread of their
predictions as an uncertainty signal, which behaves like an approximate
Bayesian model average without requiring you to define or sample from an
explicit posterior over weights. Last-layer Laplace approximations offer a
cheaper partial substitute — you keep a point estimate for most of the
network and only place a Gaussian approximation over the final layer's
weights, which is enough to fix much of the overconfidence you see far from
the training data, because the source of that overconfidence turns out to
live mostly in the last linear layer of a ReLU network. You treat these as a
cost-accuracy spectrum: temperature scaling for cheap in-distribution
calibration, last-layer Laplace for cheap epistemic uncertainty, and full deep
ensembles when you can afford several full training runs and need robustness
under distribution shift, where cheaper post-hoc methods degrade the fastest.

## Model selection

### The open question

AIC and BIC answer different questions and disagree on purpose: AIC targets
good prediction and is not consistent for the true model, while BIC targets
finding the true model and is not minimax-optimal for prediction. No single
information criterion dominates both goals. Cross-validation is often used as
a criterion-free alternative, but it inherits its own failure modes,
especially once you use the same procedure both to select a model or a tuning
parameter and to report a confidence interval or p-value on what that
procedure selected.

### Work to read

- Sylvain Arlot and Alain Celisse (2010), "A Survey of Cross-Validation
  Procedures for Model Selection," *Statistics Surveys* 4:40-79.
  [arXiv:0907.4728](https://arxiv.org/abs/0907.4728)
- Yuhong Yang (2005), "Can the Strengths of AIC and BIC Be Shared? A Conflict
  Between Model Identification and Regression Estimation," *Biometrika*
  92(4):937-950. [DOI: 10.1093/biomet/92.4.937](https://doi.org/10.1093/biomet/92.4.937)
- Sumio Watanabe (2013), "A Widely Applicable Bayesian Information Criterion,"
  *Journal of Machine Learning Research* 14:867-897.
  [arXiv:1208.6338](https://arxiv.org/abs/1208.6338)
- Jason D. Lee, Dennis L. Sun, Yuekai Sun, and Jonathan E. Taylor (2016),
  "Exact Post-Selection Inference, with Application to the Lasso," *Annals of
  Statistics* 44(3):907-927.
  [arXiv:1311.6238](https://arxiv.org/abs/1311.6238)
- Jing Lei (2025), "A Modern Theory of Cross-Validation Through the Lens of
  Stability." [arXiv:2505.23592](https://arxiv.org/abs/2505.23592)
- (2025), "The Relative Instability of Model Comparison with
  Cross-Validation." [arXiv:2508.04409](https://arxiv.org/abs/2508.04409)

### How researchers think about it

You read AIC as an estimate of predictive risk (Kullback-Leibler distance to
the true generating process) and BIC as an approximation to the Bayesian
posterior probability of a model, and this difference in target explains why
they behave differently as sample size grows: AIC keeps a nonzero chance of
selecting an overly complex model even with infinite data, because that
complexity keeps buying small predictive improvements, while BIC's heavier
penalty on parameters lets it converge on the true model when the true model
is one of the candidates. Yang's result sharpens this into a genuine
trade-off, not a solvable inconsistency: no data-independent penalty can be
simultaneously consistent for model identification and minimax-rate optimal
for estimation.

Cross-validation sidesteps picking a penalty by directly estimating
out-of-sample error, but its reliability depends on the stability of the
procedure you are validating — how much the fitted model changes when you
perturb the training set slightly. Leave-one-out cross-validation is
inconsistent for selecting between nested models in the classical batch
setting, and even when individual risk estimates are stable, comparing two
procedures against each other can be unstable in a way that inflates the
apparent significance of small differences. You treat cross-validation as
trustworthy for estimating the risk of a single fixed procedure, and treat
comparisons between close competitors, or selection among many candidates,
with more caution.

Selecting a model and then testing hypotheses about its selected coefficients
using ordinary theory is invalid, because the selection event changes the
distribution of what you are testing — this is the same phenomenon that makes
a post-hoc "significant" subgroup look more significant than it is. Exact
post-selection inference solves this by conditioning explicitly on the
selection event: for lasso-selected coefficients, you construct a test
statistic whose distribution, conditional on which variables the lasso chose,
is fully known, which restores valid confidence intervals and p-values
without needing to split your data into separate selection and inference
sets.
