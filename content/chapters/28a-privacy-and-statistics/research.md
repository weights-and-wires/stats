---
tier: research
minutes: 22
sources:
  - "Dwork, McSherry, Nissim, and Smith (2006), Calibrating noise to sensitivity in private data analysis, https://doi.org/10.1007/11681878_14"
  - "Dong, Roth, and Su (2022), Gaussian differential privacy, https://arxiv.org/abs/1905.02383"
  - "Cai, Wang, and Zhang (2021), The cost of privacy: optimal rates of convergence for parameter estimation with differential privacy, https://arxiv.org/abs/1902.04495"
  - "Abadi et al. (2016), Deep learning with differential privacy, https://arxiv.org/abs/1607.00133"
  - "Carlini et al. (2022), Membership inference attacks from first principles, https://arxiv.org/abs/2112.03570"
  - "Abowd et al. (2022), The 2020 Census Disclosure Avoidance System TopDown Algorithm, https://arxiv.org/abs/2204.08986"
questions:
  - q: "What does $(\\varepsilon, \\delta)$-differential privacy say about a hypothesis test of whether one person's record is in the data?"
    a: "Take two datasets that differ in one record, and let an adversary test $H_0$, the data are $D$, against $H_1$, the data are $D'$, using only the mechanism's output. For any rejection region with Type I error rate $\\alpha$, the definition applied to that region bounds the power by $e^\\varepsilon \\alpha + \\delta$, and the symmetric bound gives a second constraint. So no test, however clever, can be both rarely wrong under the null and often right under the alternative. With $\\varepsilon = 1$ and $\\delta = 0$, a test at level $0.05$ has power at most $e \\times 0.05 \\approx 0.136$."
  - q: "Why does composing many Gaussian mechanisms give a cleaner privacy guarantee in Gaussian differential privacy than in $(\\varepsilon, \\delta)$ terms?"
    a: "A mechanism is $\\mu$-GDP when distinguishing neighbouring datasets from its output is no easier than distinguishing $N(0,1)$ from $N(\\mu,1)$. Composing $\\mu_i$-GDP mechanisms is exactly $\\sqrt{\\sum_i \\mu_i^2}$-GDP, with no slack, because the composed test is a test between two shifted Gaussian vectors. In $(\\varepsilon, \\delta)$ terms, composition has to track a whole curve of pairs and the general optimal bound is expensive to compute. Dong, Roth, and Su also prove a central limit theorem: the composition of many mechanisms of any kind, each individually very private, is approximately GDP."
  - q: "In the Cai-Wang-Zhang rate for private mean estimation in $d$ dimensions, when does the privacy term dominate the sampling term?"
    a: "The minimax squared error is of order $\\sigma^2 \\left( d/n + d^2 \\log(1/\\delta)/(n^2\\varepsilon^2) \\right)$. The second term exceeds the first exactly when $n < d \\log(1/\\delta)/\\varepsilon^2$. So privacy is nearly free for large samples in low dimension, and the dominant cost when the sample is small relative to the dimension or the budget $\\varepsilon$ is small."
  - q: "How does a membership inference attack give a lower bound on the $\\varepsilon$ of a trained model, and why is the bound only a lower bound?"
    a: "The attack is a test of whether a chosen canary record was in the training data. Differential privacy forces its true positive rate to satisfy $\\mathrm{TPR} \\le e^\\varepsilon \\mathrm{FPR} + \\delta$, so any measured pair implies $\\varepsilon \\ge \\log((\\mathrm{TPR} - \\delta)/\\mathrm{FPR})$, after replacing the rates with conservative confidence bounds from repeated trials. It is only a lower bound because it measures one attack on one kind of canary, and a stronger attack or a worse-case record could reveal more leakage than the audit observed."
---

The definition of differential privacy, its main mechanisms, and the way
privacy loss adds up across analyses are settled, and so are the minimax
rates for the simplest estimation problems. What is open sits at the edges
where privacy meets inference rather than estimation: confidence intervals
and tests that are exactly valid with the privacy noise included, analysis
of data that a government has already privatised and post-processed, and
the gap between the guarantee proved for a trained model and the leakage
anyone can measure. Large language models make the last question urgent,
because they demonstrably memorise some of their training text.

## What is settled

A randomised mechanism $M$ is
[$(\varepsilon, \delta)$-differentially private](https://doi.org/10.1007/11681878_14)
if, for every pair of datasets $D, D'$ differing in one record and every
event $S$,

$$
P(M(D) \in S) \le e^\varepsilon P(M(D') \in S) + \delta.
$$

The Laplace mechanism releases $T(D) + \mathrm{Laplace}(\Delta_1/\varepsilon)$,
where $\Delta_1$ is the largest change in $T$ that one record can cause in
$\ell_1$ norm, and achieves $\delta = 0$. Any function of a private output
is private at the same level, and privacy losses compose.
[Kairouz, Oh, and Viswanath](https://arxiv.org/abs/1311.0776) give the
optimal composition bound.

The definition is a constraint on hypothesis tests.
[Wasserman and Zhou](https://arxiv.org/abs/0811.2501) brought this reading
into statistics, and [Dong, Roth, and Su](https://arxiv.org/abs/1905.02383)
built a framework on it. For a test of $H_0\colon D$ against $H_1\colon D'$
with Type I error $\alpha$, the Type II error satisfies

$$
\beta \ge \max\{0,\ 1 - \delta - e^\varepsilon \alpha,\ e^{-\varepsilon}(1 - \delta - \alpha)\}.
$$

A mechanism is $\mu$-GDP when $\beta \ge \Phi(\Phi^{-1}(1-\alpha) - \mu)$,
the trade-off between $N(0,1)$ and $N(\mu,1)$. Adding $N(0, \sigma^2)$
noise to a statistic of $\ell_2$ sensitivity $\Delta_2$ is
$(\Delta_2/\sigma)$-GDP, and $k$ such releases compose to
$\sqrt{\sum_i \mu_i^2}$-GDP exactly. One hundred releases at $\mu = 0.1$
give $\mu = 1$, under which no level-$0.05$ test of membership has power
above $0.26$.

The cost in accuracy is known for low-dimensional means.
[Cai, Wang, and Zhang](https://arxiv.org/abs/1902.04495) show the minimax
squared error for a $d$-dimensional Gaussian mean is of order

$$
\sigma^2 \left( \frac{d}{n} + \frac{d^2 \log(1/\delta)}{n^2 \varepsilon^2} \right),
$$

up to logarithmic factors. In one dimension, the private term is second
order. For $n = 1000$ values in $[0, 1]$ at $\varepsilon = 1$, Laplace noise
on the mean has standard deviation $\sqrt{2}/1000 \approx 0.0014$, against
a sampling standard deviation as large as $0.016$.

## Open questions

**Exact private inference without a known data range.** The rate says
nothing about intervals or tests. [Karwa and Vadhan](https://arxiv.org/abs/1711.03908)
build finite-sample private confidence intervals for a normal mean with
unbounded data, and [Awan and Slavković](https://arxiv.org/abs/1805.09236)
prove a private Neyman-Pearson lemma for binomial data. Extending exact
coverage to unknown variance in many dimensions, heavy tails, and
regression is open. It is hard because the clipping range must itself be
chosen privately, and that step adds error that standard asymptotics ignore.

**Inference from released, post-processed data.** The 2020 Census
[TopDown algorithm](https://arxiv.org/abs/2204.08986) adds discrete Gaussian
noise to counts at each geographic level under zero-concentrated differential privacy,
holds some totals fixed as invariants, and post-processes the result into
non-negative integer records. The
[production budget](https://www.census.gov/newsroom/press-releases/2021/2020-census-key-parameters.html)
was $\varepsilon = 19.61$ for the redistricting data. [Kenny and colleagues](https://doi.org/10.1126/sciadv.abk3283)
found that the demonstration data biased redistricting analyses, and
[Gong](https://arxiv.org/abs/2006.08522) argues that the post-processing
breaks transparency. Noise of a published law can be modelled, but the
optimisation step makes the error depend on the data. Valid inference
from such releases has no general method.

**Closing the auditing gap.** An audit trains models with and without
canary records and measures a membership attack. The bound
$\mathrm{TPR} \le e^\varepsilon \mathrm{FPR} + \delta$ turns the attack's
rates into a lower bound on $\varepsilon$.
[Nasr and colleagues](https://arxiv.org/abs/2302.07956) make audits tight
when the adversary sees every gradient update, and
[Steinke, Nasr, and Jagielski](https://arxiv.org/abs/2305.08846) audit with
one training run. When only the final model is released, measured leakage
sits well below the proved bound. Nobody knows whether that gap reflects
weak attacks or loose accounting.

**What membership inference says about language models.**
[Duan and colleagues](https://arxiv.org/abs/2402.07841) find that
membership attacks on pretraining data barely beat random guessing.
[Hayes and colleagues](https://arxiv.org/abs/2505.18773) show that strong
attacks beat chance on pretrained models but stay weak, with an AUC below
0.7, and that many per-example decisions are no more stable across
training seeds than a coin flip. Yet
[Carlini and colleagues](https://arxiv.org/abs/2012.07805) extract
verbatim training text from GPT-2. Reconciling weak membership signals
with real extraction needs a statistical account of memorisation.
[Feldman](https://arxiv.org/abs/1906.05271) shows that some memorisation is
necessary for accuracy on long-tailed data, which puts privacy and accuracy
in tension.

## How to think about this

Treat privacy as a statistical constraint on the class of estimators, not
as noise added afterwards. A minimax question under privacy asks for the
best risk over private procedures, and the answer changes the rate, not the
constant, whenever the dimension grows with $n$.

Lower bounds use the testing reading directly. Le Cam and Fano arguments
need distributions that are hard to tell apart. Privacy adds that
neighbouring datasets yield nearly identical outputs, which is a
coupling argument. Cai, Wang, and Zhang use a fingerprinting or tracing
attack. [Duchi, Jordan, and Wainwright](https://arxiv.org/abs/1302.3203) use
a strong data-processing inequality for the local model, where each person
privatises their own record. A matching upper bound and lower bound make a
paper. An algorithm alone rarely does.

For inference, ask whether coverage holds in finite samples with the noise
law included. A Wald interval that adds the noise variance to the sampling
variance is usually wrong in small samples, and small cells are exactly the
ones privacy protects. Report privacy in a form a statistician can check.
Prefer GDP or a trade-off curve over a single $\varepsilon$, because
converting $1$-GDP to $(\varepsilon, \delta)$ form at $\varepsilon = 1$ gives
$\delta \approx 0.127$, which sounds worse than the guarantee is.

## In modern machine learning

The classical Gaussian mechanism became
[DP-SGD](https://arxiv.org/abs/1607.00133). Abadi and colleagues clip each
example's gradient to norm $C$, which bounds the sensitivity of the
minibatch sum, and add $N(0, \sigma^2 C^2 I)$ noise. Poisson subsampling
amplifies privacy, and an accountant tracks the composed loss over
thousands of steps. The GDP central limit theorem gives an accountant in
closed form.

The classical likelihood ratio test became the membership inference
attack. [Carlini and colleagues' LiRA](https://arxiv.org/abs/2112.03570)
fits Gaussian models to a record's loss under shadow models trained with
and without it, and applies the Neyman-Pearson test from
[Optimal tests](/book/19-optimal-tests). They evaluate it at a low false
positive rate, which is the regime the trade-off bound constrains.

Private training of language models is practical at moderate scale.
[Li and colleagues](https://arxiv.org/abs/2110.05679) fine-tune pretrained
transformers with DP-SGD and come close to non-private accuracy.
[McKenna and colleagues](https://arxiv.org/abs/2501.18914) fit scaling laws
for private training, and [VaultGemma](https://arxiv.org/abs/2510.15001) is
a one-billion-parameter model pretrained with DP-SGD. These laws are the
regression of [Statistics inside language models](/book/28-statistics-inside-language-models)
with a privacy budget as one more input.

## Where to start reading

- Dwork and Roth, [*The Algorithmic Foundations of Differential Privacy*](https://www.cis.upenn.edu/~aaroth/Papers/privacybook.pdf)
  (2014). The standard text on mechanisms, composition, and lower bounds.
- Dong, Roth, and Su, [Gaussian differential privacy](https://arxiv.org/abs/1905.02383)
  (2022). The hypothesis-testing framework, f-DP, and the composition
  central limit theorem.
- Cai, Wang, and Zhang, [The cost of privacy](https://arxiv.org/abs/1902.04495)
  (2021). Minimax rates for private mean estimation and regression, with
  matching algorithms.
- Karwa and Vadhan, [Finite sample differentially private confidence intervals](https://arxiv.org/abs/1711.03908)
  (2018). Exact-coverage private intervals and lower bounds on their width.
- Abowd and colleagues, [The 2020 Census Disclosure Avoidance System TopDown Algorithm](https://arxiv.org/abs/2204.08986)
  (2022). The design of the largest deployed privacy system, from
  measurements to post-processing.
- Abadi and colleagues, [Deep learning with differential privacy](https://arxiv.org/abs/1607.00133)
  (2016). DP-SGD and the moments accountant.
- Carlini and colleagues, [Membership inference attacks from first principles](https://arxiv.org/abs/2112.03570)
  (2022). Membership inference as a calibrated likelihood ratio test.
- Nasr and colleagues, [Tight auditing of differentially private machine learning](https://arxiv.org/abs/2302.07956)
  (2023). Turning attacks into confidence bounds on $\varepsilon$.
