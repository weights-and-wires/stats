---
title: Expectation and moments
subtitle: Expectation as an integral, and when limits and moments can be trusted
notes: |
  This session rebuilds expectation as one integral against a measure, then asks the question that recurs across the whole subject: when may you swap a limit and an expectation? It ends with the characteristic function, which always exists, and with moment sequences that fail to pin down a distribution.
---

# Introduction

One construction for every random variable, and the theorems that make it usable.

Note:
We start with why the undergraduate tools fall short, recall what we can assume, and lay out the session.

### Why one integral {#why-one-integral book=s-what-you-already-know video=already}

- The undergraduate tier built expectation twice: a sum and an integral
- General probability spaces have no natural sum or density
- Survival times, financial returns, heavy tails: often no MGF at all

> [!KEY]
> Replace both definitions, and the MGF, with machinery that covers every case at once.

Note:
Two habits from the undergraduate tier do not survive a general probability space. Treating discrete and continuous as two definitions that happen to agree is the first. Relying on the moment generating function is the second, because many models that matter in survival analysis and finance have none. This session replaces both. The payoff is a set of theorems you will use, often silently, in every later proof about estimators.

### What you already know {#already-know book=s-what-you-already-know}

- $\mathbb{E}[X] = \sum x\,p(x)$ or $\int x f(x)\,dx$, requiring $\mathbb{E}|X| < \infty$
- LOTUS: weight $g(x)$ against the law of $X$
- An MGF near 0 determines the law and factorises over independent sums
- Markov, Chebyshev, and Jensen
- A probability space $(\Omega, \mathcal{F}, P)$

Note:
These are the inputs. The first three are from the undergraduate tier of this chapter. The probability space is from the chapter on probability. Keep the moment generating function's two properties in mind, uniqueness and factorisation over sums, because the characteristic function at the end inherits both without the existence problem.

### The road ahead {#roadmap}

The session climbs in four steps.

```mermaid
flowchart LR
  A["E as a Lebesgue integral"] --> B["Swapping limits: MCT, Fatou, DCT"]
  B --> C["Lᵖ spaces and uniform integrability"]
  C --> D["Characteristic functions and the moment problem"]
```

Note:
First the construction of the integral. Then three convergence theorems, each proved from the one before. Then the spaces of integrable variables, the inequalities that order them, and uniform integrability, the sharp condition beneath dominated convergence. Finally characteristic functions, which always exist, and the moment problem, where even a complete list of finite moments can fail to identify a distribution.

# Expectation as an integral against a measure

Simple functions, a supremum, and a subtraction.

Note:
We build the expectation in three stages, separate defined from exists, and see why sums and density integrals are two cases of one object.

### The three-stage construction {#construction book=s-expectation-as-an-integral-against-a-measure video=integral}

```mermaid
flowchart LR
  A["Simple X = Σ cᵢ 1(Aᵢ)"] --> B["E[X] = Σ cᵢ P(Aᵢ)"]
  B --> C["X ≥ 0: sup over simple Y ≤ X"]
  C --> D["General X = X⁺ − X⁻"]
```

$$\mathbb{E}[X] = \mathbb{E}[X^+] - \mathbb{E}[X^-]$$

Note:
Stage one: a simple function takes finitely many values on measurable sets, and its expectation is the obvious weighted sum. Stage two: for a non-negative X, take the supremum of expectations of simple functions sitting below it, approximating from beneath. Stage three: split a general X into positive and negative parts and subtract. Every later proof in this session reduces to one of these three stages.

### Defined versus exists {#defined-vs-exists book=s-expectation-as-an-integral-against-a-measure}

- **Defined**: at least one of $\mathbb{E}[X^+]$, $\mathbb{E}[X^-]$ is finite
- **Exists**: both are finite
- Exists $\iff \mathbb{E}|X| = \mathbb{E}[X^+] + \mathbb{E}[X^-] < \infty$

> [!QUESTION] Why allow a defined but infinite expectation?
> It avoids only $\infty - \infty$. A non-negative variable always has an expectation in $[0, \infty]$, which monotone convergence needs.

Note:
The distinction matters in proofs. A non-negative variable always has a defined expectation, possibly infinite, and the monotone convergence theorem works in that extended sense. A finite expectation, the one we can do arithmetic with, needs both parts finite, which is the familiar condition E of absolute X finite. The Cauchy distribution has both parts infinite, so its expectation is not even defined.

### Discrete and continuous are one theory {#specialises book=s-expectation-as-an-integral-against-a-measure video=specialises}

- $P$ on countably many points: the supremum collapses to $\sum x\,p(x)$
- $P$ with density $f$ against Lebesgue measure: it collapses to $\int x f(x)\,dx$
- Standard machine: indicators, then simple, then non-negative, then integrable $g$

> [!TIP]
> The four-step standard machine proves $\mathbb{E}[g(X)] = \int g\,dP_X$, and half the subject's proofs follow its pattern.

Note:
The single construction specialises. Against counting measure the supremum collapses to the familiar sum; against Lebesgue measure with a density it collapses to the familiar integral. The change-of-variables formula, LOTUS in its general form, is proved by the standard machine: check it for indicators, which is the definition of the law of X, extend by linearity to simple functions, by monotone convergence to non-negative ones, and by splitting to integrable ones.

# Swapping limits and expectations

When does the expectation of a limit equal the limit of expectations?

Note:
This is the recurring question. Three theorems answer it under different conditions, and each one is proved from the one before.

## The failure mode

### The spike {#spike book=s-three-theorems-about-swapping-limits-and-expectations}

On $((0, 1), \text{Lebesgue})$, let $X_n = n\,\mathbf{1}_{(0, 1/n)}$.

- $X_n(\omega) \to 0$ for every $\omega$
- $\mathbb{E}[X_n] = n \cdot \tfrac1n = 1$ for every $n$
- $\lim \mathbb{E}[X_n] = 1 \neq 0 = \mathbb{E}[\lim X_n]$

> [!KEY]
> Mass can escape along a sequence. Every theorem that follows is a way to stop it.

Note:
Keep this example in your pocket for the rest of the session. Each spike is taller and thinner, with area exactly one. At any fixed point, the spike eventually passes it, so the pointwise limit is zero. Yet every expectation is one. The mass concentrates on ever smaller sets and vanishes in the limit. Each convergence theorem names a condition that rules this behaviour out.

## Three theorems

### Monotone convergence {#monotone book=s-three-theorems-about-swapping-limits-and-expectations video=monotone}

If $0 \le X_n \uparrow X$ pointwise, then $\mathbb{E}[X_n] \uparrow \mathbb{E}[X]$, infinite values allowed.

- One direction is monotonicity of $\mathbb{E}$
- Other direction: fix simple $s \le X$ and $c \in (0, 1)$
- $E_n = \{X_n \ge c\,s\} \uparrow \Omega$, so $\mathbb{E}[X_n] \ge c\,\mathbb{E}[s\,\mathbf{1}_{E_n}] \to c\,\mathbb{E}[s]$

> [!QUESTION] Why the constant $c < 1$?
> It makes $X > c\,s$ strict where $s > 0$, so the sets $E_n$ exhaust $\Omega$.

Note:
Monotonicity is what lets the supremum defining E of X be approached along this particular sequence rather than an arbitrary simple function. The proof fixes a simple function below X and shrinks it by c. Because X is strictly bigger than c times s wherever s is positive, X n eventually exceeds it, so the sets E n grow to everything. Continuity of P from below finishes it. The spike is not monotone, so the theorem does not apply to it.

### Fatou's lemma {#fatou book=s-three-theorems-about-swapping-limits-and-expectations video=fatou}

For $X_n \ge 0$:

$$\mathbb{E}\!\left[\liminf_n X_n\right] \le \liminf_n \mathbb{E}[X_n]$$

- Proof: $Y_n = \inf_{k \ge n} X_k \uparrow \liminf X_n$; apply monotone convergence
- Strict for the spike: $0 < 1$

> [!TIP]
> Fatou needs only non-negativity and gives only an inequality. It is the free lower bound.

Note:
Fatou trades strength for generality. Its only assumption is non-negativity, and its conclusion is a one-sided inequality. The proof builds an increasing sequence from tail infima and hands it to monotone convergence. The spike shows the inequality can be strict: the left side is the expectation of zero, the right side is one. The direction is worth remembering: limits can lose mass, never create it.

### Dominated convergence {#dominated book=s-three-theorems-about-swapping-limits-and-expectations video=dominated}

If $X_n \to X$ almost surely and $|X_n| \le Y$ with $\mathbb{E}[Y] < \infty$, then $\mathbb{E}[X_n] \to \mathbb{E}[X]$.

- Proof: Fatou on $Y + X_n \ge 0$ and on $Y - X_n \ge 0$
- Cancel the finite $\mathbb{E}[Y]$

> [!QUESTION] Where does integrability of $Y$ enter?
> Only in cancelling $\mathbb{E}[Y]$. If it is infinite, both inequalities read $\infty \le \infty$.

Note:
The dominating function does the job monotonicity did: it caps how much mass any single term can carry, so nothing escapes. The proof is two applications of Fatou, one giving the liminf bound and one the limsup bound. In applications, finding an integrable dominator is usually the real work. The natural bound is often a quantity that is integrable only under an extra moment assumption you must check and state.

### How the theorems depend on each other {#theorem-chain book=d-the-convergence-theorems-proved-from-the-definition}

```mermaid
flowchart LR
  A["Definition: sup over simple functions"] --> B["Monotone convergence"]
  B --> C["Fatou's lemma"]
  C --> D["Dominated convergence"]
  D --> E["Vitali: uniform integrability"]
```

Note:
Each theorem is proved from the one before, which is the best way to remember what each hypothesis is for. Monotone convergence comes from the definition. Fatou comes from monotone convergence applied to tail infima. Dominated convergence comes from Fatou applied twice. The last box, Vitali's theorem, is where we are heading: the sharpest condition of all, uniform integrability, which the next section develops.

# Integrability: Lᵖ spaces and uniform integrability

Norms, their ordering, and the sharp condition beneath dominated convergence.

Note:
We define the spaces of variables with finite pth moments, see how they nest on a probability space, and then meet uniform integrability.

## Lᵖ spaces

### Hölder and Minkowski {#holder-minkowski book=s-l-p-spaces-and-the-inequalities-that-order-them video=lp}

$\|X\|_p = (\mathbb{E}|X|^p)^{1/p}$; $L^p$ = variables with $\|X\|_p < \infty$.

$$\mathbb{E}|XY| \le \|X\|_p\,\|Y\|_q, \quad \tfrac1p + \tfrac1q = 1$$

$$\|X + Y\|_p \le \|X\|_p + \|Y\|_p$$

- $p = q = 2$: Cauchy-Schwarz
- Both follow from Young: $ab \le a^p/p + b^q/q$

Note:
Hölder bounds the expectation of a product by a product of norms, with Cauchy-Schwarz as the symmetric case. Minkowski is the triangle inequality that makes the L p norm a genuine norm. Both rest on Young's inequality, which is concavity of the logarithm. For Hölder, normalise each variable to unit norm and apply Young pointwise. Minkowski then follows by applying Hölder to each half of the bound on the absolute value of X plus Y, raised to the power p.

### On a probability space, the spaces nest {#nesting book=s-l-p-spaces-and-the-inequalities-that-order-them}

For $q \ge p \ge 1$, Jensen gives $\|X\|_p \le \|X\|_q$, so $L^q \subseteq L^p$.

```mermaid
flowchart LR
  A["L⁴"] --> B["L²: finite variance"]
  B --> C["L¹: finite mean"]
```

> [!QUESTION] Is this true on any measure space?
> No. On $[1, \infty)$, $1/x \in L^2$ but $\notin L^1$. Finite total mass is what forces the nesting.

Note:
Arrows mean "is contained in". Apply Jensen to the convex map x to the q over p. On a probability space there is no room for a function to be large on a set too small to matter, so higher moments control lower ones. That is why finite variance is a stronger condition than a finite mean. On an infinite measure space the nesting fails: one over x on the half-line from 1 is square-integrable but not integrable.

### Log-convexity of moments {#log-convexity book=d-h-lder-minkowski-and-the-log-convexity-of-moments}

For $p = (1 - \theta)p_0 + \theta p_1$, Hölder gives

$$\mathbb{E}|X|^p \le \left(\mathbb{E}|X|^{p_0}\right)^{1-\theta}\left(\mathbb{E}|X|^{p_1}\right)^{\theta}$$

- $p \mapsto \log \mathbb{E}|X|^p$ is convex
- Interpolation: $\mathbb{E}|X|^2 \le (\mathbb{E}|X|)^{1/2}(\mathbb{E}|X|^3)^{1/2}$
- Lyapunov: $\|X\|_p$ increases with $p$

Note:
This is Hölder applied to X to one power times X to another. The consequence is that the log of the pth absolute moment is a convex function of p. One use is interpolation: a second moment is controlled by the first and third. Another is Lyapunov's inequality: the convex function vanishes at zero, so its chord slope from the origin, which is the log of the p norm, increases with p. That recovers the nesting from a different direction.

## Uniform integrability

### Definition {#ui-definition book=s-uniform-integrability video=ui}

$\{X_n\}$ is uniformly integrable when

$$\sup_n \mathbb{E}\!\left[|X_n|\,\mathbf{1}\{|X_n| > M\}\right] \to 0 \text{ as } M \to \infty$$

- No $X_n$ hides unbounded expectation in its own tail, uniformly in $n$
- Spike: $\mathbb{E}[X_n \mathbf{1}\{X_n > M\}] = 1$ for $n > M$; not uniformly integrable

> [!TIP]
> Working criterion: $\sup_n \mathbb{E}|X_n|^p < \infty$ for some $p > 1$ suffices.

Note:
Uniform integrability says the tail contributions to the expectation shrink, and they shrink at the same rate across the whole family. The spike fails: beyond any level M, the later spikes still carry their full unit of mass. Checking the definition directly is rare. The usual route is a moment bound with p above one, because on the set where X n exceeds M, X n is at most X n to the p over M to the p minus 1. The criterion fails at p equals one, and the spike shows why.

### Vitali's theorem {#vitali book=s-uniform-integrability}

If $X_n \xrightarrow{p} X$, then

$$\{X_n\} \text{ uniformly integrable} \iff \mathbb{E}|X_n - X| \to 0$$

- (Converse direction assumes every $X_n$ and $X$ in $L^1$)
- One integrable dominator $\Rightarrow$ uniformly integrable, not conversely

> [!QUESTION] Is uniform integrability needed for the means alone to converge?
> No. Two opposite-sign spikes can cancel in the mean without the family being uniformly integrable.

Note:
Given convergence in probability, uniform integrability is exactly the condition for L one convergence, and so in particular for the means to converge. It is the sharp condition beneath dominated convergence: a single integrable dominator implies it, but plenty of uniformly integrable families have no dominator. Be precise about what it characterises. It is necessary for L one convergence, not for convergence of the means alone, and the callout gives the counterexample.

### Application: mean absolute error of $\bar X_n$ {#ui-application book=d-uniform-integrability-and-vitali-s-theorem-proved}

$W_n = \sqrt{n}(\bar X_n - \mu)$, with $\sigma^2 \in (0, \infty)$.

- CLT: $W_n \xrightarrow{d} \sigma Z$, only in distribution
- Skorokhod: couple $W_n' \stackrel{d}{=} W_n$ with $W_n' \to \sigma Z'$ almost surely
- $\sup_n \mathbb{E}[W_n^2] = \sigma^2$ gives uniform integrability ($p = 2$)

$$\mathbb{E}|W_n| \to \sigma\sqrt{2/\pi} \approx 0.798\,\sigma$$

Note:
A clean use of the machinery. We want the limit of the mean absolute error of a standardised sample mean. The central limit theorem gives only convergence in distribution, so Vitali does not apply directly. Skorokhod's representation from the previous chapter supplies an almost surely convergent copy with the same laws. Uniform integrability depends only on the laws, and a bounded second moment gives it. Vitali then delivers the limit. Without a second moment the argument has nothing to stand on.

# Characteristic functions and the moment problem

A transform that always exists, and moments that can lie.

Note:
We replace the moment generating function with the characteristic function, see what it buys, and then ask whether moments alone determine a law.

## Characteristic functions

### Definition and why it always exists {#characteristic book=s-characteristic-functions-and-the-moment-problem video=characteristic}

$$\varphi_X(t) = \mathbb{E}\!\left[e^{itX}\right]$$

- $|e^{itX}| = 1$, so $|\varphi_X(t)| \le 1$ for every $X$ and real $t$
- Product rule over independent sums, as for the MGF
- If $\mathbb{E}|X|^k < \infty$: $\varphi_X^{(k)}(0) = i^k\,\mathbb{E}[X^k]$

> [!QUESTION] Why can the MGF fail when this never does?
> $e^{tX}$ is unbounded for real $t \neq 0$, so its mean can diverge. $e^{itX}$ is bounded.

Note:
Boundedness of the integrand is the entire reason the characteristic function is universal. It inherits the two properties that made the moment generating function useful: the derivative property, when moments exist, and factorisation over independent sums. It is also uniformly continuous, by bounded convergence. Next we see the two theorems that make it a complete replacement: uniqueness and Lévy's continuity theorem.

### Uniqueness and Lévy's continuity theorem {#uniqueness-levy book=s-characteristic-functions-and-the-moment-problem}

- **Uniqueness**: $\varphi_X$ determines the law of $X$
- **Lévy**: $X_n \xrightarrow{d} X \iff \varphi_{X_n}(t) \to \varphi_X(t)$ for every $t$
- A pointwise limit must be continuous at 0 to be a characteristic function

> [!WARNING]
> $X_n \sim N(0, n)$: $\varphi_{X_n}(t) = e^{-nt^2/2} \to \mathbf{1}\{t = 0\}$, discontinuous at 0. Mass escapes; no limit law.

Note:
Uniqueness has a short proof by Gaussian smoothing: the characteristic function determines the density of X plus sigma Z for every sigma, and letting sigma go to zero recovers the law of X. Lévy's theorem turns convergence in distribution, a statement about whole laws, into pointwise convergence of complex functions. The warning shows why continuity at zero matters: it supplies tightness, and the spreading normals are not tight.

### The Cauchy sample mean, settled {#cauchy-mean book=d-characteristic-functions-beyond-the-statement}

Standard Cauchy: $\varphi(t) = e^{-|t|}$.

$$\varphi_{\bar X_n}(t) = \varphi(t/n)^n = e^{-|t|}$$

- By uniqueness, $\bar X_n$ is standard Cauchy for every $n$
- Averaging gains nothing

> [!QUESTION] Can the weak law hold with no mean at all?
> Yes. Pitman: $\bar X_n \xrightarrow{p}$ a constant iff $\varphi$ is differentiable at 0, which is weaker than $\mathbb{E}|X| < \infty$.

Note:
This settles the undergraduate simulation where the Cauchy running mean never converged. One line of characteristic functions and uniqueness shows the average of n draws has the same law as one draw. The callout goes further. Pitman's theorem says the weak law holds exactly when the characteristic function is differentiable at zero. There are symmetric laws with an infinite absolute mean whose characteristic function is differentiable at zero, so the weak law can hold with no mean.

## The moment problem

### Every moment finite, no MGF {#no-mgf book=s-where-the-conditions-bite video=no-mgf}

Standard lognormal: $\mathbb{E}[X^k] = e^{k^2/2}$. Series terms at $t = 0.1$:

```mermaid
xychart-beta
  title "log₁₀ of e^(k²/2) · 0.1ᵏ / k!"
  x-axis "k" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
  y-axis "log₁₀ term" -3 --> 11
  bar [0, -0.78, -1.43, -1.82, -1.91, -1.65, -1.04, -0.06, 1.29, 3.03, 5.15, 7.67, 10.59]
```

Note:
Every moment of the lognormal is finite, but they grow like e to the k squared over 2. The chart shows the log of each term in the would-be moment generating series at t equals 0.1. The terms shrink at first, then explode: about 20 at k equals 8, about 140,000 at k equals 10. The series diverges for every nonzero t. So the lognormal has every moment and no moment generating function. That route is closed, though the expectations themselves remain perfectly available.

### Moments need not determine the law {#indeterminacy book=s-characteristic-functions-and-the-moment-problem video=moment-problem}

- Heyde: $f_a(x) = f_0(x)\,(1 + a \sin(2\pi \log x))$, $|a| \le 1$
- Every $f_a$ has moments $e^{k^2/2}$, same as the lognormal
- A discrete law on $\{e^n : n \in \mathbb{Z}\}$ has them too

> [!QUESTION] Does this matter in practice?
> Method of moments assumes determinacy. Matching moments of a lognormal-like model can leave a genuine ambiguity, not only sampling error.

Note:
Substitute x equals e to the y, and each perturbation integral becomes the expectation of the sine of 2 pi times Z plus an integer k, which is zero by symmetry. So the whole family shares the lognormal's moments. More striking, a law supported on the discrete points e to the n, with weights proportional to e to the minus n squared over 2, has the same moments too. The moment sequence cannot even tell discrete from continuous.

### When moments do determine the law {#determinacy book=d-the-moment-problem-two-proofs-of-indeterminacy}

- Finite MGF near 0 $\Rightarrow$ moment-determinate
- Carleman: $\sum_k (\mathbb{E}[X^{2k}])^{-1/(2k)} = \infty$ suffices
- Lognormal fails Carleman, consistent with Heyde
- Determinacy + moment convergence $\Rightarrow X_n \xrightarrow{d} X$

> [!TIP]
> The method of moments proves the semicircle law for random matrices, where characteristic functions are awkward.

Note:
A finite moment generating function bounds moment growth enough that the characteristic function's Taylor series converges on a disc around every real point, so the moments fix the characteristic function, and uniqueness fixes the law. Carleman's condition is a weaker sufficient condition. The lognormal fails it, which is consistent with, though it does not by itself prove, Heyde's indeterminacy. When determinacy holds, convergence of every moment gives convergence in distribution.

### Where the conditions bite {#conditions book=s-where-the-conditions-bite video=conditions}

The following table lists each result and the hypothesis that matters.

| Result | Hypothesis that bites | Counterexample |
|---|---|---|
| Monotone convergence | monotone, not only $\ge 0$ | spike |
| Dominated convergence | integrable dominator | spike |
| MGF route | finite near 0 | lognormal |
| Moments fix the law | Carleman or a finite MGF | Heyde's family |
| Lévy continuity | limit continuous at 0 | $N(0, n)$ |

Note:
Five results, five hypotheses, five counterexamples, and the spike covers two of them. The spike is non-negative but not monotone, so monotone convergence does not apply and Fatou is strict. No integrable function dominates it. The lognormal closes the moment generating function route without taking expectations away. Heyde's family shows the moment sequence is weaker than the law. The spreading normals show why Lévy needs continuity at zero.

# Summary

The framework in one page, and what it is for.

Note:
We collect the key ideas, the theorems with their hypotheses, a guide to choosing among them, and where the course goes next.

### Key ideas {#key-ideas}

- Expectation is one integral, $\int X\,dP$, built from simple functions
- Sums and density integrals are the same integral on different measures
- Mass escaping along a sequence is the one failure mode to guard against
- On a probability space, $L^q \subseteq L^p$ for $q \ge p$
- Uniform integrability is the sharp condition for $L^1$ convergence
- The characteristic function always exists; moments may not fix the law

Note:
Six ideas. If you take one thing from today, take the spike. Every convergence theorem is a condition that stops mass escaping, and when a limit and an expectation refuse to commute, look for where the mass went. The last idea is the practical caution: matching moments is not the same as identifying a distribution.

### Which theorem when? {#which-theorem}

```mermaid
flowchart TD
  A["Want lim E[Xₙ] = E[lim Xₙ]"] --> B{"Xₙ ≥ 0 and increasing?"}
  B -->|Yes| C["Monotone convergence"]
  B -->|No| D{"Integrable dominator?"}
  D -->|Yes| E["Dominated convergence"]
  D -->|No| F{"Bounded Lᵖ norm, p > 1?"}
  F -->|Yes| G["Uniform integrability, then Vitali"]
  F -->|No| H["Fatou gives a one-sided bound"]
```

Note:
Work down the tree. Monotone and non-negative: use monotone convergence, infinite values allowed. Otherwise look for an integrable dominator. If none exists, a bounded pth moment with p above one gives uniform integrability, and Vitali then needs convergence in probability. If all else fails, Fatou still gives the lower bound for non-negative sequences, and the spike reminds you it can be strict.

### Formulas to remember {#formulas}

The following table collects the core statements.

| Statement | Formula |
|---|---|
| Fatou | $\mathbb{E}[\liminf X_n] \le \liminf \mathbb{E}[X_n]$ |
| Hölder | $\mathbb{E}\lvert XY \rvert \le \lVert X \rVert_p \lVert Y \rVert_q$ |
| Nesting | $\lVert X \rVert_p \le \lVert X \rVert_q$, $q \ge p$ |
| Characteristic function | $\varphi_X(t) = \mathbb{E}[e^{itX}]$, $\lvert\varphi_X\rvert \le 1$ |
| Carleman | $\sum_k (\mathbb{E}[X^{2k}])^{-1/(2k)} = \infty$ |

Note:
Five statements to carry. Fatou is the free inequality. Hölder and the nesting order the integrability classes. The characteristic function is the universal transform, bounded by one. Carleman is the standard sufficient condition for moments to determine a law. Each comes with its counterexample from the previous section, and the counterexamples are the fastest way to remember the hypotheses.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- A handful of distributions account for most of what you meet
- Moments and transforms are how you tell them apart
- Next chapter: *The standard families*
- Research tier: concentration inequalities and median-of-means

Note:
The next chapter meets the standard families, and characteristic functions and moments are how we identify and compare them. The research tier replaces the coarse mean-and-variance bounds with concentration inequalities under sub-Gaussian and sub-exponential conditions, and turns the question around with estimators such as the median-of-means that need only a finite variance. Take questions.
