---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 4"
  - "Weiss ch. 4"
questions:
  - q: "A bag holds 4 red balls and 6 blue balls. You draw one ball at random. What is the sample space, and what is the probability of the event 'red'?"
    a: "The sample space is the set of the 10 individual balls, each equally likely to be drawn. The event 'red' is the subset containing the 4 red balls, so its probability is 4/10, which is 0.4. You are dividing the count of outcomes in the event by the total count of outcomes in the sample space, which only works because every ball is equally likely to be picked."
  - q: "Two events are disjoint. Does that mean they are independent?"
    a: "No. Disjoint means the two events cannot both happen, so knowing one occurred tells you the other definitely did not, which is about as far from independent as two events can be. Independent means one event happening tells you nothing about the other. Disjoint events with positive probability are always dependent, because P(A and B) = 0 for disjoint events, while independence requires P(A and B) = P(A) times P(B), which is only 0 if one of the probabilities is already 0."
  - q: "You roll two fair dice. Using the addition rule, find the probability that the sum is 7 or both dice show the same number."
    a: "Let A be 'sum is 7' and B be 'both dice match'. There are 6 outcomes in A (1-6, 2-5, 3-4, 4-3, 5-2, 6-1) and 6 outcomes in B (1-1 through 6-6), out of 36 total outcomes. A and B cannot both happen, because a sum of 7 needs two different numbers, so A and B are disjoint and their overlap is 0. The addition rule gives P(A or B) = 6/36 + 6/36 - 0 = 12/36, which is 1/3."
  - q: "A weather app says there is a 30% chance of rain tomorrow. If it does not rain, was the app wrong?"
    a: "Not necessarily. A probability is a statement about how often rain would follow from conditions like tomorrow's, not a prediction of what will happen on this one day. A well-calibrated forecaster who says 30% is right if it rains on roughly 30% of the days they said that, and wrong only if that long-run rate is off, not because any single day went one way or the other."
---

Imagine flipping a coin, rolling a die, or picking a card from a shuffled deck.
Before you act, you cannot say exactly what will happen, but you are not
completely in the dark either. You know a die will show one of six numbers,
and you have a strong sense that each number is as likely as any other. This
chapter turns that sense into arithmetic you can use to compute an exact
answer, instead of a feeling you can only describe.

## The idea

Start with a single fair six-sided die. Rolling it once is a **random
experiment**: an action whose result you cannot predict in advance, but whose
possible results you can list completely before you act. Each possible result,
such as "the die shows 4", is an **outcome**. The set of every outcome is the
**sample space**, written $S$. For one die, $S = \{1, 2, 3, 4, 5, 6\}$.

An **event** is any collection of outcomes you care about. "The die shows an
even number" is the event $\{2, 4, 6\}$. "The die shows a 4" is the event
$\{4\}$, containing a single outcome. An event either happens, if the actual
outcome is a member of it, or does not.

### Equally likely outcomes and counting

When every outcome in $S$ is exactly as likely as every other, and $S$ has a
finite number of outcomes, you can compute the probability of an event $A$ by
counting:

$$P(A) = \frac{\text{number of outcomes in } A}{\text{number of outcomes in } S}$$

For "the die shows an even number", $P(A) = 3/6 = 0.5$. This counting rule only
works when the outcomes are equally likely. A biased die, or a race between
runners of different speeds, needs a different assignment of probabilities to
outcomes, and the rules below hold whether or not the outcomes are equally
likely.

### The three rules every probability obeys

Whatever assigns the numbers, three rules must hold for the assignment to
deserve the name "probability".

1. Every event's probability is between 0 and 1. With a finite list of
   outcomes, an event with probability 0 never happens; one with probability
   1 always does.
2. The whole sample space has probability 1. Something in your list of
   possible outcomes happens, with certainty.
3. If two events cannot both happen, meaning they share no outcome, their
   probabilities add: $P(A \text{ or } B) = P(A) + P(B)$.

Two events that share no outcome are called **disjoint**. "The die shows 1"
and "the die shows 6" are disjoint. "The die shows an even number" and "the
die shows a number above 3" are not disjoint, because 4 and 6 belong to both.

### Complement, union, and the overlap you must not double-count

The **complement** of an event $A$, written $A^c$, is everything in $S$ that is
not in $A$. Since $A$ and $A^c$ together make up all of $S$ and share no
outcome, rule 3 gives $P(A) + P(A^c) = 1$.

For two events that are not disjoint, adding their probabilities counts the
overlap twice. The fix subtracts it back out:

$$P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$$

Picture the outcomes 4 and 6, which sit in both "even" and "above 3". Add the
two events' probabilities and those two outcomes are counted in both sums.
Subtracting $P(A \text{ and } B)$ removes the duplicate.

### Why relative frequency settles down

Roll the die once and you learn nothing about the probability of a 4; it
either shows or it does not. Roll it a thousand times and the fraction of
rolls showing a 4 gets close to $1/6$ and stays close. This settling down is
called the **relative frequency** interpretation of probability: not a
guarantee about any one roll, but a description of what a long run of
identical, independent rolls looks like.

```demo
{ "id": "dice-and-frequencies", "caption": "Roll the dice many times and watch the relative frequency of each face close in on 1/6." }
```

## The formulas you need

Write $S$ for the sample space and $A$, $B$ for events.

The equally-likely-outcomes rule, valid only when every outcome in $S$ is
equally likely:

$$P(A) = \frac{\text{number of outcomes in } A}{\text{number of outcomes in } S}$$

The bounds every probability satisfies:

$$0 \le P(A) \le 1$$

The probability of the whole sample space:

$$P(S) = 1$$

The complement rule, where $A^c$ is "$A$ does not happen":

$$P(A^c) = 1 - P(A)$$

The addition rule for disjoint events, where $A$ and $B$ share no outcome:

$$P(A \text{ or } B) = P(A) + P(B)$$

The general addition rule, for events that may share outcomes:

$$P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$$

## A worked example

Roll two fair dice and record the two numbers shown. Writing the first die's
result and the second die's result as a pair, the sample space has 36 equally
likely outcomes:

$$S = \{(1,1), (1,2), \dots, (6,5), (6,6)\}$$

**Question 1: what is the probability the two dice sum to 8?**

The pairs summing to 8 are $(2,6), (3,5), (4,4), (5,3), (6,2)$, which is 5
outcomes. So $P(\text{sum} = 8) = 5/36$.

**Question 2: what is the probability of at least one 6?**

Counting the pairs with a 6 directly is fiddly, so use the complement. "No 6
on either die" leaves 5 choices for each die, giving $5 \times 5 = 25$
outcomes. So

$$P(\text{at least one } 6) = 1 - P(\text{no } 6) = 1 - \frac{25}{36} = \frac{11}{36}$$

**Question 3: what is the probability the sum is 8 or both dice match?**

Let $A$ be "sum is 8" with $P(A) = 5/36$, and $B$ be "both dice match" with 6
outcomes, $(1,1)$ through $(6,6)$, so $P(B) = 6/36$. Only $(4,4)$ sits in both,
so $P(A \text{ and } B) = 1/36$. The general addition rule gives

$$P(A \text{ or } B) = \frac{5}{36} + \frac{6}{36} - \frac{1}{36} = \frac{10}{36} = \frac{5}{18}$$

Rolling two dice, you should expect a sum of 8 or a matching pair a little more
often than one time in four.

## Common mistakes

- **Forgetting the overlap.** Adding $P(A)$ and $P(B)$ directly when $A$ and
  $B$ can both happen double-counts the outcomes they share. Check whether the
  events are disjoint before choosing which addition rule to use.
- **Using the counting formula on unequal outcomes.** $P(A) = |A|/|S|$ only
  holds when every outcome is equally likely. "Rain" and "no rain" are two
  outcomes, but they are not equally likely, so treating each as probability
  $1/2$ is a mistake, not a shortcut.
- **Treating a single trial as evidence about the rule.** A coin landing heads
  three times in a row does not mean the next toss is more likely to be tails.
  Each toss is a separate event, and relative frequency settles down only over
  many repetitions, not within a handful of them.
- **Confusing an event with an outcome.** "The die shows an even number" is an
  event containing three outcomes, not one outcome by itself. Probabilities
  attach to events, and an outcome is an event with a single member.
- **Assuming disjoint means independent, or the reverse.** Disjoint events are
  strongly dependent, because one happening rules the other out completely.
  Independence is a separate idea that the next chapter defines properly.

## Stepping up

Here, probability meant counting equally likely outcomes, and the addition
rule only covered two events at a time. The undergraduate tier states the
rules as axioms that hold for any sample space, equally likely or not, finite
or infinite, and shows that everything above follows logically from three of them alone. It
extends the addition rule to countably many events, proves
a rule for three events at once, and replaces "count the outcomes" with
systematic counting techniques, permutations and combinations, for sample
spaces too large to list by hand. The die and card examples stay the same; what
changes is why you are allowed to trust the arithmetic.
