---
tier: school
minutes: 14
sources:
  - title: "NCERT Mathematics Class 11, chapter 14: Probability"
    url: "https://ncert.nic.in/textbook/pdf/kemh114.pdf"
  - title: "MIT 18.05 Introduction to Probability and Statistics, Reading 2: Probability terminology and examples"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class02-prep_pdf/"
  - title: "Grinstead and Snell, Introduction to Probability, chapter 1"
    url: "https://math.dartmouth.edu/~prob/prob/prob.pdf"
  - title: "OpenIntro Statistics, chapter 3: Probability"
    url: "https://www.openintro.org/book/os/"
---

## Why these three rules and not others

The three rules in the core tier can look like arbitrary choices. They are
not. They are the three things that are true of every fraction you could ever
compute by counting, so any sensible idea of "how likely" has to obey them.

Picture a long record of an experiment: 1,000 rolls of a die, each written
down. For any event, you can compute the fraction of rolls on which it
happened. That fraction has three properties you cannot avoid.

- It sits between 0 and 1, because an event cannot happen on fewer than none
  of the rolls or on more than all of them.
- The fraction for "something in the sample space happened" is exactly 1,
  because every roll produced some outcome.
- If two events never happen together, the fraction for "one or the other" is
  the sum of the two fractions, because each roll on which either happened is
  counted in exactly one of them.

A probability is meant to be the value these fractions settle towards. If an
assignment of numbers broke one of the rules, no long record could ever
produce it, and the numbers would describe no experiment at all. The rules
are the smallest list that captures "behaves like a fraction of a whole".

Everything else follows from those three. Take the complement rule. The
events $A$ and $A^c$ never happen together and between them cover all of $S$,
so rules 2 and 3 give $P(A) + P(A^c) = P(S) = 1$. Take the impossible event,
the empty set $\varnothing$. It is the complement of $S$, so
$P(\varnothing) = 1 - 1 = 0$. Neither of these needed counting, which is why
they stay true for a biased die, a cricket match, or tomorrow's weather.

The general addition rule has the same kind of reason behind it. Split
$A \text{ or } B$ into three pieces that share nothing: outcomes only in $A$,
outcomes only in $B$, and outcomes in both. Adding $P(A)$ and $P(B)$ counts
the first two pieces once and the shared piece twice. Subtracting
$P(A \text{ and } B)$ once leaves every piece counted exactly once. The
formula is a bookkeeping correction, not a separate law.

## A second worked example: a pack of cards

A standard pack has 52 cards in four suits of 13. Shuffle it well and draw one
card, so every card is equally likely.

**Question 1: what is the probability the card is a king or a heart?**

Let $K$ be "king", with 4 outcomes, and $H$ be "heart", with 13. They overlap
in one card, the king of hearts. The general addition rule gives

$$P(K \text{ or } H) = \frac{4}{52} + \frac{13}{52} - \frac{1}{52} = \frac{16}{52} = \frac{4}{13}$$

A quick check by direct counting: the 13 hearts plus the 3 kings that are not
hearts make 16 cards, and $16/52 = 4/13$.

**Question 2: what is the probability the card is neither a king nor a heart?**

"Neither" is the complement of "king or heart", so

$$P(\text{neither}) = 1 - \frac{4}{13} = \frac{9}{13}$$

**Question 3: draw two cards together. What is the probability both are aces?**

Order does not matter here, so count unordered pairs. The number of ways to
choose 2 cards from 52 is $\binom{52}{2} = 1326$, and the number of ways to
choose 2 of the 4 aces is $\binom{4}{2} = 6$. Every pair is equally likely, so

$$P(\text{two aces}) = \frac{6}{1326} = \frac{1}{221}$$

That is about 0.45%, or roughly one deal in 221. The one trap is mixing
methods: if you count ordered pairs on top of the fraction, you must count
ordered pairs on the bottom too. Both $6/1326$ and $12/2652$ give $1/221$.

## A third worked example: probabilities from data

Equally likely outcomes are rare outside games. Most probabilities come from
records. A college blood-donation camp records the blood group of 500
donors, with the following counts:

| Blood group | O | B | A | AB | Total |
|---|---|---|---|---|---|
| Donors | 180 | 160 | 110 | 50 | 500 |

The four groups are the outcomes, and they are far from equally likely.
Using the relative frequencies as probabilities for a donor drawn at random
from this camp gives $P(O) = 0.36$, $P(B) = 0.32$, $P(A) = 0.22$, and
$P(AB) = 0.10$. The four values add to 1, as rule 2 demands.

**Which donors can give red cells to a patient with group B?** Groups O and B
can. These are disjoint outcomes, so rule 3 gives $P(O \text{ or } B) =
0.36 + 0.32 = 0.68$.

**What fraction of donors carry the A antigen or the B antigen?** A donor
carries the A antigen in groups A and AB, so $P(\text{A antigen}) = 0.22 +
0.10 = 0.32$. A donor carries the B antigen in groups B and AB, so
$P(\text{B antigen}) = 0.32 + 0.10 = 0.42$. These two events overlap in group
AB, so

$$P(\text{A antigen or B antigen}) = 0.32 + 0.42 - 0.10 = 0.64$$

Check it another way. The only donors carrying neither antigen are group
O, so the complement rule gives $1 - 0.36 = 0.64$. Two different routes, the
same answer: that agreement is what the rules guarantee.

The counting formula $|A|/|S|$ played no part here. The rules held because
the numbers came from fractions of a real record, which is the whole point of
the first section.

## Try it yourself

Work these three before reading the answers that follow them.

1. A number is chosen at random from 1 to 100. Find the probability it is
   divisible by 3 or by 5.
2. Three fair coins are tossed. Find the probability of at least one head.
3. For two events, $P(A) = 0.5$, $P(B) = 0.4$, and $P(A \text{ or } B) = 0.7$.
   Find $P(A \text{ and } B)$ and the probability that exactly one of $A$ and
   $B$ happens.

**Answers.**

1. There are 33 multiples of 3 and 20 multiples of 5 up to 100. The numbers
   divisible by both are the multiples of 15, and there are 6 of them. So the
   probability is $(33 + 20 - 6)/100 = 47/100$.
2. Use the complement. "No head" means all three show tails, which is 1
   outcome out of $2^3 = 8$. So $P(\text{at least one head}) = 1 - 1/8 = 7/8$.
3. Rearranging the general addition rule gives
   $P(A \text{ and } B) = 0.5 + 0.4 - 0.7 = 0.2$. "Exactly one" is "at least
   one" with "both" removed, so it is $0.7 - 0.2 = 0.5$.

## Classic confusions, looked at closely

**Counting cases that are not equally likely.** In 1754 the French
mathematician d'Alembert argued that the chance of at least one head in two
tosses is $2/3$. He counted three cases: heads first, tails then heads, and two
tails. Those three cases are not equally likely. Listing all four ordered
pairs, HH, HT, TH, and TT, shows that "heads first" covers two of them, so the
chance of at least one head is $3/4$. Naming the cases you care about is not
the same as listing outcomes that are equally likely. The same trap catches
the sum of two dice: there are 11 possible sums from 2 to 12, and a sum of 7
has probability $6/36$, while a sum of 2 has only $1/36$.

**The gambler's fallacy.** After three heads, the chance of heads on the
fourth toss of a fair coin is still $1/2$. The sequence HHHH has probability
$1/16$, which feels rare. But HHHT also has probability $1/16$. Once three
heads have happened, those two sequences are the only ones left, and they are
equally likely. The coin does not keep a record to balance.

**Expecting the long run in a short run.** Seven heads in ten tosses of a fair
coin feels like evidence of bias. It is not strong evidence. The chance of 7
or more heads in 10 fair tosses is $176/1024$, about 0.17, so about one person
in six tossing a fair coin ten times sees it. Relative frequency settles down
only over many repetitions, and ten is not many.

**Adding probabilities that overlap.** A student reads that a mobile shop's
customers buy a case with probability 0.6 and a screen guard with probability
0.5, and concludes that the probability of buying at least one is 1.1. A
probability above 1 is the alarm. The two events overlap, and the overlap must
be subtracted before the sum means anything.

## Where this is used: reading a weather forecast

A forecast of "30% chance of rain" is a probability you can test, but only
over many days. Suppose a weather office issued that forecast on 40 days in a
season, and it rained on 13 of them. The relative frequency is $13/40 = 0.325$,
close to the stated 0.30. A forecaster whose 30% days bring rain about 30% of
the time is called **well calibrated**.

This is the relative-frequency meaning from the core tier at work. No single
day can prove the forecaster right or wrong, because on one day it either
rains or it does not. A season of forecasts can, because the fraction of rainy
days among the "30%" days is a relative frequency, and it has to settle near
0.30 if the forecasts mean what they say. Forecast offices check their
calibration this way, grouping days by the probability they announced and
comparing each group's announced value with what happened.

## Further reading

- [NCERT Mathematics Class 11, chapter 14: Probability](https://ncert.nic.in/textbook/pdf/kemh114.pdf).
  The school text's own treatment of events and the axiomatic approach, with
  many solved card and dice examples in the style used here.
- [MIT 18.05, Reading 2: Probability terminology and examples](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class02-prep_pdf/).
  A short, clear introduction to sample spaces, events, and the rules, from a
  first university course that assumes only school mathematics.
- [Grinstead and Snell, Introduction to Probability](https://math.dartmouth.edu/~prob/prob/prob.pdf),
  chapter 1. A free textbook that simulates coin and dice experiments to show
  relative frequency settling down, with historical notes.
- [OpenIntro Statistics](https://www.openintro.org/book/os/), chapter 3. Free
  and applied, with probabilities computed from real tables of data like the
  blood-group example.
