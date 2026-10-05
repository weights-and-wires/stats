---
title: Statistics inside language models
subtitle: Cross-entropy, sampling, scaling laws, and honest benchmarks
notes: |
  This session makes the school story precise. We write down the quantity a
  language model's training minimises, prove it is chapter 14's negative
  log-likelihood, take apart the sampling knobs, read a scaling law as a
  regression, and put proper standard errors on benchmark scores. Then we
  list the assumptions and where each one fails.
---

# Introduction

What the loss curve, the sampling knobs, and the leaderboard measure.

Note:
We open with the dashboard every machine learning team looks at, recall the
tools from earlier chapters, and set out the route.

### Three numbers on a dashboard {#hook}

Your team's model report shows three numbers.

- Validation loss: 2.0 nats per token, so perplexity $e^{2.0} \approx 7.4$
- A scaling plot predicting the loss of a model ten times larger
- Benchmark accuracy: 65% against a rival's 60%

> [!KEY] Each number is a classical statistic: a negative log-likelihood, a regression prediction, and a sample proportion.

Note:
These are the numbers a manager asks about. What does a loss of 2 nats mean?
Can we trust the extrapolation? Is 65 against 60 a real gap? By the end of the
session each question has a precise answer, and each answer is a tool you
already know, applied at a scale nobody pictured. Next, those tools.

### What you already know {#already-know book=s-what-you-already-know video=tools}

- Maximum likelihood picks the parameter that makes the data most probable (chapter 14)
- Logs turn a product of probabilities into a sum
- A standard error shrinks like $1/\sqrt n$ (chapters 1 and 11)
- A power law becomes a straight line on log axes, fitted by least squares (chapter 4)
- A paired comparison removes variance two measurements share

Note:
Each line has a job today. Likelihood and logs give cross-entropy. The
standard error gives honest benchmark scores. Least squares on log axes gives
scaling laws. Pairing gives the right comparison between two models on one
test. The school tier said training makes real text probable without naming
the quantity; we name it next.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Training as maximum likelihood"] --> B["Reshaping the distribution"]
  B --> C["Scaling laws as regression"]
  C --> D["Calibration and benchmarks"]
  D --> E["Assumptions that fail"]
  E --> F["Summary"]
```

Note:
Five content stops. Training first, because everything else rests on the
loss. Then the two sampling knobs, temperature and top-p. Then scaling laws as
a regression with a trap in it. Then how to evaluate a model's confidence and
its score. We finish with the assumptions behind all of it. Let's start with
the factorisation.

# Training as maximum likelihood

The loss is a negative log-likelihood.

Note:
This section defines cross-entropy and perplexity, proves the link to chapter
14, works one example, and says what the loss can and can't reach.

## The objective

### One token at a time {#factorise book=s-training-as-maximum-likelihood video=factorise}

$$p_\theta(x_{1:T}) = \prod_{t=1}^{T} p_\theta(x_t \mid x_{<t})$$

```mermaid
flowchart LR
  A["x₁ x₂ x₃ x₄: the context x<₅"] --> B["model with parameters θ"]
  B --> C["p_θ of x₅ given x<₅"]
```

- The same $\theta$ produces every conditional, at every position

Note:
A language model defines a probability for a whole sequence by the chain rule:
one conditional per token, given every token before it. The shorthand x less
than t means x1 through x t minus 1. Stress the bullet. There is one set of
parameters, theta, shared across all positions and all documents. That shared
theta is what training estimates. Next, the loss it minimises.

### The cross-entropy loss {#cross-entropy book=s-training-as-maximum-likelihood video=cross-entropy}

$$\mathcal{L}(\theta) = -\frac{1}{T}\sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})$$

- Each term is a cost: $-\ln 0.9 \approx 0.1$, $-\ln 0.1 \approx 2.3$
- A confident correct token costs little; a surprising one costs a lot

> [!QUESTION] Why average rather than sum?
> The average lets you compare passages of different lengths. The minimiser is the same either way.

Note:
Cross-entropy is the average, over positions, of the negative log-probability
the model gave the real next token. The two examples on the slide set the
scale: a token at 0.9 costs about a tenth of a nat, a token at 0.1 costs about
2.3. Averaging or summing changes the number but not which theta wins, which
matters on the next slide.

### Cross-entropy is negative log-likelihood {#ce-is-nll book=s-training-as-maximum-likelihood video=cross-entropy}

$$T\,\mathcal{L}(\theta) = -\sum_{t} \log p_\theta(x_t \mid x_{<t}) = -\log \prod_t p_\theta(x_t \mid x_{<t}) = -\log L(\theta \mid x_{1:T})$$

- Minimising cross-entropy is maximising the likelihood
- Training is chapter 14's maximum likelihood estimation of $\theta$

> [!QUESTION] The tokens aren't independent. Does that break it?
> No. The factorisation is exact without independence. What changes is the asymptotics: each context overlaps the next.

Note:
Multiply the loss by T, and the sum of logs becomes the log of a product. That
product is the likelihood of the text under the model's own factorisation. So
the familiar recipe, maximise the likelihood, is literally what the optimiser
does. The one honest difference from chapter 14 is that the observations are
not independent draws. The likelihood is still correct; the classical
large-sample theory needs more care. Next, a friendlier scale for the loss.

### Perplexity {#perplexity book=s-training-as-maximum-likelihood video=perplexity}

$$\operatorname{PPL} = e^{\mathcal{L}(\theta)} \quad (\mathcal{L} \text{ in nats})$$

- A fair choice among 20 tokens costs $\ln 20$ each, so perplexity is exactly 20
- Perplexity 20 means "as uncertain per token as that fair choice"
- One nat is $1/\ln 2 = 1.443$ bits

> [!QUESTION] Can I compare perplexities across two vendors' models?
> Only with the same tokeniser. Different tokenisers split a sentence into different numbers of tokens.

Note:
A loss in nats is hard to picture, so exponentiate it. The anchor is the
uniform case: if every step were a fair choice among 20 tokens, the loss would
be log 20 and the perplexity exactly 20. A real model with perplexity 20 is
that uncertain on average, though no single step offers 20 equal options. The
question matters at work: comparisons across tokenisers use bits per
character or per byte instead. Next, the likelihood picture in motion.

### Watch a likelihood peak {#likelihood-demo book=s-training-as-maximum-likelihood}

```demo
{ "id": "likelihood-curve", "caption": "Adjust a toy model's single parameter and watch the log-likelihood curve rise and fall the way training loss does over an epoch." }
```

Training walks $\theta$ uphill on this curve, with billions of dimensions in place of one.

Note:
Use the demo for a minute. Move the parameter and watch the log-likelihood
rise to a peak and fall away. Training a language model is the same climb,
with gradient steps instead of a slider and a parameter vector in place of one
number. The loss is the negative of this curve, divided by the number of
tokens. Next, a worked example with real numbers.

## A worked example

### Steps 1 and 2: costs and their average {#worked-1 book=s-a-worked-example video=worked-example}

A model gives the four real next tokens probabilities 0.5, 0.2, 0.8, 0.4.

```mermaid
xychart-beta
  title "Cost −ln p for each token"
  x-axis "token probability" [0.5, 0.2, 0.8, 0.4]
  y-axis "nats" 0 --> 1.8
  bar [0.693, 1.609, 0.223, 0.916]
```

$$\mathcal{L} = \frac{3.441}{4} = 0.860 \text{ nats per token}$$

Note:
Step one: take the negative natural log of each probability. The surprising
token, at 0.2, costs the most, 1.609 nats. The confident one, at 0.8, costs
only 0.223. Step two: average. The costs add to 3.441, and a quarter of that
is 0.860 nats per token. That is the cross-entropy on this passage. Next, we
turn it into perplexity.

### Steps 3 and 4: perplexity and its meaning {#worked-2 book=s-a-worked-example video=worked-example}

$$\operatorname{PPL} = e^{0.860} \approx 2.36$$

- As uncertain as a uniform choice among about 2.4 tokens
- The real probabilities ranged from 0.2 to 0.8; perplexity summarises them in one number
- More training on similar text pushes this number down

```python
probs = np.array([0.5, 0.2, 0.8, 0.4])
print(np.exp(-np.mean(np.log(probs))))   # 2.362...
```

Note:
Step three: exponentiate. Step four: read the result. A perplexity of 2.36
means the model's average uncertainty on this passage equals a fair choice
among about 2.4 tokens. The three lines of Python are the whole
computation, and worth running once so the number is not magic. Next, why
the loss can never reach zero.

## What the loss can reach

### Cross-entropy splits into entropy and KL {#ce-kl book=d-cross-entropy-entropy-and-kl-divergence}

$$H(p, q) = \underbrace{-\sum_w p(w)\log p(w)}_{H(p)} + \underbrace{\sum_w p(w)\log\frac{p(w)}{q(w)}}_{\mathrm{KL}(p\,\Vert\,q)}$$

- Gibbs' inequality: $\mathrm{KL}(p\,\Vert\,q) \ge 0$, zero only when $q = p$
- **Floor:** even a perfect model pays $H(p)$ per token
- **Misspecified:** training minimises KL, which spreads mass over everything the data contains

> [!QUESTION] Why do models sometimes produce implausible text?
> KL is infinite if $q$ is zero where $p$ isn't, so the fit covers all real text and leaks mass elsewhere.

Note:
Let p be the true next-token distribution and q the model's. Adding and
subtracting the entropy splits cross-entropy in two. The entropy term doesn't
involve the model; the KL term is never negative, by Jensen's inequality on
the concave log. Three consequences: the truth minimises the loss, the loss
has a floor because language is uncertain, and under misspecification the fit
errs toward covering too much. The floor returns in the scaling section.

### The gradient is predicted minus observed {#gradient book=d-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy}

With logits $z$, $q = \operatorname{softmax}(z)$ and observed token $y$:

$$\frac{\partial\ell}{\partial z_w} = q_w - \mathbf 1\{w = y\}$$

- Two classes: the score of logistic regression (chapter 23)
- With a bias per token, average predicted probability matches observed frequency
- A language model is a multinomial logistic regression on learned features

Note:
Differentiate the loss on one token, minus z y plus log-sum-exp, and the
gradient is predicted probability minus the observed indicator. With two
classes it is exactly the logistic-regression score. Setting the summed
gradient to zero gives moment matching, the property every canonical
generalised linear model has. That sentence, a language model is multinomial
logistic regression, is the one to leave on the board. Next, sampling.

# Reshaping the distribution

Temperature and top-$p$ change the draw, not the model.

Note:
Generation samples from the model's conditional distribution, chapter 7's
random draw, but almost never unmodified. This section covers the two
standard modifications.

### Temperature {#temperature book=s-reshaping-the-distribution-before-drawing-from-it video=temperature}

$$p_\tau(w) = \frac{\exp(z_w / \tau)}{\sum_{w'} \exp(z_{w'} / \tau)}$$

- $\tau < 1$ sharpens toward the top token; $\tau > 1$ flattens toward uniform
- $\tau \to 0$ is greedy decoding, if the top logit is unique
- Order never changes; $\theta$ never changes

> [!QUESTION] Is temperature scaling the same thing as tuning the model?
> No. It's a transformation of the output distribution at sampling time. The parameters stay fixed.

Note:
Temperature divides the logits before the softmax. Below 1, differences
between logits grow, so the favourite gains; above 1, they shrink, so the
distribution flattens. Every setting gives a valid distribution over the same
vocabulary, with the same ranking of tokens. Next, a precise statement of
"flattens", using entropy.

### Entropy rises with temperature {#entropy-temperature book=d-the-gradient-of-the-softmax-loss-and-what-temperature-does-to-entropy}

Logits $(2, 1, 0, -1)$; entropy 0.455, 0.948, 1.245 nats at $\tau = 0.5, 1, 2$.

```mermaid
xychart-beta
  title "Probabilities at τ = 0.5, 1, 2"
  x-axis "token logit" [2, 1, 0, -1]
  y-axis "probability" 0 --> 0.9
  line [0.865, 0.117, 0.016, 0.002]
  line [0.644, 0.237, 0.087, 0.032]
  line [0.455, 0.276, 0.167, 0.102]
```

$$\frac{dH}{d\tau} = \frac{\operatorname{Var}_q(z)}{\tau^3} \ge 0$$

Note:
The three lines are the same four logits at three temperatures. The steep one
is temperature one half; the flat one is temperature 2. The entropy climbs
from 0.455 to 1.245 nats, heading for log 4, which is 1.386, the uniform
limit. The derivative says entropy rises strictly with temperature unless all
logits are equal. Next, a knob that truncates instead of reshaping.

### Top-p (nucleus) sampling {#top-p book=s-reshaping-the-distribution-before-drawing-from-it video=top-p}

Keep the smallest set of tokens whose probabilities reach $p$, renormalise, draw.

| Probabilities | 0.45 | 0.25 | 0.15 | 0.10 | 0.05 |
|---|---|---|---|---|---|
| Top-$p$, $p = 0.8$ | 0.529 | 0.294 | 0.176 | 0 | 0 |

> [!QUESTION] Why truncate rather than lower the temperature?
> Any temperature leaves a long tail. Over a long generation, rare tail draws accumulate into incoherent text.

Note:
Sort and add from the top: 0.45, then 0.70, then 0.85, which passes 0.8. So
the nucleus is the first three tokens, with total mass 0.85. Divide each by
0.85 to get the second row. The two rarest tokens can never be drawn. Holtzman
and coauthors introduced it for the reason in the callout. Like temperature,
it changes what gets sampled, not theta. Next, scaling laws.

# Scaling laws as regression

A straight line on log axes, and the floor it ignores.

Note:
Teams use scaling laws to decide how big to build the next model. This section
shows the regression underneath and the trap in fitting it naively.

### A power law is a line on log axes {#scaling-line book=s-scaling-laws-as-regression video=scaling-law}

$$L(N) \approx (N_c/N)^\alpha \quad\Longrightarrow\quad \log L(N) = \alpha \log N_c - \alpha \log N$$

- Fit by least squares on $(\log N, \log L)$: chapter 4's line
- The slope estimates $-\alpha$
- Used to predict the loss of a model nobody has trained

> [!QUESTION] How far can I extrapolate?
> Like any regression, only inside the fitted range. The power form is an empirical fit, not a derived law.

Note:
Loss falls roughly as a power of the parameter count N. Take logs, and the
power law is linear in log N, so fitting it is the fitting-a-line problem of
chapter 4 on transformed axes. The prize is extrapolation: predicting a large
model's loss from small ones. That is also where it fails, as the next slide
shows with a simulation.

### The true curve has a floor {#scaling-floor book=d-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores}

Truth $L = 1.7 + 400N^{-0.34}$; six sizes from $10^7$ to $10^9$; naive line fitted.

```mermaid
xychart-beta
  title "True loss and the naive straight-line fit"
  x-axis "log₁₀ N" [7, 7.5, 8, 8.5, 9, 9.5, 10, 10.5, 11]
  y-axis "loss" 1 --> 3.5
  line [3.367, 2.827, 2.462, 2.215, 2.048, 1.936, 1.859, 1.808, 1.773]
  line [3.236, 2.865, 2.536, 2.246, 1.988, 1.760, 1.559, 1.380, 1.222]
```

Note:
The upper line at the right is the truth, which flattens toward its floor of
1.7, the entropy of text from the KL slide. The lower line is a straight line
fitted on log axes to six model sizes between ten million and a billion
parameters. Inside that range the two agree. Beyond it, the line keeps falling
and the truth doesn't. The numbers on the next slide quantify the damage.

### What the naive fit gets wrong {#scaling-numbers book=d-fitting-a-scaling-law-and-the-floor-the-straight-line-ignores}

$$L(N, D) = E + \frac{A}{N^\alpha} + \frac{B}{D^\beta}$$

- Naive exponent 0.106 against a true 0.34
- Floor subtracted: 0.334, standard error 0.003
- At $N = 10^{11}$ the line predicts 1.222, below the floor; the truth is 1.773

> [!WARNING] In practice $E$ is estimated too, so the fit is nonlinear and its standard errors are much wider.

Note:
Hoffmann and coauthors used the form on the slide, with an explicit floor E.
The log of E plus a power is not linear in log N, so the line averages its
curvature into a shallow slope, less than a third of the true exponent. With
the floor known, the exponent is recovered. Extrapolated a hundredfold, the
naive line predicts a loss the model can never reach. Next, evaluation.

# Calibration and benchmarks

Confidence and scores, judged as estimates.

Note:
Two questions: does the model's stated confidence mean what it says, and how
precise is a benchmark score?

### Reliability diagram {#calibration book=s-calibration video=calibration}

```mermaid
xychart-beta
  title "Stated confidence against observed accuracy"
  x-axis "confidence bin %" [60, 80, 95]
  y-axis "percent" 50 --> 100
  line [60, 80, 95]
  line [54, 71, 82]
```

Calibrated means the curve follows the diagonal: chapter 16's coverage question.

> [!QUESTION] Can an accurate model be poorly calibrated?
> Yes. Overconfidence on its errors is enough.

Note:
Bin the predictions by stated confidence and plot the observed accuracy in
each bin. These are 300 answers in bins of 50, 100, and 150. The diagonal is
perfect calibration; the model sits below it everywhere, furthest at the top,
so it is overconfident. It is the question chapter 16 asks of an interval:
does the stated number match how often the claim is right? Next, a summary
number and its weakness.

### Measuring the gap properly {#ece book=d-measuring-calibration-properly}

$$\mathrm{ECE} = \sum_{m=1}^M\frac{|B_m|}{n}\,\big|\operatorname{acc}(B_m) - \operatorname{conf}(B_m)\big|$$

- Observed ECE 0.105; a perfectly calibrated model averages 0.027 here, by simulation
- ECE depends on the bins and is biased upwards
- Brier and log scores are proper; absolute error is not
- Temperature scaling fixes calibration without changing accuracy

Note:
ECE is the weighted average gap across bins. Its weakness is noise: each bin's
accuracy is a noisy proportion, and the absolute value turns noise into a
positive gap. So 0.105 means something, but an ECE of 0.03 on 300 predictions
would not. Proper scoring rules avoid binning, and absolute error rewards
overstating confidence. Temperature scaling, fitted by maximum likelihood on
held-out data, rescales confidence without reordering. Next, benchmark scores.

### Pair the comparison {#paired book=s-benchmark-scores-as-estimates video=paired-scores}

For per-question differences $D_i = B_i - A_i$:

$$\operatorname{SE}(\bar D) = \frac{s_D}{\sqrt{n}}, \qquad \operatorname{Var}(D_i) = \operatorname{Var}(A_i) + \operatorname{Var}(B_i) - 2\operatorname{Cov}(A_i, B_i)$$

- Both models face the same questions, so their scores share question difficulty
- Pairing cancels that shared variance; the unpaired formula drops the covariance

> [!QUESTION] Why not compare the two confidence intervals?
> Overlapping intervals ignore the covariance, so they hide real but small gaps.

Note:
A benchmark score is a sample proportion, with the standard error from the
school tier. When two models answer identical questions, work with the
per-question difference. The variance formula shows what the unpaired
calculation gets wrong: it drops the covariance term, which is large and
positive because easy questions are easy for both. Next, the numbers.

### Pairing on 200 questions {#paired-worked book=d-benchmark-variance-pairing-clustering-and-repeated-sampling video=paired-scores}

| | B right | B wrong |
|---|---|---|
| A right | 112 | 8 |
| A wrong | 18 | 62 |

- $\operatorname{Cov} = 0.56 - 0.60 \times 0.65 = 0.17$, correlation 0.73
- $\operatorname{Var}(D_i) = 0.24 + 0.2275 - 0.34 = 0.1275$
- SE of the gap: 0.048 unpaired, 0.025 paired; the gap of 0.05 is about 2 SEs
- McNemar: $10^2/26 = 3.85$, square root 1.96

Note:
A gets 60 percent and B gets 65. On 174 questions they agree, which carries no
information about the difference. The covariance, 0.17, is large, and
subtracting twice it halves the standard error. The gap goes from about one
standard error to about two. McNemar's test from chapter 20 uses only the 26
discordant questions and agrees. Next, the assumptions behind everything so
far.

# Assumptions and when they fail

Each derivation leaned on something.

Note:
Two slides: the mismatch between training and generation, and four more
assumptions with the failure each invites.

### Teacher forcing {#teacher-forcing book=s-assumptions-and-when-they-fail video=teacher-forcing}

```mermaid
flowchart TD
  A["Training: condition on the real history"] --> B["Every step scored on correct context"]
  C["Generation: condition on own output"] --> D["One wrong token"]
  D --> E["Later steps build on the error"]
```

Cross-entropy never scores the model under its own mistakes.

Note:
Training scores each conditional against the real preceding tokens, so every
step sees a correct history. Generation conditions on the model's own tokens,
which may already contain an error. A zero training loss does not guarantee
good autoregressive generation, because errors can compound over a long
output in contexts the likelihood never scored. Chapter 27 warned about the
same compounding for forecasts. Next, four more assumptions.

### Four more conditions {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Correct specification.** No finite network contains the true source; training finds the best approximation
- **Fixed tokeniser.** Perplexities compare only within one tokeniser
- **Independent items.** Five questions per passage with $\rho = 0.3$ inflate the variance by 2.2
- **Fitted range.** A scaling law holds only where it was fitted

> [!QUESTION] Does sampling each question many times fix the standard error?
> Barely. With 500 questions it falls from 0.0214 to 0.0173 at most. Only more questions help.

Note:
Each bullet is a failure from earlier. Maximum likelihood is consistent only
for a correctly specified family, and language never is. Tokenisers change
the unit. The design effect, 1 plus m minus 1 times rho, comes from survey
sampling, and here the naive standard error is too small by a factor of 1.48.
In the callout the first variance term, which questions were chosen, doesn't
shrink with more samples. Then we summarise.

# Summary

What to keep, and where the theory goes next.

Note:
Four slides: the key ideas, the formulas, a decision guide, and what the
postgraduate tier adds.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- Cross-entropy is average negative log-probability; minimising it is maximum likelihood
- Loss has a floor, the entropy of text; perplexity is the effective number of options
- Temperature and top-$p$ reshape the draw without touching $\theta$
- A scaling law is a log-log regression; extrapolation past its range is risky
- Scores and confidences are estimates: pair comparisons, check calibration

Note:
Read these back as answers to the dashboard. The loss is a negative
log-likelihood with a floor. The scaling plot is a regression whose
extrapolation is fragile, especially without the floor. The benchmark gap is
an estimate whose standard error depends on pairing. Next, the formulas on one
page.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Cross-entropy | $\mathcal{L} = -\frac1T\sum_t \log p_\theta(x_t \mid x_{<t})$ |
| Perplexity | $e^{\mathcal{L}}$ |
| Decomposition | $H(p,q) = H(p) + \mathrm{KL}(p\,\Vert\,q)$ |
| Temperature | $p_\tau(w) \propto \exp(z_w/\tau)$ |
| Scaling law | $\log L = \alpha\log N_c - \alpha \log N$ |
| Paired SE | $s_D/\sqrt n$ |

Note:
Six formulas carry the session. The decomposition is the one that explains
the most: why the truth minimises the loss, why there is a floor, and why a
misspecified fit spreads its mass. Next, which tool answers which question.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> A["Fit of a model to text"]
  Q --> B["More or less varied output"]
  Q --> C["Loss of a bigger model"]
  Q --> D["Is model B better?"]
  A --> A1["Cross-entropy or perplexity, same tokeniser"]
  B --> B1["Temperature or top-p"]
  C --> C1["Scaling fit with a floor, inside range"]
  D --> D1["Paired SE or McNemar"]
```

Note:
Use this as a decision guide at work. Fit to text means cross-entropy or
perplexity, compared only within a tokeniser. Output variety means a sampling
knob. A prediction for a larger model means a scaling fit that includes the
floor and stays near its data. A comparison on one benchmark means pairing.
Last, where the theory goes next.

### What comes next {#whats-next}

- This is the book's last chapter, so the next step is a deeper tier
- The postgraduate tier names the exponential family the softmax belongs to
- It derives the Bradley-Terry likelihood behind preference learning, and DPO
- It proves speculative decoding samples exactly from the large model

> [!TIP] For any method you meet, ask which likelihood it maximises and which assumption it needs.

Note:
There is no later chapter; every idea here came from an earlier one. The
postgraduate tier asks what structure sits under the tools we used: the
softmax as an exponential family, preference votes as a Bradley-Terry model,
and an exact rejection-sampling identity behind faster generation. The tip is
the habit to keep: find the likelihood, then find the assumption.
