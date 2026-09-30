---
tier: postgrad
minutes: 27
sources:
  - title: "Rafailov, Sharma, Mitchell, Ermon, Manning, and Finn (2023), Direct preference optimization: your language model is secretly a reward model"
    url: "https://arxiv.org/abs/2305.18290"
  - title: "Azar and colleagues (2023), A general theoretical paradigm to understand learning from human preferences"
    url: "https://arxiv.org/abs/2310.12036"
  - title: "Ahmadian and colleagues (2024), Back to basics: revisiting REINFORCE style optimization for learning from human feedback in LLMs"
    url: "https://arxiv.org/abs/2402.14740"
  - title: "Davis and Recht (2025), What is the objective of reasoning with reinforcement learning?"
    url: "https://arxiv.org/abs/2510.13651"
  - title: "Liu and colleagues (2025), Understanding R1-Zero-like training: a critical perspective"
    url: "https://arxiv.org/abs/2503.20783"
  - title: "Leviathan, Kalman, and Matias (2022), Fast inference from transformers via speculative decoding"
    url: "https://arxiv.org/abs/2211.17192"
  - title: "Mohri and Hashimoto (2024), Language models with conformal factuality guarantees"
    url: "https://arxiv.org/abs/2402.10978"
  - title: "Fernandez, Chaffin, Tit, Chappelier, and Furon (2023), Three bricks to consolidate watermarks for large language models"
    url: "https://arxiv.org/abs/2308.00113"
---

The core tier stated each transplant as a claim with its key step. This page
proves the claims, and for each one gives the counterexample that shows
which hypothesis the proof needed: an MLE that does not exist, a preference
dataset that makes the KL penalty inert, a baseline that biases the gradient,
a sampling shortcut that looks exact and is not, a coverage guarantee that
can be met by saying nothing, and a normal approximation that understates a
false-positive rate by a factor of four.

## The softmax family: curvature, identifiability, and existence

Write $A(z) = \log\sum_v e^{z_v}$ and $q = \operatorname{softmax}(z)$. The core
tier used $\nabla A = q$. Differentiating once more,

$$\nabla^2 A(z) = \operatorname{diag}(q) - qq^\top$$

**Lemma 1.** $\nabla^2A(z)$ is positive semi-definite with null space
spanned by $\mathbf 1$. *Proof.* For $u \in \mathbb{R}^V$,
$u^\top(\operatorname{diag}(q) - qq^\top)u = \sum_v q_vu_v^2 - (\sum_v q_vu_v)^2 = \operatorname{Var}_q(u_Y)$,
the variance of $u_Y$ when $Y \sim q$. That is non-negative, and since every
$q_v > 0$ it vanishes only when $u$ is constant. $\square$

Three consequences follow.

- **The loss is convex in the logits.** $\ell(z) = -z_y + A(z)$ has Hessian
  $\nabla^2A$, so it is convex. In a network, the logits are a non-convex
  function of the weights, which is where the non-convexity of training
  comes from.
- **The logits are not identified.** $z$ and $z + c\mathbf 1$ give the same
  distribution, so the Fisher information $\nabla^2A$ has rank $V - 1$. Any
  statement about "the" logits needs a constraint, such as $\sum_v z_v = 0$.
  On that subspace $A$ is strictly convex, and the MLE is unique when it
  exists.
- **The MLE need not exist.** For a canonical exponential family, the MLE
  exists exactly when the average sufficient statistic lies in the interior of
  the convex hull of its support. Here the average one-hot vector is the
  vector of empirical frequencies, and the interior of the simplex requires
  every count to be positive. If $n_w = 0$, the likelihood increases towards
  its supremum as $z_w \to -\infty$, and no finite $z$ attains it.

With features, the last point becomes the separation phenomenon of logistic
regression. If some direction in the network's representation perfectly
separates a memorised continuation from every alternative, the likelihood
approaches its supremum only at infinity, and the logits grow without bound during
training. Label smoothing replaces the one-hot target by
$(1-\epsilon)\mathbf 1_y + \epsilon/V$. That puts the target average in the
interior and restores a finite maximiser. Weight decay does the same job
through a penalty.

## From KL-regularised reward maximisation to the DPO loss

**Lemma 2 (Gibbs variational principle).** For a reward $r(y)$, a reference
distribution $\pi_{\mathrm{ref}}$, and $\beta > 0$, the maximiser of
$\mathbb{E}_\pi[r(Y)] - \beta\,\mathrm{KL}(\pi\,\Vert\,\pi_{\mathrm{ref}})$ over
all distributions $\pi$ is

$$\pi^*(y) = \frac{\pi_{\mathrm{ref}}(y)\,e^{r(y)/\beta}}{Z}, \qquad Z = \sum_y\pi_{\mathrm{ref}}(y)e^{r(y)/\beta}$$

*Proof.* Collect the terms under one expectation:

$$\mathbb{E}_\pi[r] - \beta\,\mathbb{E}_\pi\Big[\log\frac{\pi}{\pi_{\mathrm{ref}}}\Big] = \beta\,\mathbb{E}_\pi\Big[\log\frac{\pi_{\mathrm{ref}}e^{r/\beta}}{\pi}\Big] = \beta\log Z - \beta\,\mathrm{KL}(\pi\,\Vert\,\pi^*)$$

The first term does not involve $\pi$, and the second is maximised, at 0, by
$\pi = \pi^*$ by Gibbs' inequality. $\square$

Apply this for each prompt $x$ and solve for the reward:
$r(x, y) = \beta\log\{\pi^*(y\mid x)/\pi_{\mathrm{ref}}(y\mid x)\} + \beta\log Z(x)$.
Substitute into the Bradley-Terry likelihood. The $\beta\log Z(x)$ terms cancel
in the difference for any pair sharing a prompt. Replacing $\pi^*$ by a
parametric $\pi_\theta$ and writing $h_\theta(y) = \log\{\pi_\theta(y\mid x)/\pi_{\mathrm{ref}}(y\mid x)\}$
gives the DPO loss over preferred and rejected responses $(y_w, y_l)$:

$$\mathcal L_{\mathrm{DPO}}(\theta) = -\mathbb{E}\big[\log\sigma\big(\beta h_\theta(y_w) - \beta h_\theta(y_l)\big)\big]$$

This is the Bradley-Terry negative log-likelihood with the reward
difference written through the policy. If the Bradley-Terry model holds and
the policy class contains $\pi^*$, the population minimiser recovers the same
policy as fitting a reward model and then solving the regularised problem.

The derivation assumes the reward difference is finite, and Bradley-Terry
maximum likelihood can fail to deliver that. The classical condition, due to
Zermelo and to Ford, is that the Bradley-Terry MLE exists, and is unique up to
a common shift, if and only if the comparison graph is strongly connected.
For every split of the items into two non-empty groups, some item in each
group must beat some item in the other. An undefeated item breaks this, and
its fitted strength is $+\infty$.

The counterexample follows directly. Take one prompt, two responses, and
annotators who always prefer $y_w$. Then
$\mathcal L_{\mathrm{DPO}} = -\log\sigma(\beta\{h_\theta(y_w) - h_\theta(y_l)\})$,
whose infimum 0 is approached only as $h_\theta(y_w) - h_\theta(y_l) \to \infty$.
Gradient descent drives $\pi_\theta(y_l)/\pi_{\mathrm{ref}}(y_l) \to 0$
whatever the value of $\beta$. In the two-stage procedure, $\beta$ would keep
$\pi^*$ close to $\pi_{\mathrm{ref}}$ for any finite reward. Here the fitted
reward difference is infinite, so the KL penalty has no effect. Azar and
coauthors identify this as a source of overfitting in DPO when preferences
are close to deterministic. Their IPO objective replaces the logit map of the
preference probability with the identity, which keeps the objective bounded.
Its empirical loss regresses $h_\theta(y_w) - h_\theta(y_l)$ onto a fixed
target set by the regularisation strength, instead of pushing it to infinity.

## Baselines, groups, and importance weights in policy gradients

Let $g(y) = \nabla_\theta\log\pi_\theta(y)$ and $J(\theta) = \mathbb{E}_{\pi_\theta}[R(Y)]$
over a finite output set.

**Lemma 3 (score identity).** $\mathbb{E}_{\pi_\theta}[g(Y)] = 0$ and
$\nabla J = \mathbb{E}[R(Y)g(Y)]$. *Proof.*
$\sum_y\pi_\theta(y)\nabla\log\pi_\theta(y) = \nabla\sum_y\pi_\theta(y) = \nabla 1 = 0$.
The second identity is the same computation with $R$ inside the sum. $\square$
For infinite output spaces the exchange of $\nabla$ and $\sum$ needs a
domination condition. A finite vocabulary and bounded length make it
automatic.

**Lemma 4 (optimal constant baseline).** Among estimators $(R(Y) - b)g(Y)$,
all unbiased, the trace of the covariance is minimised at
$b^* = \mathbb{E}[R\lVert g\rVert^2]/\mathbb{E}[\lVert g\rVert^2]$. *Proof.* The
trace of the covariance is $\mathbb{E}[(R-b)^2\lVert g\rVert^2] - \lVert\nabla J\rVert^2$,
a quadratic in $b$. Set its derivative $-2\mathbb{E}[(R-b)\lVert g\rVert^2]$ to 0. $\square$
The mean reward is the optimum only when $R$ and $\lVert g\rVert^2$ are
uncorrelated.

**Lemma 5 (the group mean includes its own sample).** Draw $Y_1, \dots, Y_G$
i.i.d. from $\pi_\theta$ and let $\bar R$ be their mean reward. Then
$\mathbb{E}[(R_i - \bar R)g_i] = (1 - 1/G)\nabla J$. *Proof.* Expand
$\bar R = G^{-1}R_i + G^{-1}\sum_{j\ne i}R_j$. The first part contributes
$G^{-1}\mathbb{E}[R_ig_i] = G^{-1}\nabla J$. For $j \ne i$, independence and
Lemma 3 give $\mathbb{E}[R_jg_i] = \mathbb{E}[R_j]\,\mathbb{E}[g_i] = 0$. $\square$

The group-mean baseline shrinks the gradient by $1 - 1/G$ and does not
change its direction, so for a fixed $G$ it acts as a rescaled step size. The
factor appears even with a single gradient step per group, because the
baseline depends on the sampled $y_i$ itself. The standard argument that a
baseline leaves the gradient unbiased covers only baselines that do not
depend on the sample.
The leave-one-out baseline $\bar R_{-i}$ is exactly unbiased, and
$R_i - \bar R_{-i} = \frac{G}{G-1}(R_i - \bar R)$, so the two differ only by a
constant factor. The leave-one-out baseline goes back to Kool, van Hoof, and
Welling (2019), and Ahmadian and coauthors revive it for language model
fine-tuning. A Monte Carlo check with $G = 4$ and a
three-output softmax policy, 400,000 groups, matches $\nabla J$ to within 0.0002
in every coordinate after dividing the group-mean estimate by $1 - 1/G$.

Dividing by the group's standard deviation, as GRPO does, is subtler. With
binary rewards, the case of a verifier that marks answers right or wrong, it
is still a rescaled gradient within each prompt. Let $f(R_1, \dots, R_G)$ be
any advantage for sample 1, and let $h(r) = \mathbb{E}[f \mid R_1 = r]$. Then
$\mathbb{E}[f\,g_1] = \sum_y\pi_\theta(y)h(r(y))\nabla\log\pi_\theta(y) = (h(1) - h(0))\nabla p$,
where $p$ is the success probability, and $\nabla J = \nabla p$. The factor
$h(1) - h(0)$ depends on $p$, so within a prompt the update is ascent on a
transformed objective. Davis and Recht identify it as the arcsine of
$\sqrt p$. An exact enumeration with $G = 4$ and a three-output policy gives
the same ratio, 1.630, in every coordinate. With non-binary rewards the
ratio differs across coordinates (1.98, 2.28, and 1.49 in the same example),
so the direction changes. The bias with binary rewards is across prompts. A
prompt on which the policy almost always succeeds or almost always fails has
a small spread, and its gradient is inflated. Liu and coauthors identify this
question-level reweighting, together with a length-normalisation effect, as
optimisation biases and remove both. The group construction also has a blind spot. With
binary rewards, a group in which all $G$ rewards are equal gives zero
advantage to every member. At success probability 0.05 and $G = 8$, that
happens with probability $0.95^8 = 0.66$, so two thirds of groups on a hard
prompt carry no gradient.

**Importance weights.** Reusing samples from an older policy $q$ to estimate
an expectation under $p$ uses weights $w = p/q$, with $\mathbb{E}_q[w] = 1$ and
$\mathbb{E}_q[w^2] = 1 + \chi^2(p\,\Vert\,q)$, where
$\chi^2(p\,\Vert\,q) = \sum_y p(y)^2/q(y) - 1$. For per-token distributions
$p = (0.5, 0.3, 0.2)$ and $q = (0.2, 0.5, 0.3)$, $\chi^2 = 0.563$. Over 20
tokens with independent ratios, the sequence weight has variance
$1.563^{20} - 1 \approx 7{,}600$. This is why practical methods use per-token
ratios and clip them. Clipping trades a variance that grows exponentially in
sequence length for a bias that the derivation above does not control.

## Speculative decoding: the proof and the acceptance rate

Let $p$ be the target distribution and $q$ the draft's, over a finite
vocabulary. Draw $X \sim q$, accept with probability $\min\{1, p(X)/q(X)\}$,
and on rejection draw from $r(x) = (p(x) - q(x))^+/\sum_{x'}(p(x') - q(x'))^+$.

**Theorem.** The output has distribution $p$, and the acceptance probability
is $1 - d_{TV}(p, q)$. *Proof.* The acceptance probability is
$a = \sum_x q(x)\min\{1, p(x)/q(x)\} = \sum_x\min\{p(x), q(x)\}$. Since
$\sum_x(p - q)^+ = \sum_x(p - \min\{p, q\}) = 1 - a$, and this also equals
$d_{TV}(p, q)$, the output probability of $x$ is

$$\min\{p(x), q(x)\} + (1 - a)\,\frac{(p(x) - q(x))^+}{1 - a} = \min\{p(x), q(x)\} + (p(x) - q(x))^+ = p(x)$$

$\square$ When $p = q$ the residual is undefined, but then $a = 1$ and it is
never used.

For $p = (0.5, 0.3, 0.2)$ and $q = (0.2, 0.5, 0.3)$ over three tokens,
$\min\{p, q\} = (0.2, 0.3, 0.2)$, so $a = 0.7$ and $d_{TV} = 0.3$. The residual
is $(0.3, 0, 0)/0.3$, all mass on the first token, and the output is
$(0.2 + 0.3, 0.3, 0.2) = p$.

The residual step is the whole trick. A plausible-looking shortcut, which on
rejection draws again from $q$ and repeats until something is accepted,
outputs $\min\{p, q\}/a = (0.286, 0.429, 0.286)$. The draft's favourite token
is over-represented, and the error is invisible without checking the
algebra.

With $\gamma$ draft tokens per step, verification applies the theorem
position by position, conditional on the accepted prefix. At the first
rejection it resamples from the residual and discards the rest. If every
draft is accepted, the target contributes one extra token. If acceptances are
independent with rate $a$, the expected number of tokens per target call is
$\sum_{k=0}^{\gamma}a^k = (1 - a^{\gamma+1})/(1 - a)$. At $a = 0.7$ this is 2.19
for $\gamma = 2$, 2.77 for $\gamma = 4$, and 3.20 for $\gamma = 8$. The draft
cost grows linearly in $\gamma$ and the gain saturates at $1/(1-a) = 3.33$, so
the best $\gamma$ is small. The identity holds for whatever $p$ you mean to
sample from. To sample at temperature $\tau$, both the ratio and the residual
must use the target's tempered distribution.

## Conformal filtering of generated claims

Mohri and Hashimoto split a generated answer into claims $c_1, \dots, c_k$,
each with a confidence score $s(c_j)$, and keep only claims scoring above a
threshold. The construction is split conformal prediction applied to a
threshold, and the proof is short enough to give in full.

Let $F_\tau(x) = \{c_j : s(c_j) > \tau\}$. It shrinks as $\tau$ grows, and it
is "acceptable" when every retained claim is true. For calibration example
$i$, let $S_i$ be the largest score among its false claims, or $-\infty$ if
it has none. Then $F_\tau(X_i)$ is acceptable exactly when $\tau \ge S_i$.
Set $\hat\tau$ to the $k$-th smallest of $S_1, \dots, S_n$ with
$k = \lceil(n+1)(1-\alpha)\rceil$, and $\hat\tau = +\infty$ if $k > n$.

**Proposition.** If $(X_1, S_1), \dots, (X_{n+1}, S_{n+1})$ are exchangeable,
then $P(F_{\hat\tau}(X_{n+1}) \text{ is acceptable}) \ge 1 - \alpha$. Without
ties the probability is at most $1 - \alpha + 1/(n+1)$. *Proof.* Acceptance
means $S_{n+1} \le \hat\tau$. By exchangeability, and without ties, the rank
of $S_{n+1}$ among all $n+1$ scores is uniform on $\{1, \dots, n+1\}$.
$S_{n+1}$ is at most the $k$-th smallest of the others exactly when its rank
is at most $k$, which has probability $k/(n+1)$. Ties only increase it. $\square$

With $n = 200$ and $\alpha = 0.1$, $k = 181$, and without ties the coverage
is exactly $181/201 = 0.9005$. Ties are common in practice, though, because
many answers contain no false claims and all have $S_i = -\infty$. Then only
the lower bound holds, and the coverage can sit well above 0.9. Two caveats
show what the guarantee costs:

- **It can be met by saying nothing.** $F_{+\infty}$ retains no claims and is
  always acceptable. Validity is free. The useful quantity is how many true
  claims survive, and conformal theory says nothing about it. It depends
  entirely on how well $s$ separates true from false claims.
- **Its inputs are labels.** $S_i$ requires every false claim in the
  calibration answers to be found. An annotator who misses false claims
  understates $S_i$, lowers $\hat\tau$, and breaks the guarantee without any
  visible sign. The coverage is relative to the labelling process, not to
  truth.

## Exact watermark tests and what the null assumes

In the green-list scheme, a hash of the previous token seeds a partition of the
vocabulary, a fraction $\gamma$ is green, and generation adds $\delta$ to
green logits. A detector with the key counts green tokens $G$ in $T$ scored
tokens.

**The null model.** If the text was produced without the key, each token's
green status is a pseudo-random function of a (previous token, token) pair,
so it behaves like an independent $\operatorname{Bernoulli}(\gamma)$ draw.
That independence holds only across distinct pairs. A repeated pair has the
same status each time, so repetitive text inflates the variance of $G$. The
standard repair scores each distinct pair once.

**The exact test.** Under the null, $G \sim \operatorname{Binomial}(T, \gamma)$,
and the exact p-value is $P(\operatorname{Bin}(T, \gamma) \ge g)$. The
$z$-test replaces it by a normal tail, and the approximation fails exactly
where a watermark detector operates, far in the tail. Take $\gamma = 0.25$
and reject at $z \ge 4$, whose nominal false-positive rate is
$3.2 \times 10^{-5}$.

- **At $T = 200$**, $z \ge 4$ means $G \ge 75$, and the exact rate is
  $6.2 \times 10^{-5}$, about twice the nominal rate.
- **At $T = 50$**, $z \ge 4$ means $G \ge 25$, and the exact rate is
  $1.2 \times 10^{-4}$, about four times the nominal rate.
- **At a target of $10^{-6}$ with $T = 200$**, the $z$ threshold of 4.75 means
  $G \ge 80$, with an exact rate of $2.2 \times 10^{-6}$. The exact binomial
  threshold is $G \ge 82$, with rate $5.1 \times 10^{-7}$.

The binomial is skewed right when $\gamma < 1/2$, so its upper tail is heavier
than the normal's. Fernandez and coauthors make this point and give exact
tests that stay valid below $10^{-6}$.

**Power, and the most powerful test.** If watermarked text has green rate
0.45, the $T = 200$ test with $G \ge 75$ detects it with probability 0.987,
and the $T = 50$ test with $G \ge 25$ with probability 0.284. Short texts are
hard to detect. Against a fixed green rate the count test is uniformly most
powerful, because the binomial has monotone likelihood ratio. In fact the
green probability under the alternative, $\gamma_t'$, varies by position. It
is close to $\gamma$ where the model's next-token distribution has low
entropy, since a nearly certain token cannot be pushed toward green. The
likelihood-ratio test then weights token $t$ by
$\log\{\gamma_t'(1-\gamma)/(\gamma(1-\gamma_t'))\}$ and gives
low-entropy tokens almost no weight. A detector without access to the model
cannot compute $\gamma_t'$, so it pays for its ignorance in power, never in
validity.

## Further reading

- [Rafailov and coauthors (2023)](https://arxiv.org/abs/2305.18290) derive
  the DPO objective from the KL-regularised problem and prove that the
  reparameterisation loses no generality within Bradley-Terry reward classes.
- [Azar and coauthors (2023)](https://arxiv.org/abs/2310.12036) analyse when
  the Bradley-Terry link makes DPO and RLHF overfit and propose a bounded
  alternative.
- [Liu and coauthors (2025)](https://arxiv.org/abs/2503.20783) show how
  GRPO's standard-deviation and length normalisations bias the gradient, and
  compare the unnormalised group baseline.
- [Leviathan, Kalman, and Matias (2022)](https://arxiv.org/abs/2211.17192)
  prove the speculative sampling identity and derive the expected speed-up.
- [Mohri and Hashimoto (2024)](https://arxiv.org/abs/2402.10978) build the
  conformal claim filter and evaluate how much text survives it.
- [Fernandez and coauthors (2023)](https://arxiv.org/abs/2308.00113) replace
  the normal approximation in watermark detection with exact tests valid at
  very low false-positive rates.
