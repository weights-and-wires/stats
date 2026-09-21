---
tier: undergrad
minutes: 18
sources:
  - "Wackerly ch. 9"
  - "Wackerly ch. 11"
  - "Weiss ch. 4"
questions:
  - q: "Explain, in one sentence, why minimising cross-entropy loss during training is the same activity as chapter 14's maximum likelihood estimation."
    a: "Cross-entropy is the average of $-\\log p_\\theta(x_t \\mid x_{<t})$ over the tokens in the training corpus, and minimising an average of negative log-probabilities is exactly maximising the corresponding log-likelihood, so choosing the parameters $\\theta$ that minimise cross-entropy is choosing the parameters that maximise the likelihood of the observed text under the model's own factorisation."
  - q: "A model assigns per-token probabilities $0.5, 0.2, 0.8, 0.4$ to the four actual next tokens of a held-out sentence. Compute the cross-entropy in nats and the perplexity, and say what the perplexity number means."
    a: "The negative log-probabilities are $-\\ln 0.5 = 0.693$, $-\\ln 0.2 = 1.609$, $-\\ln 0.8 = 0.223$, $-\\ln 0.4 = 0.916$, which average to $0.860$ nats of cross-entropy per token. Perplexity is $e^{0.860} \\approx 2.36$. It means the model is, on average, as uncertain about each next token as if it had to choose uniformly among about 2.4 equally likely options, even though its actual probabilities were uneven."
  - q: "Why does teacher forcing during training create a mismatch with how the model is actually used at generation time?"
    a: "Teacher forcing feeds the true previous tokens from the training corpus into the model at every step, so each conditional probability $p(x_t \\mid x_{<t})$ is evaluated on a real, correct history. At generation time, the model conditions on its own previously generated tokens, which can already contain an error, so any mistake can compound into contexts the training likelihood never scored. The training objective never evaluates the model under its own errors, only under the true data."
  - q: "Two models are compared on the same 500-question benchmark. Why is a paired standard error more appropriate here than treating the two scores as independent?"
    a: "Both models answer the identical set of questions, so their scores share the variance coming from which questions happened to be easy or hard. An unpaired calculation, which adds the two scores' individual variances, ignores this shared question-difficulty variance and overstates the uncertainty in the difference. A paired calculation, working with the per-question difference in correctness, removes that shared component and can detect a real gap that the unpaired calculation would call noise."
---

The school tier described training as making real text probable and
generation as drawing from a distribution, without naming the quantity that
training minimises or the mechanics of the draw. This tier makes both
precise, using tools you already have from chapter 14's likelihood and
chapter 4's least squares.

## What you already know

- Maximum likelihood estimation picks the parameter value under which the
  observed data has the highest probability, from chapter 14.
- The log-likelihood turns a product of probabilities into a sum, and
  maximising it is the same as minimising its negative, from chapter 14.
- A statistic computed from a sample carries a standard error that shrinks
  with the square root of the sample size, from chapters 1 and 11.
- Taking logarithms of both sides of a power-law relationship turns it into a
  straight line you can fit by least squares, from chapter 4.
- A paired comparison removes the variance shared by two measurements taken
  on the same unit, which an unpaired comparison cannot remove.

## Training as maximum likelihood

A language model defines a distribution over a sequence of tokens
$x_1, \ldots, x_T$ by factorising it one token at a time:

$$p_\theta(x_{1:T}) = \prod_{t=1}^{T} p_\theta(x_t \mid x_{<t})$$

where $x_{<t}$ is shorthand for $x_1,\ldots,x_{t-1}$ and $\theta$ collects the
model's parameters. Training minimises the cross-entropy loss, the average
negative log-probability the model assigns to the real next token at every
position:

$$\mathcal{L}(\theta) = -\frac{1}{T}\sum_{t=1}^{T} \log p_\theta(x_t \mid x_{<t})$$

Summed rather than averaged, $-\sum_t \log p_\theta(x_t \mid x_{<t})$ is
exactly $-\log L(\theta \mid x_{1:T})$, the negative log-likelihood from
chapter 14, for a sample of size $T$ drawn from the conditional
distributions $p_\theta(\cdot \mid x_{<t})$. Cross-entropy training over a
corpus of many documents is maximum likelihood estimation of $\theta$, run on
a scale of tokens rather than of independent observations, because each
$x_t$'s conditioning set overlaps with the next one's.

**Perplexity** rescales the cross-entropy back onto the scale of "how many
options was the model choosing among": $\operatorname{PPL} = e^{\mathcal{L}(\theta)}$
when $\mathcal{L}$ is measured in nats. A perplexity of 20 says the model is,
on average, as uncertain per token as a fair choice among 20 outcomes, even
though no single step actually offers 20 equally likely words.

```demo
{ "id": "likelihood-curve", "caption": "Adjust a toy model's single parameter and watch the log-likelihood curve rise and fall the way training loss does over an epoch." }
```

## Reshaping the distribution before drawing from it

Generation samples a token from $p_\theta(\cdot \mid x_{<t})$, the random
draw of chapter 7, but rarely from that distribution unmodified. **Temperature**
$\tau$ rescales the logits $z$ before the softmax that produces $p_\theta$:

$$p_\tau(w) = \frac{\exp(z_w / \tau)}{\sum_{w'} \exp(z_{w'} / \tau)}$$

A temperature below 1 sharpens the distribution toward the highest-probability
words; above 1, it flattens it toward uniform. **Top-$p$ (nucleus) sampling**
truncates the distribution to the smallest set of words whose probabilities
sum to at least $p$, renormalises within that set, and draws from the result.
Both operations produce a new, valid probability distribution over the
vocabulary, and both change what gets sampled without changing which
parameters $\theta$ the model holds.

## Scaling laws as regression

The cross-entropy loss of a trained model falls in an approximately
power-law relationship with the number of parameters $N$ or training tokens
$D$: $L(N) \approx (N_c/N)^\alpha$ for constants $N_c, \alpha$. Taking logs
turns this into a line:

$$\log L(N) = \log N_c \cdot \alpha - \alpha \log N$$

which is linear in $\log N$, exactly the fitting-a-line problem of chapter 4,
run on log-transformed axes. Fitting this line to loss measurements from
models of many sizes gives an estimate of the exponent $\alpha$, which is used
to predict the loss of a model nobody has trained. As with any regression, the
fitted exponent depends on the range of $N$ used to fit it and on details of
the fitting procedure, and extrapolating far past the fitted range carries the
same risk as extrapolating any regression line beyond its data.

## Calibration

A model's stated confidence is calibrated when, among every prediction it made
at a stated confidence of, say, 80%, close to 80% turn out correct. A
**reliability diagram** bins predictions by their stated confidence and plots
the observed accuracy in each bin against that confidence; a perfectly
calibrated model traces the diagonal. This is the same question chapter 16
asks about a confidence interval's coverage: does the number attached to the
uncertainty match how often the underlying claim is actually right. A model
can be highly accurate and poorly calibrated at once, if it is overconfident
on the questions it gets wrong and underconfident on the ones it gets right.

## Benchmark scores as estimates

A benchmark score is a sample proportion, $\hat p = x/n$ over $n$ test items,
carrying the standard error $\sqrt{\hat p(1-\hat p)/n}$ from the school tier.
When comparing two models on the same question set, work with the per-question
difference in correctness $D_i$ rather than the two raw scores, and compute
the standard error of $\bar D$ directly:

$$\operatorname{SE}(\bar D) = \frac{s_D}{\sqrt{n}}, \qquad s_D^2 = \frac{1}{n-1}\sum_i (D_i - \bar D)^2$$

Because both models answer identical questions, $D_i$ cancels the
question-difficulty variance that an unpaired comparison of the two scores
would carry, and a genuine but small difference between two models can be
detectable in the paired statistic while invisible in the unpaired one.

## Assumptions and when they fail

- **Teacher forcing matches training to the true history.** Training scores
  $p_\theta(x_t \mid x_{<t})$ against the real preceding tokens. Generation
  conditions on the model's own, possibly wrong, preceding tokens, so a
  training loss of zero does not guarantee correct autoregressive generation.
  Errors can compound over a long generation in a way that cross-entropy,
  computed on true histories, never penalises.
- **The model family need not contain the true distribution.** Maximum
  likelihood is consistent for the parameter of a correctly specified family.
  A neural network with finite capacity approximating an open-ended language
  source is never correctly specified, so training converges to the best
  approximation the model can represent, not to a fixed "true" distribution.
- **Perplexity compares only within a fixed tokeniser.** A token is not a
  fixed unit of text, and two models with different vocabularies split the
  same sentence into different numbers of tokens, so their perplexities are
  not on the same scale.
- **The standard error for a benchmark score assumes independent items.** Test
  items that share context, a passage, or a skill are correlated, and the true
  variance of the score is larger than the independent formula gives, the same
  failure chapter 1 flagged for clustered samples.
- **A fitted scaling law holds only inside its fitted range.** The power-law
  form is an empirical fit, not a derived law, and predicting loss far beyond
  the largest model actually trained is extrapolation, with the same
  vulnerability to a changing regime as any regression extrapolation.

## A worked example

A model is evaluated on a held-out passage and assigns these probabilities to
the four actual next tokens: $0.5, 0.2, 0.8, 0.4$.

**Step 1.** Take the negative natural log of each probability.

$$-\ln 0.5 = 0.693, \quad -\ln 0.2 = 1.609, \quad -\ln 0.8 = 0.223, \quad -\ln 0.4 = 0.916$$

**Step 2.** Average them to get the cross-entropy in nats per token.

$$\mathcal{L} = \frac{0.693 + 1.609 + 0.223 + 0.916}{4} = \frac{3.441}{4} = 0.860$$

**Step 3.** Exponentiate to get perplexity.

$$\operatorname{PPL} = e^{0.860} \approx 2.36$$

**Step 4.** Read the result. A perplexity of 2.36 means the model's average
per-token uncertainty on this passage matches a uniform choice among roughly
2.4 options, even though the individual probabilities ranged from 0.2 to 0.8.
A model fit to more similar text would push this number down, the same
direction training pushes cross-entropy on every batch.

```python
import numpy as np

probs = np.array([0.5, 0.2, 0.8, 0.4])
cross_entropy = -np.mean(np.log(probs))   # nats per token
perplexity = np.exp(cross_entropy)
print(cross_entropy, perplexity)          # 0.860..., 2.362...
```

## Stepping up

This tier treated the next-token distribution as an arbitrary probability
vector, without asking what mathematical family it belongs to, and it treated
"one model prefers response A" as a fact rather than asking what likelihood
generates preference data in the first place. It also used sampling and
speculative-decoding-style tricks without asking whether a shortcut changes
the distribution being sampled from. The postgraduate tier names the
exponential family the softmax layer sits inside, derives the Bradley-Terry
likelihood behind preference learning and its reparameterisation as direct
preference optimisation, and states the exact identity that lets a smaller
draft model speed up generation from a larger one without changing its
output distribution at all.
