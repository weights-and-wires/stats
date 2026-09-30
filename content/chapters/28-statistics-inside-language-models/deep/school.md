---
tier: school
minutes: 13
sources:
  - title: "NCERT Mathematics, class 12, chapter 13: Probability"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "Jurafsky and Martin, Speech and Language Processing (3rd ed. draft), chapter 3: N-gram language models"
    url: "https://web.stanford.edu/~jurafsky/slp3/3.pdf"
  - title: "3Blue1Brown, Transformers, the tech behind LLMs"
    url: "https://www.3blue1brown.com/lessons/gpt"
  - title: "Miller (2024), Adding error bars to evals: a statistical approach to language model evaluations"
    url: "https://arxiv.org/abs/2411.00640"
---

The core tier showed a model predicting the next word, a probability for a
two-word phrase, and a standard error for a test score. This page goes
further with five questions a curious student asks next. How do you score a
whole sentence fairly? Where do the probabilities come from? What does the
"temperature" setting on a chatbot do? How do you tell whether one model is
really better than another? And when a model says it is 80% sure, can you
believe it? Each answer uses only the probability you already know.

## Scoring a whole sentence, and why you average the surprise

A model reads the sentence "It is raining today" one word at a time. It gives
"It" probability 0.3 as a first word, then "is" probability 0.5 given "It",
then "raining" probability 0.1 given "It is", then "today" probability 0.4
given the rest. By the multiplication rule from the core tier, the whole
sentence has probability

$$0.3 \times 0.5 \times 0.1 \times 0.4 = 0.006$$

That number has two problems as a score. First, it shrinks with every word.
A 40-word paragraph would get a probability smaller than one in a trillion
even from an excellent model, so longer texts always look worse. Second, the
numbers get so small that a computer stops being able to store them
accurately.

Both problems have the same fix: take logarithms. The logarithm turns the
product into a sum, $\ln 0.006 = \ln 0.3 + \ln 0.5 + \ln 0.1 + \ln 0.4$. The
values are $-1.204$, $-0.693$, $-2.303$, and $-0.916$. Each negative log,
$-\ln p$, measures how surprised the model was by that word. A word the model
was sure of, with $p$ near 1, costs almost nothing. A word it thought unlikely
costs a lot. "Raining" was the biggest surprise here, at 2.303.

Averaging the surprises per word removes the length problem:

$$\text{average surprise} = \frac{1.204 + 0.693 + 2.303 + 0.916}{4} = 1.279$$

This average is exactly what the undergraduate tier calls the cross-entropy.
It is what training tries to make small.

A number like 1.279 is hard to picture, so people convert it back with the
exponential: $e^{1.279} = 3.59$. This is the **perplexity**. It has a useful
meaning. Think of a fair die. Each face has probability $1/6$, so every roll
has surprise $\ln 6$, and the perplexity is $e^{\ln 6} = 6$: the die chooses
among six equally likely options. A perplexity of 3.59 says the model was, on
average, as uncertain as if it were choosing among about 3.6 equally likely
words at each step. A smaller perplexity means a model that is less surprised
by real text.

There is a shortcut that avoids logarithms. Perplexity is one divided by the
geometric mean of the probabilities: $1/0.006^{1/4} = 1/0.2783 = 3.59$. The
geometric mean, the fourth root of the product of four numbers, is the
"typical" probability per word.

Why the logarithm, and not some other way of measuring surprise? Because the
multiplication rule builds a sentence's probability as a product of one
conditional probability per word, and the logarithm is the function that
turns multiplying into adding. Any fair score for a sentence has to add up the
costs of its words, and the logarithm is what makes that possible.

## Where the probabilities come from: counting

Before neural networks, language models were built by counting, and the
counting version shows exactly why training is the likelihood idea from the
[likelihood](/book/14-likelihood) chapter.

Suppose that in a small collection of text, the word "good" is followed by
another word 10 times: "morning" 6 times, "night" 3 times, and "luck" once.
What probability should the model give to each word after "good"?

The natural answer is the relative frequency: 0.6, 0.3, and 0.1. Check that
this is the choice that makes the observed text most probable. Under those
probabilities, the ten observed pairs have probability

$$0.6^6 \times 0.3^3 \times 0.1^1 = 0.000126$$

Try another choice, 0.5, 0.4, and 0.1:
$0.5^6 \times 0.4^3 \times 0.1 = 0.000100$, which is smaller. Try equal
probabilities of one third each: $(1/3)^{10} = 0.0000169$, far smaller. The
relative frequencies win against every alternative. That is a general fact:
for counts like these, the maximum likelihood choice is always the observed
proportion. A large language model does the same job with billions of
adjustable numbers instead of a table of counts, because it has to handle
sentences it has never seen.

Counting has one trap. The phrase "good grief" never appeared, so its
estimated probability is 0. If the model then meets "good grief" in a test
sentence, the sentence's probability is 0, its surprise $-\ln 0$ is infinite,
and the average surprise of the whole test is infinite. One unseen pair ruins
the score. The oldest fix is **add-one smoothing**: pretend every possible
word was seen once more than it was. With four possible words after "good",
the counts become 7, 4, 2, and 1 out of 14, giving probabilities 0.5, 0.286,
0.143, and 0.071. Nothing is impossible any more. [The Bayesian account](/book/17-the-bayesian-account)
explains why this trick is a sensible prior belief and not only a
patch.

## Temperature: turning the randomness up or down

Chatbots have a setting called temperature, written $\tau$. It changes the
probabilities before the model draws a word. The rule is to raise each
probability to the power $1/\tau$ and then rescale so they add to 1 again.

Suppose the next word has probabilities 0.6, 0.3, and 0.1.

**Temperature 0.5.** The power is $1/0.5 = 2$. Squaring gives 0.36, 0.09,
and 0.01, which add to 0.46. Dividing each by 0.46 gives 0.783, 0.196, and
0.022. The favourite word became more likely, and the rare word almost
disappeared.

**Temperature 2.** The power is $1/2$, a square root. The roots are 0.775,
0.548, and 0.316, which add to 1.639. Dividing gives 0.473, 0.334, and 0.193.
The three words became closer to equally likely.

At $\tau = 1$ nothing changes. As $\tau$ gets close to 0, the favourite word's
probability approaches 1 and the model always picks it, which is called
greedy decoding. As $\tau$ grows large, every word approaches the same
probability, and the output turns into noise. Low temperature suits a factual
answer, where you want the most likely words. Higher temperature suits
brainstorming, where variety matters more than the single best guess.

Temperature never changes the order of the words. The favourite stays the
favourite. It only changes how strongly the model prefers it.

## Comparing two models on the same questions

Two models, A and B, answer the same 200 questions. A gets 120 right (60%)
and B gets 130 right (65%). Is B better, or is the 5-point gap luck?

The core tier's standard error treats each score as if it came from its own
sample of questions. Combining the two standard errors gives

$$\sqrt{\frac{0.60 \times 0.40}{200} + \frac{0.65 \times 0.35}{200}} = 0.048$$

The gap of 0.05 is only about one standard error, which looks like luck.

But the two models answered the same questions, and that changes the
calculation. Sort the questions into four groups:

| | B right | B wrong |
|---|---|---|
| A right | 112 | 8 |
| A wrong | 18 | 62 |

On 174 questions the models agree, both right or both wrong. Those questions
say nothing about which model is better. All the evidence is in the 26
questions where they disagree: B won 18 of them and A won 8.

For each question, score $+1$ if only B was right, $-1$ if only A was right,
and 0 if they agree. The mean score is $(18 - 8)/200 = 0.05$, the same gap.
Its spread is much smaller, because 174 of the 200 scores are 0. The variance
of the per-question scores is $26/200 - 0.05^2 = 0.1275$, so the standard
error of the mean is

$$\sqrt{\frac{0.1275}{200}} = 0.0252$$

With pairing, the gap is $0.05/0.0252 = 1.98$ standard errors. The verdict
moves from "luck" to borderline evidence at the 5% level that B is better.
The first method threw away
the fact that some questions are easy for both models and some hard for both.
This is the paired comparison, and it is why careful evaluation reports show
results question by question.

## Does 80% confident mean 80% right?

Some chatbots can report a confidence with each answer. A confidence is
**calibrated** if, among all the answers given at 80% confidence, about 80%
are correct. A weather forecaster who says "70% chance of rain" on 100 days is
calibrated if it rains on about 70 of them.

Suppose a model's 300 answers are grouped by stated confidence, as in the
following table.

| Stated confidence | Answers | Correct | Actual accuracy | Gap |
|---|---|---|---|---|
| 60% | 50 | 27 | 54% | 6 points |
| 80% | 100 | 71 | 71% | 9 points |
| 95% | 150 | 123 | 82% | 13 points |

In every group, the model claims more than it delivers, and the gap is
largest where it is most confident. This model is overconfident.

Could the gap be chance? Each actual accuracy is a sample proportion. In the
95% group, the standard error is $\sqrt{0.82 \times 0.18/150} = 0.031$, and
the 13-point gap is more than four standard errors. It is not chance.

A single summary is the average gap, weighted by how many answers are in each
group: $(50 \times 6 + 100 \times 9 + 150 \times 13)/300 = 10.5$ points. This
is called the expected calibration error. A perfectly calibrated model scores
0.

Calibration and accuracy are different things. A model that answers
everything at 50% confidence and is right half the time is perfectly
calibrated and useless. The goal is a model that is often right, and that
knows when it is not.

## Try it yourself

Work each exercise before reading its answer.

**Exercise 1.** A model gives each word of a three-word sentence probability
0.5. What is its perplexity on the sentence?

**Exercise 2.** The next word has probabilities 0.8 and 0.2. What are they at
temperature 0.5?

**Exercise 3.** A model answers 300 of 400 test questions correctly. Give its
accuracy with a margin of about two standard errors.

**Answer 1.** The sentence probability is $0.5^3 = 0.125$, and the perplexity
is $1/0.125^{1/3} = 1/0.5 = 2$. The model is as uncertain as a fair coin at
every word.

**Answer 2.** Squaring gives 0.64 and 0.04, which add to 0.68. The
probabilities become $0.64/0.68 = 0.941$ and $0.04/0.68 = 0.059$.

**Answer 3.** The accuracy is $300/400 = 0.75$, and the standard error is
$\sqrt{0.75 \times 0.25/400} = 0.0217$. Two standard errors is about 0.043,
so the accuracy is $75\% \pm 4.3$ percentage points.

## Further reading

- [NCERT Mathematics, class 12, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf)
  covers the multiplication rule and conditional probability that every
  calculation on this page rests on.
- [Jurafsky and Martin, chapter 3](https://web.stanford.edu/~jurafsky/slp3/3.pdf)
  builds counting language models step by step, with perplexity, add-one
  smoothing, and sampling sentences from a model.
- [3Blue1Brown's lesson on transformers](https://www.3blue1brown.com/lessons/gpt)
  shows visually how a modern model turns a prompt into a probability for
  every possible next word, including what temperature does.
- [Miller, Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  explains, for a technical reader, why evaluation scores need standard errors
  and why paired comparisons are the right tool.
