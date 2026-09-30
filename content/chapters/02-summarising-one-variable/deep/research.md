---
tier: research
minutes: 29
sources:
  - title: "Lugosi and Mendelson (2019), Mean estimation and regression under heavy-tailed distributions: a survey"
    url: "https://arxiv.org/abs/1906.04280"
  - title: "Devroye, Lerasle, Lugosi, and Oliveira (2016), Sub-Gaussian mean estimators"
    url: "https://arxiv.org/abs/1509.05845"
  - title: "Catoni (2012), Challenging the empirical mean and empirical variance: a deviation study"
    url: "https://arxiv.org/abs/1009.2048"
  - title: "Lee and Valiant (2021), Optimal sub-Gaussian mean estimation in R"
    url: "https://arxiv.org/abs/2011.08384"
  - title: "Diakonikolas and Kane (2019), Recent advances in algorithmic high-dimensional robust statistics"
    url: "https://arxiv.org/abs/1911.05911"
  - title: "Asi, Ullman, and Zakynthinou (2023), From robustness to privacy and back"
    url: "https://arxiv.org/abs/2302.01855"
  - title: "Cormode, Karnin, Liberty, Thaler, and Veselý (2021), Relative error streaming quantiles"
    url: "https://arxiv.org/abs/2004.01668"
  - title: "Yin, Chen, Ramchandran, and Bartlett (2018), Byzantine-robust distributed learning: towards optimal statistical rates"
    url: "https://arxiv.org/abs/1803.01498"
  - title: "Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart (2018), Robustly learning a Gaussian: getting optimal error, efficiently"
    url: "https://arxiv.org/abs/1704.03866"
  - title: "Diakonikolas, Kane, Pensia, and Pittas (2023), Near-optimal algorithms for Gaussians with Huber contamination"
    url: "https://arxiv.org/abs/2312.01547"
  - title: "Hopkins, Kamath, Majid, and Narayanan (2023), Robustness implies privacy in statistical estimation"
    url: "https://arxiv.org/abs/2212.05015"
  - title: "Lee and Valiant (2022), Optimal sub-Gaussian mean estimation in very high dimensions"
    url: "https://doi.org/10.4230/LIPIcs.ITCS.2022.98"
  - title: "Zhang, Karimireddy, Veit, Kim, Reddi, Kumar, and Sra (2020), Why are adaptive methods good for attention models?"
    url: "https://arxiv.org/abs/1912.03194"
---

## Median of means, with every constant

The core tier said median-of-means achieves sub-Gaussian concentration under a
finite variance. The proof is short enough to carry every constant, and the
constants are where the research questions live.

**Theorem.** Let $X_1,\dots,X_n$ be i.i.d. with mean $\mu$ and variance
$\sigma^2$, and let $\delta \in (0, 1)$. Split the sample into
$k = \lceil 8\ln(1/\delta) \rceil \le n$ blocks of size $b = \lfloor n/k
\rfloor$, discarding any remainder, and let $\hat\mu_{\mathrm{MoM}}$ be the
median of the $k$ block means. Then

$$P\left(|\hat\mu_{\mathrm{MoM}} - \mu| > \frac{2\sigma}{\sqrt{b}}\right) \le \delta, \qquad \frac{2\sigma}{\sqrt b} \approx \sigma\sqrt{\frac{32\ln(1/\delta)}{n}}$$

*Proof.* Each block mean $Y_j$ has variance $\sigma^2/b$, so Chebyshev gives
$P(|Y_j - \mu| > 2\sigma/\sqrt{b}) \le 1/4$. If the median of the $Y_j$ is more
than $2\sigma/\sqrt{b}$ from $\mu$, at least half the blocks are. The blocks are
independent, so the number of bad blocks is dominated by a
$\operatorname{Bin}(k, 1/4)$ variable, and Hoeffding's inequality bounds the
chance that it reaches $k/2$ by $\exp(-2k(1/2 - 1/4)^2) = e^{-k/8} \le \delta$. $\square$

The technique is a confidence boost: turn a weak estimator that succeeds with
probability $3/4$ into a strong one by independent repetition and a median vote.
The median enters through its breakdown point of $1/2$, since the vote fails
only if half the blocks are corrupted by the heavy tail.

**The empirical mean cannot do this.** Fix $n$ and $\delta$, let $p = \delta/n$,
and let $X$ equal $\pm M$ with probability $p/2$ each and 0 otherwise, so that
$\mu = 0$ and $\sigma^2 = pM^2$. With probability $np(1-p)^{n-1} \ge
\delta(1-\delta)$, exactly one observation is nonzero, and then $|\bar X| = M/n
= \sigma/\sqrt{n\delta}$. So Chebyshev's $\sigma/\sqrt{n\delta}$ is the true
deviation of the empirical mean at level $\delta$, up to a factor tending to 1,
for some distribution with variance $\sigma^2$. Catoni proves the general form
of this lower bound.

**A worked instance.** Take $n = 10{,}000$ and $\delta = 10^{-6}$. Then
$k = \lceil 8 \times 13.82 \rceil = 111$ blocks of $b = 90$, and the
median-of-means error is at most $2\sigma/\sqrt{90} \approx 0.21\sigma$. The
empirical mean's worst case at the same level is $\sigma/\sqrt{0.01} =
10\sigma$, nearly fifty times worse. The Gaussian benchmark,
$\sigma\sqrt{2\ln(1/\delta)/n} \approx 0.053\sigma$, is four times better than
median-of-means, and that factor of $\sqrt{32}/\sqrt{2} = 4$ is the price of
Chebyshev plus Hoeffding. Lee and Valiant close it in one dimension: their
estimator attains $\sigma(1 + o(1))\sqrt{2\ln(1/\delta)/n}$, with the $o(1)$
term vanishing as $\delta \to 0$ and $\ln(1/\delta)/n \to 0$, and it needs no
knowledge of $\sigma$. Like median-of-means, it takes $\delta$ as an input, and
that is unavoidable. Devroye, Lerasle, Lugosi, and Oliveira show that over the
whole finite-variance class no single estimator is sub-Gaussian for a
nontrivial range of $\delta$ at once,
and that knowing the variance, or bounding the kurtosis, restores such
estimators.

## The spectral certificate behind efficient robust means

In $d$ dimensions with an $\epsilon$ fraction of adversarial points, the
coordinate-wise median fails in a way that is easy to compute. Put the whole
$\epsilon$ fraction at one far point on the diagonal. In each coordinate the
median of $(1-\epsilon)N(0,1) + \epsilon\delta_{+\infty}$ solves
$(1-\epsilon)\Phi(m) = 1/2$, so $m \approx \epsilon\sqrt{\pi/2} \approx
1.25\epsilon$. Summed over $d$ coordinates, the $\ell_2$ error is about
$1.25\,\epsilon\sqrt{d}$. The survey by Diakonikolas and Kane records the same
$\Omega(\epsilon\sqrt{d})$ behaviour for the geometric median, against an
information-theoretic optimum of order $\epsilon$ that does not grow with $d$.

The polynomial-time fix rests on a certificate. Treat the population level
first. Let the data law be $P = (1-\epsilon)G + \epsilon B$ with good part
$G = N(\mu, I)$, and let $v$ be the unit vector along the shift
$\mu_P - \mu$. The shift is $\epsilon(\mu_B - \mu)$, so write
$D = \lVert\mu_B - \mu\rVert$ and $\lVert\mu_P - \mu\rVert = \epsilon D$. The
law of total variance in the direction $v$ gives

$$v^\top\Sigma_P v = (1-\epsilon)\cdot 1 + \epsilon\, v^\top\Sigma_B v + \epsilon(1-\epsilon)D^2 \ge (1-\epsilon) + \epsilon(1-\epsilon)D^2$$

So if the top eigenvalue satisfies $\lambda_{\max}(\Sigma_P) \le 1 + \eta$, then
$D^2 \le (\eta + \epsilon)/(\epsilon(1-\epsilon))$, and

$$\lVert\mu_P - \mu\rVert = \epsilon D \le \sqrt{\frac{\epsilon(\eta + \epsilon)}{1-\epsilon}}$$

A small top eigenvalue certifies that the plain mean is accurate. A large one
hands you a direction $v$ in which the corrupted points are over-represented
in the tails, and the filter algorithm removes or down-weights points with
large $|v^\top(x - \hat\mu)|$, then repeats. With $\epsilon = 0.05$ and an
observed $\lambda_{\max} = 1.02$, the bound is $\sqrt{0.05 \times 0.07/0.95}
\approx 0.061$, independent of $d$. At $d = 1{,}000$ the coordinate-wise median
would sit near $1.25 \times 0.05 \times 31.6 \approx 2.0$.

The finite-sample version adds concentration terms, and which rate comes out
depends on what the adversary may do. The mixture above is Huber's model, in
which the adversary only adds points. Under that model, and even when the added
points are chosen after seeing the inliers, polynomial-time algorithms reach
the optimal $O(\epsilon)$:
[Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart (2018)](https://arxiv.org/abs/1704.03866)
first, and
[Diakonikolas, Kane, Pensia, and Pittas (2023)](https://arxiv.org/abs/2312.01547)
in almost-linear time with $\tilde O(d/\epsilon^2)$ samples. In the stronger
total-variation model, the adversary may also delete or replace inliers, which
shifts the surviving good points' own mean and covariance. The filter then
certifies only $\eta = O(\epsilon\log(1/\epsilon))$ and reaches error
$O(\epsilon\sqrt{\log(1/\epsilon)})$. In that model, the survey records that
improving on this rate is impossible for statistical query algorithms in
polynomial time, and that is the gap the core tier described.

## Bounded influence is bounded sensitivity

Differential privacy asks that replacing one observation change the law of the
output by at most a factor $e^{\varepsilon}$, up to a slack $\delta$. The
standard route adds noise scaled to the sensitivity, the worst change one
replacement can cause. That is the finite-sample twin of the gross-error
sensitivity from the postgraduate tier: the mean has unbounded influence and
unbounded sensitivity, and so admits no private release without truncation.

Clip each value to $[-\tau, \tau]$ first. The clipped mean has replace-one
sensitivity $2\tau/n$, and the Gaussian mechanism adds noise with standard
deviation $(2\tau/n)\sqrt{2\ln(1.25/\delta)}/\varepsilon$ for $\varepsilon < 1$.
With $\tau = 3$, $n = 10{,}000$, $\varepsilon = 0.5$, and $\delta = 10^{-6}$ for
unit-variance data, that is about 0.0064, against a sampling standard error of
0.01. Privacy raises the total standard error to about 0.0119. Clipping biases
the estimate unless the distribution is symmetric about the centre of
$[-\tau, \tau]$ or puts negligible mass outside it, which is why
CoinPress and its relatives spend part of the privacy budget on a coarse
localisation before the fine estimate.

The connection runs deeper than an analogy. Dwork and Lei built private
estimators of scale, the median, and trimmed means directly from robust
statistics. Asi, Ullman, and Zakynthinou show that the optimal error of
$\varepsilon$-private estimators essentially matches the optimal error of
estimators robust to adversarial corruption of about $1/\varepsilon$ samples,
with transformations in both directions under the conditions they state.

## Per-example gradient clipping is one step of a Huber iteration

The bridge to training neural networks is exact for one kind of clipping. Let
$g_1,\dots,g_n$ be per-example gradients, and define the radial clip
$\psi_\tau(u) = u\min(1, \tau/\lVert u\rVert)$. A multivariate Huber-type
location estimate $\hat\theta$ solves $\sum_i \psi_\tau(g_i - \hat\theta) = 0$.
The natural fixed-point iteration is

$$\theta_{t+1} = \theta_t + \frac{1}{n}\sum_{i=1}^{n}\psi_\tau(g_i - \theta_t)$$

Started from $\theta_0 = 0$, one step gives $\theta_1 = n^{-1}\sum_i
\psi_\tau(g_i)$, which is the per-example clip-then-average rule of
differentially private SGD. The classical object, an M-estimator of location
with a bounded $\psi$, became a per-step aggregation rule, and its known
properties transfer. It has bounded influence, which is why DP-SGD can
calibrate noise to $\tau$. It is biased for the mean gradient whenever the
gradients are not centred near zero, because it is a Huber iteration started
from the wrong place and stopped after one step. Even run to convergence, it
estimates Huber's location functional, which equals the mean gradient only when
the gradient distribution is symmetric about its mean.

The identification does not cover the clipping used in most large-model
training, which rescales the averaged mini-batch gradient,
$\psi_\tau(n^{-1}\sum_i g_i)$. That applies $\psi_\tau$ once to the mean rather
than averaging $\psi_\tau$ over examples, so it caps the step length and does
nothing to limit any single example's influence. It is this global-norm form
that [Zhang and colleagues](https://arxiv.org/abs/1912.03194) analyse, after
reporting heavy-tailed stochastic gradient noise in attention models: clipping
the step helps when the noise has heavy tails, a robustness to the step rather
than to individual examples. In distributed training the per-example idea
returns as aggregation across workers.
[Yin and colleagues](https://arxiv.org/abs/1803.01498) prove order-optimal
statistical rates for the coordinate-wise median and the coordinate-wise
trimmed mean as gradient aggregators robust to faulty workers.

## A map of the literature

The following lines of work each settled one piece of the problem this
chapter's summaries pose at scale.

- **Classical robustness.** [Huber (1964)](https://doi.org/10.1214/aoms/1177703732)
  introduced M-estimators and the minimax treatment of contamination. Hampel's
  influence function and asymptotic breakdown point, and the finite-sample
  breakdown point of Donoho and Huber (1983), supplied the local and global
  measures the postgraduate tier uses.
- **Heavy tails without contamination.** Median-of-means goes back to work in
  optimisation and streaming algorithms in the 1980s and 1990s.
  [Catoni (2012)](https://arxiv.org/abs/1009.2048) gave sharp deviation bounds
  and the empirical mean's lower bound.
  [Devroye, Lerasle, Lugosi, and Oliveira (2016)](https://arxiv.org/abs/1509.05845)
  mapped which classes admit sub-Gaussian estimators.
  [Lugosi and Mendelson (2019)](https://arxiv.org/abs/1702.00482) gave the
  multivariate sub-Gaussian rate through median-of-means tournaments,
  [Hopkins (2020)](https://arxiv.org/abs/1809.07425) reached it in polynomial
  time, and Lee and Valiant found the sharp constant
  [in one dimension (2021)](https://arxiv.org/abs/2011.08384) and
  [in very high dimension (2022)](https://doi.org/10.4230/LIPIcs.ITCS.2022.98).
- **Algorithmic robustness in high dimension.**
  [Diakonikolas, Kamath, Kane, Li, Moitra, and Stewart (2016)](https://arxiv.org/abs/1604.06443)
  gave the first efficient estimator with dimension-free error, and
  [Lai, Rao, and Vempala (2016)](https://arxiv.org/abs/1604.06968),
  independently, an efficient estimator whose error grows only logarithmically
  in the dimension. [Statistical query lower bounds](https://arxiv.org/abs/1611.03473)
  from Diakonikolas, Kane, and Stewart (2017) explain the remaining
  $\sqrt{\log(1/\epsilon)}$ gap in the total-variation model, while in Huber's
  additive model efficient algorithms reach $O(\epsilon)$.
- **Privacy.** [Dwork and Lei (2009)](https://www.stat.cmu.edu/~jinglei/dl09.pdf)
  linked robust and private estimation.
  [Karwa and Vadhan (2018)](https://arxiv.org/abs/1711.03908) gave
  finite-sample private confidence intervals,
  [CoinPress (2020)](https://arxiv.org/abs/2006.06618) made private mean and
  covariance estimation practical,
  [Hopkins, Kamath, Majid, and Narayanan (2023)](https://arxiv.org/abs/2212.05015)
  gave polynomial-time Gaussian estimators that are private and robust at once
  with nearly optimal trade-offs, and
  [Asi, Ullman, and Zakynthinou (2023)](https://arxiv.org/abs/2302.01855) proved
  the two problems nearly equivalent.
- **Streaming quantiles.** [Karnin, Lang, and Liberty (2016)](https://arxiv.org/abs/1603.05346)
  settled the space for additive-error comparison-based sketches,
  [Cormode and colleagues (2021)](https://arxiv.org/abs/2004.01668) gave
  relative-error sketches within $O(\sqrt{\log(\epsilon n)})$ of optimal, and
  [Gupta, Singhal, and Wu (2024)](https://arxiv.org/abs/2404.03847) showed that
  leaving the comparison model beats the comparison lower bound.

## Open problems at a finer grain

**The sharp constant between one dimension and very high dimension.** Lee and
Valiant's high-dimensional result attains the optimal sub-Gaussian sample
complexity to within a factor $1 + o(1)$ when the effective dimension
$d_{\text{eff}} = \operatorname{tr}(\Sigma)/\lambda_{\max}(\Sigma)$ grows faster
than $\log^2(1/\delta)$, and
[their paper](https://doi.org/10.4230/LIPIcs.ITCS.2022.98) states the general
problem as open. As of 2026, the sharp constant outside that regime,
between one dimension and very high dimension, is not settled, and neither is
whether an efficient estimator attains it. The difficulty is that the optimal
rate has two terms, $\sqrt{\operatorname{tr}(\Sigma)/n}$ and
$\sqrt{2\lambda_{\max}\ln(1/\delta)/n}$, and when they are comparable the
known techniques control one sharply and the other only up to a constant.

**The last logarithm for Gaussian robust means.** In the total-variation
contamination model, efficient algorithms achieve
$O(\epsilon\sqrt{\log(1/\epsilon)})$ and the information-theoretic rate is
$\Theta(\epsilon)$. In Huber's additive model the gap is closed, so the question
is specific to adversaries that can remove inliers. Statistical query lower
bounds say the gap cannot be closed by that class of algorithm. Whether some
polynomial-time algorithm outside the class closes it, or whether a reduction
from an average-case hard problem proves it cannot be closed, is open. A result
either way would be a template for other statistical-computational gaps.

**Relative-error quantiles.** A sketch that answers every rank query within a
factor $1 \pm \epsilon$ of the true rank uses $O(\epsilon^{-1}\log^{1.5}
(\epsilon n))$ items, within $O(\sqrt{\log(\epsilon n)})$ of the lower bound.
Removing that factor, or proving it necessary for comparison-based sketches,
is open, and the Gupta-Singhal-Wu result suggests asking the same question
outside the comparison model.

**One estimator for robustness, privacy, and heavy tails together.** For
Gaussian data, Hopkins, Kamath, Majid, and Narayanan give polynomial-time
estimators that are private and robust at once with nearly optimal trade-offs.
For heavy-tailed data with only a finite second moment and an unknown
covariance, an efficient estimator that is simultaneously private, robust to an
$\epsilon$ fraction of corruption, and sub-Gaussian, with matching lower bounds
on all three costs, is not available in general. The obstacle is that each
guarantee is proved with a different stability argument, and outside the
Gaussian case the arguments do not compose without losing factors.

## Further reading

- Lugosi and Mendelson, [Mean estimation and regression under heavy-tailed distributions: a survey](https://arxiv.org/abs/1906.04280)
  (2019). The reference for median-of-means, tournaments, and the multivariate
  sub-Gaussian rate.
- Devroye, Lerasle, Lugosi, and Oliveira, [Sub-Gaussian mean estimators](https://arxiv.org/abs/1509.05845)
  (2016). What is possible and impossible for single-level and multiple-level
  guarantees, with the impossibility proofs in full.
- Diakonikolas and Kane, [Recent advances in algorithmic high-dimensional robust statistics](https://arxiv.org/abs/1911.05911)
  (2019). The filter algorithm, the spectral certificate, and the lower bounds,
  written as a tutorial.
- Asi, Ullman, and Zakynthinou, [From robustness to privacy and back](https://arxiv.org/abs/2302.01855)
  (2023). The transformations between robust and private estimators and the
  resulting near-equivalence of their optimal rates.
- Cormode, Karnin, Liberty, Thaler, and Veselý, [Relative error streaming quantiles](https://arxiv.org/abs/2004.01668)
  (2021). The relative-error sketch and the remaining gap to the lower bound.
- Yin, Chen, Ramchandran, and Bartlett, [Byzantine-robust distributed learning](https://arxiv.org/abs/1803.01498)
  (2018). Coordinate-wise median and trimmed mean as gradient aggregators, with
  statistical rates.
