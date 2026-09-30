---
tier: research
minutes: 22
sources:
  - title: "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference"
    url: "https://arxiv.org/abs/2210.01948"
  - title: "Vovk and Wang (2021), E-values: calibration, combination, and applications"
    url: "https://arxiv.org/abs/1912.06116"
  - title: "Grünwald, de Heide, and Koolen (2024), Safe testing"
    url: "https://arxiv.org/abs/1906.07801"
  - title: "Wasserman, Ramdas, and Balakrishnan (2020), Universal inference"
    url: "https://arxiv.org/abs/1912.11436"
  - title: "Pérez-Ortiz, Lardy, de Heide, and Grünwald (2024), E-statistics, group invariance and anytime-valid testing"
    url: "https://arxiv.org/abs/2208.07610"
  - title: "Larsson, Ramdas, and Ruf (2024), The numeraire e-variable and reverse information projection"
    url: "https://arxiv.org/abs/2402.18810"
  - title: "Fernandez, Chaffin, Tit, Chappelier, and Furon (2023), Three bricks to consolidate watermarks for large language models"
    url: "https://arxiv.org/abs/2308.00113"
  - title: "Li, Ruan, Wang, Long, and Su (2024), A statistical framework of watermarks for large language models"
    url: "https://arxiv.org/abs/2404.01245"
  - title: "Dong, Roth, and Su (2019), Gaussian differential privacy"
    url: "https://arxiv.org/abs/1905.02383"
  - title: "Duan and coauthors (2024), Do membership inference attacks work on large language models?"
    url: "https://arxiv.org/abs/2402.07841"
  - title: "Dror, Baumer, Shlomov, and Reichart (2018), The hitchhiker's guide to testing statistical significance in natural language processing"
    url: "https://aclanthology.org/P18-1128/"
---

The core tier named e-values as the repair for optional stopping and listed
three places where machine learning runs hypothesis tests. This page does the
mathematics. It proves Ville's inequality and the growth-optimality of the
likelihood ratio, runs a betting test on a coin with simulated numbers, and
proves the one-line validity argument behind universal inference. It then
works watermark detection, membership inference, and benchmark comparison as
Neyman-Pearson problems with explicit null distributions, and it closes with
a map of the literature and sharper statements of the open problems.

## E-values and Ville's inequality, proved

An **e-variable** for a null hypothesis $H_0$ is a statistic $E \ge 0$ with
$\mathbb{E}_P[E] \le 1$ for every $P \in H_0$. Markov's inequality gives
$P(E \ge 1/\alpha) \le \alpha$, so rejecting when $E \ge 1/\alpha$ is a
level-$\alpha$ test. Three facts make e-values behave differently from
$p$-values.

- **Conversion.** $\min(1, 1/E)$ is a valid $p$-value. In the other direction,
  for $\kappa \in (0,1)$ the calibrator $f(p) = \kappa p^{\kappa-1}$ turns a
  valid $p$-value into an e-value, because $f$ is decreasing with
  $\int_0^1 f = 1$, and a super-uniform $p$ gives $\mathbb{E}f(p) \le 1$.
- **Averaging.** Any average of e-values is an e-value, under any dependence,
  by linearity of expectation. Averaging $p$-values does not give a $p$-value.
  The $p$-merging functions valid under any dependence, such as Bonferroni or
  twice the arithmetic mean, pay a factor of up to $k$ or 2 (Vovk and Wang,
  2021).
- **Multiplying in sequence.** If $E_n$ is an e-value conditionally on
  $\mathcal{F}_{n-1}$, the information before step $n$, then
  $M_n = \prod_{i \le n} E_i$ is a nonnegative supermartingale with $M_0 = 1$
  under every $P \in H_0$, called a **test supermartingale**.

**Theorem (Ville, 1939).** For a test supermartingale,
$P\big(\sup_n M_n \ge 1/\alpha\big) \le \alpha$.

*Proof.* Let $\tau = \inf\{n : M_n \ge 1/\alpha\}$. For fixed $N$, $\tau \wedge N$
is a bounded stopping time, so optional stopping gives
$\mathbb{E}[M_{\tau\wedge N}] \le M_0 = 1$. On $\{\tau \le N\}$,
$M_{\tau\wedge N} \ge 1/\alpha$, and $M \ge 0$ elsewhere, so
$P(\tau \le N)/\alpha \le 1$. Let $N \to \infty$. $\square$

This is the statement that fixes optional stopping. The event "the evidence
ever reaches $1/\alpha$" has probability at most $\alpha$, so a scientist may
look after every observation and stop for any reason. By Fatou's lemma, $M_\tau$
is itself an e-value at any stopping time $\tau$, including one chosen by
looking at the data. The $z$ statistic has no such property: by the law of
the iterated logarithm, $S_n/\sqrt n$ exceeds $1.96$ infinitely often with
probability one under the null.

**The likelihood ratio is the best bet.** For a simple null $P_0$ and a simple
alternative $Q$, the ratio $q(X)/p_0(X)$ is an e-variable, since its
$P_0$-expectation is 1. Among all e-variables it maximises the expected
log-growth under $Q$. For any e-variable $E$, Jensen's inequality gives

$$\mathbb{E}_Q\big[\log E\big] - \mathbb{E}_Q\left[\log\frac{q}{p_0}\right] = \mathbb{E}_Q\left[\log\frac{E\,p_0}{q}\right] \le \log\mathbb{E}_Q\left[\frac{E\,p_0}{q}\right] = \log\mathbb{E}_{P_0}[E] \le 0$$

and the optimal growth rate is $\operatorname{KL}(Q\,\|\,P_0)$. This
growth-rate optimality is the e-value analogue of the Neyman-Pearson lemma,
with log-wealth playing the part of power. For a composite null and a simple
alternative $Q$ the optimum is the numeraire e-variable. Larsson, Ramdas, and
Ruf (2024) prove it always exists and connect it to the reverse information
projection of $Q$ onto the null.

## Betting against a fair coin: a worked instance

Test $H_0: p = 1/2$ for a coin. A bettor stakes a fraction $\lambda$ of her
wealth on heads each flip, so the per-flip e-value is
$E_i = 1 + \lambda(2X_i - 1)$, with expectation 1 under $H_0$ for any
$\lambda \in [-1,1]$. Against the alternative $p = 0.6$, maximising
$0.6\log(1+\lambda) + 0.4\log(1-\lambda)$ gives $\lambda^\ast = 2p - 1 = 0.2$.
Then $E_i$ is $1.2$ on heads and $0.8$ on tails, which is exactly
$q(X_i)/p_0(X_i)$, and the growth rate is
$\operatorname{KL}(0.6\,\|\,0.5) \approx 0.0201$ nats per flip.

Reaching $1/\alpha = 20$ takes about $\log 20/0.0201 \approx 149$ flips on
average, before overshoot. In 20,000 simulated sequences with $p = 0.6$, the
median stopping time was 117 flips and the mean 153, and $64.5\%$ of
sequences stopped within 153 flips. Under $H_0$, the wealth reached 20 within
2,000 flips in $4.5\%$ of sequences, below the $5\%$ Ville allows. A $z$ test
checked after every flip up to 2,000 rejected in $57\%$ of null sequences.

For comparison, a fixed-sample one-sided exact binomial test with power $0.8$
at $p = 0.6$ needs 158 flips. With the alternative known, the betting test
gives up little and can stop early. With the alternative unknown, the
bettor chooses $\lambda_n$ from past flips only, for example by plugging in
the running proportion of heads. Predictability keeps each factor an
e-value, and the lost log-wealth is a regret term, typically of order
$\log n$. That is why proofs in this area borrow regret bounds from online
learning: a good betting strategy is a low-regret online learner.

**The price of looking forever.** For a Gaussian mean with unit variance,
Robbins's mixture of likelihood ratios over a $N(0,\tau^2)$ distribution on
the alternative mean has a closed form,

$$M_n = \int e^{\lambda S_n - n\lambda^2/2}\,\phi_\tau(\lambda)\,d\lambda = \frac{1}{\sqrt{1+n\tau^2}}\exp\left(\frac{\tau^2S_n^2}{2(1+n\tau^2)}\right)$$

found by completing the square. It crosses $1/\alpha$ when

$$\frac{|S_n|}{\sqrt n} \ge \sqrt{\frac{1+n\tau^2}{n\tau^2}\Big(2\log(1/\alpha) + \log(1+n\tau^2)\Big)}$$

With $\tau = 1$ and $\alpha = 0.05$, the boundary on the $z$ scale is $3.04$ at
$n = 10$, $3.27$ at $n = 100$, $3.59$ at $n = 1{,}000$, and $3.90$ at
$n = 10{,}000$, against the fixed-sample $1.96$. The boundary grows like
$\sqrt{\log n}$. The law of the iterated logarithm says no anytime-valid
boundary can grow slower than $\sqrt{2\log\log n}$, and the stitched
boundaries of Howard, Ramdas, McAuliffe, and Sekhon attain that rate up to
constants.

## Universal inference: an e-value without regularity

Wilks's theorem needs a regular model. Wasserman, Ramdas, and Balakrishnan
(2020) give a test that needs only a likelihood. Split the data into $D_0$
and $D_1$. Let $\hat\theta_1$ be any estimator computed from $D_1$, let
$L_0$ be the likelihood of $D_0$, and let $\hat\theta_0$ maximise $L_0$ over
$\Theta_0$. Define the split likelihood ratio
$U = L_0(\hat\theta_1)/L_0(\hat\theta_0)$.

**Claim.** $U$ is an e-variable for $H_0: \theta \in \Theta_0$.

*Proof.* Let $\theta^\ast \in \Theta_0$ be the truth. Since $\hat\theta_0$
maximises over a set containing $\theta^\ast$,
$U \le L_0(\hat\theta_1)/L_0(\theta^\ast)$. Conditionally on $D_1$,
$\hat\theta_1$ is fixed, and the expectation of a likelihood ratio under its
denominator is the integral of the numerator density, which is 1:
$\mathbb{E}_{\theta^\ast}\big[L_0(\hat\theta_1)/L_0(\theta^\ast) \mid D_1\big] = 1$.
$\square$

Nothing in the proof uses smoothness, identifiability, or the parameter lying
in the interior. The test is valid for the number of components in a
Gaussian mixture, where the likelihood ratio statistic has a nonstandard
limit, and for shape-constrained densities, where no usable limit is
available. The
cost is power. The threshold $\log U \ge \log 20 \approx 3.0$ on half the data
compares with $\log\Lambda \ge 3.84/2 = 1.92$ on all of it for a regular
one-parameter test.

## Detection as a Neyman-Pearson problem

**Watermark detection with a count.** The scheme of Kirchenbauer and
coauthors marks a fraction $\gamma$ of the vocabulary "green" at each step,
using a key and the preceding token, and nudges generation toward green
tokens. Under the null that the text was written without the key, each token
is green with probability $\gamma$. With $s$ green tokens among $T$, the
detector reports $z = (s - \gamma T)/\sqrt{T\gamma(1-\gamma)}$. The following
table compares the normal tail with the exact binomial tail at $\gamma = 0.25$:

| Tokens $T$ | Green $s$ | $z$ | Normal $p$-value | Exact binomial $p$-value |
|---|---|---|---|---|
| 200 | 90 | 6.53 | $3.2 \times 10^{-11}$ | $6.5 \times 10^{-10}$ |
| 50 | 22 | 3.10 | $9.6 \times 10^{-4}$ | $2.6 \times 10^{-3}$ |

A detector that flags $z \ge 4$ on 50 tokens claims a false-positive rate of
$3.2 \times 10^{-5}$. The exact rate, $P(s \ge 25)$, is $1.2 \times 10^{-4}$,
four times larger. Detection runs at very small false-positive rates, where
the normal approximation is worst. Fernandez and coauthors (2023) replace it
with exact tests, and they score each repeated context-and-token pair once,
because repeated text makes tokens dependent and breaks the binomial null.

**Watermark detection with a pivot.** In a Gumbel-max scheme, each generated
token yields a pivot $r_t \in (0,1)$ computed from the key, uniform and
independent under the null. The score $-\log(1 - r_t)$ is then exponential with
mean 1, so the sum over $T$ tokens is exactly $\text{Gamma}(T, 1)$. A total
score of 75 over 50 tokens has exact $p$-value $0.0009$. Under the
alternative, the pivots are stochastically larger by an amount that depends on
the unknown next-token distributions. If that distribution were known, the
Neyman-Pearson lemma would give the likelihood ratio score. Because it is
not, the problem is a composite alternative, and Li and coauthors (2024)
derive score functions that are optimal in a minimax sense over the unknown
distributions.

**Membership inference and privacy as a bound on power.** Deciding whether a
record $x$ was in a model's training set is a test of $H_0$: $x$ was not
used, against $H_1$: it was. The likelihood-ratio attack of Carlini and
coauthors fits Gaussians to a model's confidence on $x$ from shadow models
trained with and without $x$, and thresholds their density ratio. Differential
privacy is a statement about all such tests at once. If training is
$(\varepsilon, \delta)$-differentially private, then applying the definition to
the event "the test rejects" gives, for every membership test,

$$\text{TPR} \le e^{\varepsilon}\,\text{FPR} + \delta$$

With $\varepsilon = 1$ and $\delta = 10^{-5}$, a test with false-positive rate
$0.001$ has true-positive rate at most $0.0027$. Gaussian differential privacy
(Dong, Roth, and Su) makes the correspondence exact. A $\mu$-GDP mechanism is
one for which telling the two hypotheses apart is at least as hard as telling
$N(0,1)$ from $N(\mu,1)$, so $\text{TPR} \le 1 - \Phi\big(\Phi^{-1}(1-\text{FPR}) - \mu\big)$.
At $\mu = 1$ and $\text{FPR} = 0.001$ that is $0.018$. A privacy guarantee is a
ceiling on the power function of every test, which is the Neyman-Pearson
framework turned into a definition.

## Comparing two models on one benchmark

Two models answer the same 1,000 items. Both are right on 752 and both wrong
on 168. Model A alone is right on 52 and model B alone on 28, so the
accuracies are $80.4\%$ and $78.0\%$.

The paired null says the two discordant cells have equal probability. The
concordant items carry no information about the difference. Conditionally on
the $b + c = 80$ discordant items, the count $b$ for "A alone right" is
$\text{Binomial}(80, 1/2)$ under the null. This is Neyman structure from the
postgraduate tier: the discordant total is sufficient for the nuisance
parameter. The exact two-sided $p$-value is $0.0097$, and McNemar's
approximation, $(b-c)^2/(b+c) = 7.2$ on one degree of freedom, gives $0.0073$.

Treating the two accuracies as independent proportions gives $z = 1.32$ and
$p = 0.19$. The unpaired standard error, $0.0181$, is about twice the paired
one, $0.0089$, because it charges the difference for variation in the 920
concordant items that the two models share. The same scores lead to opposite
conclusions depending on whether the test respects the design.

Two cautions complete the picture. The items are themselves a sample from a
population of possible questions, and items often come in clusters from one
source, which inflates standard errors, the point of Miller (2024). And each
model is one draw from a training process with random seeds. A test over
items with the seed fixed conditions on that draw, so a real difference
between two training recipes needs replication over seeds, which
[Bouthillier and coauthors (2021)](https://arxiv.org/abs/2103.03098) quantify. Dror and coauthors (2018) give
the corresponding guidance for language processing benchmarks.

## A map of the literature, and the open problems

The lines of work, with what each established:

- **Sequential foundations.** Ville (1939) proved the maximal inequality, Wald
  (1945) built the sequential probability ratio test on the same idea, and
  [Robbins (1970)](https://doi.org/10.1214/aoms/1177696786) built mixture
  boundaries and linked them to the law of the iterated logarithm.
- **E-values and game-theoretic probability.** Shafer and Vovk recast
  probability as betting. Vovk and Wang (2021) worked out calibration and
  merging, Grünwald, de Heide, and Koolen developed growth-rate optimal
  e-values for composite nulls, and Ramdas and coauthors (2023) survey the
  field as safe anytime-valid inference.
- **Confidence sequences.** Howard and coauthors (2021) gave time-uniform
  nonparametric bounds, and betting constructions for bounded means give the
  tightest known. Bounded support is exactly the restriction under which the
  Bahadur-Savage obstruction of the postgraduate tier disappears.
- **Validity without regularity.** Universal inference (2020) gives tests from
  any likelihood, and e-value versions of false discovery rate control work
  under arbitrary dependence.
- **The significance debate.** The ASA statement (2016), the 2019 editorial,
  and the proposal of Benjamin and coauthors (2018) to use $0.005$ set out the
  positions. Tracking studies measure what changed.
- **Testing in machine learning.** Watermarks (Kirchenbauer and coauthors
  2023, Fernandez and coauthors 2023, Li and coauthors 2024), membership
  inference (Carlini and coauthors 2022, Duan and coauthors 2024), and
  evaluation (Dror and coauthors 2018, Miller 2024).

The open problems, at a grain a thesis could take on:

1. **Growth-optimal e-processes with nuisance parameters.** The numeraire
   exists for a single observation and a composite null. Computable
   growth-optimal e-processes are known in specific exponential-family
   problems and for group-invariant problems with an amenable group, such as a
   $t$ test with unknown variance
   ([Pérez-Ortiz, Lardy, de Heide, and Grünwald, 2024](https://arxiv.org/abs/2208.07610)). A
   general construction, with its growth rate characterised, is open.
2. **The detection-delay cost of anytime validity.** The law of the iterated
   logarithm fixes the rate of the boundary. Non-asymptotic bounds on the
   expected stopping time of the best level-$\alpha$ e-process against
   composite alternatives, matched by constructions, are known only in simple
   parametric cases.
3. **Watermark detection under edits.** After paraphrasing, the alternative
   distribution of the pivots moves toward the null. Minimax detection bounds
   as a function of an edit budget and of the text's entropy per token would
   tell designers what no detector can do. Robust schemes such as that of
   [Kuditipudi and coauthors (2023)](https://arxiv.org/abs/2307.15593) trade detection power for resistance to edits
   without such a bound.
4. **A valid null for single-document membership.** Duan and coauthors
   (2024) find that membership attacks on pretraining data of large language
   models barely beat chance once members and non-members are drawn from the
   same distribution, and many reported successes reflect a shift between
   those distributions. A membership test for one document with a null
   distribution known to be correct, rather than estimated from a proxy set,
   does not exist.
5. **One error budget for a model's lifetime.** Watermark checks,
   contamination checks, and membership audits run repeatedly on one model.
   Merging their evidence with e-values under unknown dependence, with a
   false discovery guarantee over the whole stream, is the open problem the
   core tier named, and averaging e-values is the natural first tool.

## Further reading

- [Ramdas, Grünwald, Vovk, and Shafer (2023)](https://arxiv.org/abs/2210.01948).
  The survey of safe anytime-valid inference: test martingales, e-processes,
  confidence sequences, and the betting interpretation.
- [Vovk and Wang (2021)](https://arxiv.org/abs/1912.06116). Calibrators between
  $p$-values and e-values and the theory of merging them, with the results
  used in the first section.
- [Wasserman, Ramdas, and Balakrishnan (2020)](https://arxiv.org/abs/1912.11436).
  Universal inference, with the split likelihood ratio test and examples
  where classical asymptotics fail.
- [Li, Ruan, Wang, Long, and Su (2024)](https://arxiv.org/abs/2404.01245).
  Watermark detection as hypothesis testing on pivots, with minimax-optimal
  detection rules.
- [Dong, Roth, and Su (2019)](https://arxiv.org/abs/1905.02383). Differential
  privacy defined through the trade-off between the two errors of a
  membership test.
- [Dror and coauthors (2018)](https://aclanthology.org/P18-1128/). A practical
  guide to choosing and reporting significance tests when comparing systems
  on benchmarks.
