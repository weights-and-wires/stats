---
tier: research
minutes: 18
sources:
  - "Kiefer and Wolfowitz (1960), The equivalence of two extremum problems — https://doi.org/10.4153/CJM-1960-030-4"
  - "Chaloner and Verdinelli (1995), Bayesian experimental design: a review — https://doi.org/10.1214/ss/1177009939"
  - "Rainforth, Foster, Ivanova, and Bickford Smith (2023), Modern Bayesian experimental design — https://arxiv.org/abs/2302.14545"
  - "Johari, Pekelis, and Walsh (2015), Always valid inference: bringing sequential analysis to A/B testing — https://arxiv.org/abs/1512.04922"
  - "Ugander, Karrer, Backstrom, and Kleinberg (2013), Graph cluster randomization — https://arxiv.org/abs/1305.6979"
  - "Hadad, Hirshberg, Zhan, Wager, and Athey (2019), Confidence intervals for policy evaluation in adaptive experiments — https://arxiv.org/abs/1911.02768"
  - "Kasy and Sautmann (2021), Adaptive treatment assignment in experiments for policy choice — https://doi.org/10.3982/ECTA17527"
  - "Frazier (2018), A tutorial on Bayesian optimization — https://arxiv.org/abs/1807.02811"
questions:
  - q: >-
      Why does the ordinary sample mean of an arm lose its normal limit when
      treatment is assigned by a bandit algorithm?
    a: >-
      In a fixed design, the number of units on each arm is set in advance,
      so the arm mean is an average of a fixed number of independent draws
      and the central limit theorem applies. A bandit makes the number of
      draws, and the timing of each draw, depend on earlier outcomes. An arm
      that looks bad early is sampled rarely, so its estimate stays low and
      its count stays random and small. The normalised mean then has a
      non-normal limit, especially when two arms have nearly equal means.
      Hadad and colleagues restore normality by reweighting each
      observation with an adaptive weight that stabilises its variance.
  - q: >-
      What does an always-valid p-value protect against that a fixed-horizon
      p-value doesn't?
    a: >-
      A fixed-horizon p-value controls the type I error only if you look at
      the data once, at a sample size chosen in advance. Checking a running
      A/B test every day and stopping at the first p below 0.05 inflates the
      false-positive rate far above 5%. An always-valid p-value, built from
      a sequential test or a confidence sequence, satisfies
      $P(\text{some } p_t \le \alpha) \le \alpha$ over all times $t$
      together, so you can stop whenever you like without breaking the
      guarantee. The cost is wider intervals at any one fixed time.
  - q: >-
      In what sense is Bayesian optimisation a sequential design problem in
      the sense of this chapter?
    a: >-
      Each evaluation of an expensive function, such as training a model at
      one hyperparameter setting, is a run of an experiment. A Gaussian
      process surrogate plays the role of the response-surface model, and
      the acquisition function chooses the next design point given all the
      data so far. Classical response surface methods move along a path of
      steepest ascent from a fitted quadratic. Bayesian optimisation
      replaces the quadratic with a nonparametric model and replaces the
      path with a rule that trades exploring uncertain regions against
      exploiting promising ones.
---

Classical design is a finished subject in one sense. For a fixed linear
model, a fixed design region, and a fixed sample size, the postgraduate tier
gave you the information matrix, the equivalence theorem, and the catalogues
of block designs and fractions. What is not finished is everything that
happens when one of those three things stops being fixed. The model can be
nonlinear or unknown, the sample size can depend on what you have seen, and
the units can affect one another. Then the design and the analysis can no
longer be chosen separately, and that is where the open problems live.

## What is settled

For linear models, approximate optimal design theory is complete. The
Kiefer-Wolfowitz equivalence theorem characterises D-optimality, convex
analysis extends it to the other standard criteria, and balanced designs
such as BIBDs and regular fractions are optimal where they exist.
Randomisation inference for a completely randomised or blocked experiment
with a fixed sample size and no interference is also settled. The
difference in means is unbiased, Neyman's variance estimator is
conservative, and regression adjustment with treatment-by-covariate
interactions can't hurt asymptotic precision.

## Open questions

**Inference after adaptive assignment.** When a bandit or a
response-adaptive trial changes allocation as outcomes arrive, standard
estimators lose their normal limits, most severely when arms are close.
[Hadad, Hirshberg, Zhan, Wager, and Athey (2019)](https://arxiv.org/abs/1911.02768)
restore asymptotic normality with adaptively weighted estimators, and
[Zhang, Janson, and Murphy (2020)](https://arxiv.org/abs/2002.03217) do the
same for batched bandits. It's hard because the data are a martingale whose
conditional variances are themselves random, and efficient inference under
arbitrary adaptive designs has no general answer.

**Interference in experiments at scale.** On a social network or a
two-sided marketplace, one user's treatment changes another user's outcome,
and the difference in means estimates neither the effect of launching to
everyone nor of launching to no one.
[Ugander, Karrer, Backstrom, and Kleinberg (2013)](https://arxiv.org/abs/1305.6979)
randomise whole graph clusters, and
[Bojinov, Simchi-Levi, and Zhao (2020)](https://arxiv.org/abs/2009.00148)
randomise over time in switchback designs. It's hard because the
interference structure is rarely known, and every design trades bias from
spillovers against variance from randomising fewer, larger units.

**Sequential monitoring without losing power.** Analysts look at running
A/B tests every day.
[Johari, Pekelis, and Walsh (2015)](https://arxiv.org/abs/1512.04922) and
[Howard, Ramdas, McAuliffe, and Sekhon (2021)](https://arxiv.org/abs/1810.08240)
give p-values and confidence sequences that stay valid under continuous
monitoring. It's hard because time-uniform validity costs width at every
fixed time, and combining it with variance reduction, stratification, and
many metrics at once is still being worked out.

**Learning versus earning.** An experiment seeks a precise estimate; a
bandit seeks reward during the experiment. When the goal is to choose a
policy afterwards, neither objective is right.
[Kasy and Sautmann (2021)](https://doi.org/10.3982/ECTA17527) design
assignment to minimise the regret of the final choice, and
[Russo (2016)](https://arxiv.org/abs/1602.08448) gives top-two Thompson
sampling for best-arm identification. It's hard because the right objective
depends on what the experiment is for, and the optimal policies are rarely
computable.

**Bayesian experimental design at scale.** The Bayesian analogue of
D-optimality maximises expected information gain, a nested expectation with
no closed form outside linear-Gaussian models.
[Rainforth, Foster, Ivanova, and Bickford Smith (2023)](https://arxiv.org/abs/2302.14545)
survey the estimators, and
[Foster, Ivanova, Malik, and Rainforth (2021)](https://arxiv.org/abs/2103.02438)
train a policy network to propose designs in real time. It's hard because
every candidate design needs a posterior computation inside the
optimisation, and amortised policies carry no guarantee under model
misspecification.

## How to think about this

Start every problem by naming the estimand, the unit of randomisation, and
the information the designer has when each decision is made. Most
confusions in adaptive and networked experiments come from leaving one of
the three implicit. A good question changes exactly one of the classical
assumptions, such as fixed $n$, independent units, a known model, or a
single response, and asks what the information matrix, the
randomisation distribution, or the regret becomes.

The proofs use a small set of tools. Martingale central limit theorems
handle adaptive allocation. Nonnegative supermartingales and Ville's
inequality give time-uniform validity. Exposure mappings and
Horvitz-Thompson weights handle interference, following
[Aronow and Samii (2013)](https://arxiv.org/abs/1305.6156). Convex analysis
on the space of design measures handles optimality.

A result is publishable rather than merely true when it gives a lower
bound alongside the procedure, or when it shows that a method practitioners
already use is valid, or exactly how it fails. Johari and colleagues'
[analysis of interference in platform experiments](https://arxiv.org/abs/2410.06580)
is a model: it explains when the naive estimator still supports the right
decision, which is the question a practitioner asks.

## In modern machine learning

**Response surfaces became Bayesian optimisation.** The classical object
is a quadratic fitted near the current best setting and climbed by steepest
ascent. It became a Gaussian process surrogate with an acquisition function
that chooses the next point.
[Snoek, Larochelle, and Adams (2012)](https://arxiv.org/abs/1206.2944)
showed it can reach or surpass expert tuning of convolutional networks and
other learning algorithms, and
[Frazier (2018)](https://arxiv.org/abs/1807.02811) gives the tutorial
account.

**D-optimality became active learning and active evaluation.** The
classical object is the design point that most reduces the volume of the
parameter's confidence region. It became the unlabelled example with the
largest expected information gain about the model, the BALD criterion that
[Gal, Islam, and Ghahramani (2017)](https://arxiv.org/abs/1703.02910)
apply to deep networks.
[Kossen, Farquhar, Gal, and Rainforth (2021)](https://arxiv.org/abs/2103.05331)
apply the same idea to evaluation: choose which test points to label so the
estimate of a model's error stays unbiased with fewer labels. That problem
recurs when evaluating large language models on expensive human or expert
judgements.

**Online controlled experiments run the products.** Search ranking,
recommendation, and features built on language models are launched through
A/B tests, with variance reduction from pre-experiment covariates
([Deng, Xu, Kohavi, and Walker, 2013](https://doi.org/10.1145/2433396.2433413))
playing the role that blocking played at Rothamsted.

## Where to start reading

- Kiefer and Wolfowitz,
  [The equivalence of two extremum problems](https://doi.org/10.4153/CJM-1960-030-4)
  (1960). The theorem that founded approximate optimal design.
- Chaloner and Verdinelli,
  [Bayesian experimental design: a review](https://doi.org/10.1214/ss/1177009939)
  (1995). The bridge from alphabetic optimality to expected utility.
- Rainforth, Foster, Ivanova, and Bickford Smith,
  [Modern Bayesian experimental design](https://arxiv.org/abs/2302.14545)
  (2023). The survey of expected-information-gain estimators and adaptive
  policies.
- Kohavi, Tang, and Xu,
  [Trustworthy Online Controlled Experiments](https://doi.org/10.1017/9781108653985)
  (2020). The practitioner's book on A/B testing at scale, including the
  ways experiments fail in production.
- Johari, Pekelis, and Walsh,
  [Always valid inference: bringing sequential analysis to A/B testing](https://arxiv.org/abs/1512.04922)
  (2015). Why peeking breaks p-values, and a fix deployed at scale.
- Hadad, Hirshberg, Zhan, Wager, and Athey,
  [Confidence intervals for policy evaluation in adaptive experiments](https://arxiv.org/abs/1911.02768)
  (2019). Inference that survives bandit allocation.
- Shahriari, Swersky, Wang, Adams, and de Freitas,
  [Taking the human out of the loop: a review of Bayesian optimization](https://doi.org/10.1109/JPROC.2015.2494218)
  (2016). The review that connects Bayesian optimisation to sequential
  design.
