---
tier: research
minutes: 22
sources:
  - title: "Ross (2011), Fundamentals of Stein's method"
    url: "https://arxiv.org/abs/1109.1880"
  - title: "Arratia, Goldstein, and Gordon (1989), Two moments suffice for Poisson approximations: the Chen-Stein method"
    url: "https://doi.org/10.1214/aop/1176991491"
  - title: "Chen (1975), Poisson approximation for dependent trials"
    url: "https://projecteuclid.org/journals/annals-of-probability/volume-3/issue-3/Poisson-Approximation-for-Dependent-Trials/10.1214/aop/1176996359.full"
  - title: "Hyvärinen (2005), Estimation of non-normalized statistical models by score matching"
    url: "https://jmlr.org/papers/v6/hyvarinen05a.html"
  - title: "Koehler, Heckett, and Risteski (2022), Statistical efficiency of score matching: the view from isoperimetry"
    url: "https://arxiv.org/abs/2210.00726"
  - title: "Chen, Chewi, Li, Li, Salim, and Zhang (2022), Sampling is as easy as learning the score"
    url: "https://arxiv.org/abs/2209.11215"
  - title: "Oko, Akiyama, and Suzuki (2023), Diffusion models are minimax optimal distribution estimators"
    url: "https://arxiv.org/abs/2303.01861"
  - title: "Maddison, Tarlow, and Minka (2014), A* sampling"
    url: "https://arxiv.org/abs/1411.0030"
  - title: "Sly and Sun (2012), The computational hardness of counting in two-spin models on d-regular graphs"
    url: "https://arxiv.org/abs/1203.2602"
  - title: "Clauset, Shalizi, and Newman (2009), Power-law distributions in empirical data"
    url: "https://arxiv.org/abs/0706.1062"
  - title: "Barbour and Brown (1992), Stein's method and point process approximation (Stochastic Processes and their Applications)"
    url: "https://doi.org/10.1016/0304-4149(92)90073-y"
  - title: "Brown and Xia (2001), Stein's method and birth-death processes (Annals of Probability)"
    url: "https://doi.org/10.1214/aop/1015345606"
  - title: "Zhai (2018), A high-dimensional CLT in W2 distance with near optimal convergence rate"
    url: "https://arxiv.org/abs/1602.05565"
  - title: "Fang and Koike (2021), High-dimensional central limit theorems by Stein's method"
    url: "https://arxiv.org/abs/2001.10917"
  - title: "Boucheron and Thomas (2015), Tail index estimation, concentration and adaptivity"
    url: "https://arxiv.org/abs/1503.05077"
---

The core tier mapped where the standard families stop: heavy tails,
mixtures, simulators, and energy-based models. This page goes one level
down. It works one proof technique in full, the Stein-Chen method, because
it is the tool that turns "the Poisson is a good approximation" into a
theorem with a constant. It then works three machine learning constructions
through as mathematics rather than analogy, gives the literature as a map of
who established what, and states the open problems precisely enough to
start on.

## The Stein-Chen method, worked through

The binomial-to-Poisson limit in the undergraduate tier says nothing about
how large the error is at a finite $n$. Stein's method answers that
question, and its logic transfers to normal, gamma, and many other targets.

**Step 1: a characterising operator.** A non-negative integer random
variable $W$ is Poisson($\lambda$) if and only if

$$\mathbb{E}\left[\lambda\,g(W + 1) - W\,g(W)\right] = 0 \qquad \text{for every bounded } g$$

The forward direction is a one-line index shift in the Poisson sum,
$\mathbb{E}[Wg(W)] = \sum_k k\,g(k)e^{-\lambda}\lambda^k/k! = \lambda\,\mathbb{E}[g(W+1)]$.

**Step 2: the Stein equation.** For a set $A$ of integers, solve

$$\lambda\,g_A(j + 1) - j\,g_A(j) = \mathbf{1}\{j \in A\} - \mathrm{Po}_\lambda(A), \qquad j \ge 0$$

recursively for $g_A$. Substituting $j = W$ and taking expectations turns the
approximation error into a Stein expectation:

$$P(W \in A) - \mathrm{Po}_\lambda(A) = \mathbb{E}\left[\lambda\,g_A(W+1) - W\,g_A(W)\right]$$

The value $g_A(0)$ never enters, since the equation at $j = 0$ involves only
$g_A(1)$, so fix it arbitrarily. The analytic input is a bound on the
solution's increments, due to Barbour and Eagleson:
$\sup_A \sup_{j \ge 1} |g_A(j+1) - g_A(j)| \le (1 - e^{-\lambda})/\lambda$.
Ross's survey sketches the proof (Lemma 4.4) and refers to Barbour, Holst,
and Janson's monograph *Poisson Approximation* for the details.

**Step 3: the coupling.** Let $W = \sum_i I_i$ with independent
$I_i \sim \text{Bernoulli}(p_i)$ and $\lambda = \sum_i p_i$. Write
$W_i = W - I_i$, which is independent of $I_i$. Then
$\mathbb{E}[I_i\,g(W)] = p_i\,\mathbb{E}[g(W_i + 1)]$, so

$$\mathbb{E}[\lambda\,g(W+1) - W\,g(W)] = \sum_i p_i\,\mathbb{E}\left[g(W + 1) - g(W_i + 1)\right]$$

The two arguments differ by $I_i$, so the bracket is zero unless $I_i = 1$,
which has probability $p_i$ independently of $W_i$. Each term is at most
$p_i^2$ times the bound on the differences of $g$:

$$\sup_A \left|P(W \in A) - \mathrm{Po}_\lambda(A)\right| \le \frac{1 - e^{-\lambda}}{\lambda}\sum_i p_i^2$$

For the binomial this is $(1 - e^{-np})\,p$. At $n = 200$, $p = 0.02$, the
bound is 0.0196 and the true total variation distance is 0.0051, so the
bound is within a factor of four and has the right order in $p$.

**Step 4: dependence.** The method's power is that Step 3 survives
dependence. Suppose each $I_\alpha$ has a neighbourhood $B_\alpha \ni \alpha$
such that $I_\alpha$ is independent of $\{I_\beta : \beta \notin B_\alpha\}$.
Repeating the calculation with $W_\alpha = \sum_{\beta \notin B_\alpha} I_\beta$
in place of $W_i$ gives, with $p_\alpha = \mathbb{E}[I_\alpha]$,

$$\sup_A \left|P(W \in A) - \mathrm{Po}_\lambda(A)\right| \le \frac{1 - e^{-\lambda}}{\lambda}\,(b_1 + b_2), \qquad b_1 = \sum_\alpha\sum_{\beta \in B_\alpha} p_\alpha p_\beta, \quad b_2 = \sum_\alpha\sum_{\beta \in B_\alpha \setminus \{\alpha\}}\mathbb{E}[I_\alpha I_\beta]$$

This is the Arratia-Goldstein-Gordon theorem with its third term zero.

**A worked instance: shared birthdays.** Among 23 people, let $I_\alpha$
indicate that pair $\alpha$ shares a birthday, with 365 equally likely days.
There are 253 pairs, each with $p = 1/365$, so $\lambda = 0.6932$. A pair is
independent of every pair disjoint from it, so $B_\alpha$ holds $\alpha$ and
the $2 \times 21 = 42$ pairs sharing one person, and two such overlapping
pairs are in fact independent, so $\mathbb{E}[I_\alpha I_\beta] = p^2$. This
gives $b_1 = 253 \times 43/365^2 = 0.0817$ and
$b_2 = 253 \times 42/365^2 = 0.0798$, and the bound is 0.116. The bound
holds for every set $A$ at once. For the single event $\{W = 0\}$, the truth
is $P(W = 0) = 0.4927$ against $e^{-\lambda} = 0.5000$, an error of 0.0073,
so for this one event the bound is valid and loose. It tends to zero when the number of days grows
with $\lambda$ fixed, which is the regime the theorem is built for, and its
real value is that it required no knowledge of the joint law beyond first
and second moments on neighbourhoods.

## Three machine learning constructions, as mathematics

**The Gumbel-max trick is an exponential race.** Let $G_1, \dots, G_K$ be
independent standard Gumbel, $P(G \le g) = \exp(-e^{-g})$. Define
$E_k = \exp\{-(\eta_k + G_k)\}$. Then

$$P(E_k > t) = P\left(G_k < -\log t - \eta_k\right) = \exp\{-t\,e^{\eta_k}\}$$

so $E_k$ is exponential with rate $e^{\eta_k}$. The index maximising
$\eta_k + G_k$ is the index minimising $E_k$, and the minimum of independent
exponentials falls on index $k$ with probability equal to its share of the
total rate. Hence

$$P\left(\operatorname*{arg\,max}_k(\eta_k + G_k) = k\right) = \frac{e^{\eta_k}}{\sum_j e^{\eta_j}}$$

the softmax. The trick is a theorem about the exponential distribution of
this chapter and the minimum of exponentials from [several variables at
once](/book/10-several-variables-at-once). Maddison, Tarlow, and Minka
extend it to continuous spaces as A* sampling, and the Gumbel-softmax
relaxation replaces the argmax with a tempered softmax to get gradients.

**Cross-entropy training is moment matching.** The categorical distribution
with one-hot $T(y) = e_y$ has $A(\eta) = \log\sum_j e^{\eta_j}$. The loss
$-\log p_\eta(y) = A(\eta) - \eta_y$ has gradient $\nabla A(\eta) - e_y =
\operatorname{softmax}(\eta) - e_y$, the postgraduate tier's
$\nabla A = \mathbb{E}[T]$ identity at work. At a stationary point of the
average loss, predicted class frequencies equal observed ones. The Hessian
$\operatorname{diag}(p) - pp^\top$ is singular in the direction
$(1, \dots, 1)$, because adding a constant to every logit leaves the
distribution unchanged: the softmax parameterisation is not minimal, which
is why the logits of a trained network are identified only up to a shift.

**Score matching removes the normaliser, and Tweedie's formula connects it
to denoising.** For a model $q_\theta$ on $\mathbb{R}$ with score
$s_\theta(x) = \frac{d}{dx}\log q_\theta(x)$, the normalising constant
disappears because it does not depend on $x$. Hyvärinen's objective is

$$J(\theta) = \tfrac12\,\mathbb{E}_p\left[\left(s_\theta(X) - (\log p)'(X)\right)^2\right] = \mathbb{E}_p\left[\tfrac12 s_\theta(X)^2 + s_\theta'(X)\right] + \text{const}$$

where the second form comes from integrating the cross term by parts,
$\int s_\theta\,p' = -\int s_\theta'\,p$, valid when $s_\theta\,p \to 0$ in
both tails. Fitting $N(\mu, 1/\tau)$ gives $s = -\tau(x - \mu)$ and
$s' = -\tau$, and minimising the empirical
$\frac1n\sum[\tfrac12\tau^2(x_i - \mu)^2 - \tau]$ returns $\hat\mu = \bar x$
and $1/\hat\tau = n^{-1}\sum(x_i - \bar x)^2$, the maximum likelihood
estimates. Diffusion models learn a score at every noise level. If
$X_t = aX_0 + \sigma_tZ$ with $Z \sim N(0, 1)$ independent of $X_0$, then
differentiating $p_t(x) = \int \sigma_t^{-1}\phi((x - ax_0)/\sigma_t)\,p_0(x_0)\,dx_0$
under the integral gives **Tweedie's formula**:

$$\mathbb{E}[aX_0 \mid X_t = x] = x + \sigma_t^2\,\frac{d}{dx}\log p_t(x)$$

A network trained to denoise is therefore a network trained to estimate a
score. The forward chain
$X_t = \sqrt{1 - \beta_t}\,X_{t-1} + \sqrt{\beta_t}\,Z_t$ has
$X_t \mid X_0 \sim N(\sqrt{\bar\alpha_t}X_0, 1 - \bar\alpha_t)$ with
$\bar\alpha_t = \prod_{u \le t}(1 - \beta_u)$, by induction on sums of
independent normals: the variance recursion is
$(1 - \beta_t)(1 - \bar\alpha_{t-1}) + \beta_t = 1 - \bar\alpha_t$.

## A map of the literature

Each line of work below established something specific. The list moves
from classical probability to the questions machine learning raised.

- **Poisson approximation.** Chen (1975) adapted Stein's normal-approximation
  idea to Poisson targets for dependent trials. Arratia, Goldstein, and
  Gordon (1989) packaged it into the three-term local-dependence bound used
  in the preceding section, which made the method routine in combinatorics,
  sequence analysis, and extreme values. Ross (2011) is the modern survey,
  covering normal, Poisson, and exponential targets with size-bias and
  exchangeable-pair couplings.
- **Exponential families and duality.** Diaconis and Ylvisaker (1979)
  characterised conjugate priors by linear posterior means. Brown's 1986
  monograph fixed the convex-analytic foundations: steepness, existence of
  the maximum likelihood estimator, and the Legendre duality between
  natural and mean parameters.
- **Unnormalised models.** Hyvärinen (2005) introduced score matching.
  Koehler, Heckett, and Risteski (2022) showed that its statistical
  efficiency relative to maximum likelihood is governed by isoperimetric
  constants of the target, the same constants that govern Langevin mixing:
  efficient for well-connected targets and badly inefficient for
  multimodal ones.
- **Hardness of the normaliser.** Sly and Sun (2012) proved that, for
  antiferromagnetic two-spin models on $d$-regular graphs in the
  non-uniqueness regime, approximating the partition function is NP-hard,
  so no fully polynomial randomised approximation scheme exists unless NP
  equals RP. For an exponential family on a large discrete space, computing
  $A(\eta)$ is therefore not merely expensive: under that complexity
  assumption it is intractable in the worst case.
- **Diffusion theory.** Chen and coauthors (2022) showed that, given an
  $L^2$-accurate score at each noise level, a Lipschitz score, and a target
  with finite second moment, the diffusion sampler's output is close to the
  target in total variation with only polynomial dependence on dimension
  and no log-concavity assumption. Oko, Akiyama, and Suzuki
  (2023) showed that exact minimisers of the empirical score matching loss
  attain the minimax rate, up to logarithmic factors, for density
  estimation over Besov classes, and
  adapt to data near low-dimensional sets.
- **Heavy tails.** Boucheron and Thomas (2015) built an adaptive Hill
  estimator of the tail index that meets a known minimax lower bound. Its
  proofs use Rényi's representation of exponential order statistics, which
  is this chapter's exponential distribution applied to $\log X$: for an
  exact Pareto tail $P(X > x) = x^{-\alpha}$ on $x \ge 1$, $\log X$ is
  Exponential($\alpha$).

## Open problems, stated precisely

**When is score matching as efficient as maximum likelihood, for models
people train?** Koehler, Heckett, and Risteski bound the asymptotic
variance of the score matching estimator in terms of the Poincaré and
log-Sobolev constants of the target and show that the gap to maximum
likelihood can be exponential in the separation of modes. Open: for a
specified class of energy-based or diffusion models on high-dimensional,
multimodal data, find estimators that avoid computing $A(\eta)$ and lose at
most a polynomial factor in efficiency, or prove a matching lower bound
that holds for every estimator using only score evaluations. Annealing
across noise levels, as diffusion models do, is the leading candidate, and
no general efficiency theorem for it exists as of 2026.

**Rates for the estimator that is actually computed.** Oko, Akiyama, and
Suzuki show that minimising the empirical score matching loss over a
suitable class of networks gives a sampler whose output is within the
minimax rate $n^{-s/(2s + d)}$ of a smoothness-$s$ Besov density in total
variation, and they extend the analysis to data concentrated near a
low-dimensional set. Their estimator is an exact empirical risk minimiser.
Networks in practice are trained by stochastic gradient descent, stopped
early, and far from any exact minimiser. Open: prove that a
gradient-trained score network of realistic size attains a rate of the
same order, or exhibit a data class where the optimisation path provably
falls short of it. Combined with the reduction of Chen and coauthors, which
turns score error into sampling error, such a result would give an
end-to-end guarantee for diffusion models as they are built.

**Separating a power law from its imitators with a guarantee.** For
tails that are second-order regularly varying, the Hall class, the Hill
estimator with an adaptively chosen number $k$ of upper order statistics is
rate-optimal.
Clauset, Shalizi, and Newman's practical question is different: given a
sample, decide between a power-law tail and a log-normal body-and-tail. A
log-normal is not regularly varying, yet over any finite range it can be
approximated by a power law with slowly drifting exponent. Open: formulate
this as a composite testing problem with a separation that shrinks with
$n$, and find the minimax separation rate. Without that, every published
"power law" is a model-selection judgement rather than a test with known
error rates.

**The right Stein factors for Poisson processes.** For approximating a
point process by a Poisson process, total variation is too strong a
metric: the Stein factors that play the role of $(1 - e^{-\lambda})/\lambda$
do not shrink as the mean measure grows. Barbour and Brown (1992) introduced
a weaker Wasserstein-type metric, $d_2$, in which they do shrink, up to a
logarithmic factor, and Brown and Xia (2001) sharpened those factors with a
birth-death process argument. Open: the optimal $d_2$ Stein factors for
general mean measures, and whether the logarithm can be removed without
extra conditions on the process.

**Dimension dependence in multivariate normal approximation.** For sums of
$n$ i.i.d. vectors in $\mathbb{R}^d$ with norm at most $\beta$, Zhai (2018)
proved a rate of order $\sqrt d\,\beta\log n/\sqrt n$ in quadratic
Wasserstein distance, within $\log n$ of optimal. Fang and Koike (2021) used
Stein's method to get bounds on hyperrectangles that vanish even when $d$ is
much larger than $n$, and optimal up to $\log n$ for isotropic log-concave
summands. Open: the optimal dependence on $d$ and $n$ jointly for locally
dependent summands, and for summands without log-concavity, where the known
Stein-method bounds are not known to be sharp.

## Further reading

- [Ross, Fundamentals of Stein's method](https://arxiv.org/abs/1109.1880).
  The survey to start with: Poisson, normal, and exponential approximation,
  with every coupling this page used and the bounds on Stein solutions.
- [Arratia, Goldstein, and Gordon, Two moments suffice for Poisson approximations](https://doi.org/10.1214/aop/1176991491).
  The local-dependence theorem and a catalogue of worked applications,
  including the birthday and sequence-matching problems.
- [Hyvärinen, Estimation of non-normalized statistical models by score matching](https://jmlr.org/papers/v6/hyvarinen05a.html).
  The integration-by-parts identity that removes the normaliser, with
  consistency conditions.
- [Koehler, Heckett, and Risteski, Statistical efficiency of score matching](https://arxiv.org/abs/2210.00726).
  Where score matching loses to maximum likelihood, and by how much.
- [Chen and coauthors, Sampling is as easy as learning the score](https://arxiv.org/abs/2209.11215).
  The reduction from diffusion sampling error to score estimation error.
- [Maddison, Tarlow, and Minka, A* sampling](https://arxiv.org/abs/1411.0030).
  The Gumbel-max trick generalised to continuous spaces through the
  exponential-race view.
