---
title: Statistics inside language models
subtitle: Probability, likelihood, and standard errors behind a chatbot
notes: |
  This last session opens up a chatbot and finds the book inside it. We follow
  a language model through its life: how it is trained, how it writes, and how
  anyone measures whether it is good. Every step uses an idea you already have.
---

# Introduction

A chatbot, seen as a statistics machine.

Note:
We start with something everyone in the room has typed into, then name the
earlier chapters we need, and lay out the route for the session.

### The capital of France is ... {#hook book=s-the-idea video=fill-the-blank}

You type "The capital of France is". The chatbot answers "Paris".

- It feels like a lookup in a table of facts
- It's actually a choice: the word judged most likely to come next
- Behind the choice sits a probability for every word the model knows

> [!QUESTION] So the model doesn't know facts?
> It stores probabilities, not facts. A true fact is often the likeliest next word, but nothing guarantees that.

Note:
Open with the sentence on the slide and ask the room what the model did. Most
people say it looked something up. Stress the reframe: the model picked
"Paris" because, out of everything it could say, "Paris" had the highest
probability. That single shift, from fact to probability, is the thread for
the whole session. Next, the tools we bring with us.

### What you already know {#already-know}

- A probability distribution: values that are never negative and add to 1 (chapter 5)
- A random variable: a quantity drawn by chance (chapter 7)
- Likelihood: choose the settings that make the observed data least surprising (chapter 14)
- A sample proportion and its standard error (chapters 1 and 11)

> [!KEY] Every step of a language model's life uses one of these four ideas.

Note:
Chapter 27 ended the tour of methods by asking where all of it went once
machines took over the estimating. This chapter answers it. Read the four
lines quickly; each one gets a job today. Distributions and random variables
explain how the model writes, likelihood explains training, and the standard
error explains how to read a benchmark score.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Training: make real text probable"] --> B["Generation: draw the next word"]
  B --> C["Evaluation: score it, with a margin"]
  C --> D["Summary"]
```

Note:
The session follows the model's life in order. First, training: how the model
gets its probabilities. Second, generation: how it turns probabilities into
words. Third, evaluation: how anyone claims a model is good, and why that
claim needs a margin. Let's start with the probabilities themselves.

# Training

How the model learns its probabilities from real text.

Note:
This section covers the model's job at each step, how it scores a whole
sentence, and how training adjusts it. The key link is to chapter 14.

## One blank at a time

### A distribution over the next word {#next-word book=s-the-formulas-you-need video=add-to-one}

After the word "good", a model holds these probabilities.

```mermaid
xychart-beta
  title "Next word after good"
  x-axis "word" [morning, night, luck]
  y-axis "probability" 0 --> 0.7
  bar [0.6, 0.3, 0.1]
```

$$\sum_{w} p(w) = 1, \qquad p(w) \ge 0$$

Note:
At every step the model fills in a blank. It keeps a probability for every
word in its vocabulary, so this chart is a tiny slice of a list with tens of
thousands of entries. The rule underneath is chapter 5's: no probability is
negative, and together they add to 1. The model is certain the next word is
something, even when it is unsure which. Next, how it scores more than one
word.

### A sentence is a chain of conditionals {#chain book=s-the-formulas-you-need video=chain}

$$P(w_1, \ldots, w_T) = p(w_1) \times p(w_2 \mid w_1) \times \cdots \times p(w_T \mid w_1, \ldots, w_{T-1})$$

```mermaid
flowchart LR
  A["It · 0.3"] --> B["is · 0.5"] --> C["raining · 0.1"] --> D["today · 0.4"]
  D --> E["0.3 × 0.5 × 0.1 × 0.4 = 0.006"]
```

Note:
Each word gets a probability given every word before it. "Is" gets 0.5 given
that "It" came first; "raining" gets 0.1 given "It is". Multiply the four, and
the whole sentence has probability 0.006. This is the multiplication rule for
conditional probability, applied once per word. Training is about making this
product large for real text, which is the next slide.

### Training is likelihood {#training book=s-the-idea video=training}

- Show the model billions of real sentences
- At each word, nudge its numbers so the real next word gets more probability
- Nobody writes the rule "Paris follows capital of France"
- The rule falls out of making real text as probable as possible

> [!QUESTION] Isn't that the likelihood idea from chapter 14?
> Yes, the same idea: pick the settings under which the data you saw is least surprising. Only the scale is different.

Note:
Stress the last bullet. No one types in facts. The model ends up giving high
probability to words that plausibly follow, because those are the words that
plausibly followed in everything it read. That is maximum likelihood, the
recipe from chapter 14, run on billions of sentences instead of a handful of
measurements. The counting version on the next slide shows the idea with
numbers you can check.

### Counting gives the likelihood answer {#counting book=d-where-the-probabilities-come-from-counting}

In some text, "good" is followed by "morning" 6 times, "night" 3 times, "luck" once.

| Choice for morning, night, luck | Probability of the 10 pairs |
|---|---|
| 0.6, 0.3, 0.1 (relative frequencies) | 0.000126 |
| 0.5, 0.4, 0.1 | 0.000100 |
| One third each | 0.0000169 |

> [!QUESTION] What if a phrase never appeared, like "good grief"?
> Its probability is 0, so one unseen pair ruins any test. Add-one smoothing adds 1 to every count, so nothing is impossible.

Note:
Before neural networks, models were built by counting. The relative
frequencies, 0.6, 0.3, and 0.1, make the observed text more probable than any
alternative; the table tries two. That is the general rule: for counts, the
maximum likelihood answer is the observed proportion. With four possible words
after "good", add-one smoothing turns the counts into 7, 4, 2, and 1 out of
14. A large model does the same job with billions of numbers, so it can handle
sentences it has never seen.

### Worked example: a two-word phrase {#worked-phrase book=s-a-worked-example video=worked-phrase}

A model gives "good" probability 0.5, then "morning" probability 0.6 given "good".

**Step 1.** Multiply.

$$P(\text{good, morning}) = 0.5 \times 0.6 = 0.30$$

**Step 2.** Compare. A model that gives this phrase 0.30 fits it better than one that gives 0.05. Training moves toward the model that does better across every sentence, not only this one.

Note:
These are steps one and two of the worked example. The multiplication is
the chain rule from two slides back. The point to stress is step two: training
does not chase one phrase. It nudges the numbers toward the settings that make
all of the training text, taken together, more probable. Next, a fair way to
score a whole sentence.

## Scoring a sentence

### Surprise per word {#surprise book=d-scoring-a-whole-sentence-and-why-you-average-the-surprise}

Surprise is $-\ln p$: near 0 for a sure word, large for an unlikely one.

```mermaid
xychart-beta
  title "Surprise for It is raining today"
  x-axis "word" [It, is, raining, today]
  y-axis "surprise −ln p" 0 --> 2.5
  bar [1.204, 0.693, 2.303, 0.916]
```

Note:
The raw probability, 0.006, has two problems. It shrinks with every word, so
longer texts always look worse, and it gets too small for a computer to store
accurately. Logarithms fix both. The log turns the product into a sum, and
each term, minus the log of the probability, measures how surprised the model
was. "Raining" was the biggest surprise, at 2.303. Next, we average.

### Average surprise and perplexity {#perplexity book=d-scoring-a-whole-sentence-and-why-you-average-the-surprise}

$$\text{average surprise} = \frac{1.204 + 0.693 + 2.303 + 0.916}{4} = 1.279$$

$$\text{perplexity} = e^{1.279} = 3.59$$

- A fair die has perplexity 6: six equally likely faces
- 3.59 means "as unsure as choosing among about 3.6 equal words"

> [!QUESTION] Why a logarithm and not some other score?
> A sentence's probability is a product, and the log is the function that turns multiplying into adding.

Note:
Averaging removes the length problem. The undergraduate tier calls this
average the cross-entropy, and it is what training makes small. Perplexity
turns it back into a count you can picture. The die is the anchor: every face
has probability one sixth, so the perplexity is exactly 6. A shortcut for the
same number is one over the geometric mean of the probabilities, 1 over 0.2783.
Smaller perplexity means less surprise at real text.

# Generation

How the model turns probabilities into words.

Note:
Training gave the model a probability for every word. This short section is
about how it picks one, and the setting that controls how adventurous it is.

### Drawing a slip from a bag {#bag book=s-the-idea video=generation}

- Each word gets slips of paper in proportion to its probability
- "morning" has 6 slips in 10, "night" 3, "luck" 1
- The model draws one slip, writes the word, and moves on
- This is chapter 7's random variable, made literal

> [!QUESTION] Why do I get two different answers to the same question?
> The model drew a different slip. The bag, and the numbers behind it, did not change.

Note:
Often the model does not take the top word. It draws at random, weighted by
the probabilities. So "morning" comes out six times in ten, but "night" and
even "luck" do appear. Running the same prompt twice is like rolling the same
weighted die twice. The variation is by design, not a malfunction. Next, the
knob that changes the bag before the draw.

### Temperature reshapes the bag {#temperature book=d-temperature-turning-the-randomness-up-or-down}

Raise each probability to the power $1/\tau$, then rescale to add to 1.

```mermaid
xychart-beta
  title "morning, night, luck at three temperatures"
  x-axis "word" [morning, night, luck]
  y-axis "probability" 0 --> 0.8
  line [0.783, 0.196, 0.022]
  line [0.6, 0.3, 0.1]
  line [0.473, 0.334, 0.193]
```

> [!QUESTION] Does temperature change what the model knows?
> No. The favourite stays the favourite; only the strength of the preference moves.

Note:
The steepest line is temperature 0.5: square each probability, giving 0.36,
0.09, and 0.01, then divide by their total, 0.46. The middle line is
temperature 1, which changes nothing. The flattest is temperature 2, using
square roots. Low temperature suits factual answers; higher temperature suits
brainstorming. As temperature approaches 0, the model always picks the top
word, which is called greedy decoding. Next, how we judge the result.

# Evaluation

A benchmark score is a statistic, with a margin.

Note:
This section treats a model's test score the way the book treats any sample
statistic: an estimate with a standard error, compared with care.

### A score is a sample proportion {#score book=s-a-worked-example video=worked-score}

A model answers $n = 150$ test questions and gets $x = 90$ right.

$$\hat p = \frac{x}{n} = \frac{90}{150} = 0.60$$

$$\operatorname{SE}(\hat p) = \sqrt{\frac{\hat p(1-\hat p)}{n}} = \sqrt{\frac{0.60 \times 0.40}{150}} = 0.04$$

A different set of 150 similar questions would typically move the score by about 4 points.

Note:
These are steps three to five of the worked example. The accuracy is a
fraction of a sample of questions, so it moves if you change the sample, the
same way a survey result moves. The standard error measures that typical
movement. So the honest report is 60 percent, give or take about 4 points.
Reporting 60 percent alone overstates how precisely the test pins down the
model. Next, what that means for comparing two models.

### Two close scores {#close-scores book=s-common-mistakes video=close-scores}

Model A scores 61% and model B scores 63% on the same 100 questions.

- Each score has a standard error of about 0.049, roughly 5 points
- The 2-point gap sits well inside that margin
- The test hasn't told you which model is better

> [!QUESTION] So B is not better?
> We can't tell from this test. A larger test, or a paired comparison, might settle it.

Note:
A friend says B is definitely better. Ask the room what is missing, and wait
for "the standard error". With 100 questions, the standard error of a score
near 60 percent is about 0.049. A 2-point gap is less than half of one
standard error. This is the mistake chapter 1 warned about: one number without
its margin invites a claim the data can't support. The next slide shows a
better way to compare.

### Use the fact that they took the same test {#paired book=d-comparing-two-models-on-the-same-questions}

Two models answer the same 200 questions: A gets 60%, B gets 65%.

| | B right | B wrong |
|---|---|---|
| A right | 112 | 8 |
| A wrong | 18 | 62 |

- Unpaired standard error of the gap: 0.048, so the gap is about 1 standard error
- Paired, using only the 26 disagreements: 0.0252, so the gap is 1.98 standard errors

Note:
On 174 questions the models agree, and those say nothing about which is
better. All the evidence is in the 26 questions where they disagree: B won 18
and A won 8. Score each question plus 1, minus 1, or 0, and the mean is still
0.05, but its spread is much smaller. The verdict moves from "luck" to
borderline evidence at the 5 percent level. Careful evaluation reports show
results question by question for this reason.

### Does 80% confident mean 80% right? {#calibration book=d-does-80-confident-mean-80-right}

```mermaid
xychart-beta
  title "Stated confidence against actual accuracy, 300 answers"
  x-axis "stated confidence %" [60, 80, 95]
  y-axis "percent" 50 --> 100
  line [60, 80, 95]
  line [54, 71, 82]
```

> [!QUESTION] Could the gaps be chance?
> Not at 95%: the standard error there is 0.031, and the 13-point gap is over four of them.

Note:
The upper line is perfect calibration: stated confidence equals actual
accuracy. The lower line is the model. It claims more than it delivers in
every group, and the gap is largest where it is most confident, so it is
overconfident. The weighted average gap, the expected calibration error, is
10.5 points. Calibration is not accuracy: a model that always says 50 percent
and is right half the time is calibrated and useless. Next, the mistakes to
avoid.

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Treating a high probability as a guarantee of truth
- Reporting one benchmark score as a fixed ability
- Declaring a winner from two close scores
- Expecting more skewed text to fix a skewed model
- Expecting the model always to give its single best answer

> [!WARNING] More data shrinks random noise, not a systematic tilt.

Note:
Walk through these five quickly; each one came up earlier in the session.
Spend a moment on the fourth. If the training text is skewed on some topic,
more of the same text reproduces the skew. That is chapter 1's lesson about
bias, inside a modern model. Then we summarise.

# Summary

What to keep from the last chapter.

Note:
Three short slides: the ideas, the formulas, and where to go from here.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- At every step the model holds a distribution over the next word
- A sentence's probability is a product of conditionals; training maximises it on real text
- Average surprise and perplexity score a sentence fairly
- Generation draws a word at random; temperature sharpens or flattens the draw
- A benchmark score is a sample proportion with a standard error

Note:
Read these as the life of a model: what it holds, how it learns, how it is
scored, how it writes, and how it is judged. Each line is an earlier chapter
at work, run at a scale nobody pictured when the method was invented. Next,
the formulas on one slide.

### Formulas and when to use them {#formulas}

| Question | Tool |
|---|---|
| How probable is this sentence? | $P = p(w_1)\,p(w_2 \mid w_1) \cdots$ |
| How surprised is the model? | Average of $-\ln p$; perplexity $e^{\text{average}}$ |
| How spread out is the draw? | Temperature: $p^{1/\tau}$, rescaled |
| How good is the model? | $\hat p = x/n$, $\operatorname{SE} = \sqrt{\hat p(1-\hat p)/n}$ |
| Is A better than B? | Paired comparison on the same questions |

Note:
This table is the cheat sheet. Each row pairs a question someone asks at work
with the tool that answers it. The last row is the one most often skipped in
practice: when two models take the same test, compare them question by
question. Next, what comes after this chapter.

### Where this leaves you {#whats-next}

- This is the book's last chapter; every idea in it came from an earlier one
- The undergraduate tier names cross-entropy and shows it equals negative log-likelihood
- It adds top-$p$ sampling, scaling laws as regression, and calibration diagrams

> [!TIP] Next time you read a model score, ask for its standard error and whether the comparison was paired.

Note:
There is no next chapter; the book ends here. If you want to go further, the
undergraduate tier writes down the exact quantity training minimises and
proves it is chapter 14's negative log-likelihood. It also treats the other
sampling knob, top-p, and the regression behind scaling laws. Leave with the
tip: a score without a margin is half an answer.
