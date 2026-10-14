---
tier: research
minutes: 22
sources:
  - "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference, https://arxiv.org/abs/2210.01948"
  - "Ramdas and Wang (2025), Hypothesis testing with e-values, https://arxiv.org/abs/2410.23614"
  - "Vovk and Wang (2021), E-values: calibration, combination, and applications, https://arxiv.org/abs/1912.06116"
  - "Grünwald, de Heide, and Koolen (2024), Safe testing, https://arxiv.org/abs/1906.07801"
  - "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences, https://arxiv.org/abs/1810.08240"
  - "Waudby-Smith and Ramdas (2024), Estimating means of bounded random variables by betting, https://arxiv.org/abs/2010.09686"
  - "Wang and Ramdas (2022), False discovery rate control with e-values, https://arxiv.org/abs/2009.02824"
questions:
  - q: "Why is the stopped value of a test supermartingale an e-value at every stopping time, and what does Ville's inequality add to that?"
    a: "A test supermartingale is nonnegative, starts at 1, and has conditional expectation at most its current value under every null distribution. Optional stopping for nonnegative supermartingales gives an expected stopped value of at most 1 at any stopping time, including one that may never stop, so the stopped value is an e-value. Ville's inequality strengthens this from one stopping time to all of them at once: the probability that the process ever reaches 1/alpha is at most alpha. That uniform statement is what lets an analyst reject the first time the wealth crosses 1/alpha, however often they look."
  - q: "For a simple null P and a simple alternative Q, which e-variable is growth-rate optimal, and what is its growth rate?"
    a: "Growth-rate optimality maximises the expected logarithm of the e-variable under the alternative, over all nonnegative variables with expectation at most 1 under the null. For simple P and Q the maximiser is the likelihood ratio q/p, which is Kelly betting, and its optimal growth rate is the Kullback-Leibler divergence from Q to P. Multiplying such ratios over observations gives Wald's likelihood ratio process, so the SPRT's statistic is the growth-optimal test martingale for this problem, and the expected number of observations to reach 1/alpha grows like log(1/alpha) divided by that divergence."
  - q: "What does the e-BH procedure reject, and why does it need no correction for dependence while Benjamini-Hochberg does?"
    a: "Given e-values for K hypotheses, e-BH sorts them in decreasing order and rejects the k largest, where k is the largest index with the k-th largest e-value at least K/(alpha k). Each rejected null has an e-value of at least K/(alpha k), so its contribution 1/k to the false discovery proportion is at most alpha times its e-value divided by K. Summing over nulls and taking expectations bounds the false discovery rate by alpha K_0/K, using only linearity of expectation, whatever the joint law of the e-values. Benjamini-Hochberg on p-values relies on a property of the joint distribution, such as positive regression dependence, and under arbitrary dependence it needs the Benjamini-Yekutieli harmonic-sum correction."
  - q: "How does a betting confidence sequence for a bounded mean turn a family of tests into a set of plausible means?"
    a: "For each candidate mean m in [0,1], the analyst runs a betting game whose wealth multiplies by 1 plus a predictable bet times (X_t minus m) at each step, with the bet kept small enough that wealth stays nonnegative. If the true mean is m, that wealth is a test martingale, so by Ville's inequality it reaches 1/alpha with probability at most alpha. The confidence sequence at time t is the set of m whose wealth is still below 1/alpha, and the true mean leaves that set at some time with probability at most alpha."
---

The floor of this subject is solid: Ville's inequality, the e-value as a
nonnegative statistic with null expectation at most 1, and the fact that
test martingales give tests and confidence sequences valid at every
stopping time are settled mathematics. What is open is how much power and
width that validity costs, how to build good e-values when the null is
composite or nonparametric, how to handle data collected adaptively, and how
to put these tools inside machine learning pipelines that never stop
producing data.

## What is settled

An **e-variable** for a null $\mathcal{H}_0$ is a statistic $E \ge 0$ with
$\mathbb{E}_P[E] \le 1$ for every $P \in \mathcal{H}_0$, so Markov's
inequality gives $P(E \ge 1/\alpha) \le \alpha$. A **test supermartingale**
is a nonnegative process $M_t$ with $M_0 = 1$ that is a supermartingale under
every null law, and **Ville's inequality** states

$$P\big(\exists\, t : M_t \ge 1/\alpha\big) \le \alpha,$$

so rejecting the first time $M_t$ crosses $1/\alpha$ is a level-$\alpha$
test under continuous monitoring. Wald's likelihood ratio $\Lambda_n$ from
[Data in time](/book/27-data-in-time) is a test martingale under $H_0$, which
is why the SPRT boundary $A \approx (1-\beta)/\alpha$ never exceeds $1/\alpha$.
Calibration runs both ways: $\min(1, 1/E)$ is a p-value, and
$\kappa\, p^{\kappa - 1}$ for $\kappa \in (0,1)$ is an e-value. Products of
sequentially valid e-values and averages of arbitrarily dependent ones are
e-values, and inverting a family of test martingales gives a **confidence
sequence**, a sequence of sets that covers the parameter at all times
simultaneously with probability at least $1-\alpha$.

## Open questions

**What the right e-value is for a composite null.** For a simple null and
alternative, the growth-rate optimal e-variable, the one maximising
$\mathbb{E}_Q[\log E]$, is the likelihood ratio, and its growth rate is
$D(Q \,\Vert\, P)$. For composite nulls, Grünwald, de Heide, and Koolen's
[Safe testing](https://arxiv.org/abs/1906.07801) shows the optimum is a
likelihood ratio against a reverse information projection of $Q$ onto the
null, and Larsson, Ramdas, and Ruf's
[The numeraire e-variable and reverse information projection](https://arxiv.org/abs/2402.18810)
proves that, against a point alternative, a log-optimal e-variable exists under no conditions at all. Existence
is not computation. For nonparametric nulls and composite alternatives, nobody
has a general recipe that is both computable and close to optimal, and the
projection is an infinite-dimensional optimisation.

**When no test martingale has power.** Ramdas, Ruf, Larsson, and Koolen's
[Testing exchangeability: fork-convexity, supermartingales, and e-processes](https://arxiv.org/abs/2102.00630)
proves that every nonnegative supermartingale under the exchangeable null for
binary data is nonincreasing, so it can never reject. An **e-process**, a
process whose stopped value is an e-value at every stopping time but which
is only dominated by a different test martingale under each null law, still
works. A companion paper,
[Admissible anytime-valid sequential inference must rely on nonnegative martingales](https://arxiv.org/abs/2009.03167),
shows martingales are nonetheless behind every admissible method. Which
composite nulls need e-processes, and how to construct powerful ones, is
largely unmapped.

**The price of validity in multiple testing.** Wang and Ramdas's
[False discovery rate control with e-values](https://arxiv.org/abs/2009.02824)
proves that e-BH, rejecting the $k^*$ largest e-values with
$k^* = \max\{k : e_{(k)} \ge K/(\alpha k)\}$, controls the false discovery
rate at $\alpha K_0/K$ under arbitrary dependence. Under independence it is
typically less powerful than Benjamini-Hochberg run on p-values from the same
data. Ignatiadis,
Wang, and Ramdas's
[Asymptotic and compound e-values](https://arxiv.org/abs/2409.19812) show
every FDR procedure is e-BH applied to some compound e-values, which reframes
the question as which compound e-values recover the lost power without
giving up dependence-robustness.

**Asymptotic anytime validity.** Exact confidence sequences need bounded
data, known tails, or a parametric model. Waudby-Smith and colleagues'
[Time-uniform central limit theory and asymptotic confidence sequences](https://arxiv.org/abs/2103.06476)
defines an asymptotic analogue through strong approximation. What asymptotic
time-uniform coverage should mean, and how fast it is reached under heavy
tails or dependence, is not settled, and it matters because most deployed
monitoring uses the asymptotic version.

## How to think about this

Start every problem by writing down the betting game. Name the null as a set
of laws, name what the bettor may bet on at time $t$, and require that every
bet is fair or unfavourable under every null law. Validity then follows from
Ville's inequality, and the whole research question becomes one of power:
how fast wealth grows under the alternatives you care about.

Growth rate is the power analogue. A fixed-$n$ test is judged by its power at
one sample size, while an e-process is judged by $\mathbb{E}_Q[\log E]$ per
observation, which sets the expected time to rejection near
$\log(1/\alpha)/D(Q \,\Vert\, P)$. A result is publishable when it shows a
construction reaches the optimal growth rate for a whole class of
alternatives at once, without knowing which one holds.

The proof techniques are few and reusable. Mixture or plug-in bets handle
unknown alternatives, and their regret against the best constant bet comes
from online learning and universal coding. Stitching many fixed-time bounds
over geometric epochs gives confidence sequences whose width shrinks at the
iterated-logarithm rate $\sqrt{\log\log t / t}$, which the law of the iterated
logarithm shows cannot be beaten. Optional stopping and Ville's inequality do
the rest.

A merely true result restates a classical bound with a supremum over time. A
publishable one changes what a practitioner can do: test a null nobody could
test sequentially, merge evidence nobody could merge, or shrink a confidence
sequence to within a constant of the fixed-$n$ interval.

## In modern machine learning

The classical object is Wald's likelihood ratio process. In machine learning
it became the e-process, which drops the requirement that either hypothesis
be simple and so fits the questions engineers ask of systems that run
indefinitely.

**Online experiments.** Johari, Pekelis, and Walsh's
[Always valid inference: bringing sequential analysis to A/B testing](https://arxiv.org/abs/1512.04922)
replaced fixed-horizon p-values with always-valid p-values on a commercial
experimentation platform, so that product teams who peek no longer inflate
their false-positive rate. The same construction extends to contextual
bandits in Waudby-Smith and colleagues'
[Anytime-valid off-policy inference for contextual bandits](https://arxiv.org/abs/2210.10768).

**Monitoring deployed models.** Podkopaev and Ramdas's
[Tracking the risk of a deployed model and detecting harmful distribution shifts](https://arxiv.org/abs/2110.06177)
uses confidence sequences on the risk of a model to raise an alarm only when
a distribution shift hurts accuracy or calibration, with a false-alarm
guarantee that survives months of continuous checking.

**Language model text detection and watermarks.** Detecting a watermark is a
test of independence between tokens and a pseudo-random key, and the text
arrives one token at a time. Su, Wang, and Zhao's
[Online LLM watermark detection via e-processes](https://arxiv.org/abs/2602.14286)
builds adaptive e-processes for this test, and Huang and colleagues'
[Towards anytime-valid statistical watermarking](https://arxiv.org/abs/2602.17608)
designs the watermark itself around a growth-optimal e-value. Chen and Wang's
[Online detection of LLM-generated texts via sequential hypothesis testing by betting](https://arxiv.org/abs/2410.22318)
applies testing by betting to a stream of posts from one source.

**Evaluation that tolerates post-hoc choices.** Dhillon and colleagues'
[E-scores for (in)correctness assessment of generative model outputs](https://arxiv.org/abs/2510.25770)
replaces the p-values inside conformal filtering of language model answers
with e-values, so a user can pick the tolerance level after seeing the
scores. The open bridge is evaluation itself: a benchmark scored prompt by
prompt is a sequential sample, and an evaluator who stops when the gap looks
convincing needs a confidence sequence, not a fixed-$n$ interval.

## Where to start reading

- Ramdas, Grünwald, Vovk, and Shafer,
  [Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948)
  (2023). The survey to read first, covering test martingales, e-processes,
  and confidence sequences in one notation.
- Ramdas and Wang,
  [Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614)
  (2025). The monograph, with calibration, merging, multiple testing, and
  optimality treated in full.
- Shafer, Shen, Vereshchagin, and Vovk,
  [Test martingales, Bayes factors and p-values](https://arxiv.org/abs/0912.4269)
  (2011). The paper that connects Ville's test martingales to Bayes factors
  and to p-value calibration.
- Shafer,
  [The language of betting as a strategy for statistical and scientific communication](https://arxiv.org/abs/1903.06991)
  (2021). The case for reporting evidence as a betting score, published as
  "Testing by betting".
- Vovk and Wang,
  [E-values: calibration, combination, and applications](https://arxiv.org/abs/1912.06116)
  (2021). Calibrators, and the result that the arithmetic mean essentially
  dominates every symmetric way of merging dependent e-values.
- Howard, Ramdas, McAuliffe, and Sekhon,
  [Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
  (2021). Stitching and mixture boundaries that reach the iterated-logarithm
  width.
- Waudby-Smith and Ramdas,
  [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686)
  (2024). The betting confidence sequence for a bounded mean, and the
  tightest practical construction for that problem.
- Wald,
  [Sequential tests of statistical hypotheses](https://doi.org/10.1214/aoms/1177731118)
  (1945). The original SPRT, whose likelihood ratio process is the first test
  martingale most readers meet.
