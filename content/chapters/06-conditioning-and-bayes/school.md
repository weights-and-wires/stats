---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 4"
  - "Weiss ch. 4"
questions:
  - q: "A bag has 3 red and 7 blue balls. A ball is drawn and kept aside without you seeing its colour, then a second ball is drawn. Given that the second ball is red, does that tell you anything about the colour of the first? Explain in one sentence why or why not."
    a: "Yes. Once you know the second ball is red, there is one fewer red ball available for the first draw to have taken, which changes the probability that the first ball was red compared to before you knew the second ball's colour. The two draws are not independent, because removing a ball changes the bag for the next draw."
  - q: "A test for a condition present in 2% of a population is 95% accurate for both people who have it and people who do not. Without doing the full calculation, say whether the chance a positive result really means the person has the condition is closer to 95%, 50%, or 20%, and say why."
    a: "It is closer to 20%. Because only 2% of the population has the condition, the healthy 98% produce far more false positives, at a 5% rate, than the sick 2% produce true positives at a 95% rate. The pool of false alarms from the large healthy group outweighs the pool of true detections from the small sick group, which pulls the answer well below 95%."
  - q: "Two events are mutually exclusive. Are they independent? Justify your answer."
    a: "No, unless one of them has probability zero. Mutually exclusive means the two events cannot both happen, so once you learn that one has occurred, the probability of the other becomes exactly zero. Independence means learning about one event leaves the other's probability unchanged. Dropping a probability to zero is about as large a change as a probability can undergo, so mutually exclusive events are strongly dependent, not independent."
  - q: "A factory's machine A makes 70% of all bulbs and machine B makes the remaining 30%. Machine A's bulbs are defective 2% of the time and machine B's are defective 6% of the time. What fraction of all bulbs are defective?"
    a: "Use the law of total probability. The defective fraction is $(0.70)(0.02) + (0.30)(0.06) = 0.014 + 0.018 = 0.032$. So 3.2% of all bulbs coming off the line are defective, combining both machines' contributions weighted by how much each machine produces."
---

A school runs a free health camp and screens every student for a rare eye
condition using a five-minute test. Almost none of the 1,200 students in the
school are expected to have the condition. One student's test comes back
positive. Before the result, that student had almost no reason to worry. After
it, how worried should they actually be? Answering that question precisely,
rather than by gut feeling, is what this chapter teaches.

## The idea

Start with a phrase you already use loosely: "given that". "Given that it is
raining, take an umbrella." Probability has a precise version of this idea,
called **conditional probability**, and it means restricting your attention to
a smaller world.

Picture the sample space, the set of every possible outcome, as a rectangle.
An event is a region inside it. Ordinary probability asks what fraction of the
whole rectangle an event covers. Conditional probability asks a narrower
question: once you are told that event $B$ has happened, you throw away
everything outside $B$ and ask what fraction of $B$ is covered by event $A$.
That fraction is written $P(A \mid B)$, read "the probability of $A$ given
$B$", and it is defined as

$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}$$

Learning that $B$ happened does not change the world. It changes which part of
the world you are still considering.

### Independence, and how it differs from "cannot happen together"

Two events are **independent** when learning about one tells you nothing
about the other: $P(A \mid B) = P(A)$. Roll a fair die. Let $A$ be "the result
is even" and $B$ be "the result is more than 3". Knowing the result is more
than 3 leaves three equally likely outcomes, 4, 5, and 6, two of which are
even, so $P(A \mid B) = 2/3$, while $P(A) = 1/2$ on its own. These two events are not
independent — one shifts your view of the other.

Students often mix up independence with a different idea: **mutually
exclusive** events, which cannot happen together at all, so
$P(A \cap B) = 0$. These are close to the opposite of independent. If $A$ and
$B$ are mutually exclusive and you learn $B$ happened, then $A$ becomes
impossible: $P(A \mid B) = 0$, a large change from whatever $P(A)$ was before.
Two events with no overlap depend on each other about as strongly as two
events can.

### Combining probabilities in stages: a factory example

A factory has two machines. Machine A makes 70% of all bulbs, and 2% of its
bulbs are defective. Machine B makes the remaining 30%, and 6% of its bulbs
are defective. What fraction of all bulbs leaving the factory are defective?

A tree diagram makes this concrete. The first branch splits bulbs by machine,
70% down the A branch and 30% down the B branch. From each machine, a second
branch splits bulbs into defective and fine, using that machine's own
defect rate. Multiplying along a path gives the probability of that path, and
adding every path that ends in "defective" gives the overall defective
fraction:

$$P(\text{defective}) = P(A)P(\text{defective} \mid A) + P(B)P(\text{defective} \mid B)$$

This is the **law of total probability**: to find the probability of an
event, split the sample space into non-overlapping pieces that cover
everything possible, find the event's probability inside each piece, and add
the pieces back together, weighted by how likely each piece is.

### Turning the question around

The factory's manager can now ask the reverse question: given that a bulb
pulled off the shelf is defective, what is the chance it came from machine A
rather than machine B? This reverse question, from effect back to cause, is
answered by **Bayes' theorem**:

$$P(A \mid \text{defective}) = \frac{P(A)P(\text{defective} \mid A)}{P(\text{defective})}$$

The denominator is exactly the law of total probability calculation above.
Bayes' theorem is not a separate fact to memorise. It is the definition of
conditional probability, applied twice, once forwards and once backwards, and
divided through.

This is precisely the calculation the health camp needs, and it is the
subject of the worked example below.

## The formulas you need

Let $A$, $B$ be events, and let $A_1, A_2, \dots, A_k$ be a set of events that
are mutually exclusive and together cover every possible outcome.

**Conditional probability.** How likely $A$ is, once you know $B$ happened:

$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \qquad P(B) > 0$$

**Multiplication rule.** Rearranging the definition to find the probability
that both happen:

$$P(A \cap B) = P(A \mid B)\,P(B)$$

**Independence.** $A$ and $B$ are independent exactly when knowing one
changes nothing about the other:

$$P(A \cap B) = P(A)\,P(B)$$

**Law of total probability.** The overall probability of $B$, built from its
probability inside each piece $A_i$ of the sample space:

$$P(B) = \sum_{i=1}^{k} P(B \mid A_i)\,P(A_i)$$

**Bayes' theorem.** Reversing the direction of conditioning, from $A_i$ given
$B$ back to $B$ given $A_i$:

$$P(A_i \mid B) = \frac{P(B \mid A_i)\,P(A_i)}{\sum_{j=1}^{k} P(B \mid A_j)\,P(A_j)}$$

## A worked example

The eye condition from the opening affects 1% of students. The screening
test correctly flags 99% of students who have the condition (its
**sensitivity**) and correctly clears 99% of students who do not (its
**specificity**). A student's test comes back positive. What is the chance
they actually have the condition?

**Step 1.** Work with a concrete population so the arithmetic stays visible.
Imagine 10,000 students with the same rates as the school. Of these, 1% have
the condition:

$$10{,}000 \times 0.01 = 100 \text{ students with the condition}$$

$$10{,}000 - 100 = 9{,}900 \text{ students without it}$$

**Step 2.** Apply the test's accuracy to each group. Among the 100 with the
condition, 99% test positive:

$$100 \times 0.99 = 99 \text{ true positives}$$

Among the 9,900 without it, the test wrongly flags 1% of them, since its
specificity is 99%:

$$9{,}900 \times 0.01 = 99 \text{ false positives}$$

**Step 3.** Add up everyone who tested positive, for any reason:

$$99 + 99 = 198 \text{ total positives}$$

**Step 4.** Of those 198 positive results, only 99 are real. The chance a
positive result is genuine is

$$P(\text{condition} \mid \text{positive}) = \frac{99}{198} = 0.50$$

**What the answer means.** Despite a test that is 99% accurate by every
individual measure, a positive result on this rare condition means only a
50% chance of actually having it. The false positives from the enormous
healthy majority equal the true positives from the tiny affected group. This
is not a flaw in the arithmetic; it is what a rare condition and an imperfect
test genuinely produce together. A doctor seeing this result orders a second,
different test rather than starting treatment on the first positive alone.

## Common mistakes

- **Swapping the direction of conditioning.** $P(\text{positive} \mid
  \text{condition})$, the test's sensitivity, is not the same number as
  $P(\text{condition} \mid \text{positive})$, the number the patient actually
  wants. The worked example shows how far apart 99% and 50% can be.
- **Treating "mutually exclusive" and "independent" as similar ideas.** They
  point in nearly opposite directions. Mutually exclusive events become
  impossible once you learn about each other; independent events stay
  exactly as likely as before.
- **Judging a test by its accuracy alone.** A 99% accurate test says nothing
  about the final answer on its own. How rare the condition is in the group
  being tested matters equally, and ignoring it is the single most
  common error people make when reading medical or forensic evidence.
- **Building a law of total probability sum from pieces that overlap or miss
  cases.** The pieces $A_1, \dots, A_k$ must be mutually exclusive and cover
  every possibility. Leaving out a machine, or letting two categories share
  bulbs, wrecks the sum.
- **Dividing by zero without noticing.** $P(A \mid B)$ is undefined when
  $P(B) = 0$. If an event genuinely cannot happen, asking "given that it
  happened" is not asking a meaningful question.

## Stepping up

This tier treated $P(A \mid B)$ as a ratio computed on the spot, checked one
pair of events for independence, and stopped at a handful of outcomes. The
undergraduate tier shows that fixing $B$ and looking at $P(\cdot \mid B)$
produces a full, well-behaved probability rule of its own, so every property
you already know — complements, unions, addition — keeps working unchanged
inside it. It also extends independence beyond two events at a time, where a
surprising fact appears: three events can each pair up independently while
still, all three together, failing to behave independently as a group.
