---
title: Transformations and generating functions
subtitle: From known ingredients to the distribution of a sum, a ratio, or a random total
notes: |
  You already know the standard families one at a time. Today we learn to build new distributions from them: squares, ratios, sums, and sums with a random number of terms.
---

# Introduction

Known ingredients, unknown result.

Note:
This section sets up the question, recalls the five facts we lean on, and lays out the route from one variable to random sums.

### The question behind the chapter {#hook}

- One customer's service time is known; what about five customers?
- Two independent noisy signals are normal; what is their ratio?
- An insurer knows claim sizes and claim counts; what is the monthly total?

> [!KEY]
> Each quantity is a function of variables you already understand. This chapter gives the procedure that finds its distribution.

Note:
Open with the three situations, because each maps to a section: the sum of service times is convolution or the mgf, the ratio is the Jacobian with an auxiliary variable, and the monthly total is a random sum. The previous chapter named these methods in a paragraph each. Today each one becomes a procedure you can run on an exam paper or in code. We finish on the insurer, with real numbers.

### What you already know {#already-know book=s-what-you-already-know}

- Monotone $g$: $f_Y(y) = f_X(g^{-1}(y))\,\lvert (g^{-1})'(y)\rvert$
- One-to-one $(X, Y) \to (U, V)$: multiply by $\lvert J\rvert$, $J = \partial(x,y)/\partial(u,v)$
- Independent sums: $M_{X+Y}(t) = M_X(t)M_Y(t)$, and an mgf pins down its law
- Gamma($\alpha, \lambda$) has mgf $(\lambda/(\lambda - t))^\alpha$; $\chi^2_k$ is Gamma($k/2, 1/2$)
- $\mathbb{E}[Y] = \mathbb{E}[\mathbb{E}[Y \mid X]]$

Note:
Five facts carry the whole talk. The first three come from the random variables, moments, and several-variables chapters, and today we use them in anger. The Gamma fact matters because Gamma is the family that keeps reappearing: exponentials add to it, chi-square is a special case, and Beta comes out of a ratio of two of them. The last fact, conditioning, is how we handle a sum with a random number of terms.

### The road ahead {#roadmap}

The talk climbs from one variable to random sums.

```mermaid
flowchart LR
  A["One variable"] --> B["Two variables + auxiliary"]
  B --> C["Convolution"]
  C --> D["pgf and random sums"]
  D --> E["mgf as identifier"]
  E --> F["Insurer example"]
```

Note:
We start with a single variable, where the cdf method always works and the change-of-variable formula is its shortcut. Then two variables, where a second, auxiliary variable makes the Jacobian method work. Sums get their own tool, convolution. Convolution gets tedious, so we switch to generating functions, which turn sums into products. We end on a compound Poisson payout where everything meets.

# One variable

Note:
This section turns the cdf method into a habit and shows where the shortcut formula comes from and where it breaks.

### The cdf method always works {#cdf-method book=s-the-cdf-method-and-the-change-of-variable-formula}

$U \sim \text{Uniform}(0, 1)$, $Y = -2\ln U$. The map is decreasing, so $Y \le y \iff U \ge e^{-y/2}$:

$$F_Y(y) = 1 - e^{-y/2}, \qquad f_Y(y) = \tfrac12 e^{-y/2}, \quad y > 0$$

- Exponential with mean 2, which is Gamma($1, 1/2$), which is $\chi^2_2$
- We reuse this fact for Box–Muller

Note:
Three steps: rewrite the event about Y as an event about U, compute its probability, differentiate. Stress the reversal of the inequality. Because minus two log is decreasing, Y small means U large. Students who skip that step get one minus the right answer. Point out the three names for the same distribution. We will need the chi-square-two identity later, when we turn two uniforms into two normals.

### Where the absolute value comes from {#abs-value book=s-the-cdf-method-and-the-change-of-variable-formula}

- Increasing $g$: differentiate $F_X(g^{-1}(y))$
- Decreasing $g$: differentiate $1 - F_X(g^{-1}(y))$, and the minus signs cancel

$$f_Y(y) = f_X\big(g^{-1}(y)\big)\left\lvert \frac{d}{dy}g^{-1}(y)\right\rvert$$

> [!QUESTION] Why an absolute value rather than two formulas?
> A density can't be negative. The absolute value folds the decreasing case, with its extra minus sign, into one rule.

Note:
Derive both cases on the board in two lines each. The increasing case gives a positive derivative directly. The decreasing case starts from one minus the cdf, and the chain rule produces a negative derivative of the inverse, so the two minus signs cancel. Writing the absolute value lets one formula cover both. Check it on the previous slide: the inverse is e to the minus y over two, its derivative is negative, and its absolute value is the density we found.

### Linear maps keep the shape {#linear-maps book=s-the-cdf-method-and-the-change-of-variable-formula}

For $Y = aX + b$ with $a \ne 0$:

$$f_Y(y) = \frac{1}{\lvert a\rvert}\,f_X\!\left(\frac{y - b}{a}\right)$$

- A linear function of a normal is normal
- Standardising, $(X - \mu)/\sigma$, is this formula with $a = 1/\sigma$

> [!QUESTION] Does a linear map keep every family?
> No. It keeps location-scale families such as the normal. A linear shift of a Poisson is no longer Poisson, since its values leave the non-negative integers.

Note:
This is the most used special case, and it is why z-scores work. The factor one over the absolute value of a rescales the height so the area stays one. Contrast with the Poisson: shifting it by a constant moves its support, so it is no longer Poisson. Scaling a Gamma, by contrast, keeps it Gamma with a new rate, which we prove later with the mgf.

### When the map folds over {#not-one-to-one book=s-transformations-that-are-not-one-to-one}

Add the contributions of every preimage:

$$f_Y(y) = \sum_{x_i:\, g(x_i) = y} \frac{f_X(x_i)}{\lvert g'(x_i)\rvert}$$

For $Z \sim N(0,1)$ and $Y = Z^2$, the preimages $\pm\sqrt y$ each give $\phi(\sqrt y)/(2\sqrt y)$:

$$f_Y(y) = \frac{1}{\sqrt{2\pi}}\,y^{-1/2}e^{-y/2}, \quad y > 0$$

This is Gamma($1/2, 1/2$), so $Z^2 \sim \chi^2_1$.

Note:
Squaring sends z and minus z to the same y, so the probability near y arrives from two places. Apply the monotone formula on each branch and add. The result is the chi-square with one degree of freedom, a fact the standard families chapter asked you to accept on trust. Now it has a two-line proof. This fact and the Gamma sum rule together give chi-square with k degrees of freedom.

### An asymmetric support changes the count {#asymmetric-square book=s-transformations-that-are-not-one-to-one}

$X \sim \text{Uniform}(-1, 2)$, $Y = X^2$: two preimages below 1, one above.

```mermaid
xychart-beta
  title "Density of Y = X² for X ~ Uniform(−1, 2)"
  x-axis "y" ["0.25", "0.5", "0.75", "1", "1.5", "2", "3", "4"]
  y-axis "f(y)" 0 --> 0.7
  line [0.667, 0.471, 0.385, 0.333, 0.136, 0.118, 0.096, 0.083]
```

> [!QUESTION] Why does the density drop by half at y = 1?
> Above 1, only the positive root lies in the support, so one branch stops contributing.

Note:
The density is one over three root y below 1, from two branches, and one over six root y between 1 and 4, from one branch. The chart shows the halving at y equals 1. The check that catches the usual mistake: the two pieces integrate to two thirds and one third, which add to one. Writing the two-branch formula on the whole range gives four thirds, which flags the error immediately.

# Two variables

Note:
This section handles a single function of two variables by adding a second function, applying the Jacobian, and integrating the extra variable away.

### The auxiliary-variable recipe {#recipe book=s-two-variables-and-an-auxiliary-variable}

One function $U = g(X, Y)$ isn't invertible, so add a partner $V$.

```mermaid
flowchart LR
  A["Choose V so (x,y) ↔ (u,v) is one-to-one"] --> B["Solve x(u,v), y(u,v); find J"]
  B --> C["f(u,v) = f(x,y)·|J| on the new support"]
  C --> D["Integrate v out"]
```

> [!TIP]
> Pick $V$ to make the inverse and the last integral easy: often the denominator or the sum.

Note:
Walk the four boxes. The key idea is that the Jacobian method needs as many outputs as inputs, so we invent one. Its choice is free, and a good one makes the algebra short. The third box carries the most common error in these exam problems: forgetting to transform the support. Write the new support explicitly every time, before integrating anything.

### Ratios, and why normals give a Cauchy {#ratios book=s-two-variables-and-an-auxiliary-variable}

$Z = X/Y$, $W = Y$: $x = zw$, $y = w$, $J = w$.

$$f_Z(z) = \int_{-\infty}^{\infty} \lvert w\rvert\, f_{X,Y}(zw, w)\,dw$$

For independent $N(0, 1)$, this gives $f_Z(z) = 1/[\pi(1 + z^2)]$: standard Cauchy.

> [!QUESTION] The ratio is symmetric about 0, so isn't its mean 0?
> No. The tails decay like $1/z^2$, so $\mathbb{E}\lvert Z\rvert$ is infinite and the mean does not exist.

Note:
Do the integral live. The integrand is the absolute value of w times e to the minus w squared times one plus z squared over two, over two pi. The absolute value makes it twice the integral over positive w, which gives two over one plus z squared. Divide by two pi. The punchline is that a ratio of two perfectly well-behaved normals has no mean. Ratios of noisy measurements in practice inherit this fragility when the denominator can come close to zero.

### Beta from two Gammas {#beta-from-gammas book=s-two-variables-and-an-auxiliary-variable}

$X \sim \text{Gamma}(\alpha, \lambda)$, $Y \sim \text{Gamma}(\beta, \lambda)$ independent. Take $U = X/(X+Y)$, $V = X + Y$, so $x = uv$, $y = (1-u)v$, $J = v$:

$$f_{U,V}(u, v) = \frac{u^{\alpha-1}(1-u)^{\beta-1}}{B(\alpha, \beta)}\cdot\frac{\lambda^{\alpha+\beta}v^{\alpha+\beta-1}e^{-\lambda v}}{\Gamma(\alpha+\beta)}$$

on $0 < u < 1$, $v > 0$.

Note:
Compute the Jacobian on the board: the partials of x are v and u, the partials of y are minus v and one minus u, so the determinant is v times one minus u plus u times v, which is v. Substitute into the product of the two Gamma densities. The powers of v collect to alpha plus beta minus one, the exponentials collect to e to the minus lambda v, and the constants rearrange into a Beta constant times a Gamma constant.

### What the factorisation tells you {#beta-meaning book=s-two-variables-and-an-auxiliary-variable}

- $U \sim \text{Beta}(\alpha, \beta)$
- $V \sim \text{Gamma}(\alpha + \beta, \lambda)$
- $U$ and $V$ are independent: the density factors on a rectangle
- The common rate $\lambda$ drops out of $U$

> [!QUESTION] Is a proportion always independent of the total?
> No. This needs Gammas with a common rate. With different rates, the joint density does not factor.

Note:
Spell out the independence argument. A joint density that is a function of u times a function of v, on a product region, means independence. This is the reason JAM and GATE love this problem: the answer is a named family, and the independence is a bonus. It also proves that a sum of two Gammas with a common rate is Gamma, with no mgf needed.

### Box–Muller: two uniforms make two normals {#box-muller book=s-two-variables-and-an-auxiliary-variable}

Polar coordinates, $S = X^2 + Y^2$: the Jacobian is $1/2$, and $f_{S,\Theta} = \tfrac12 e^{-s/2}\cdot\tfrac{1}{2\pi}$.

```mermaid
flowchart LR
  U1["U₁ ~ Uniform(0,1)"] --> S["S = −2 ln U₁"]
  U2["U₂ ~ Uniform(0,1)"] --> T["Θ = 2π U₂"]
  S --> X["X = √S cos Θ"]
  T --> X
  S --> Y["Y = √S sin Θ"]
  T --> Y
```

Note:
The polar change shows that, for two independent standard normals, the squared radius is exponential with mean 2 and the angle is uniform, independent of each other. Run the map backwards. The first slide of the one-variable section showed that minus two log of a uniform is exponential with mean 2. So two uniforms give a radius and an angle, and the radius and angle give two independent normals. Many random number libraries have used this or a close variant.

# Sums and generating functions

Note:
This section treats sums: first directly by convolution, then through generating functions that turn convolution into multiplication.

### Convolution {#convolution book=s-convolution-for-sums}

$Z = X + Y$ with $W = X$ has $\lvert J\rvert = 1$. For independent $X$ and $Y$:

$$p_Z(z) = \sum_{k} p_X(k)\,p_Y(z - k), \qquad f_Z(z) = \int f_X(x)\,f_Y(z - x)\,dx$$

- Two Exponential($\lambda$): $\int_0^z \lambda^2 e^{-\lambda z}\,dx = \lambda^2 z\,e^{-\lambda z}$, Gamma($2, \lambda$)
- Two Poissons: the binomial theorem gives Poisson($\lambda_1 + \lambda_2$)

Note:
Convolution is the auxiliary-variable recipe with the simplest possible Jacobian. Read the formula aloud: to land at z, the first variable takes some value x and the second must supply z minus x; add over every x. For two exponentials the exponentials combine into one that does not depend on x, so the integral is length times height. For Poissons, the sum over k is a binomial expansion of lambda one plus lambda two to the n.

### Where the work lies: the limits {#triangle book=s-convolution-for-sums}

Two independent Uniform(0, 1): $f_Z(z) = z$ on $(0, 1)$, $2 - z$ on $(1, 2)$.

```mermaid
xychart-beta
  title "Density of the sum of two Uniform(0, 1)"
  x-axis "z" ["0", "0.25", "0.5", "0.75", "1", "1.25", "1.5", "1.75", "2"]
  y-axis "f(z)" 0 --> 1.1
  line [0, 0.25, 0.5, 0.75, 1, 0.75, 0.5, 0.25, 0]
```

> [!QUESTION] Why two formulas?
> The range of $x$ where both densities are positive changes at $z = 1$.

Note:
Write the two conditions, zero less than x less than one and zero less than z minus x less than one. For z below one they give zero to z, so the integral is z. For z above one they give z minus one to one, so it is two minus z. The integrand is the constant one; all the work is in the limits. That is the general lesson about convolution: the formula is easy, and the case analysis on the support is where marks are lost.

### Probability generating functions {#pgf book=s-probability-generating-functions}

For $X$ on $\{0, 1, 2, \dots\}$:

$$G_X(s) = \mathbb{E}[s^X] = \sum_{k} p_X(k)\,s^k, \qquad \lvert s\rvert \le 1$$

- $p_X(k) = G_X^{(k)}(0)/k!$: the pmf is the coefficients
- $G'(1) = \mathbb{E}[X]$, $G''(1) = \mathbb{E}[X(X-1)]$
- $\operatorname{Var}(X) = G''(1) + G'(1) - G'(1)^2$
- Independent sums: $G_{X+Y} = G_X G_Y$

Note:
The pgf stores the whole pmf as power series coefficients, so it exists for every count and needs no tail condition. Derivatives at zero read off probabilities; derivatives at one read off factorial moments. Warn about the variance formula: the second derivative is the second factorial moment, not the second moment, so you must add back the first derivative. The relation to the mgf is that the mgf is the pgf evaluated at e to the t.

### The counting families in one table {#pgf-table book=s-probability-generating-functions}

The following pgfs cover most exam problems.

| Distribution | $G_X(s)$ |
|---|---|
| Bernoulli($p$) | $1 - p + ps$ |
| Binomial($n, p$) | $(1 - p + ps)^n$ |
| Poisson($\lambda$) | $e^{\lambda(s-1)}$ |
| Geometric($p$) on $\{1, 2, \dots\}$ | $ps/[1 - (1-p)s]$ |

> [!QUESTION] Why learn the pgf when the mgf exists?
> For counts, the pgf composes cleanly in random sums and reads off probabilities as coefficients.

Note:
Point out that the binomial row is the Bernoulli row to the nth power, which is the pgf proof that a binomial is a sum of n independent Bernoulli trials. The Poisson row is the one to memorise, because it composes beautifully. The geometric row counts trials up to and including the first success, matching the convention in the standard families chapter.

### Random sums compose {#random-sums book=s-random-sums}

$S = X_1 + \dots + X_N$, $X_i$ i.i.d., $N$ independent of them. Condition on $N$:

$$G_S(s) = G_N\big(G_X(s)\big), \qquad M_S(t) = G_N\big(M_X(t)\big)$$

$$\mathbb{E}[S] = \mathbb{E}[N]\,\mathbb{E}[X], \qquad \operatorname{Var}(S) = \mathbb{E}[N]\operatorname{Var}(X) + \operatorname{Var}(N)\,\mathbb{E}[X]^2$$

> [!QUESTION] Where does the second variance term come from?
> From not knowing how many terms you add. Fix $N$ and it vanishes.

Note:
Given N equals n, the expectation of s to the S is G of X to the n. Averaging that over N is exactly the pgf of N evaluated at G of X. The mgf version handles continuous terms such as claim sizes. The variance formula is the law of total variance: the first term is the average conditional variance, the second is the variance of the conditional mean, N times the mean of X.

### Thinning and family trees {#thinning book=s-random-sums}

$N \sim \text{Poisson}(\lambda)$ arrivals, each kept with probability $p$:

$$G_S(s) = e^{\lambda(1 - p + ps - 1)} = e^{\lambda p(s - 1)}$$

- The kept arrivals are Poisson($\lambda p$)
- Branching processes: a line dies out with probability equal to the smallest root of $G(s) = s$ in $[0, 1]$

> [!KEY]
> A Poisson stream filtered at random stays Poisson.

Note:
Thinning is the result to remember from this section. A shop's arrivals are Poisson, each customer buys with some probability, so the number of buyers is Poisson too. The same composition of pgfs drives branching processes, where each generation is a random sum over the previous one. The extinction result appears in the practice problems with a worked quadratic.

### The mgf as an identifier {#mgf-identifier book=s-moment-generating-functions-as-identifiers}

Multiply the mgfs, then recognise the product.

| Independent terms | Sum |
|---|---|
| Binomial($n_i, p$), common $p$ | Binomial($\sum n_i, p$) |
| Poisson($\lambda_i$) | Poisson($\sum\lambda_i$) |
| $N(\mu_i, \sigma_i^2)$, weights $a_i$ | $N(\sum a_i\mu_i, \sum a_i^2\sigma_i^2)$ |
| Gamma($\alpha_i, \lambda$), common $\lambda$ | Gamma($\sum\alpha_i, \lambda$) |
| $\chi^2_{k_i}$ | $\chi^2_{\sum k_i}$ |

Note:
Uniqueness does all the work: once the product matches a known mgf on an interval around zero, the distribution is settled. Stress the conditions in the left column. Binomials need a common success probability and Gammas need a common rate. Without them, the product is a perfectly good mgf of a sum, but it is not the mgf of anything in the family.

### Scaling a Gamma into a chi-square {#gamma-scaling book=s-moment-generating-functions-as-identifiers}

$M_{cX}(t) = M_X(ct)$, so for $X \sim \text{Gamma}(\alpha, \lambda)$:

$$M_{cX}(t) = \left(\frac{\lambda}{\lambda - ct}\right)^\alpha = \left(\frac{\lambda/c}{\lambda/c - t}\right)^\alpha$$

- $cX \sim \text{Gamma}(\alpha, \lambda/c)$
- With $c = 2\lambda$: $2\lambda X \sim \chi^2_{2\alpha}$

> [!QUESTION] Where does this get used?
> Sum $n$ exponential waiting times with rate $\lambda$: $2\lambda\sum X_i \sim \chi^2_{2n}$, which gives exact intervals for $\lambda$.

Note:
Multiplying a variable by c divides its rate by c, which is the direction students get wrong. Then set c to two lambda, so the new rate is one half, which is chi-square with two alpha degrees of freedom. This identity turns exponential data into a chi-square pivot, which is the basis of an exact interval for a rate once you have chi-square tables.

### When the mgf doesn't exist {#characteristic-function book=s-moment-generating-functions-as-identifiers}

$$\varphi_X(t) = \mathbb{E}[e^{itX}], \qquad \lvert e^{itX}\rvert = 1$$

- Exists for every distribution, determines it, multiplies over independent sums
- Standard Cauchy: $\varphi(t) = e^{-\lvert t\rvert}$
- Mean of $n$ Cauchy: $\varphi(t/n)^n = e^{-\lvert t\rvert}$, standard Cauchy again

> [!QUESTION] Why not use characteristic functions everywhere?
> You can, but recognising a product needs complex exponentials. For most exam families the mgf exists and is easier.

Note:
The mgf fails for heavy tails, because e to the tX blows up. Putting an i in the exponent makes the integrand bounded by one, so the characteristic function always exists. The Cauchy example is striking: averaging n Cauchy observations gives back exactly one Cauchy observation's worth of spread. The law of large numbers needs a finite mean, and here there isn't one.

### Assumptions that bite {#assumptions book=s-assumptions-and-when-they-fail}

- Monotone, non-zero derivative: otherwise sum over preimages
- Transform the support with the map
- Independence for convolution and products of transforms
- Common rate for Gammas, common $p$ for binomials
- $N$ independent of the terms in a random sum
- An mgf near 0; otherwise use $\varphi$

> [!WARNING]
> Forgetting the new support, such as $0 < u < 1$ and $v > 0$, is the most common error in Jacobian problems.

Note:
Go down the list and give the failure for each. Without monotonicity, the formula misses branches. Without the support, densities integrate to the wrong total. Without independence, no product of marginal transforms gives the answer, though the dependent convolution integral still holds. If the number of claims depends on their sizes, the composition formula and the mean formula both fail. Cauchy is the standard example of a missing mgf.

# A worked example

Note:
This section brings every tool to one problem: the monthly payout of an insurer with a Poisson number of exponential claims.

### The insurer's monthly payout {#insurer-setup book=s-a-worked-example}

- Claims a month: $N \sim \text{Poisson}(4)$
- Claim sizes, in thousands of rupees: $X_i$ i.i.d. Exponential, mean 2
- So $\mathbb{E}[X] = 2$, $\operatorname{Var}(X) = 4$
- Payout: $S = X_1 + \dots + X_N$

$$M_S(t) = \exp\{4[1/(1 - 2t) - 1]\}, \qquad t < 1/2$$

Note:
This is a compound Poisson sum, the basic model of insurance risk. Write the mgf by plugging the exponential mgf into the Poisson pgf. It matches no named family, so uniqueness alone doesn't help us here; we need to compute the quantities we care about directly. The next slide gets the moments from the random-sum formulas.

### Moments and an atom at zero {#insurer-moments book=s-a-worked-example}

$$\mathbb{E}[S] = 4 \times 2 = 8, \qquad \operatorname{Var}(S) = 4 \times 4 + 4 \times 2^2 = 32$$

- Standard deviation $\sqrt{32} \approx 5.66$
- $P(S = 0) = P(N = 0) = e^{-4} \approx 0.0183$
- $S$ is mixed: an atom at 0 and a density on $(0, \infty)$

Note:
Half the variance comes from claim sizes and half from the count, which shows the second term isn't a correction to ignore. The atom at zero is a month with no claims. That makes S neither discrete nor continuous, the mixed type from the random variables chapter. Next, the tail probability that an insurer actually reserves against.

### The tail: exact, simulated, and normal {#insurer-tail book=s-a-worked-example}

Given $N = n \ge 1$, $S \sim \text{Gamma}(n, 1/2)$; weight by Poisson probabilities.

```mermaid
xychart-beta
  title "P(S > 15) by three methods"
  x-axis ["Exact", "Simulation", "Normal approx."]
  y-axis "Probability" 0 --> 0.14
  bar [0.1156, 0.1157, 0.108]
```

> [!QUESTION] Why does the normal approximation fall short?
> $S$ is skewed to the right, so its upper tail is heavier than a symmetric curve allows.

Note:
Condition on the number of claims. Given n claims, the total is a sum of n exponentials with rate one half, which is Gamma n, one half. Sum the Gamma tails times the Poisson weights: 0.1156. A simulation of 200,000 months agrees. The normal curve with mean 8 and standard deviation 5.66 gives 0.108, too small. Reserves set from it would be too thin.

# Summary

Note:
This section collects the techniques, the formulas, and a guide to choosing between them, then hands over to sampling distributions.

### Which tool when {#decision book=s-stepping-up}

```mermaid
flowchart TD
  Q["What is the function?"] --> A["One variable"]
  Q --> B["Ratio or product"]
  Q --> C["Sum of independents"]
  A --> A1["cdf method or change of variable"]
  B --> B1["Jacobian with auxiliary variable"]
  C --> C1["Named family? Multiply mgfs"]
  C --> C2["Random number of terms? Compose pgfs"]
  C --> C3["Otherwise: convolution"]
```

Note:
Use this as the decision guide. For one variable, the cdf method is the safe default. For a ratio or product, add an auxiliary variable. For a sum, try the mgf first, because recognising a family is fastest. If the number of terms is random, compose. If nothing matches, convolve and handle the limits carefully.

### Formulas to remember {#formulas}

$$f_Y(y) = \sum_{g(x_i) = y} \frac{f_X(x_i)}{\lvert g'(x_i)\rvert}, \qquad f_{X+Y}(z) = \int f_X(x) f_Y(z - x)\,dx$$

$$G_S(s) = G_N(G_X(s)), \qquad \operatorname{Var}(S) = \mathbb{E}[N]\operatorname{Var}(X) + \operatorname{Var}(N)\,\mathbb{E}[X]^2$$

- Beta from Gammas: $X/(X+Y) \sim \text{Beta}(\alpha, \beta)$, independent of $X + Y$
- $2\lambda X \sim \chi^2_{2\alpha}$ for $X \sim \text{Gamma}(\alpha, \lambda)$

Note:
These four lines and the two bullets solve most of the exam problems in this area. The preimage sum covers every one-variable case, including monotone ones with a single term. Convolution covers sums when no family matches. The random-sum pair handles compound totals. Beta from Gammas and the chi-square scaling are the two named results that keep coming back.

### What comes next {#next book=s-stepping-up}

- A statistic is a function of many random variables
- These tools give its exact distribution
- Next chapter: $\bar X$, $S^2$, and the chi-square, $t$, and $F$ distributions

> [!KEY]
> The chi-square sum rule and $Z^2 \sim \chi^2_1$ from today are what make $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ provable.

Note:
Close by pointing forward. The sampling distributions chapter builds the chi-square from sums of squared normals, the t from a ratio of a normal to the root of an independent chi-square, and the F from a ratio of chi-squares. Every one of those is a transformation from today. The proofs that a characteristic function determines a distribution, and the continuity theorem behind the central limit theorem, live in the postgraduate tiers of the moments and large-samples chapters.
