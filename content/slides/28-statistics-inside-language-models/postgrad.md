---
title: Statistics inside language models
subtitle: Exponential families, Bradley-Terry, control variates, and exact tests
notes: |
  This session treats a language model's machinery as classical theory. The
  output layer is an exponential family, preference learning is Bradley-Terry
  maximum likelihood, a policy-gradient baseline is a control variate,
  speculative decoding is rejection sampling, and coverage and watermark
  detection are exchangeability and a binomial test. For each claim we give
  the proof idea and the condition it quietly needs.
---

# Introduction

Which claims are theorems, and under which conditions?

Note:
We open with three claims a team hears when it ships a model, recall the
classical results we need, and lay out the route.

### Three claims on a launch review {#hook}

Picture a launch review that makes three claims.

- DPO tuning needs no reward model, and its KL penalty keeps the policy close to the base model
- Speculative decoding is exact: the same output distribution, faster
- The watermark detector, rejecting at $z \ge 4$, has a false-positive rate of $3.2 \times 10^{-5}$

> [!KEY] One of these is an exact theorem, one fails on deterministic preferences, and one understates its error rate by a factor of two to four.

Note:
These are typical of the claims a reviewer is asked to sign off, not quotes from any real document. Each sounds like engineering,
and each is a statement in classical statistics with a hypothesis attached.
By the end of the session you can say which is exact, which breaks and when,
and how to repair the third. Keep the three in mind; each returns as a worked
example. Next, the tools.

### What you already know {#already-know book=s-what-you-already-know video=known}

- Exponential family: $p(x \mid \eta) = h(x)\exp(\eta^\top T(x) - A(\eta))$, with $\nabla A(\eta) = \mathbb{E}_\eta[T(X)]$
- MLE is consistent and efficient under regularity, and a KL projection under misspecification
- Logistic regression is the canonical GLM for binary outcomes
- Rejection sampling turns draws from $q$ into exact draws from $p$
- A test compares a statistic with its null distribution

Note:
Each line is a load-bearing fact today. The mean-parameter identity drives the
softmax section. Logistic regression is the Bradley-Terry fit. Rejection
sampling is speculative decoding. The test is the watermark detector. The
undergraduate tier used these tools without naming the structure; this tier
names it and checks the conditions.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Softmax as exponential family"] --> B["Preferences as Bradley-Terry"]
  B --> C["Baselines as control variates"]
  C --> D["Speculative decoding"]
  D --> E["Conformal and watermark tests"]
  E --> F["Summary"]
```

Note:
Five stops, each one a classical result transplanted. We start with the
output layer, because its score identity is reused twice later: for the
policy-gradient baseline and for the preference gradient. Then preferences,
baselines, sampling, and two guarantees about generated text.

# The softmax layer as an exponential family

The output probabilities are mean parameters.

Note:
This section states the claim, draws out the classical consequences, and
shows where the classical existence theory bites.

### The claim {#softmax-family book=s-the-softmax-layer-as-an-exponential-family video=softmax-family}

For logits $z \in \mathbb{R}^V$ and one-hot token $x$:

$$p(x \mid z) = \exp\big(z^\top x - A(z)\big), \qquad A(z) = \log\sum_v e^{z_v}$$

- Sufficient statistic $x$, natural parameter $z$, log-partition $A$
- $\nabla A(z) = \mathbb{E}[X] = \operatorname{softmax}(z)$

Note:
Write the categorical distribution in canonical form and it is an exponential
family. The token is its own sufficient statistic, the logits are the natural
parameter, and log-sum-exp is the log-partition function. The general
identity, gradient of A equals the mean of T, evaluates to the softmax. So the
model's output probabilities are the family's mean parameters, not an
arbitrary squashing of the logits. Next, what that buys.

### What comes for free {#softmax-score book=s-the-softmax-layer-as-an-exponential-family video=softmax-score}

- Score in $z$: $x - \operatorname{softmax}(z)$, with mean zero at the true $z$
- Fisher information: $\nabla^2 A(z)$
- Moment matching at the MLE, as in every canonical GLM

> [!QUESTION] If it's classical, what's different about a language model?
> Only that $z$ is not a free parameter per observation. It's a shared function of the whole context, computed by a network.

Note:
Because the softmax is an exponential family, its classical results apply to
the logits unchanged. The score is observed minus expected. Its mean is zero
at the truth, a fact we reuse in the policy-gradient section. The Fisher
information is the Hessian of the log-partition function. The callout is the
honest caveat: the structure is classical; the parameterisation of z is not.
Next, the Hessian in detail.

### Curvature and identifiability {#softmax-hessian book=d-the-softmax-family-curvature-identifiability-and-existence}

$$\nabla^2 A(z) = \operatorname{diag}(q) - qq^\top, \qquad u^\top \nabla^2 A\, u = \operatorname{Var}_q(u_Y) \ge 0$$

- Positive semi-definite, null space spanned by $\mathbf 1$
- The loss is convex in the logits; non-convexity comes from the network
- $z$ and $z + c\mathbf 1$ give the same distribution: Fisher information has rank $V - 1$

Note:
The quadratic form is a variance, so the Hessian is positive semi-definite,
and it vanishes only for constant directions because every probability is
positive. Three consequences. The per-token loss is convex in the logits, so
the hardness of training lives in the map from weights to logits. The logits
are identified only up to a shift, so impose a constraint like summing to
zero. And on that subspace the MLE is unique when it exists. Next, when it
doesn't.

### The MLE need not exist {#softmax-existence book=d-the-softmax-family-curvature-identifiability-and-existence}

- The MLE exists iff the mean sufficient statistic is interior to its convex hull
- Here: every empirical count $n_w$ must be positive
- If $n_w = 0$, the likelihood rises as $z_w \to -\infty$; no finite $z$ attains it
- With features: separation, so logits grow without bound on memorised text

> [!QUESTION] How do practitioners stop the logits diverging?
> Label smoothing, target $(1-\epsilon)\mathbf 1_y + \epsilon/V$, moves the target inside the simplex. Weight decay does it with a penalty.

Note:
This is the classical existence theorem for canonical exponential families,
specialised. The average one-hot vector is the vector of frequencies, and the
interior of the simplex needs every count positive. A zero count drives its
logit to minus infinity. With features, it becomes the separation problem of
logistic regression. Label smoothing and weight decay both restore a finite
maximiser. Next, preferences.

# Preference learning as Bradley-Terry

RLHF and DPO fit the same likelihood.

Note:
This section derives DPO from a variational principle, shows it is Bradley-
Terry maximum likelihood, and then shows two ways the model's conditions bite.

### The Bradley-Terry model {#bradley-terry book=s-preference-learning-as-bradley-terry video=bradley-terry}

$P(y_1 \succ y_2 \mid x) = \sigma\big(r(y_1) - r(y_2)\big)$ for a scalar strength $r$.

```mermaid
xychart-beta
  title "Preference probability σ(Δr)"
  x-axis "strength difference Δr" [-3, -2, -1, -0.5, 0, 0.5, 1, 2, 3]
  y-axis "P(y₁ preferred)" 0 --> 1
  line [0.047, 0.119, 0.269, 0.378, 0.5, 0.622, 0.731, 0.881, 0.953]
```

Fitting $r$ by MLE on votes is logistic regression on the pair difference.

Note:
Each response has one scalar strength, and the chance the first is preferred
is the logistic function of the difference. Equal strengths give a coin flip;
a difference of 1 gives 0.731. Fitting strengths by maximum likelihood on
observed votes is logistic regression, the generalised linear model of chapter
23. Both the RLHF reward model and DPO start here. Next, the optimisation
problem DPO starts from.

### Gibbs variational principle {#gibbs book=d-from-kl-regularised-reward-maximisation-to-the-dpo-loss}

$$\max_\pi\ \mathbb{E}_\pi[r] - \beta\,\mathrm{KL}(\pi\,\Vert\,\pi_{\mathrm{ref}}) \quad\text{is attained at}\quad \pi^*(y) = \frac{\pi_{\mathrm{ref}}(y)\,e^{r(y)/\beta}}{Z}$$

- Proof: the objective equals $\beta\log Z - \beta\,\mathrm{KL}(\pi\,\Vert\,\pi^*)$; apply Gibbs' inequality
- Invert per prompt: $r(x, y) = \beta\log\dfrac{\pi^*(y\mid x)}{\pi_{\mathrm{ref}}(y\mid x)} + \beta\log Z(x)$

Note:
RLHF maximises expected reward minus a KL penalty to a reference policy. Put
the two terms under one expectation and the objective is a constant minus beta
times a KL divergence to the tilted distribution pi star, so pi star is the
maximiser. The key move is the last line: solve for the reward. Reward is beta
times a log-ratio, plus a term that depends only on the prompt. Next, put that
into Bradley-Terry.

### The DPO loss {#dpo book=s-preference-learning-as-bradley-terry video=dpo}

Substitute into Bradley-Terry; $\beta\log Z(x)$ cancels for a shared prompt. With $h_\theta(y) = \log\{\pi_\theta(y\mid x)/\pi_{\mathrm{ref}}(y\mid x)\}$:

$$\mathcal L_{\mathrm{DPO}}(\theta) = -\mathbb{E}\big[\log\sigma\big(\beta h_\theta(y_w) - \beta h_\theta(y_l)\big)\big]$$

> [!QUESTION] Is DPO still maximum likelihood?
> Yes, for the same Bradley-Terry model. The reparameterisation changes which parameters are fitted, not the model.

Note:
The prompt-level term appears once with each sign, so it cancels whatever its
value, and that is why no separate reward network is needed. Replace pi star
by a parametric policy and the Bradley-Terry negative log-likelihood becomes
the DPO loss. If Bradley-Terry holds and the policy class contains pi star,
the population minimiser matches the two-stage procedure. Next, the condition
that can fail.

### When the KL penalty is inert {#dpo-existence book=d-from-kl-regularised-reward-maximisation-to-the-dpo-loss}

- Zermelo and Ford: the BT MLE exists iff the comparison graph is strongly connected
- An undefeated response has fitted strength $+\infty$
- One prompt, annotators always prefer $y_w$: the loss infimum 0 needs $h_\theta(y_w) - h_\theta(y_l) \to \infty$
- So $\pi_\theta(y_l)/\pi_{\mathrm{ref}}(y_l) \to 0$, whatever $\beta$ is

> [!QUESTION] Is there a fix?
> IPO replaces the logit map with the identity, so the loss regresses the log-ratio gap onto a finite target.

Note:
This is the first launch claim. The Bradley-Terry MLE needs every split of
the responses to have wins both ways. Deterministic preferences break that,
the fitted reward gap is infinite, and the KL penalty, which only restrains a
finite reward, does nothing. Azar and coauthors name this as a source of
overfitting in DPO. Next, a second condition: one strength for everyone.

### One strength for everyone {#one-strength book=s-where-the-conditions-bite video=one-strength}

An illustration: 60% of annotators prefer A nine times in ten; 40% prefer B nine times in ten.

```mermaid
flowchart LR
  G1["Group 1, 60%: A wins 0.9"] --> P["Pooled: A wins 0.58"]
  G2["Group 2, 40%: A wins 0.1"] --> P
  P --> S["Fitted gap: logit 0.58 = 0.32"]
```

A mild shared preference is reported; a sharp split is averaged away.

Note:
Pooled, A wins 0.6 times 0.9 plus 0.4 times 0.1, which is 0.58 of votes, and
the fitted strength gap is the log-odds, about 0.32. A leaderboard will report
that number, and it is internally consistent. But it describes a population
that doesn't exist: nobody here is mildly in favour of A. Bradley-Terry
assumes one shared ordering, and the fit averages away structured
disagreement. Next, policy gradients.

# Baselines as control variates

The score identity, and what GRPO's group mean does to it.

Note:
Policy-gradient fine-tuning rests on one identity from the softmax section:
the score has mean zero. This section uses it and then checks GRPO against it.

### A baseline leaves the gradient unbiased {#baseline book=s-variance-reduction-in-policy-gradient-estimators video=baseline}

$$\hat g = \frac{1}{n}\sum_i \big(R(y_i) - b\big)\nabla_\theta \log \pi_\theta(y_i \mid x)$$

$$\mathbb{E}\big[b\,\nabla_\theta \log \pi_\theta(y)\big] = b\,\mathbb{E}\big[\nabla_\theta \log \pi_\theta(y)\big] = 0$$

- Holds for any $b$ that doesn't depend on the sampled $y_i$
- The optimal constant is $\mathbb{E}[R\lVert g\rVert^2]/\mathbb{E}[\lVert g\rVert^2]$, not the mean reward in general

Note:
This is the control-variate identity from Monte Carlo. The score has
expectation zero, the fact we proved for the softmax, so subtracting a
baseline costs nothing in expectation and can cut the variance a lot when
rewards sit far from zero. The second bullet is a quadratic minimisation in
b. GRPO replaces a learned value function with the mean reward of a sampled
group. The next slide checks the condition.

### The group mean includes its own sample {#grpo-bias book=d-baselines-groups-and-importance-weights-in-policy-gradients video=grpo-bias}

$$\mathbb{E}\big[(R_i - \bar R)\,g_i\big] = \Big(1 - \frac1G\Big)\nabla J$$

- Split $\bar R = G^{-1}R_i + G^{-1}\sum_{j\ne i}R_j$; the other samples contribute 0
- A shrunken but correctly directed gradient: $G = 4$ gives three quarters
- Leave-one-out mean: $R_i - \bar R_{-i} = \frac{G}{G-1}(R_i - \bar R)$, exactly unbiased

> [!QUESTION] Then why does GRPO work?
> With one step per group the bias only rescales the step size. Reusing a group for several steps adds an off-policy bias the derivation never covers.

Note:
The condition fails because the baseline contains the sample it multiplies.
Expand the mean: independent samples contribute nothing, by the score
identity, but the sample's own share subtracts one G-th of the gradient. So
the expected update is the true gradient times 1 minus 1 over G. The
leave-one-out baseline removes the factor exactly. The bigger issue is reuse,
which the importance-weight slide quantifies. First, a blind spot of groups.

### Groups with no signal {#zero-advantage book=d-baselines-groups-and-importance-weights-in-policy-gradients}

With binary rewards, a group where all $G$ rewards agree gives every member zero advantage.

```mermaid
xychart-beta
  title "P(all 8 rewards equal) against success probability"
  x-axis "success probability" [0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.95]
  y-axis "probability" 0 --> 0.7
  bar [0.663, 0.43, 0.168, 0.058, 0.008, 0.058, 0.43, 0.663]
```

At success probability 0.05, two thirds of groups carry no gradient.

Note:
The chance all eight rewards agree is p to the eighth plus 1 minus p to the
eighth. On a hard prompt with success rate 0.05 that is 0.95 to the eighth,
0.66. Dividing by the group standard deviation, as GRPO does, reweights
prompts too: near-certain or near-hopeless prompts have tiny spread, so their
gradients are inflated. Liu and coauthors identify and remove this bias. Next,
reusing samples from an older policy.

### Importance weights explode with length {#importance book=d-baselines-groups-and-importance-weights-in-policy-gradients}

$$\mathbb{E}_q[w] = 1, \qquad \mathbb{E}_q[w^2] = 1 + \chi^2(p\,\Vert\,q)$$

- Per token $p = (0.5, 0.3, 0.2)$, $q = (0.2, 0.5, 0.3)$: $\chi^2 = 0.563$
- 20 independent tokens: sequence-weight variance $1.563^{20} - 1 \approx 7{,}600$
- Practical methods use per-token ratios and clip them

> [!WARNING] Clipping trades exponential variance for a bias the derivation does not control.

Note:
After the first gradient step the policy is no longer the one that sampled
the group, so correct estimation needs importance weights. Their second
moment is 1 plus the chi-squared divergence, and over a sequence it
multiplies. A modest per-token mismatch becomes a variance in the thousands
after 20 tokens. That is why practice clips per-token ratios, and why the
off-policy bias from the group-mean slide is real. Next, sampling.

# Speculative decoding

An exact rejection-sampling identity.

Note:
This is the second launch claim. It is the one that holds exactly, and the
proof is three lines.

### The algorithm {#speculative book=s-speculative-decoding-as-an-exact-rejection-sampling-identity video=speculative}

```mermaid
flowchart TD
  A["Draft proposes x from q"] --> B{"Accept with prob min of 1 and p/q"}
  B -->|accept| C["Output x"]
  B -->|reject| D["Draw from residual ∝ max of 0 and p − q"]
  D --> C
```

$p$ is the target model, $q$ a cheap draft model.

Note:
The draft model proposes a token cheaply. The target accepts it with
probability the smaller of 1 and p over q. On rejection, it draws from the
residual, the positive part of p minus q, renormalised. The speedup comes from
the draft proposing several tokens that the target verifies in one pass. Next,
why the output is exactly p.

### The proof {#speculative-proof book=d-speculative-decoding-the-proof-and-the-acceptance-rate video=speculative-proof}

Acceptance probability $a = \sum_x \min\{p(x), q(x)\} = 1 - d_{TV}(p, q)$, and $\sum_x (p - q)^+ = 1 - a$.

$$P(\text{output } x) = \min\{p, q\} + (1 - a)\,\frac{(p - q)^+}{1 - a} = \min\{p, q\} + (p - q)^+ = p(x)$$

> [!QUESTION] Is this an approximation that gets better with a better draft?
> No. It's exact for any $q$. A better draft only raises the acceptance rate, which is the speed.

Note:
Drawing x and accepting it has probability q times the acceptance
probability, which is the minimum of p and q. The rejection probability is
one minus the accepted mass, which is also the total residual mass and the
total variation distance. The residual's normaliser cancels, and minimum plus
positive part gives p term by term. Next, the numbers, and a shortcut that
looks exact and isn't.

### A worked example, and a tempting mistake {#speculative-example book=d-speculative-decoding-the-proof-and-the-acceptance-rate}

| Token | 1 | 2 | 3 |
|---|---|---|---|
| Target $p$ | 0.5 | 0.3 | 0.2 |
| Draft $q$ | 0.2 | 0.5 | 0.3 |
| $\min\{p, q\}$ | 0.2 | 0.3 | 0.2 |
| Residual | 1 | 0 | 0 |
| "Redraw from $q$" output | 0.286 | 0.429 | 0.286 |

$a = 0.7$; the residual adds the missing 0.3 to token 1, restoring $p$.

Note:
Accepted mass is 0.2, 0.3, and 0.2, total 0.7, so the total variation distance
is 0.3. The residual puts all of it on token 1, and the output is exactly p.
The last row is the shortcut: on rejection, redraw from q until accepted. It
outputs the minimum renormalised, which over-represents the draft's favourite
token. The error is invisible unless you check the algebra. Next, how much
speed to expect.

### Tokens per target call {#speculative-speed book=d-speculative-decoding-the-proof-and-the-acceptance-rate}

With $\gamma$ draft tokens and independent acceptance at rate $a = 0.7$: $\sum_{k=0}^{\gamma} a^k$.

```mermaid
xychart-beta
  title "Expected tokens per target call, a = 0.7"
  x-axis "draft length γ" [0, 1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "tokens" 0 --> 3.5
  line [1.0, 1.7, 2.19, 2.53, 2.77, 2.94, 3.06, 3.14, 3.2]
```

The gain saturates at $1/(1-a) = 3.33$, while draft cost grows linearly.

Note:
Verification applies the theorem position by position, stops at the first
rejection, and adds a bonus token if every draft is accepted. The expected
yield is a geometric sum: 2.19 at two draft tokens, 2.77 at four, 3.20 at
eight, never past 3.33. So the best draft length is small. One practical
warning: to sample at a temperature, both the ratio and the residual must use
the target's tempered distribution. Next, two guarantees about generated text.

# Conformal and watermark tests

Exchangeability and a binomial tail.

Note:
Two more transplants: a coverage guarantee for generated claims, and a
hypothesis test for whether a text was watermarked.

### Conformal coverage by ranks {#conformal book=s-conformal-prediction-applied-to-generated-outputs video=conformal}

If calibration and test data are exchangeable, for any score:

$$P\big(Y_{\text{test}} \in C(X_{\text{test}})\big) \ge 1 - \alpha$$

- Proof: the test score's rank among $n+1$ is uniform, so coverage is $k/(n+1)$
- Claim filtering: keep claims scoring above $\hat\tau$, the $k$-th smallest calibration score, $k = \lceil (n+1)(1-\alpha)\rceil$
- $n = 200$, $\alpha = 0.1$: $k = 181$, coverage $181/201 = 0.9005$ without ties

Note:
The guarantee needs no assumption that the model is right, only
exchangeability. The rank argument is the whole proof. Mohri and Hashimoto
apply it to a threshold: split an answer into claims, score each, and keep
those above a threshold calibrated so that, with probability at least 0.9,
every retained claim is true. Ties are common, since many answers have no
false claims, so coverage often sits above 0.9. Next, what the guarantee
costs.

### What the guarantee does not give {#conformal-caveats book=d-conformal-filtering-of-generated-claims}

- **It can be met by saying nothing.** Keeping no claims is always acceptable
- **Usefulness is outside the theory.** How many true claims survive depends on the score
- **Its inputs are labels.** A missed false claim lowers $\hat\tau$ and breaks coverage silently

> [!QUESTION] So is conformal filtering worth deploying?
> Yes, as a validity floor. Judge it on the true claims retained, and audit the labelling.

Note:
Validity is free: an empty answer is always acceptable. The useful quantity,
retained true claims, depends entirely on how well the score separates true
from false, and conformal theory says nothing about it. The coverage is also
relative to the labelling process, not to truth. These are the questions to
ask a vendor who quotes a conformal guarantee. Next, watermarks.

### The watermark z-test {#watermark book=s-watermark-detection-as-a-hypothesis-test video=watermark}

A green list of relative size $\gamma$ at each step. Under the null, $G \sim \operatorname{Binomial}(T, \gamma)$:

$$z = \frac{G - \gamma T}{\sqrt{T\gamma(1-\gamma)}}$$

- $T = 200$, $\gamma = 0.25$: null mean 50, standard deviation 6.12
- 80 green tokens give $z \approx 4.9$
- The null assumes independence across distinct (previous token, token) pairs

Note:
The detector counts green tokens and standardises the count. The central
limit theorem of chapter 12 makes z roughly standard normal under the null,
and this is the one-sided test of a binomial proportion. Stress the last
bullet: repeated pairs have the same green status, so repetitive text
inflates the variance; score each distinct pair once. Next, the third launch
claim, which is about the tail.

### The normal tail understates false positives {#watermark-exact book=d-exact-watermark-tests-and-what-the-null-assumes}

Reject at $z \ge 4$, nominal rate $3.2 \times 10^{-5}$, $\gamma = 0.25$:

| $T$ | Threshold | Exact rate | Power at green rate 0.45 |
|---|---|---|---|
| 200 | $G \ge 75$ | $6.2 \times 10^{-5}$, about 2 times nominal | 0.987 |
| 50 | $G \ge 25$ | $1.2 \times 10^{-4}$, about 4 times nominal | 0.284 |

> [!QUESTION] What's the repair?
> Use the exact binomial tail. At a target of $10^{-6}$ with $T = 200$, it gives $G \ge 82$, not the z-test's 80.

Note:
For gamma below one half the binomial is right-skewed, so its upper tail is
heavier than the normal's, and the z-test understates false positives exactly
where a detector operates. The power column shows the other cost: short texts
are hard to detect. Against a fixed green rate the count test is uniformly
most powerful, by monotone likelihood ratio, but a position-weighted test
would do better if the detector knew the model. Then we summarise.

# Summary

The structure, the conditions, and where it leads.

Note:
Three slides: the key ideas, a table of each result with its condition, and
what the research tier asks next.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- The softmax is a categorical exponential family; its probabilities are $\nabla A(z)$
- DPO is Bradley-Terry maximum likelihood, reparameterised through the policy
- A baseline is a control variate; GRPO's group mean shrinks the gradient by $1 - 1/G$
- Speculative decoding is exact rejection sampling with a residual step
- Conformal coverage and watermark tests carry over, with their conditions

Note:
Read these back against the launch review. DPO's claim holds only when the
preference graph is connected. Speculative decoding is exact for any draft.
The watermark rate needs the exact binomial tail. Every result is classical,
and every one is only as good as the condition it quietly assumes. Next,
those conditions in one table.

### Each result and its condition {#conditions}

| Result | Needs | Fails as |
|---|---|---|
| Softmax MLE exists | Every count positive | Logits diverge; label smoothing |
| DPO matches RLHF | Connected comparisons, one BT strength | Infinite gap; averaged disagreement |
| Baseline unbiased | $b$ independent of the sample | Factor $1 - 1/G$; off-policy reuse |
| Speculative output is $p$ | Residual step, same tempered $p$ | Redraw shortcut biases toward $q$ |
| Conformal coverage | Exchangeability, correct labels | Silent under-coverage |
| Watermark $z$-test | Distinct pairs, large $T$ | Tail rate 2 to 4 times nominal |

Note:
This is the decision table to keep. When someone cites one of these results,
check the middle column before trusting the first. The right column is what
you will see when the condition fails, which is how you diagnose it in
practice. Last, where the theory runs out.

### What comes next {#whats-next}

- This is the book's last chapter; the research tier asks where the transplant is incomplete
- What consistency means when the model family can never contain the true distribution
- Whether one scalar strength can be defended for disagreeing annotators
- Which guarantees exist for usefulness, not only likelihood

> [!TIP] For any method you meet, find the likelihood it maximises, then the condition its proof needs.

Note:
There is no next chapter. The research tier takes the machinery of this
session as settled and asks where it does not fit: misspecification that never
goes away, annotator populations that disagree, and the gap between a
generation's likelihood and its usefulness. The tip is the habit the whole
book has been building.
