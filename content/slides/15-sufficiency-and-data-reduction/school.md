---
title: Sufficiency and data reduction
subtitle: How much of your data can you throw away and lose nothing?
notes: |
  Today's question sounds like a storage problem, and it is one: how much of
  a dataset can you discard without losing anything you need? By the end you
  will know when one number can stand in for a whole sample, and when it
  can't.
---

# Introduction

A storage question with a statistical answer.

Note:
We start with a problem you meet at work, state the chapter's question, and
remind ourselves what we already know from the likelihood chapter. Then I'll
show you the road map for the session.

### Keep the log, or keep the count? {#hook}

- A quality engineer logs pass or fail for every item on a line
- A café owner counts customers hour by hour
- Both want one thing: the underlying rate
- Storing every record costs space and attention

**The chapter's question:** how much of your data can you throw away and lose nothing?

> [!QUESTION] Isn't throwing data away always a loss?
> Usually, yes. Today is about the specific cases where provably nothing is lost.

Note:
Open with the everyday version. Plenty of teams log every event and then
report one number, such as a pass rate or an average per hour. The question
is whether that number keeps everything the log had to say about the rate.
Stress that the answer is not "always" and not "never": it depends on the
model and on which unknown you care about.

### What you already know {#already-know}

You have three tools from earlier chapters:

- A **statistic** is a number computed from a sample, such as a count or a total
- A **likelihood** multiplies one factor per observation
- The estimate of a coin's heads-chance is the proportion of heads, $\hat p = x/n$

The likelihood chapter kept noticing that the likelihood needed only the total. Today explains why.

Note:
Connect to the previous chapter. When we built likelihoods for coin tosses
and counts, the product of factors kept collapsing to something that depended
only on the total. Today we take that observation seriously and give it a
name. Nothing on this slide is unfamiliar mathematics; it is the toolkit we will use.

### Road map {#roadmap}

The session climbs in four steps:

```mermaid
flowchart LR
  A["Order does not matter"] --> B["Formulas and a worked example"]
  B --> C["Using it well"]
  C --> D["Summary"]
```

Note:
First we see, with a coin, why the order of tosses carries no information.
Then we write the formulas down and check them with numbers. Then we look at
a case where the useful summary is not a total, and at the mistakes people
make. We finish with what to remember and where the next chapter goes.

# Order does not matter

A coin, a café, and one idea.

Note:
This section builds the idea from scratch with a coin. Then we see the same
pattern with counts of customers, and finish with a test that tells a
sufficient summary from one that loses evidence.

## Ten tosses

### One factor per toss {#one-factor video=one-factor-per-toss book=s-the-idea}

Toss a coin with unknown heads-chance $p$ ten times:

**H, T, H, H, T, H, T, H, T, H**: six heads, four tails.

Each head contributes $p$; each tail contributes $1-p$:

$$P(\text{this exact sequence}) = p^6(1-p)^4$$

> [!QUESTION] Why multiply?
> The tosses are independent, so the chance of the whole sequence is the product of the chances of each toss.

Note:
Write the sequence on the board and build the product one toss at a time.
Six factors of p, four factors of one minus p. The point to stress is that
we wrote down the probability of this exact sequence, order and all. On the
next slide we change the order and see what happens.

### Reorder the tosses, keep the product {#reorder video=reorder book=s-the-idea}

Slide every head to the front:

**H, H, H, H, H, H, T, T, T, T**

$$P(\text{this sequence}) = p^6(1-p)^4$$

- The identical expression
- Multiplication does not care about order
- All $\binom{10}{6} = 210$ arrangements of six heads share this probability

Note:
This is the heart of the session. A completely different-looking sequence
gives exactly the same probability, for every value of p, because six p's
and four one-minus-p's multiply to the same thing in any order. There are
210 such arrangements and every one of them gets the same number. Pause here
and let that land before moving on.

### Same count, same evidence {#same-evidence video=same-evidence book=s-the-idea}

Every sequence with 6 heads draws this same curve over $p$ (values × 1000):

```mermaid
xychart-beta
  title "p⁶(1 − p)⁴ for any sequence with 6 heads"
  x-axis "p" [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
  y-axis "probability × 1000" 0 --> 1.3
  line [0.001, 0.026, 0.175, 0.531, 0.977, 1.194, 0.953, 0.419, 0.053]
```

The curve peaks at $p = 0.6$, whichever arrangement you saw.

Note:
Ask each arrangement how strongly it supports each value of p. They all give
the same answer, so they all draw this one curve, peaking at 0.6. As
evidence about the coin, two sequences with the same count are
indistinguishable. That is what we will mean by "the order adds nothing".

### A summary that keeps everything {#sufficient-statistic video=sufficient-statistic book=s-the-idea}

A **sufficient statistic** is a summary that keeps every scrap of information the full data has about a parameter.

- The count of heads $x$ is sufficient for $p$
- Keep the count, discard the sequence, lose nothing about $p$

> [!QUESTION] Is that the same as a "sufficient sample size"?
> No. Sample size is about precision. Sufficiency is about whether a summary keeps all the evidence, for any sample size.

Note:
Give the name. A statistic is any number computed from the sample;
sufficiency asks a sharper question about it. Does it keep everything the
sample says about this particular unknown? The question box heads off the
most common confusion in the room: the shared word "sufficient" means two
unrelated things.

## Counts

### The café: the total is enough {#cafe video=cafe book=s-the-idea}

Customers in four hours: 3, 5, 2, 4. Total 14. Relative likelihood of the rate $\lambda$:

```mermaid
xychart-beta
  title "Café likelihood, scaled to 1 at the peak"
  x-axis "λ, customers per hour" [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7]
  y-axis "relative likelihood" 0 --> 1.1
  line [0.001, 0.021, 0.16, 0.491, 0.854, 1, 0.878, 0.618, 0.365, 0.188, 0.086, 0.014]
```

Any four hours totalling 14 give this curve, peaking at $14/4 = 3.5$.

Note:
The same pattern appears whenever we count things. Multiply out the chance
of 3, 5, 2, and 4 customers, and the rate appears only through their sum,
14. Another four hours, say 6, 1, 4, and 3, also total 14. Its probability
differs only by a constant factor from the factorials, so once scaled it
draws exactly this curve, peaking at 3.5 customers an hour.

### Check it with conditional probability {#conditional-check book=d-checking-sufficiency-with-conditional-probability}

Toss 4 times and learn only that 2 heads came up. How likely is HTHT?

$$P(\text{HTHT} \mid 2 \text{ heads}) = \frac{p^2(1-p)^2}{6p^2(1-p)^2} = \frac{1}{6}$$

The $p$ cancels. With $p = 0.2$: $0.0256/0.1536 = 1/6$. With $p = 0.6$: $0.0576/0.3456 = 1/6$.

> [!KEY]
> A summary is sufficient when, once you know it, the remaining detail has the same probabilities whatever the parameter.

Note:
This is a sharper test, and it is the one the undergraduate course builds on.
Once you know there were two heads, each of the six arrangements is equally
likely, whatever the coin. So the arrangement cannot tell you anything about
p. Work through one of the numeric rows to show the cancellation is real.

### A summary that loses evidence {#not-sufficient book=d-checking-sufficiency-with-conditional-probability}

Toss twice; record only "at least one head".

$$P(\text{HH} \mid \text{at least one head}) = \frac{p}{2-p}$$

- With $p = 0.2$: about $0.111$
- With $p = 0.6$: about $0.429$
- The answer depends on $p$, so the detail still carries evidence

> [!QUESTION] How do I know a summary is losing something?
> If the leftover detail's probabilities change with the parameter, the detail still has something to say.

Note:
Contrast matters. Here the leftover detail, one head or two, has
probabilities that move with p. So knowing "at least one head" leaves
evidence on the table. Sufficiency is exactly the case where this does not
happen. That gives us both halves of the idea; next we collect the formulas.

# Formulas and a worked example

Write it down, then check it with numbers.

Note:
Next we gather the formulas in one place and run the worked example: two sequences with six heads, one candidate value of p.

### The formulas you need {#formulas video=formulas book=s-the-formulas-you-need}

For $n$ tosses with $x$ heads, and for counts $x_1, \ldots, x_n$ with total $T$:

$$P(\text{sequence}) = p^{x}(1-p)^{n-x}, \qquad \hat p = \frac{x}{n}$$

$$P(x_1,\ldots,x_n) = e^{-n\lambda}\,\frac{\lambda^{\,x_1+\cdots+x_n}}{x_1!\,x_2!\cdots x_n!}, \qquad \hat\lambda = \frac{T}{n}$$

- Coin: depends on the sequence only through $x$
- Counts: $\lambda$ enters only through $T$; the factorials hold no $\lambda$

Note:
Two formulas, two estimates. The coin probability depends on the sequence
only through the count x. In the count formula, everything except the total
is a fixed number once the counts are known, and none of it involves lambda.
That is why the estimate of lambda uses only the total.

### Worked example: sequence A {#worked-a video=worked-example book=s-a-worked-example}

Check $p = 0.6$ against **H, T, H, H, T, H, T, H, T, H**.

$$P(A) = 0.6^6 \times 0.4^4$$

1. $0.6^3 = 0.216$, so $0.6^6 = 0.216^2 = 0.046656$
2. $0.4^2 = 0.16$, so $0.4^4 = 0.16^2 = 0.0256$
3. $P(A) = 0.046656 \times 0.0256 \approx 0.001194$

Note:
Do this arithmetic live. Squaring 0.216 and 0.16 keeps the numbers
manageable. The answer, about 0.001194, is small, and that is fine: any one
exact sequence of ten tosses is unlikely. What matters is the comparison on
the next slide.

### Worked example: sequence B and the verdict {#worked-b video=worked-example book=s-a-worked-example}

Sequence B: **H, H, H, H, H, H, T, T, T, T**.

$$P(B) = 0.6^6 \times 0.4^4 \approx 0.001194$$

- The same six factors of 0.6 and four of 0.4
- The candidate $p = 0.6$ gets identical support from A and B
- The estimate is $\hat p = 6/10 = 0.6$ either way

> [!QUESTION] Does this hold for other candidate values of p?
> Yes. Both sequences give $p^6(1-p)^4$ for every $p$, so they agree everywhere.

Note:
Sequence B is built from exactly the same factors, so its probability is the
same number. Whichever sequence you saw, the coin gets the same support and
your estimate is 0.6. Someone usually asks whether we picked a lucky value of
p. We did not: the algebra makes the two equal for every p.

# Using it well

Not always a total, and always for one unknown.

Note:
Two lessons in this section. The useful summary is not always a total, and a
sufficient summary is sufficient for one unknown in one model. Then we list
the mistakes that trip people up.

### Not always a total: the largest serial {#tanks book=d-a-third-example-serial-numbers-and-the-largest-value}

Tanks are numbered $1, \ldots, N$; captured serials are 19, 40, 42, 60.

- The chance of these captures is $0$ if $N < 60$
- For $N \ge 60$ it depends on $N$ alone, not on 19, 40, or 42
- The **largest serial** is the sufficient statistic
- Estimate: $\hat N = m + m/k - 1 = 60 + 15 - 1 = 74$

> [!QUESTION] Is the sufficient statistic always a sum or a mean?
> No. When the unknown is a boundary, the largest value carries it.

Note:
This is the German tank problem from the Second World War. Only the largest
serial decides where the probability switches from zero to positive, so it
is the summary to keep. The estimate pushes beyond 60 by one typical gap.
For August 1942 this method gave 327 tanks a month against intelligence
reports of about 1,550; German records showed 342.

### Sufficient for what? {#sufficient-for-what video=mistakes book=s-common-mistakes}

The café total is sufficient for the **average rate**, not for every question.

- It cannot say which hour was busiest
- It is sufficient only if every hour shares the same rate
- Sufficiency belongs to one unknown in one model, not to the number itself

> [!QUESTION] So can the café owner discard the daily counts?
> Only for the average rate. To compare Mondays with Fridays, she needs the daily breakdown.

Note:
This is the mistake with real cost. A total that is sufficient for one
question can be useless for another. If you might later ask about patterns,
such as busy hours or weekday effects, the detail you discarded was the
evidence. Keep raw data when the questions are not settled.

### Three more mistakes {#more-mistakes book=s-common-mistakes}

- **"Sufficient statistic" is not "sufficient sample size."** Same word, unrelated ideas.
- **Data reduction usually loses information.** Sufficiency names the provable exceptions.
- **One or two matching sequences prove nothing.** The algebra must show every sequence with the same count agrees.

> [!WARNING]
> Different probabilities need not mean different evidence; a fixed ratio across all parameter values means the same evidence.

Note:
Run through these briskly. The third one matters for anyone who checks
things by example: two cases agreeing is a coincidence until the algebra
says it holds for all. The warning is from the café: two different count
patterns with the same total have different probabilities, but their ratio
does not depend on the rate, so they carry the same evidence.

# Summary

What to keep, and where we go next.

Note:
Let's pull the session together: the ideas, the formulas, a quick decision
guide, and a pointer to the next chapter.

### Key ideas {#key-ideas}

- Any sequence with $x$ heads in $n$ tosses has probability $p^x(1-p)^{n-x}$
- So the order adds nothing about $p$ once you know the count
- A summary that keeps all the evidence about a parameter is a **sufficient statistic**
- For counts, the total is sufficient for the rate
- The summary is not always a total: for a boundary, keep the largest value
- Sufficiency is always for one unknown, in one model

Note:
Six lines to take away. If you remember one thing, make it the last line:
sufficiency is a property of a summary relative to a question and a model.
Everything else is the coin and café examples that show why.

### Formulas to remember {#formulas-to-remember}

The table collects what each model lets you keep:

| Model | Keep | Estimate |
|---|---|---|
| Coin tosses | count of heads $x$ | $\hat p = x/n$ |
| Counts at a steady rate | total $T$ | $\hat\lambda = T/n$ |
| Serial numbers $1, \ldots, N$ | largest value $m$ | $\hat N = m + m/k - 1$ |

Note:
Read the table row by row. The middle column is the sufficient statistic, the
right column is the estimate built from it. The third row, from the tank example, is there to remind you that the
summary depends on the model.

### Keep the detail or the summary? {#decision}

Use this check before discarding raw data:

```mermaid
flowchart TD
  A["Which unknown do you need?"] --> B{"Is the model settled?"}
  B -->|No| K["Keep the raw data"]
  B -->|Yes| C{"Is the summary sufficient for that unknown?"}
  C -->|Yes| S["Keep the summary"]
  C -->|No| K
```

Note:
This is the working rule. Name the unknown, confirm the model is one you
trust, and check that the summary is sufficient for that unknown in that
model. If any answer is no or unsure, keep the raw data. Storage is cheap
compared with evidence you can't get back.

### What's next {#whats-next video=where-next book=s-stepping-up}

- A best single number is still a single number
- The next chapter, on confidence intervals, gives a sense of how wrong it might be
- The undergraduate course makes "the order adds nothing" precise and turns any crude estimate into one that is never worse

Note:
Close by looking ahead. We know which summary to keep and how to estimate
from it. But an estimate of 0.6 says nothing about how far from the truth it
might be. The next chapter supplies that: a range with a stated level of
confidence.
