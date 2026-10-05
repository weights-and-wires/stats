---
title: Several variables at once
subtitle: Joint densities, conditioning, covariance, and functions of random variables
notes: |
  Welcome. The school tier read a two-by-two table. Real pairs of variables are usually continuous, so today we rebuild joint, marginal, and conditional distributions with densities, and then learn how to find the distribution of a sum, a maximum, or a minimum of several random variables.
---

# Introduction

Rebuilding the joint table for continuous variables.

Note:
This section explains why a table is no longer enough, lists what we assume you know, and lays out the route through the talk.

### Beyond tables {#beyond-tables video=beyond-tables book=s-what-you-already-know}

A machine has two components with random lifetimes $X$ and $Y$. It fails when the first one does.

- Lifetimes are continuous, so no finite table holds them.
- The quantity you care about, $\min(X, Y)$, is a **function** of both.
- You need its distribution, built from the joint behaviour of $X$ and $Y$.

> [!KEY]
> A function of several random variables is a random variable, and its distribution comes from the joint one.

Note:
Open with the machine because it carries the whole talk. Two lifetimes, both continuous, so the joint table from the school tier becomes a joint density. And the question we care about is not about X or Y alone but about the minimum of the two. That is a function of several random variables, and finding its distribution is the last and most useful skill of the chapter. We solve this exact machine at the end. First, the tools you bring.

### What you already know {#already-know book=s-what-you-already-know}

- A pmf or density, and a cdf $F(x) = P(X \le x)$ that recovers either.
- Linearity: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$, with no assumption about dependence.
- For independent $X, Y$: $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- Substitution in an integral brings in a derivative factor.
- A moment generating function, when it exists, pins down a distribution.

Note:
These five facts are the prerequisites. Two deserve stress. Linearity of expectation needs no independence; we lean on that constantly. The variance rule does need something, and part of today is finding out exactly what. The substitution rule from calculus becomes the Jacobian, and the mgf uniqueness result becomes a shortcut for sums. Here is the route.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  J["Joint density"] --> M["Marginals"]
  J --> C["Conditionals"]
  C --> T["Total expectation and variance"]
  J --> I["Independence and covariance"]
  I --> F["Functions: sums, max, min"]
  T --> F
```

- Basics first, then conditioning, then dependence, then functions.

Note:
Everything flows from the joint density. Marginals and conditionals are the two ways to read it. Conditioning leads to the laws of total expectation and variance, which are the workhorses of applied modelling. Independence and covariance describe how the two variables are linked. And all of it feeds the final section, finding the distribution of a function of several variables. Let's start with the joint density.

# Joint and marginal distributions

From a table of probabilities to a surface of density.

Note:
Three slides: the definition of a joint density, the running example we use all talk, and its two marginals.

### Joint pmf and joint density {#joint-density video=joint-triangle book=s-joint-and-marginal-distributions}

Discrete: $p(x, y) = P(X = x, Y = y)$. Continuous: a density $f(x, y) \ge 0$ with

$$P\big((X, Y) \in A\big) = \iint_A f(x, y)\, dx\, dy, \qquad \iint_{\mathbb{R}^2} f = 1$$

- A school-tier table is a joint pmf on a finite grid.
- Probability is volume under the surface over a region $A$.

> [!QUESTION] Is $f(x, y)$ itself a probability?
> No. It is a density per unit area; only its integral over a region is a probability, and $f$ can exceed 1.

Note:
The joint pmf is the school table written as a function. The joint density replaces cell probabilities with a surface: the probability of landing in a region is the volume under the surface over that region. Two conditions make a valid density: non-negative everywhere, and total volume 1. The question on the slide catches many people: a density is not a probability and can exceed 1, as our running example does. Here it is.

### The running example: a triangle {#triangle video=joint-triangle book=s-joint-and-marginal-distributions}

$$f(x, y) = 2 \quad \text{for } 0 < x < y < 1, \text{ and } 0 \text{ elsewhere}$$

- The support is the triangle above the diagonal $y = x$.
- Total volume: $\int_0^1 \int_x^1 2\, dy\, dx = \int_0^1 2(1 - x)\, dx = 1$.
- One way it arises: $X$ is the smaller and $Y$ the larger of two independent uniforms.

> [!TIP]
> Sketch the support before integrating. The limits come from the picture.

Note:
This density is flat at height 2, but only over the triangle where x is less than y. The height is 2 because the triangle has area one half. Check the total: integrate y from x to 1, then x from 0 to 1, and you get 1. Stress the tip: most errors with joint densities are wrong integration limits, and the limits come straight from a sketch of the support. One natural source of this density is the smaller and larger of two uniform draws. Next, its marginals.

### Marginals: integrate the other variable out {#marginals video=marginals book=s-joint-and-marginal-distributions}

$f_X(x) = \int_x^1 2\, dy = 2(1 - x)$ and $f_Y(y) = \int_0^y 2\, dx = 2y$, on $(0, 1)$.

```mermaid
xychart-beta
  title "Marginal densities of the triangle"
  x-axis "value" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "density" 0 --> 2
  line [2, 1.8, 1.6, 1.4, 1.2, 1, 0.8, 0.6, 0.4, 0.2, 0]
  line [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8, 2]
```

- Falling line: $f_X$, so $X$ tends to be small. Rising line: $f_Y$, so $Y$ tends to be large.

Note:
Summing a row of a table becomes integrating along a slice. For X, fix x and integrate y from x up to 1, giving 2 times 1 minus x. For Y, fix y and integrate x from 0 up to y, giving 2y. The chart shows both. X piles up near 0 and Y near 1, which matches the smaller-and-larger story. As in the school tier, the marginals don't let you rebuild the joint: many joint densities share these marginals. Next, conditioning.

# Conditioning

Slicing the joint density, and averaging over the slices.

Note:
This section builds conditional densities and conditional expectations, then the two laws that let you compute a mean or variance by conditioning. We end with regression to the mean.

## Conditional densities

### Conditional density: a rescaled slice {#conditional video=conditional book=s-conditional-distributions-and-conditional-expectation}

$$f_{Y \mid X}(y \mid x) = \frac{f(x, y)}{f_X(x)}, \qquad f_X(x) > 0$$

- Triangle: $f_{Y \mid X}(y \mid x) = \dfrac{2}{2(1 - x)} = \dfrac{1}{1 - x}$ on $x < y < 1$.
- That is uniform on $(x, 1)$: given $X = x$, $Y$ is equally likely anywhere above $x$.

> [!QUESTION] How can we condition on $X = x$ when that event has probability zero?
> Treat it as a limit of thin strips around $x$. The postgraduate tier shows this needs care.

Note:
The conditional density takes one vertical slice of the joint surface and rescales it so it integrates to 1. Dividing by the marginal does the rescaling, exactly as dividing by the row total did in the school table. For the triangle, the slice at x is flat on the interval from x to 1, so Y given X is uniform there. The question is a good one: P of X equals x is zero for a continuous variable. The working answer is thin strips; the postgraduate tier shows the answer can depend on how the strips are drawn. Next, the conditional mean.

### Conditional expectation and the law of total expectation {#total-expectation video=total-expectation book=s-conditional-distributions-and-conditional-expectation}

Triangle: $\mathbb{E}[Y \mid X = x] = \dfrac{1 + x}{2}$, the midpoint of $(x, 1)$.

$$\mathbb{E}[Y] = \mathbb{E}\big[\mathbb{E}[Y \mid X]\big]$$

- With $\mathbb{E}[X] = 1/3$: $\mathbb{E}[Y] = (1 + 1/3)/2 = 2/3$.
- Directly: $\int_0^1 y \cdot 2y\, dy = 2/3$. Same answer.
- Why: in the double integral, $f_X(x)$ cancels and leaves $\iint y f(x, y)$.

Note:
The conditional expectation is the mean of the conditional distribution. For the triangle, it is the midpoint of x and 1. Averaging those conditional means over the distribution of X gives the ordinary mean of Y; that is the law of total expectation, also called the tower law. Check both routes on the slide; they agree at two thirds. The proof is one line: write the inner expectation as an integral against f over f X, then the outer expectation multiplies by f X and it cancels. Next, the matching law for variance.

## Total variance

### The law of total variance {#total-variance video=total-variance book=d-conditioning-laws-proved}

$$\operatorname{Var}(Y) = \mathbb{E}\big[\operatorname{Var}(Y \mid X)\big] + \operatorname{Var}\big(\mathbb{E}[Y \mid X]\big)$$

- First term: average spread **within** each slice. Second: spread **of** the slice centres.
- Triangle: $\mathbb{E}[(1 - X)^2/12] = 1/24$ and $\operatorname{Var}((1 + X)/2) = 1/72$.
- Total $1/24 + 1/72 = 1/18$, matching $\operatorname{Var}(Y) = 1/2 - 4/9$ from $f_Y$.

> [!QUESTION] Where would I use this?
> Whenever data come in groups: total variation splits into within-group and between-group parts.

Note:
The law of total variance splits the variance of Y into two pieces: how spread out Y is within each slice of X, averaged, and how much the slice centres move around. It follows from applying the tower law to Y squared. Check it on the triangle: the uniform on x to 1 has variance 1 minus x squared over 12, which averages to one twenty-fourth, and the centres contribute one seventy-second. They sum to one eighteenth, the variance from the marginal. The question points at its main use, groups. Here is a business example.

### A random number of random amounts {#compound-sum book=d-an-extended-example-a-random-number-of-random-amounts}

A shop serves $N \sim \text{Poisson}(40)$ customers a day. Each spends $X_i$ rupees, mean $m = 250$, standard deviation 100, independent of $N$. Takings: $S = X_1 + \dots + X_N$.

- $\mathbb{E}[S \mid N] = Nm$, so $\mathbb{E}[S] = 40 \times 250 = 10{,}000$ rupees.
- $\operatorname{Var}(S \mid N) = N \times 100^2$.

$$\operatorname{Var}(S) = \mathbb{E}[N]\,\sigma_X^2 + \operatorname{Var}(N)\,m^2 = 400{,}000 + 2{,}500{,}000 = 2{,}900{,}000$$

Note:
This is a sum whose number of terms is itself random, so the fixed-n rules don't apply directly. Conditioning on N fixes that. Given N, the takings are a sum of N independent amounts: mean N times 250, variance N times 100 squared. The tower law gives the mean, 10,000 rupees. The law of total variance adds the two sources of spread: the spending spread averaged over N, plus the spread in N scaled by the mean spend squared. Poisson has variance equal to its mean, 40. The standard deviation is about 1,703 rupees. Next, what goes wrong if you ignore the randomness of N.

### Ignoring the random count {#compound-pitfall book=d-an-extended-example-a-random-number-of-random-amounts}

```mermaid
xychart-beta
  title "Standard deviation of daily takings, rupees"
  x-axis ["Fix N at 40", "N random, Poisson(40)"]
  y-axis "rupees" 0 --> 2000
  bar [632, 1703]
```

- Fixing $N = 40$ gives $\sqrt{40} \times 100 \approx 632$, less than half the truth.
- The customer-count term is more than six times the spending term.

Note:
Here is the cost of a lazy model. If you treat every day as exactly 40 customers, the standard deviation is about 632 rupees. The real figure is about 1,703. Most of the day-to-day variation comes from how many customers arrive, not how much each spends. A shopkeeper who sets cash reserves from the smaller number runs short on busy days far more often than planned. The same structure drives insurance claim totals. Next, conditioning as prediction.

## Prediction

### Bivariate normal and regression to the mean {#regression-to-mean book=d-the-bivariate-normal-built-from-independent-pieces}

For a bivariate normal with correlation $\rho$:

$$Y \mid X = x \sim N\!\left(\mu_Y + \rho\,\frac{\sigma_Y}{\sigma_X}(x - \mu_X),\ \sigma_Y^2(1 - \rho^2)\right)$$

- Fathers and sons: both $N(175, 7^2)$ cm, $\rho = 0.5$. Father 189 cm.
- Son's expected height: $175 + 0.5 \times 14 = 182$ cm; conditional SD $7\sqrt{0.75} \approx 6.06$.
- $P(\text{son} > 189) = P(Z > 1.155) \approx 0.124$.

> [!QUESTION] Why does regression estimate a conditional mean?
> $\mathbb{E}[Y \mid X]$ minimises mean squared error among all functions of $X$.

Note:
Build the bivariate normal from two independent standard normals. Conditioning is transparent: the conditional mean is a straight line, the regression line, and the conditional variance shrinks by 1 minus rho squared. With the heights example, a father two standard deviations above average has a son expected only one standard deviation above, and only a 12 percent chance of being taller than him. Nothing pulls anyone toward the mean; the effect comes from rho being less than 1. Stress the work lesson: selecting on an extreme first reading and seeing improvement often measures only this. Next, independence.

# Independence and covariance

How to tell whether two variables are linked, and how strongly.

Note:
This section gives the factorisation test, the support trap, covariance, and the rule for the variance of a sum.

### Independence means the density factors {#independence video=independence-support book=s-independence-and-covariance}

$$f(x, y) = f_X(x)\, f_Y(y) \quad \text{for every } (x, y)$$

- Factorisation forces the support to be a **rectangle**: $x$'s range can't depend on $y$.
- The triangle fails at once: given $X = x$, $Y$ must exceed $x$.
- Check the support first and skip a wasted integral.

> [!QUESTION] The triangle's density is the constant 2. Isn't a constant a product?
> The indicator $\mathbf{1}\{x < y\}$ is part of the density, and it couples the variables.

Note:
Independence for densities is the same product rule as the school table, applied at every point. A consequence is quick to check: the set where the density is positive must be a rectangle, because if x's possible values change with y, knowing y tells you something about x. The triangle fails this immediately. The question on the slide is the trap: f equals 2 looks like a product of constants, but the support restriction is part of the formula. The next slide shows the same trap with a formula that looks even more like a product.

### A density that factors on a triangle {#factor-trap book=d-assumptions-and-a-concrete-failure-for-each}

Take $f(x, y) = 8xy$ on $0 < x < y < 1$. It looks like $g(x)h(y)$.

$$f_X(x) = 4x(1 - x^2), \qquad f_Y(y) = 4y^3$$

- Product of marginals: $16xy^3(1 - x^2) \ne 8xy$.
- The test needs the formula **and** the support to factor: $g(x)h(y)$ on a product set.

> [!WARNING]
> Never declare independence from the formula alone. Look at where it is non-zero.

Note:
Here is the trap at full strength. The formula 8xy is a function of x times a function of y, and that tempts people to declare independence. Compute the marginals: integrate y from x to 1 for f X, and x from 0 to y for f Y. Their product is not 8xy. The support is a triangle, so the variables are dependent despite the friendly-looking formula. Stress the warning as a working habit. Next, a number that measures linear dependence.

### Covariance {#covariance video=covariance book=s-independence-and-covariance}

$$\operatorname{Cov}(X, Y) = \mathbb{E}[XY] - \mathbb{E}[X]\,\mathbb{E}[Y]$$

- Under independence the double integral for $\mathbb{E}[XY]$ splits: $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$.
- So independence gives $\operatorname{Cov}(X, Y) = 0$.
- The converse is false: $X \sim N(0, 1)$, $Y = X^2$ gives $\operatorname{Cov} = \mathbb{E}[X^3] = 0$, yet $Y$ is a function of $X$.

Note:
Covariance is the excess of the average product over the product of averages; the school tier's 0.0375 excess in the quiz was exactly this. Under independence the integrand xy times f X times f Y splits, so the double integral becomes a product and covariance is zero. The converse fails badly: Y equals X squared is completely determined by X, yet symmetry makes the covariance zero. Covariance only sees the straight-line part of a relationship. The next slide places these ideas in order.

### Three strengths of "unrelated" {#three-strengths book=d-assumptions-and-a-concrete-failure-for-each}

```mermaid
flowchart LR
  I["Independent"] -->|"implies"| M["E[Y given X] constant"]
  M -->|"implies"| C["Cov(X, Y) = 0"]
  C -.->|"fails: X uniform on -1,0,1, Y = X²"| M
  M -.->|"fails: Y = S·X, random sign S"| I
```

- Each arrow holds; neither converse does.
- Regression assumes the middle condition, not independence.

Note:
There are three levels of unrelated, and each implies the next. Independence implies the conditional mean of Y doesn't move with X, which implies zero covariance. The dashed arrows show counterexamples to the converses. With X uniform on minus one, zero, one and Y equal to X squared, the covariance is zero but the conditional mean moves. With Y equal to a random sign times X, the conditional mean is constant but the absolute values match exactly. Regression models assume the middle condition. Next, how covariance enters the variance of a sum.

### The variance of a sum {#var-sum video=covariance book=s-independence-and-covariance}

$$\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$$

- Reduces to the plain sum exactly when $\operatorname{Cov}(X, Y) = 0$.
- Independence is sufficient, but zero covariance is the minimal condition.
- Positive covariance widens the total; negative covariance narrows it.

> [!QUESTION] Is this why diversified portfolios are less risky?
> Yes. Assets with low or negative covariance add less variance together than their parts suggest.

Note:
This formula finishes what the school tier started: the quiz total varied more than the parts because the covariance was positive. The plain addition rule holds exactly when the covariance is zero, so that is the condition to quote, not independence. The question links to finance, where the same formula, with weights, is the basis of portfolio risk. Next, the final section: the distribution of a function of several variables.

# Functions of several variables

Sums, ratios, maxima, and minima have distributions too.

Note:
This section gives three methods for finding the distribution of a function of several random variables, then order statistics, then the worked machine example, and finally the assumptions that each method needs.

## Three methods

### Choosing a method {#choose-method video=functions book=s-functions-of-several-random-variables}

```mermaid
flowchart TD
  Z["Z = g(X, Y)"] --> S{"Sum of independent variables with mgfs?"}
  S -->|"Yes"| G["MGF method: multiply mgfs"]
  S -->|"No"| O{"One-to-one map to a pair (U, V)?"}
  O -->|"Yes"| J["Change of variables with Jacobian"]
  O -->|"No"| C["CDF method: integrate over the region g ≤ z"]
```

- All three start from the joint distribution.

Note:
Here is a decision guide for the three techniques. If you want a sum of independent variables and their moment generating functions exist, multiply the mgfs and recognise the result. If the transformation is one-to-one onto a pair of variables, use the Jacobian formula. Otherwise, fall back on the cdf method, which always works in principle: find the probability of the region where g is at most z, then differentiate. We take them in turn, starting with the cdf method.

### The cdf method, and the convolution formula {#cdf-method book=d-the-jacobian-at-work-gamma-and-beta-together}

$F_Z(z) = P(g(X, Y) \le z)$, then differentiate. For a sum of independent variables:

$$f_{X+Y}(z) = \int f_X(x)\, f_Y(z - x)\, dx$$

```mermaid
xychart-beta
  title "Sum of two independent Uniform(0, 1)"
  x-axis "z" [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8, 2]
  y-axis "density" 0 --> 1.2
  line [0, 0.2, 0.4, 0.6, 0.8, 1, 0.8, 0.6, 0.4, 0.2, 0]
```

Note:
The cdf method works straight from the definition: the cdf of Z is the joint probability of the region where g is at most z. For a plain sum of independent variables, differentiating gives the convolution formula. Two uniforms make a clean example: the integrand is 1 when both x and z minus x lie in 0 to 1, an interval of length z, then 2 minus z. The sum has a triangular density peaking at 1. Two dice show the same shape, which is why 7 is the likeliest total. Next, the Jacobian.

### Change of variables {#jacobian book=s-functions-of-several-random-variables}

For a one-to-one $(X, Y) \to (U, V)$ with inverse $x(u, v),\ y(u, v)$:

$$f_{U,V}(u, v) = f_{X,Y}\big(x(u, v),\, y(u, v)\big)\,|J|, \qquad J = \frac{\partial(x, y)}{\partial(u, v)}$$

- $J$ is the determinant of the inverse map's derivative matrix.
- It is the two-dimensional version of $dx = |x'(u)|\, du$.
- To find one variable, add a convenient second one, then integrate it out.

Note:
The Jacobian formula is the substitution rule from single-variable calculus in two dimensions. A small rectangle in the u, v plane maps to a small parallelogram in the x, y plane, and the absolute determinant is the ratio of their areas. A practical habit: if you want the distribution of one function, invent a second one that makes the map one-to-one, apply the formula, and integrate the helper variable out. The next slide shows the most useful example.

### Gamma and beta together {#gamma-beta book=d-the-jacobian-at-work-gamma-and-beta-together}

Independent $X \sim \text{Gamma}(a, 1)$, $Y \sim \text{Gamma}(b, 1)$. Set $U = X + Y$, $V = X/(X + Y)$.

- Inverse: $x = uv$, $y = u(1 - v)$, so $|J| = u$.
- The joint density factors on a rectangle into $\text{Gamma}(a + b, 1) \times \text{Beta}(a, b)$.
- So $U$ and $V$ are independent, and $B(a, b) = \Gamma(a)\Gamma(b)/\Gamma(a + b)$ drops out.

> [!QUESTION] Isn't it strange that the share is independent of the total?
> It is surprising. It relies on the two gammas sharing a scale, and it is how Dirichlet vectors are sampled.

Note:
Take two independent gammas with the same scale, and switch to their total and the share coming from X. The inverse map is x equals uv and y equals u times 1 minus v, with Jacobian of absolute value u. Substituting, the density splits into a gamma for the total times a beta for the share, on a rectangle. Three results come at once: independence, the gamma sum, and the beta function identity the previous chapter used without proof. Next, the fastest method for sums.

### The mgf method for sums {#mgf-method book=s-functions-of-several-random-variables}

If $X$ and $Y$ are independent, $M_{X+Y}(t) = M_X(t)\, M_Y(t)$.

- Poisson means $\lambda_1, \lambda_2$:

$$e^{\lambda_1(e^t - 1)}\, e^{\lambda_2(e^t - 1)} = e^{(\lambda_1 + \lambda_2)(e^t - 1)}$$

- That is the Poisson($\lambda_1 + \lambda_2$) mgf, so the sum is Poisson. No integral needed.
- Requires an mgf near $t = 0$; the Cauchy has none.

Note:
For a sum of independent variables, the mgf of the sum is the product of the mgfs, because the expectation of a product of independent terms factors. Multiply and look for a family you recognise; uniqueness of the mgf does the rest. Two Poisson counts, such as calls arriving at two desks, sum to a Poisson count with the combined rate. Point out the limitation in the last bullet; we return to it in the assumptions slide. Next, a special family of functions: sorted values.

## Order statistics

### The maximum and the minimum {#order-stats video=order-stats book=s-order-statistics}

For an i.i.d. sample from continuous $F$ with density $f$:

$$F_{X_{(n)}}(x) = F(x)^n, \qquad f_{X_{(n)}}(x) = n\,F(x)^{n-1} f(x)$$

- The maximum is at most $x$ exactly when every $X_i$ is; independence makes it a product.
- Minimum: $F_{X_{(1)}}(x) = 1 - [1 - F(x)]^n$, density $n[1 - F(x)]^{n-1} f(x)$.

> [!QUESTION] Why $F^{n-1}$ in the density but $F^n$ in the cdf?
> Differentiating brings down $n$: one variable lands at $x$, the other $n - 1$ fall below it.

Note:
Sort the sample to get the order statistics. The maximum is at most x exactly when every observation is at most x, and independence turns that joint probability into F to the power n. Differentiate for the density. The minimum works the same way from the other side: it exceeds x exactly when every observation does. The question is a common exam and interview question, and the answer gives a counting story: n choices for which variable sits at x, and the rest below. Now we can solve the machine.

### Worked example: the two-component machine {#worked video=worked book=s-a-worked-example}

$X, Y$ independent Exponential(1) years; $Z = \min(X, Y)$.

$$P(Z \le z) = 1 - [e^{-z}]^2 = 1 - e^{-2z}$$

```mermaid
xychart-beta
  title "Density: one component vs the machine"
  x-axis "years" [0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "density" 0 --> 2
  line [1, 0.607, 0.368, 0.223, 0.135, 0.082, 0.05]
  line [2, 0.736, 0.271, 0.1, 0.037, 0.013, 0.005]
```

- $Z \sim$ Exponential(2): mean $1/2$ year, half a single component's.

Note:
Back to the opening machine. With F of x equal to 1 minus e to the minus x, the minimum formula gives 1 minus e to the minus 2z: an exponential with rate 2. The chart compares one component, the flatter curve, with the machine, which starts at 2 and falls twice as fast. The machine lasts half as long on average. A simulation of 200,000 pairs confirms a mean near 0.5. Stress the design lesson: putting parts in series shortens life. Next, what each method assumes.

## What breaks

### Assumptions and their failures {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

| Assumption | Needed for | Failure case |
|---|---|---|
| Independence | $F^n$ for max and min | Fails for readings close in time |
| Rectangular support | Factorisation test | A triangle rules out independence |
| One-to-one, non-zero Jacobian | Change of variables | $Z = X^2$ needs splitting into pieces |
| MGF exists near 0 | MGF method | Cauchy has none |
| Linear dependence only | Covariance | Zero covariance isn't independence |

Note:
Each tool comes with a condition, and this table pairs them. Order statistic formulas need independence; sensor readings taken seconds apart violate it. The factorisation test needs the support to be checkable as a rectangle. The Jacobian needs a one-to-one map; for X squared, split the line into positive and negative halves first. The mgf method fails for the Cauchy, whose average never settles, a point the large-samples chapter returns to. And covariance only measures linear dependence. Let's summarise.

# Summary

What to remember and where it leads.

Note:
Three closing slides: key ideas, the formulas to keep, and what the next chapter does with them.

### Key ideas {#key-ideas video=where-next}

- The joint density holds everything; marginals integrate out, conditionals rescale a slice.
- Tower law and total variance compute moments by conditioning.
- Independence is factorisation of formula **and** support.
- Covariance captures linear dependence only; it enters $\operatorname{Var}(X + Y)$.
- A function of several variables has a distribution: cdf, Jacobian, or mgf.
- Order statistics come from counting how many observations fall below $x$.

Note:
Six ideas to take away. Read them in order, because they follow the talk. The joint density is the master object. Conditioning gives two laws used everywhere in applied work. Independence needs both the formula and the support to factor. Covariance is a partial measure of dependence. And the final section showed that functions of several variables have distributions we can compute, with three methods. Next, the formulas.

### Formulas to remember {#formulas book=s-functions-of-several-random-variables}

| Idea | Formula |
|---|---|
| Marginal | $f_X(x) = \int f(x, y)\, dy$ |
| Conditional | $f_{Y \mid X}(y \mid x) = f(x, y)/f_X(x)$ |
| Total expectation | $\mathbb{E}[Y] = \mathbb{E}[\mathbb{E}[Y \mid X]]$ |
| Total variance | $\mathbb{E}[\operatorname{Var}(Y \mid X)] + \operatorname{Var}(\mathbb{E}[Y \mid X])$ |
| Variance of a sum | $\operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$ |
| Maximum, minimum | $F^n$ and $1 - (1 - F)^n$ |

Note:
Here are the formulas in one place. The first two are the reading rules for a joint density. The next two are the conditioning laws. The variance of a sum carries the covariance term that the school tier hinted at. And the last row is the pair of order statistic cdfs. If you remember the stories behind them, slicing, rescaling, averaging, and counting, you can rebuild each one in a line.

### What's next {#whats-next video=where-next book=s-stepping-up}

- A statistic computed from a sample is a function of many random variables.
- So it has a distribution of its own: the next chapter, **sampling distributions**.
- The postgraduate tier justifies swapping integrals and proves $\bar X$ and $S^2$ are independent for normal samples.

> [!TIP]
> Before combining quantities, write down their joint distribution, or at least their covariance.

Note:
Close by pointing forward. The sample mean is a function of n random variables, so everything today applies to it: it has a distribution, and finding that distribution is the next chapter. The postgraduate tier fills two gaps we left open today, why swapping integrals is allowed and how the multivariate normal works, and proves a result the t-test depends on. Thank the room and take questions.
