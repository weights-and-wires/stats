---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 7"
  - "12.pdf ch. 4"
questions:
  - q: "You ask a chatbot the same question twice and get two answers that are worded differently. The model has not changed between the two runs. Why are the answers not identical?"
    a: "At each step the model does not always output the single most likely next word. It computes a probability for every candidate word and then draws one at random, with each word's chance of being drawn equal to its probability. This is the same random draw idea as chapter 7's random variable. Running the same prompt twice is like rolling the same weighted die twice: the die has not changed, but a random draw is not required to repeat itself."
  - q: "A model assigns probability 0.4 to the word \"rain\" as the first word of a forecast, and probability 0.7 to \"tomorrow\" as the second word given that \"rain\" came first. What probability does the model assign to the two-word sequence \"rain tomorrow\" appearing in that order?"
    a: "Multiply the two probabilities: $0.4 \\times 0.7 = 0.28$. Training a language model means choosing its internal numbers so that sequences like this one, taken from real text, get as high a product as possible. That is the same likelihood idea from chapter 14, applied one word at a time instead of to a whole dataset in one step."
  - q: "A chatbot answers 90 of 150 questions on a test correctly. Compute the accuracy and its standard error, and say in one sentence what the standard error tells you."
    a: "The accuracy is $\\hat p = 90/150 = 0.60$. The standard error is $\\sqrt{0.60 \\times 0.40 / 150} = \\sqrt{0.0016} = 0.04$. It tells you that if you gave the model a different random set of 150 similar questions, its measured accuracy would typically land within about 4 percentage points of 60%, so the 60% is an estimate with a margin, not an exact fact about the model."
  - q: "Model A scores 61% and Model B scores 63% on the same 100-question test. A friend says Model B is definitely better. What is missing from that claim?"
    a: "The standard error. With 100 questions, a proportion's standard error is roughly $\\sqrt{0.6 \\times 0.4 / 100} \\approx 0.049$, or about 5 percentage points. A 2-point gap is well inside that margin, so the test alone cannot tell the two models apart. This is the same mistake chapter 1 warned about: a single number without its standard error invites a claim the data cannot support."
---

You ask a chatbot to finish the sentence "The capital of France is", and it
answers "Paris". It feels as though the model looked up a fact. What it
actually did was pick the word "Paris" because, out of every word it knows,
"Paris" was the one it judged most likely to come next. Underneath the
conversation is a machine built entirely out of the ideas in this book, run on
a quantity of text no single person could read in a lifetime.

## The idea

Think of the model's job, at every single step, as filling in a blank. Given
everything typed so far, it has to decide what word comes next. It does this
by keeping, in its memory, a probability for every word it knows: a large
number for "Paris" after "The capital of France is", and a tiny number for
"banana". These probabilities always add up to one, because the model is
certain the next word will be *something* in its vocabulary, the same rule
that governs any probability distribution in chapter 5.

**Training** is how the model gets those probabilities right in the first
place. It is shown an enormous amount of real text, sentence after sentence,
and its internal numbers are adjusted so that the real next word, the one that
actually appears in the text it is reading, gets as high a probability as
possible. Do this across billions of sentences, and the model ends up
assigning high probability to words that plausibly follow, because those are
the words that plausibly followed in everything it read. This is the
likelihood idea of chapter 14: pick the settings that make the data you
actually saw look as unsurprising as possible. Nobody hand-writes the rule
"Paris follows capital of France." The rule falls out of maximising a
probability over a huge pile of examples.

**Generation** is the reverse direction: once the model has a probability for
every candidate next word, it has to pick one. Often it does not take
the top choice. It draws a word at random, weighted by the probabilities it
computed, the way you would draw a name from a bag where likelier words have
more slips of paper inside it. That is why the same question can get two
differently worded answers: the model drew a different slip both times, even
though the bag itself, and the numbers behind it, did not change.

**Evaluation** is how anyone claims a model is good at something. You give it
a set of test questions, mark each answer right or wrong, and report the
fraction it got right. That fraction is a statistic, not a fact carved in
stone: give the model a different set of similarly hard questions, and the
score moves around, exactly the way a survey's result moves if you ask a
different sample of people. Chapter 1 built the vocabulary for this, and
chapter 11 explained why a statistic computed from a sample of data has a
predictable spread of its own.

## The formulas you need

Write $p(w)$ for the probability the model assigns to a candidate next word
$w$, out of a vocabulary of possible words. Every probability distribution
obeys the same rule as chapter 5's:

$$\sum_{w} p(w) = 1, \qquad p(w) \ge 0 \text{ for every } w$$

For a sequence of words $w_1, w_2, \ldots, w_T$, the probability the model
assigns to the whole sequence is the product of each word's probability given
everything before it:

$$P(w_1, w_2, \ldots, w_T) = p(w_1) \times p(w_2 \mid w_1) \times \cdots \times p(w_T \mid w_1, \ldots, w_{T-1})$$

Here $p(w_t \mid w_1,\ldots,w_{t-1})$ means "the probability of word $w_t$,
given that the words before it were exactly $w_1$ through $w_{t-1}$." Training
adjusts the model's numbers to make this product as large as possible over
real text.

For evaluation, write $n$ for the number of test questions and $x$ for the
number the model answered correctly. The accuracy is the sample proportion
from chapter 1:

$$\hat p = \frac{x}{n}$$

and its standard error, which measures how much $\hat p$ would move if you
tested on a different sample of $n$ questions, is:

$$\operatorname{SE}(\hat p) = \sqrt{\frac{\hat p (1 - \hat p)}{n}}$$

## A worked example

Suppose a model, midway through a sentence, is trying to reproduce the phrase
"good morning". It assigns probability 0.5 to "good" as the next word and,
given that "good" appeared, probability 0.6 to "morning" as the word after it.

**Step 1.** Multiply the two probabilities to get the probability of the whole
two-word phrase.

$$P(\text{good, morning}) = 0.5 \times 0.6 = 0.30$$

**Step 2.** Read what that means for training. A model whose numbers gave
"good morning" a probability of 0.30 fits this one example better than a model
that gave it 0.05. Training nudges the numbers toward the model that does
better across every sentence in its training text, not only this one.

**Step 3.** Now evaluate a finished model. It is tested on 150 questions and
gets 90 right.

$$\hat p = \frac{90}{150} = 0.60$$

**Step 4.** Compute the standard error.

$$\operatorname{SE}(\hat p) = \sqrt{\frac{0.60 \times 0.40}{150}} = \sqrt{0.0016} = 0.04$$

**Step 5.** State the answer. The model scored 60% on this test, and a
different set of 150 similar questions would typically move that score by
about 4 percentage points in either direction. Reporting "60%" without that
margin overstates how precisely the test pins down the model's true ability.

## Common mistakes

- **Treating the model's stated probability as a guarantee of truth.** A model
  can assign a high probability to a confident-sounding, wrong answer. The
  probability describes how unsurprising the words are together, not whether
  the fact is correct.
- **Reporting one benchmark score as the model's fixed ability.** A score from
  a sample of test questions is a statistic, and it comes with a standard
  error like any other statistic in this book. Two runs on two different
  question sets will not match exactly.
- **Comparing two close scores and declaring a winner.** If the gap between
  two models is smaller than the combined standard error of their scores, the
  test has not told you which model is better, only that they are close.
- **Assuming more training text fixes a biased pattern in the model's
  answers.** If the text the model learned from is itself skewed on some
  topic, feeding it more of the same skewed text will not correct the skew.
  This is the same lesson as chapter 1's warning about bias: more data shrinks
  random noise, not a systematic tilt.
- **Thinking the model always gives its single best answer.** Because
  generation draws from a distribution rather than always taking the top
  probability, the same prompt can produce different wordings, and that
  variation is by design, not a malfunction.

## Stepping up

This tier said training makes real text probable and generation draws from a
distribution, without naming the exact quantity training tries to minimise or
showing how that random draw can be tuned. The undergraduate tier writes down
cross-entropy as the precise measure of how surprised the model is by real
text, shows it is the same object as chapter 14's negative log-likelihood, and
explains temperature and top-p sampling, the two knobs that reshape the
model's probabilities before it draws a word. It also treats a benchmark
comparison properly, using both models' answers to the same questions rather
than treating the two scores as independent.
