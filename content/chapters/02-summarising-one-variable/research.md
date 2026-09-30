---
tier: research
minutes: 14
sources:
  - "Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart (2016), Robust estimators in high dimensions without the computational intractability"
  - "Lugosi and Mendelson (2019), Mean estimation and regression under heavy-tailed distributions: a survey"
  - "Biswas, Dong, Kamath, and Ullman (2020), CoinPress: practical private mean and covariance estimation"
  - "Karnin, Lang, and Liberty (2016), Optimal quantile approximation in streams"
questions:
  - q: "What is the difference between an information-theoretic robust mean estimator and a polynomial-time one, and why does the gap matter?"
    a: "An information-theoretically optimal estimator, such as the coordinate-wise or Tukey median, can achieve the best possible error under contamination but can take exponential time to compute in high dimensions. A polynomial-time estimator has to run in a feasible amount of time, and for some contamination models the best known polynomial-time algorithms provably cannot match the information-theoretic error rate, evidenced by statistical query lower bounds. The gap matters because it tells you whether a better algorithm is merely undiscovered or is conjectured to be impossible to run efficiently at all, which changes whether the right move is to keep searching for an algorithm or to look for a matching hardness proof."
  - q: "Why does median-of-means beat the plain sample mean for heavy-tailed data?"
    a: "The sample mean's error bound depends on the variance and degrades badly if the data has a heavy tail, because a single extreme draw can shift it by a large amount and the classical concentration bounds that justify treating the mean as reliable assume light tails. Median-of-means splits the data into groups, averages within each group, and takes the median of those averages; a few groups can be corrupted by extreme draws without moving the overall median, so the estimator achieves sub-Gaussian-style concentration, meaning error bounds as tight as if the data were Gaussian, using only a finite variance assumption."
  - q: "What does the sample complexity cost of differential privacy look like for mean estimation, in general terms?"
    a: "A differentially private mean estimator must add calibrated randomness so that no single data point's presence or absence noticeably changes the released statistic, and that added randomness increases the estimator's error compared with the non-private sample mean at the same sample size. Practical algorithms such as CoinPress narrow this gap by using a small amount of the privacy budget to first localise the mean roughly, then spend the rest of the budget on a tighter, privatised refinement, which needs far less data than privatising a single one-shot estimate to reach a target accuracy."
  - q: "What did Karnin, Lang, and Liberty resolve about streaming quantile sketches, and in what sense is a later result still relevant?"
    a: "They gave a sketch using $O((1/\\epsilon)\\log\\log(1/\\delta))$ space that answers any quantile query to within additive error $\\epsilon n$ with probability at least $1-\\delta$, and proved a matching lower bound, closing the space complexity of the problem for algorithms restricted to comparisons between elements. Gupta, Singhal, and Wu later showed that an algorithm allowed additional access to elements, beyond pairwise comparisons, can do asymptotically better, which means the comparison-based lower bound was a property of that restricted computational model rather than an absolute limit on what streaming quantile estimation can achieve."
---

The influence function and the breakdown point, from the previous tier,
settle what happens to a summary statistic under an infinitesimal
contamination of a fixed, known distribution. Almost nothing about
real data collection matches that setup. Contamination is not infinitesimal,
the dimension is not one, the data does not fit in memory, and increasingly
the data cannot be released at all without a formal promise about what an
attacker can learn from it. Each of those departures from the classical
setup is an active area with its own open questions.

## What is settled

The plug-in principle, $T(\mathbb{P}_n)$ as the sample version of a
population functional $T(F)$, is settled, and so is Glivenko-Cantelli's
guarantee that $\mathbb{P}_n$ converges to $P$ uniformly with no assumption
beyond an i.i.d. real-valued sample. The influence function correctly
predicts which classical summaries are robust, unbounded for the mean and
bounded for the median, and Huber's loss correctly interpolates between
them. Breakdown points of $0$ and $1/2$ for the mean and median are exact,
proven results, not approximations. None of this moves; what moves is what
happens once the setting stops looking like a single, fixed, low-dimensional
$F$.

## Open questions

**Robust mean estimation in high dimensions has a statistical-computational
gap.** In $d$ dimensions with an $\epsilon$ fraction of the data corrupted
adversarially, the Tukey median and related but computationally expensive
estimators achieve error close to the information-theoretic optimum. Making
this efficient took until
[Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart's 2016 algorithm](https://arxiv.org/abs/1604.06443),
which comes within a factor of order $\sqrt{\log(1/\epsilon)}$ of that optimum
in polynomial time for the basic Gaussian case.
For a range of related and harder problems, sparse robust mean estimation
among them,
[statistical query lower bounds](https://arxiv.org/abs/1611.03473)
show a super-polynomial gap between the information-theoretic rate and what
any statistical query algorithm, a broad class covering essentially every
known efficient method, can achieve. Whether that gap reflects a genuine
computational barrier or only the limits of the statistical query model
itself is open, and it is hard because nobody has a general tool for proving
computational hardness for statistical problems outside of specific
average-case reductions.

**Heavy-tailed mean estimation wants efficient, dimension-free
sub-Gaussian rates.**
[Lugosi and Mendelson's survey](https://arxiv.org/abs/1906.04280)
covers median-of-means and related estimators that achieve sub-Gaussian
concentration, meaning error bounds as tight as a Gaussian sample would give,
using only a finite variance. The univariate case is well understood; the
best achievable error for a general multivariate heavy-tailed distribution,
computed by an algorithm that runs efficiently and adapts to an unknown
covariance structure rather than assuming one, remains an active question,
and it is hard because the natural multivariate generalisations of
median-of-means involve a geometric median or a semidefinite relaxation that
is more expensive to compute than the univariate median.

**Differentially private summary statistics have an unresolved cost of
privacy in several regimes.**
[Biswas, Dong, Kamath, and Ullman's CoinPress](https://arxiv.org/abs/2006.06618)
gives practical, accurate private mean and covariance estimators for
sub-Gaussian data at realistic sample sizes, narrowing the gap between
private and non-private error. Extending matching upper and lower bounds to
heavy-tailed data, and to high-dimensional settings where the covariance
itself is unknown and must be estimated privately alongside the mean, is
open, and it is hard because privacy and robustness pull an estimator in
similar but not identical directions: both want an estimator insensitive to
individual points, but a privacy guarantee has to hold against a worst-case
adversary choosing the entire dataset, rather than only an $\epsilon$
fraction of it.

**Streaming quantile sketches depend on the computational model more than
the space bound alone suggests.**
[Karnin, Lang, and Liberty](https://arxiv.org/abs/1603.05346) settled the
optimal space for a comparison-based quantile sketch, and
[Gupta, Singhal, and Wu](https://arxiv.org/abs/2404.03847) later showed that
allowing the algorithm numeric access to the stream, rather than only
pairwise comparisons, beats that bound. Which other streaming and sketching
problems have a similar gap between their comparison-based and numeric-access
complexity is open, and it is hard because most existing lower-bound
techniques for streaming algorithms were built for the comparison model and
do not transfer without modification.

## How to think about this

Work in this area almost always starts by naming the resource under
constraint, an amount of corruption, a privacy budget, an amount of
memory, and asking for the exact rate at which error degrades as a function
of that resource, rather than asking for a single algorithm and hoping it is
good. A price-of-$X$ result, the price of robustness, the price of privacy,
the price of a single pass, states an achievability result, an algorithm
meeting a rate, side by side with a matching lower bound proving that no
algorithm can beat it, and the gap or lack of one between them is the
finding.

The other recurring move is separating what is possible from what is
efficient. A statistical question, can any procedure with unlimited
computation achieve a given error, and a computational question, can a
procedure that runs in time polynomial in the sample size and dimension
achieve it, have different answers often enough that stating your result at
the wrong level of that ladder makes an easy problem look hard or a genuinely
hard problem look solved. Statistical query lower bounds, and reductions from
problems like planted clique, are the standard evidence, short of a full
lower bound in the ordinary complexity-theoretic sense, that a
statistical-computational gap is real rather than a symptom of insufficient
cleverness.

A result becomes publishable in this area when it closes a gap that was
previously open on one side or the other: a new efficient algorithm matching
a known lower bound, or a new lower bound matching a known algorithm, or a
demonstration that a gap believed to be closeable is not, under a stated
computational model. A rate with no matching lower bound is a claim still
waiting for its other half.

## In modern machine learning

A normalisation layer inside a neural network is a running estimate of the
population mean and variance of an activation, applied exactly the way
standardisation was applied in the undergraduate tier.
[Batch normalisation](https://arxiv.org/abs/1502.03167) computes the mean
and variance of each activation across a mini-batch during training and uses
a running average of those statistics at inference time.
[Layer normalisation](https://arxiv.org/abs/1607.06450) computes the same
kind of summary across the features of a single example instead of across a
batch, which removes the dependence on batch size and makes the technique
usable in recurrent and autoregressive models where batches of comparable
examples are not available at inference time.

Computing a summary statistic on one dataset and applying it to another is
precisely the distribution-shift hazard this chapter's plug-in principle
warns about: $T(\mathbb{P}_n)$ is only a good stand-in for $T(F)$ when the
data you apply it to still comes from $F$.
[Li, Wang, Shi, Liu, and Hou](https://arxiv.org/abs/1603.04779) show this
concretely for batch normalisation: a model's batch normalisation statistics
are computed on the training domain and then held fixed at inference, so
when the deployment domain's activations have a different mean and
variance, the frozen statistics standardise the new data incorrectly, and
recomputing them on unlabelled target-domain data recovers much of the lost
accuracy. The same hazard appears earlier in the pipeline, whenever a
dataset-level mean, variance, or quantile computed during preprocessing on
training data is reused unchanged at inference on data the training set does
not represent.

## Where to start reading

- Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart,
  [Robust estimators in high dimensions without the computational
  intractability](https://arxiv.org/abs/1604.06443) (2016). The first
  polynomial-time algorithm matching the information-theoretic error rate
  for robust mean estimation of a Gaussian under adversarial contamination.
- Diakonikolas, Kane, and Stewart,
  [Statistical query lower bounds for robust estimation of high-dimensional
  Gaussians and Gaussian mixtures](https://arxiv.org/abs/1611.03473) (2017).
  The evidence that some robust estimation problems have a real gap between
  what is statistically possible and what is efficiently computable.
- Lugosi and Mendelson,
  [Mean estimation and regression under heavy-tailed distributions: a
  survey](https://arxiv.org/abs/1906.04280) (2019). The reference for
  median-of-means and sub-Gaussian mean estimation without a light-tail
  assumption.
- Biswas, Dong, Kamath, and Ullman,
  [CoinPress: practical private mean and covariance
  estimation](https://arxiv.org/abs/2006.06618) (2020). A concrete,
  accurate algorithm for differentially private mean and covariance
  estimation, and a worked example of the accuracy cost privacy imposes.
- Karnin, Lang, and Liberty,
  [Optimal quantile approximation in streams](https://arxiv.org/abs/1603.05346)
  (2016). The space-optimal streaming quantile sketch, for a stream too
  large to store.
- Gupta, Singhal, and Wu,
  [Optimal quantile estimation: beyond the comparison
  model](https://arxiv.org/abs/2404.03847) (2024). Shows the space bound
  above is a property of a comparison-restricted model, not an absolute
  limit.
- Ioffe and Szegedy,
  [Batch normalisation: accelerating deep network training by reducing
  internal covariate shift](https://arxiv.org/abs/1502.03167) (2015). The
  normalisation layer that turned a running sample mean and variance into a
  standard part of a neural network architecture.
- Li, Wang, Shi, Liu, and Hou,
  [Revisiting batch normalisation for practical domain
  adaptation](https://arxiv.org/abs/1603.04779) (2016). A direct
  demonstration of the training-statistic-at-inference-time hazard, and a
  simple fix.
