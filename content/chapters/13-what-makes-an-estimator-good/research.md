---
tier: research
minutes: 17
sources:
  - "docs/research/bayes-decisions-and-shrinkage.md"
  - "docs/research/theoretical-frontiers.md"
questions:
  - q: "What did James and Stein (1961) actually prove, and what remains open about how far it generalises?"
    a: "They proved that for estimating a normal mean vector of dimension three or more under squared-error loss, a specific shrinkage estimator has strictly smaller risk than the sample mean at every value of the parameter, so the sample mean is inadmissible in that setting. What stays open is how much to shrink and toward what target when the number of simultaneous problems runs into the thousands or millions and you want the shrinkage amount chosen from the data itself, which is the empirical Bayes question rather than the original fixed-dimension result."
  - q: "Why do classical minimax lower bound tools such as Fano's inequality and Le Cam's method fall short once data collection is adaptive?"
    a: "Fano's and Le Cam's methods bound how well any test can distinguish a fixed family of hypotheses from a fixed batch of data, using a divergence such as Kullback-Leibler or total variation between two data distributions computed in advance. When the statistician chooses each new data point based on what has been observed so far, as in a bandit or an active-learning setting, the distribution of future data depends on the outcome of past choices, so a lower bound argument has to account for information gathered adaptively rather than compare two static distributions, which the classical tools were not built to do."
  - q: "In what sense is a computational-statistical gap different from an ordinary minimax lower bound?"
    a: "An ordinary minimax lower bound says no estimator, however expensive to compute, can achieve a better rate than the bound. A computational-statistical gap says something stronger and more specific: the statistically optimal rate is achievable by some estimator, but every estimator that runs in polynomial time provably falls short of it, typically under a complexity-theoretic assumption such as the hardness of the planted clique problem. The gap is a statement about which rates are reachable by feasible computation, not about which rates are reachable at all."
  - q: "Why does adding a differential privacy constraint change the minimax rate for mean estimation rather than only adding noise to the answer?"
    a: "A differentially private mechanism must produce similar output distributions whether or not any single data point is included, which restricts how much information about $\\theta$ the output is allowed to reveal, independent of how the estimator is computed. This restriction lowers the achievable statistical accuracy below the non-private minimax rate, and the size of that loss depends on the dimension and the privacy budget in a way that has to be derived separately from the estimation problem alone, because it comes from the mechanism's constraint rather than from sampling noise."
---

The framework this chapter built, loss functions, risk, admissibility, and the
compromise between restricting a class of estimators and summarising a risk
function, is not where the disagreement lives. What is open is how far
particular results generalise, what happens when computation or privacy is
scarce rather than free, and what the bias-variance vocabulary means once a
model has far more parameters than data points.

## What is settled

Risk is expected loss, and no single estimator generally minimises it at
every parameter value, which is why the field restricts the class of
estimators considered or summarises the risk function through a Bayes or
minimax criterion. The sample mean is admissible for a scalar normal mean but
inadmissible for a normal mean vector in three or more dimensions under
squared-error loss, a result due to James and Stein (1961) that has since been
reproduced under many other loss functions and models. Consistency is a
statement about a limit and gives no bound on risk at any finite sample size,
a fact Hodges' superefficient estimator makes concrete rather than merely
plausible. None of this is where current research sits.

## Open questions

**How far Stein-type shrinkage generalises, and how to operationalise it at
scale.** The original result fixes a handful of simultaneous normal means.
Modern applications estimate thousands or millions of parameters
simultaneously — one mean per gene, per website variant, per hypothesis test —
and want the amount of shrinkage chosen from the data rather than fixed in
advance. [Efron and Morris (1975), Data analysis using Stein's estimator and
its generalizations](https://doi.org/10.1080/01621459.1975.10479864) frames
this as empirical Bayes: estimate the population distribution of the
parameters as if it were a prior, then shrink toward it. The open question is
how much structure among the parameters an empirical Bayes shrinkage rule can
exploit before the assumption that they share a common population distribution
becomes the thing being tested rather than assumed.

**Minimax lower bounds when data collection is adaptive.** Classical lower
bound arguments compare data distributions fixed in advance; a bandit
algorithm, an active learner, or a differentially private mechanism instead
chooses each observation based on what came before, so the data distribution
depends on the statistician's own past choices. [Chen, Foster, Han, Qian,
Rakhlin, and Xu (2024), Assouad, Fano, and Le Cam with interaction: a unifying
lower bound framework and characterization for bandit
learnability](https://arxiv.org/abs/2410.05117) extends the classical tools to
this interactive setting. The open question is how tightly the resulting
bounds match known algorithms across problems, since the interactive versions
of these arguments are newer and less complete than their static
counterparts.

**Whether the statistically optimal estimator is one any computer can run.**
For some high-dimensional estimation and detection problems, an estimator
achieving the best possible statistical rate exists but appears to require
exponential time, while every known polynomial-time estimator falls short by a
provable margin. [Berthet and Rigollet (2013), Complexity theoretic lower
bounds for sparse principal component
detection](https://proceedings.mlr.press/v30/Berthet13.html) established this
kind of gap for sparse principal component detection, conditional on the
hardness of the planted clique problem, and the same style of argument has
since been extended to other high-dimensional models. The open question,
unresolved even where a gap is conjectured, is proving the computational lower
bound unconditionally rather than relative to an assumption like planted
clique's hardness.

**The exact cost of a privacy constraint.** [Cai, Wang, and Zhang (2021), The
cost of privacy: optimal rates of convergence for parameter estimation with
differential privacy](https://arxiv.org/abs/1902.04495) derives minimax lower
bounds for mean estimation and linear regression under an
$(\varepsilon,\delta)$-differential privacy constraint, and gives algorithms
matching those bounds up to logarithmic factors. Closing the remaining
logarithmic gap between the achievable rate and the lower bound, and doing so
for models beyond the mean and linear regression cases already worked out,
remains open.

## How to think about this

Estimation research asks a question one level above the undergraduate and
postgraduate tiers' comparisons: not "does this estimator beat that one", but
"what is the best any estimator, or any estimator subject to a stated
constraint, could possibly do". Fix the constraint before naming a method.
Squared-error risk over an unrestricted class of estimators, risk over
estimators that run in polynomial time, risk over estimators that satisfy a
privacy guarantee, and risk over estimators an adaptive algorithm can build
one observation at a time are four different questions with four different
answers, and conflating them produces a bound that answers a question nobody
asked.

Lower bounds are built almost the same way the postgraduate tier's admissibility
proofs already gestured toward, by reduction. Le Cam's two-point method,
Assouad's lemma, and Fano's inequality all reduce estimation to a testing
problem: choose parameter values whose estimands are far apart but whose data
distributions are close, and any accurate estimator would have to solve a
testing problem that information theory says is hard. A computational lower
bound repeats the same shape of argument with an added ingredient, a
computational hardness assumption standing in for the information-theoretic
divergence, so that the reduction rules out efficient algorithms rather than
all algorithms.

A result becomes publishable in this area when it closes a gap between a
known upper bound and a known lower bound that had stood open, when it proves
a genuinely new lower bound that retires an entire family of proposed
estimators at once, or when it identifies a constraint, computational,
private, or adaptive, under which the unconstrained-optimal estimator is
provably unreachable. A rate improvement that only beats existing methods on
one dataset is not this kind of result; a matching upper and lower bound is.

## In modern machine learning

The bias-variance vocabulary this chapter built for a fixed, low-dimensional
model reappears in machine learning attached to models with far more
parameters than training examples, and it needed revision rather than a
straightforward rescaling.

**Overparameterised models break the textbook bias-variance curve.**
Classical theory predicts that a model complex enough to fit its training data
exactly should have high variance and generalise badly. [Belkin, Hsu, Ma, and
Mandal (2019), Reconciling modern machine-learning practice and the classical
bias-variance trade-off](https://arxiv.org/abs/1812.11118) shows empirically
and theoretically that risk, as a function of model capacity, can fall a
second time past the point of exact interpolation, producing a double-descent
curve rather than the classical U-shape. [Hastie, Montanari, Rosset, and
Tibshirani (2022), Surprises in high-dimensional ridgeless least squares
interpolation](https://arxiv.org/abs/1903.08560) derives the exact asymptotic
risk of a minimum-norm interpolating estimator as the ratio of parameters to
samples crosses one, giving a precise version of the bias-variance
decomposition for a family of estimators that classical theory would have
dismissed as guaranteed to overfit.

**The optimiser, not only the model, selects the estimator.** In an
overparameterised model, many different parameter settings fit the training
data equally well, so training amounts to selecting one estimator from a huge
class of candidates that all have zero training error. [Soudry, Hoffer,
Nacson, Gunasekar, and Srebro (2018), The implicit bias of gradient descent on
separable data](https://arxiv.org/abs/1710.10345) shows that gradient descent
on separable classification data converges, without any explicit
regularisation term, to the maximum-margin classifier among all the
interpolating solutions. The classical statistician's question, "which
estimator, among a restricted class, has the best risk", becomes "which
estimator, among an enormous class of equally-fitting candidates, does this
particular optimisation trajectory happen to select", with the optimiser's
geometry playing the role that a chosen class of estimators plays in decision
theory.

## Where to start reading

- James and Stein (1961), [Estimation with quadratic
  loss](https://projecteuclid.org/proceedings/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Fourth-Berkeley-Symposium-on-Mathematical-Statistics-and/Chapter/Estimation-with-Quadratic-Loss/bsmsp/1200512173).
  The original proof that the sample mean is inadmissible in three or more
  dimensions.
- Efron and Morris (1975), [Data analysis using Stein's estimator and its
  generalizations](https://doi.org/10.1080/01621459.1975.10479864). How
  shrinkage toward a common target turns into a practical, data-driven
  estimator.
- Efron (2007), [Size, power and false discovery
  rates](https://arxiv.org/abs/0710.2245). Shrinkage ideas scaled up to
  thousands of simultaneous tests, and the empirical Bayes view of false
  discovery rate control.
- Cai, Wang, and Zhang (2021), [The cost of privacy: optimal rates of
  convergence for parameter estimation with differential
  privacy](https://arxiv.org/abs/1902.04495). The minimax price of a privacy
  guarantee, worked out for mean estimation and regression.
- Berthet and Rigollet (2013), [Complexity theoretic lower bounds for sparse
  principal component detection](https://proceedings.mlr.press/v30/Berthet13.html).
  A worked example of a statistically achievable rate that no known
  polynomial-time estimator reaches.
- Belkin, Hsu, Ma, and Mandal (2019), [Reconciling modern machine-learning
  practice and the classical bias-variance
  trade-off](https://arxiv.org/abs/1812.11118). Why an overparameterised model
  that fits its training data exactly can still generalise well.
