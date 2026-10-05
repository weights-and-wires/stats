---
title: Sampling distributions, as theorems
subtitle: Cochran's theorem, exact densities, noncentrality, and where normality bites
notes: |
  The undergraduate tier reached the chi-square, t, and F results with an ad hoc MGF argument and one asserted fact. Today we replace that with the single geometric theorem that generates all of it, write the densities down exactly, compute power exactly, and put a counterexample against every condition.
---

# Introduction

One geometric statement generates the chapter, and its conditions mark exactly where it stops.

Note:
This section motivates the framework with a question every practitioner meets, recalls what is known, and lays out the route.

### Where does a reported power come from? {#power-question book=s-noncentral-distributions-and-statistical-power}

- A study plans $n = 16$ observations; software reports its power
- A regression table reports exact F-tests with $n - p$ degrees of freedom
- Both are exact normal-theory statements
- Where do the degrees of freedom and the power numbers come from?

> [!KEY]
> Both come from projecting a normal vector onto orthogonal subspaces.

Note:
Open with numbers the audience sees at work: a power figure from a sample-size calculator, and degrees of freedom in a regression printout. Neither is magic, and neither is an approximation. By the end, both will be corollaries of one theorem plus one change of variables. Keep the two questions in mind; we return to power with exact numbers mid-deck.

### What you know, and where it stops {#where-it-stops book=s-what-you-already-know video=where-it-stops}

- $\bar X \sim N(\mu,\sigma^2/n)$, $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, independent
- $t_\nu = Z/\sqrt{V/\nu}$ and $F_{d_1,d_2} = (U/d_1)/(V/d_2)$; $t_\nu^2 \sim F_{1,\nu}$
- The undergraduate proof: an MGF cancellation plus an asserted independence
- It gives no general recipe for sums of squares, and no power

> [!QUESTION] If the formulas are right, why replace the proof?
> Because the next problem, a regression or an analysis of variance, needs a recipe, not a one-off cancellation.

Note:
The undergraduate route reaches the right formulas but does not explain where the degrees of freedom come from, does not generalise to a more complicated decomposition, and says nothing about the distribution under an alternative. Those three gaps are what this deck fills. The answer to the question on the slide is the practical one: linear models are full of sums of squares, and we need one theorem that handles all of them.

### The route {#roadmap}

```mermaid
flowchart LR
  A["Cochran's theorem"] --> B["S², ANOVA, regression"]
  A --> C["x̄ and S² independent, and the converse"]
  B --> D["Exact t and F densities"]
  D --> E["Noncentral families and power"]
  E --> F["Order statistics, no normality"]
  F --> G["Counterexamples at each condition"]
```

Note:
Cochran's theorem comes first, with its applications. Then the independence of x bar and S squared, including the striking converse. Then the exact densities and their noncentral versions, which give exact power. Finally, one exact result that needs no normality at all, and a counterexample for every condition we used.

# Cochran's theorem

Rank additivity alone forces a normal sum of squares to split into independent chi-squares.

Note:
This section states the theorem, proves it in full through a short linear-algebra lemma, and applies it to the sample variance, analysis of variance, and a general covariance.

## Statement and proof

### The theorem {#cochran-statement book=s-cochran-s-theorem video=cochran}

Let $\mathbf Z \sim N(0, I_n)$ and $\|\mathbf Z\|^2 = \sum_{j=1}^{k} Q_j$, with $Q_j = \mathbf Z^\top A_j \mathbf Z$ and $A_j$ symmetric of rank $r_j$.

$$\sum_{j=1}^{k} r_j = n \quad\Longrightarrow\quad Q_j \sim \chi^2_{r_j}, \ \text{mutually independent}$$

- The identity for all $\mathbf z$ is equivalent to $\sum_j A_j = I_n$
- No positivity or idempotence is assumed

Note:
State the theorem carefully. The hypothesis is only that the quadratic forms add up to the squared length and their ranks add up to n. The equivalence with the matrices summing to the identity follows because a quadratic form determines its symmetric matrix by polarisation. Stress the second bullet: nothing says the matrices are projections. The lemma on the next slide shows rank additivity forces that.

### The lemma that carries it {#cochran-lemma book=d-a-complete-proof-of-cochran-s-theorem}

**Lemma.** If $\sum_j A_j = I_n$ and $\sum_j r_j = n$, each $A_j$ is an orthogonal projection and $A_iA_j = 0$ for $i \ne j$.

- Spectral form $A_j = U_jD_jU_j^\top$; stack $U = [U_1 \mid \cdots \mid U_k]$, square
- $I = UDU^\top$, so with $M = U^\top U$: $M = MDM$, hence $M = D^{-1}$
- Diagonal blocks of $M$ are $I_{r_j}$, so $D = I$ and $U$ is orthogonal

> [!QUESTION] Where does rank additivity enter?
> It makes $U$ square. Without it, $M$ need not be invertible and the argument collapses.

Note:
Walk through the lemma; it is short. Write each matrix by its non-zero eigenvalues. Because the ranks add to n, stacking the eigenvector blocks gives a square matrix U. The identity I equals U D U transpose makes U and D invertible, and a two-line manipulation gives M equals D inverse. Since M has ones on the diagonal and D inverse is diagonal, D is the identity and U is orthogonal. Each A j is then a projection onto its own block of orthonormal columns.

### From the lemma to the theorem {#cochran-proof book=s-cochran-s-theorem video=cochran-proof}

```mermaid
flowchart LR
  A["Ranks sum to n"] --> B["Each Aⱼ = UⱼUⱼᵀ, U orthogonal"]
  B --> C["W = UᵀZ is N(0, I)"]
  C --> D["Qⱼ = ‖Wⱼ‖², disjoint blocks"]
  D --> E["Qⱼ is χ² with rⱼ df, independent"]
```

With $\mathbf Z \sim N(\boldsymbol\mu, I_n)$, $Q_j$ is noncentral $\chi^2_{r_j}$ with $\lambda_j = \boldsymbol\mu^\top A_j \boldsymbol\mu$.

Note:
Rotate by U transpose. Rotational invariance of the standard normal makes the rotated vector again a vector of independent standard normals. Each quadratic form is the squared length of its own block of coordinates, so it is a chi-square with r j degrees of freedom, and blocks of disjoint coordinates are independent. The same proof with a non-zero mean gives independent noncentral chi-squares, which we need for power later.

## Applications

### The sample variance in one line {#cochran-variance book=s-cochran-s-theorem video=sample-variance}

$$\|\mathbf Z\|^2 = \mathbf Z^\top(I - n^{-1}J)\mathbf Z + \mathbf Z^\top(n^{-1}J)\mathbf Z$$

- $I - n^{-1}J$: projection onto $\{v : \sum_i v_i = 0\}$, rank $n-1$
- $n^{-1}J$: projection onto $(1,\dots,1)$, rank 1
- So $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, independent of $n(\bar X-\mu)^2/\sigma^2 \sim \chi^2_1$

> [!QUESTION] So what is $n - 1$, really?
> The dimension of the subspace that the constraint $\sum_i (X_i - \bar X) = 0$ leaves. Nothing more mysterious.

Note:
Here J is the all-ones matrix. The two matrices are complementary projections with ranks n minus one and one, which add to n. Cochran hands back both the chi-square result and the independence in one statement, with no MGF cancellation. The degrees of freedom are dimensions of subspaces. That interpretation is what generalises: a regression with p coefficients leaves n minus p dimensions for the residuals.

### One-way analysis of variance as a corollary {#anova book=d-a-complete-proof-of-cochran-s-theorem}

$G$ groups, $N$ observations, $X_{gi} \sim N(\mu_g, \sigma^2)$. Ranks $1 + (G-1) + (N-G) = N$, so

$$F = \frac{\sum_g n_g(\bar X_{g\cdot} - \bar X)^2/(G-1)}{\sum_{g,i}(X_{gi} - \bar X_{g\cdot})^2/(N-G)} \sim F_{G-1,\,N-G}(\lambda)$$

$$\lambda = \frac{\sum_g n_g(\mu_g - \bar\mu)^2}{\sigma^2}, \qquad \bar\mu = N^{-1}\textstyle\sum_g n_g\mu_g$$

- Numerator noncentral, denominator central; $\lambda = 0$ under $H_0$

Note:
The analysis of variance identity splits the total sum of squares about the grand mean into a between-groups piece and a within-groups piece. These are projections onto the group-indicator space with the constant removed, rank G minus one, and onto its orthogonal complement, rank N minus G. Add the rank-one projection onto the constant and the ranks sum to N. Cochran then gives the F-ratio, noncentral in the numerator under an alternative. We compute its power later in the deck.

### A general covariance {#general-covariance book=d-a-complete-proof-of-cochran-s-theorem}

For $\mathbf X \sim N(0, \Sigma)$, $\Sigma$ positive definite:

- $\mathbf X^\top A\mathbf X \sim \chi^2_r$ exactly when $A\Sigma A = A$, with rank $r$
- $A\Sigma B = 0$ implies $\mathbf X^\top A\mathbf X$ and $\mathbf X^\top B\mathbf X$ are independent
- This is the easy half of the Craig-Sakamoto theorem

> [!QUESTION] Is the converse true: independence forces $A\Sigma B = 0$?
> Yes, but it is the hard direction. Craig's 1943 argument was flawed, and several later published proofs had gaps.

Note:
Write X as Sigma to the half times Z. The quadratic form becomes Z transpose C Z with C equal to Sigma half A Sigma half. Its MGF is a product over eigenvalues of C, and matching it with a chi-square MGF forces C to be a projection, which unwinds to A Sigma A equals A. For independence, A Sigma B equals zero puts the two forms on orthogonal subspaces. Generalised least squares and any model with known error covariance use these conditions. The history of the necessity direction is a cautionary tale about published proofs.

# Independence of x̄ and S²

A second proof explains why it holds; a converse shows it holds only for the normal.

Note:
The independence of the sample mean and sample variance is the hinge of the t-distribution. Here we prove it a second way and then prove that it characterises the normal family.

### A second proof, by Basu's theorem {#basu book=d-independence-of-the-mean-and-variance-and-its-converse}

Fix $\sigma^2$; consider $N(\mu,\sigma^2)$, $\mu \in \mathbb R$.

- $\bar X$ is complete and sufficient for $\mu$
- Residuals $(X_i - \bar X)$ are unchanged by shifting all $X_i$, so $S^2$ is ancillary
- Basu: a complete sufficient statistic is independent of every ancillary
- So $\bar X$ and $S^2$ are independent; $\sigma^2$ was arbitrary

Note:
This proof explains why the fact holds, rather than verifying it. The sample mean carries all the information about location, and S squared carries none. Basu's theorem, treated in the chapter on sufficiency, says such a pair must be independent. Mention that this proof uses no matrices at all, which makes it the one to remember when the geometry is not to hand.

### The converse: Lukacs, 1942 {#lukacs book=d-independence-of-the-mean-and-variance-and-its-converse}

**Theorem.** If $X_1,\dots,X_n$, $n \ge 2$, are i.i.d. with finite $\sigma^2 > 0$, and $\bar X$ is independent of $S^2$, then the $X_i$ are normal.

Expanding $(n-1)S^2$ and using independence with $\varphi(t) = \mathbb E[e^{itX_1}]$:

$$\frac{d^2}{dt^2}\log\varphi(t) = -\sigma^2 \quad\Longrightarrow\quad \varphi(t) = \exp\left(i\mu t - \frac{\sigma^2 t^2}{2}\right)$$

- One sample size $n \ge 2$ is enough

Note:
Multiply the expansion of n minus one S squared by the exponential of i t times the sum, and take expectations two ways. Term by term gives an expression in phi and its derivatives. Independence gives sigma squared times phi to the n. Equating them gives a differential equation: the second derivative of log phi is constant. Integrating gives the normal characteristic function on an interval, and a continuity argument extends it to the whole line. The message is that the exact t-distribution is a property of the normal family, not a device that extends.

### Zero correlation is not independence {#zero-correlation book=d-counterexamples-at-each-condition}

Symmetric population: $\mu_3 = 0$, so $\operatorname{Cov}(\bar X, S^2) = \mu_3/n = 0$. Still dependent.

- Uniform on $(0,1)$, $n = 2$: $\bar X = (X_1+X_2)/2$, $S^2 = (X_1-X_2)^2/2$
- If $\bar X < 1/4$, both values are below $1/2$, so $S^2 < 1/8$
- $P(S^2 > 1/8,\ \bar X < 1/4) = 0$, but $P(S^2 > 1/8)\,P(\bar X < 1/4) = 1/32$

> [!QUESTION] Does a symmetric population make the t-distribution exact?
> No. Symmetry removes the correlation, but Lukacs rules out exact independence.

Note:
This is a clean counterexample to a common belief. Zero covariance between the mean and the variance does not give independence. In the uniform case with two observations, a small mean forces both observations into the lower half, which caps the spread. The joint probability is zero while the product of marginals is one thirty-second. Symmetry helps the t-test in practice, as the undergraduate tier's simulations show, but it never makes the t-distribution exact.

# Exact densities and power

A change of variables gives the t and F densities; shifting the normal gives their noncentral versions and exact power.

Note:
We write the densities down, then move from the null to the alternative, which is where power lives.

## The densities

### The t density {#t-density book=s-densities-of-t-and-f-by-transformation video=t-density}

$$f_T(t) = \frac{\Gamma\!\left(\frac{\nu+1}{2}\right)}{\sqrt{\nu\pi}\,\Gamma\!\left(\frac{\nu}{2}\right)}\left(1 + \frac{t^2}{\nu}\right)^{-\frac{\nu+1}{2}}$$

- Change variables $(z, v) \to (t, v)$ with $z = t\sqrt{v/\nu}$; Jacobian $\sqrt{v/\nu}$
- Integrate $v$ out against the $\chi^2_\nu$ density: a Gamma integral
- $t_\nu \xrightarrow{d} N(0,1)$ by $V/\nu \xrightarrow{p} 1$ and Slutsky

Note:
One change of variables does it. Map the independent pair Z and V to T and V. The Jacobian of z equals t root v over nu is root v over nu. The joint density then has v appearing as a Gamma kernel, with rate one half times one plus t squared over nu, so integrating v out leaves the closed form. Polynomial tail decay of order t to the minus nu plus one is visible directly, which is why moments of order nu and above do not exist.

### The F density, through the Beta {#f-density book=d-the-t-and-f-densities-with-the-jacobians-written-out video=f-density}

With $a = d_1/2$, $c = d_2/2$: $B = U/(U+V) \sim \operatorname{Beta}(a,c)$, independent of $U+V$.

$$f_F(x) = \frac{1}{\mathrm B(a,c)}\left(\frac{d_1}{d_2}\right)^{a}\frac{x^{a-1}}{(1 + d_1x/d_2)^{a+c}}, \qquad x > 0$$

> [!QUESTION] Why go through the Beta at all?
> It shows F tails and Beta tails are the same computation, and gives $\mathbb E[F] = d_2/(d_2-2)$ for $d_2 > 2$ at once.

Note:
Change variables from U and V to their sum and the proportion B. The Jacobian is s, and the joint density factorises into a Beta kernel in b and a chi-square kernel in s. So the proportion is Beta and independent of the total. F is d two over d one times B over one minus B, and a one-dimensional change of variables gives the density. The Beta route is worth the detour because it makes F tails and Beta tails one computation.

## Noncentrality and power

### Noncentral chi-square {#noncentral book=s-noncentral-distributions-and-statistical-power video=noncentral}

$Z_i \sim N(\mu_i, 1)$ independent: $\sum_i Z_i^2 \sim \chi^2_\nu(\lambda)$, $\lambda = \sum_i \mu_i^2$, mean $\nu + \lambda$, variance $2\nu + 4\lambda$.

```mermaid
xychart-beta
  title "χ² with 4 df: λ = 0 vs λ = 3"
  x-axis "value" [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15, 16.5, 18, 19.5]
  y-axis "density" 0 --> 0.2
  line [0.000, 0.177, 0.167, 0.119, 0.075, 0.044, 0.025, 0.014, 0.007, 0.004, 0.002, 0.001, 0.001, 0.000]
  line [0.000, 0.066, 0.098, 0.105, 0.096, 0.080, 0.063, 0.047, 0.034, 0.024, 0.016, 0.011, 0.007, 0.005]
```

Note:
Every result so far assumed the null. Under an alternative, the normals have non-zero means and the sum of squares becomes noncentral chi-square. With four degrees of freedom and lambda three, the mean moves from four to seven and the density shifts right and flattens, as the second curve shows. Noncentral t and F come from the same constructions with a shifted normal in place of the central one.

### The Poisson mixture {#poisson-mixture book=d-the-noncentral-chi-square-as-a-poisson-mixture}

Take $\boldsymbol\mu = (\sqrt\lambda, 0, \dots, 0)$ by rotational invariance. Then

$$M_Q(s) = (1-2s)^{-\nu/2}\exp\!\left(\frac{\lambda s}{1-2s}\right) = \sum_{m=0}^\infty e^{-\lambda/2}\frac{(\lambda/2)^m}{m!}(1-2s)^{-(\nu+2m)/2}$$

- So $\chi^2_\nu(\lambda) = \chi^2_{\nu + 2M}$ with $M \sim \operatorname{Poisson}(\lambda/2)$
- Hence stochastically increasing in $\lambda$: power rises with noncentrality

Note:
Rotational invariance lets us put all the mean in one coordinate. Completing the square in a Gaussian integral gives the MGF, and expanding the exponential term turns it into a Poisson mixture of central chi-square MGFs. The mixture form does real work: since both the central family and the Poisson are stochastically increasing, the power of any chi-square test increases with lambda. The same holds for noncentral F in its numerator noncentrality.

### Exact power of a t-test {#t-power book=d-the-noncentral-chi-square-as-a-poisson-mixture video=power}

Two-sided, $\alpha = 0.05$, $n = 16$: $T \sim t_{15}(\delta\sqrt n/\sigma)$; critical value 2.131.

```mermaid
xychart-beta
  title "Power vs effect size in σ units, n = 16"
  x-axis "effect δ/σ" [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5]
  y-axis "power" 0 --> 1
  line [0.050, 0.155, 0.465, 0.801, 0.962, 0.997, 1.000]
  line [0.050, 0.170, 0.516, 0.851, 0.979, 0.999, 1.000]
```

Lower curve: exact noncentral $t$. Upper: normal approximation. At $0.75\sigma$: 0.801 vs 0.851.

Note:
Here is the payoff. Against an effect of 0.75 sigma with sixteen observations, the noncentrality is three, and the exact power is about 0.801. The normal approximation says 0.851, overstating by five points because it ignores the variability of S. The smallest n giving ninety percent power for that effect is 21, with power about 0.905. The lecture video works the one-sided version: effect half a sigma, critical value 1.753, noncentrality two, power about 0.604.

### Exact power of an analysis of variance {#anova-power book=d-the-noncentral-chi-square-as-a-poisson-mixture}

$G = 3$ groups of 10, means $\bar\mu - 0.5\sigma$, $\bar\mu$, $\bar\mu + 0.5\sigma$: $\lambda = 5$, $F_{2,27,0.05} \approx 3.354$.

$$\text{power} = \sum_{m=0}^\infty e^{-2.5}\frac{2.5^m}{m!}\,P\!\left(F_{2+2m,27} > \frac{2 \times 3.354}{2+2m}\right) \approx 0.458$$

- 21 per group: $\lambda = 10.5$, power about 0.815, the smallest reaching 80%

> [!QUESTION] Is this what power software computes?
> Yes. Every package reporting power for a t-test or F-test evaluates one of these noncentral tails, exactly.

Note:
Conditional on the Poisson count m, the numerator is a central chi-square with two plus two m degrees of freedom, so each term is a central F tail any library evaluates. Averaging over a Poisson with mean 2.5 gives about 0.458, which agrees with a direct noncentral F routine. The m equals zero term contributes the size of the test, scaled by its Poisson weight. Raising the design to 21 per group doubles lambda and lifts power to about 0.815.

# Where normality ends

One exact result needs no normality; everything else has a counterexample at each condition.

Note:
We close the content with the boundaries: order statistics, which are exact for any continuous population, and the specific ways the normal-theory results fail.

## Exact without normality

### Order statistics {#order-statistics book=s-the-sampling-distribution-of-order-statistics video=order-statistics}

For i.i.d. continuous $X_i$ with density $f$ and distribution function $F$:

$$f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,(n-k)!}\,F(x)^{k-1}\bigl[1-F(x)\bigr]^{n-k} f(x)$$

- The factor counts $k-1$ below $x$, one at $x$, $n-k$ above
- No normality anywhere; $k = 1$ and $k = n$ give the minimum and maximum
- For a normal population $F = \Phi$, so quantiles are computed numerically

Note:
This is the one exact sampling distribution in the chapter that needs no normality. The combinatorial factor counts the arrangements that put k minus one observations below x, one at x, and the rest above. The irony for normal data is that this exact density has no simpler closed form, because Phi has none, so normal order-statistic quantiles are tabulated numerically, unlike those of x bar and S squared.

### The Beta representation {#order-beta book=d-order-statistics-without-normality}

$U_i = F(X_i)$ are i.i.d. uniform, so $F(X_{(k)}) \sim \operatorname{Beta}(k, n-k+1)$, mean $k/(n+1)$.

```mermaid
xychart-beta
  title "Uniform order statistics, n = 5: k = 1, 3, 5"
  x-axis "u" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "density" 0 --> 5
  line [5.00, 3.28, 2.05, 1.20, 0.65, 0.31, 0.13, 0.04, 0.01, 0.00, 0.00]
  line [0.00, 0.24, 0.77, 1.32, 1.73, 1.88, 1.73, 1.32, 0.77, 0.24, 0.00]
  line [0.00, 0.00, 0.01, 0.04, 0.13, 0.31, 0.65, 1.20, 2.05, 3.28, 5.00]
```

Note:
The probability integral transform turns any continuous sample into a uniform one while keeping the order. For uniforms, the k-th order statistic is below u exactly when at least k observations are, a binomial tail, and differentiating gives the Beta density. The three curves are the minimum, the median, and the maximum of five uniforms. The original density for any population follows by changing variables back.

### A distribution-free interval for the median {#median-interval book=d-order-statistics-without-normality}

$X_{(j)} \le m < X_{(k)}$ means between $j$ and $k-1$ observations fall below the median $m$:

$$P\bigl(X_{(j)} \le m < X_{(k)}\bigr) = \sum_{i=j}^{k-1}\binom ni 2^{-n}$$

- $n = 15$, $j = 4$, $k = 12$: coverage 0.9648, for any continuous population

> [!QUESTION] When would I prefer this to a t-interval?
> When the data are skewed or heavy-tailed and the median is the quantity of interest. Its coverage comes from counting, not from shape.

Note:
Each observation falls below the median with probability one half, independently, so the count below the median is binomial with parameters n and one half. The coverage of the interval between two order statistics is a binomial sum, exact whatever the population. For fifteen observations, the fourth to the twelfth order statistic gives 96.48 percent coverage. This is the exactness that survives without normality, and it is the seed of rank methods later in the course.

## Counterexamples at each condition

### Non-normal data give a different exact answer {#exponential book=s-where-the-conditions-bite video=exponential}

- Exponential, rate 1: $\sum_i X_i \sim \operatorname{Gamma}(n, 1)$, so $\bar X \sim \operatorname{Gamma}(n, n)$ for every $n$
- Never normal at any finite $n$
- t-statistic, $n = 10$, against $\pm 1.833$ from $t_9$: about 13% below, 1.4% above
- The t formula promises 5% in each tail

> [!WARNING]
> Using $t_{n-1}$ or $\chi^2_{n-1}$ here computes the wrong probability. The $t$ error is large at small $n$ and shrinks as $n$ grows; the $\chi^2$ error does not shrink.

Note:
For exponential data the sum is exactly Gamma, so the mean is exactly Gamma distributed for every sample size. A large-sample argument only shows its shape approaches the normal, which is next chapter's subject. Simulating the t-statistic for ten exponential observations gives a left-skewed distribution: about thirteen percent beyond minus 1.833 and 1.4 percent beyond plus 1.833, where the t-table promises five percent each.

### Special to the normal, and fixed in advance {#special-to-normal book=s-where-the-conditions-bite video=special-to-normal}

- Independence of $\bar X$ and $S^2$ characterises the normal family
- So no repair makes $t$ exact for other populations
- Cochran assumes the $A_j$ are fixed, not chosen from the data
- With unequal or estimated error variances, the residual sum of squares no longer splits cleanly
- Regression F-tests are exact only in the homoscedastic, fixed-design case

Note:
Two conditions bite here. First, the rotational symmetry behind Cochran's theorem belongs to the normal alone, as Lukacs showed, so the t-distribution is not a robust approximation waiting to be extended. Second, Cochran's theorem assumes the quadratic forms are fixed before seeing the data. Heteroscedastic or estimated-variance models break the clean split, and the exact F-tests that regression software prints rely on the homoscedastic, fixed-design case.

### Independent observations: a small correlation, a large error {#equicorrelated book=d-counterexamples-at-each-condition}

Equicorrelated normal sample, covariance $\sigma^2[(1-\rho)I + \rho J]$, as from a shared batch effect:

$$\frac{\sqrt n(\bar X - \mu)}{S} \sim \sqrt{\frac{1 + (n-1)\rho}{1-\rho}}\; t_{n-1}$$

- $n = 20$, $\rho = 0.1$: factor about 1.795
- A nominal 5% t-test rejects a true null with probability about 0.258

> [!QUESTION] Would I notice a correlation of 0.1?
> Probably not in a scatter plot. Yet it multiplies the error rate by about five.

Note:
Cochran's general-covariance conditions tell us exactly what happens. With equicorrelation, the centring projection still annihilates the shared component, so S squared stays a scaled chi-square independent of x bar, but the variance of x bar is inflated. The t-statistic becomes an exact multiple of a t variable. With twenty observations and correlation 0.1 the multiplier is about 1.8, and the true size jumps from five percent to about twenty-six percent. A shared batch effect must be modelled, not ignored.

# Summary

The theorems, their conditions, a map of when each applies, and what the next chapter answers.

Note:
Four closing slides: the key results, the conditions table, a decision map, and the bridge to large samples.

### Key results {#key-results book=s-stepping-up video=where-next}

- Cochran: ranks adding to $n$ give independent chi-squares; $n-1$ is a dimension
- $\bar X \perp S^2$ by rotation or by Basu, and only for the normal (Lukacs)
- $t$ and $F$ densities follow from one change of variables each
- Noncentral versions give exact power, through a Poisson mixture
- Order statistics are exact for any continuous population

Note:
Each bullet is a theorem from today. Cochran explains the degrees of freedom and the independence. The converse explains why there is no exact t-distribution outside the normal family. The densities and their noncentral versions give exact power, which is what sample-size software computes. And order statistics give the one exact distribution-free result in the chapter.

### Results and the conditions they need {#conditions-table book=s-where-the-conditions-bite}

| Result | Needs |
|---|---|
| Cochran, central | $N(0, I_n)$, fixed $A_j$, ranks sum to $n$ |
| Cochran, general $\Sigma$ | $A\Sigma A = A$; $A\Sigma B = 0$ for independence |
| Exact $t$ and $F$ | Normal, independent, equal variances for pooling |
| Noncentral power | The same, at a stated alternative |
| Order statistics | Continuous, i.i.d. only |

Note:
This is the slide to check before quoting any exact result. Every row except the last requires normality and independence. Pooled two-sample procedures also need equal variances; without them there is no exact pivot, the Behrens-Fisher problem, and Welch's method is an approximation. The last row is the outlier, needing only a continuous i.i.d. sample.

### Which tool when {#which-when}

```mermaid
flowchart TD
  A["Statistic of interest"] --> B["Quadratic form of normal data?"]
  B -->|yes| C["Cochran: χ², t, F exactly"]
  C --> D["Need power? Use noncentral versions"]
  B -->|no| E["Order statistic, continuous data?"]
  E -->|yes| F["Beta representation, exact"]
  E -->|no| G["Large-sample theory: next chapter"]
```

Note:
This map organises the chapter as a framework. If your statistic is a quadratic form in normal data, Cochran gives exact central distributions under the null and noncentral ones under alternatives. If it is an order statistic from a continuous population, the Beta representation is exact. Anything else, a correlation, a nonlinear estimator, a statistic from non-normal data, needs large-sample theory or resampling.

### What comes next {#whats-next book=s-stepping-up}

- Every exact result except order statistics assumed a normal population
- Most statistics of interest have no closed-form sampling distribution
- Next chapter, **Large samples**: why so much becomes normal as $n$ grows
- Later: bootstrap, Edgeworth refinements, and high-dimensional failures

> [!QUESTION] Can I trust a benchmark score in machine learning the same way?
> It is a sample mean, so it has a standard error. It is rarely reported, which the research tier takes up.

Note:
Close with the boundary. The exact theory we built is specific to normal data. The reason these tools still work so often is a theorem about large samples, which the next chapter proves. The research tier asks when to trust an asymptotic approximation, when to refine it with a bootstrap or an Edgeworth expansion, and what happens when the dimension grows with the sample size. Invite questions.
