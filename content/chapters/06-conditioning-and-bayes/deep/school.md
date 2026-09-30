---
tier: school
minutes: 15
sources:
  - title: "NCERT Mathematics Class 12 Part II, chapter 13: Probability"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "MIT 18.05, Reading 3: Conditional probability, independence and Bayes' theorem"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class03-prep_pdf/"
  - title: "OpenIntro Statistics, section 3.2: Conditional probability"
    url: "https://www.openintro.org/book/os/"
  - title: "Grinstead and Snell, Introduction to Probability, chapter 4"
    url: "https://math.dartmouth.edu/~prob/prob/prob.pdf"
---

## Why the formula divides by P(B)

The definition $P(A \mid B) = P(A \cap B)/P(B)$ is easiest to believe in a
table of counts. A school surveys all 200 students in class 12 and records
two facts about each: whether they play a sport and whether they wear
glasses. The results are in the following table:

| | Wears glasses | No glasses | Total |
|---|---|---|---|
| Plays a sport | 30 | 90 | 120 |
| No sport | 30 | 50 | 80 |
| Total | 60 | 140 | 200 |

Pick a student at random. The chance they wear glasses is $60/200 = 0.30$.
Suppose instead you are told the student plays a sport. You are no longer
choosing from 200 students. You are choosing from the 120 in the first row,
and 30 of them wear glasses, so

$$P(\text{glasses} \mid \text{sport}) = \frac{30}{120} = 0.25$$

Write the same fraction using probabilities of the whole group, by dividing
top and bottom by 200:

$$\frac{30}{120} = \frac{30/200}{120/200} = \frac{P(\text{glasses and sport})}{P(\text{sport})}$$

That is the formula. The top counts the students who satisfy both
conditions. The bottom rescales so that the smaller world, the sport players,
adds up to 1 again. Dividing by $P(B)$ is the step that turns "a fraction of
everyone" into "a fraction of the people you are still considering".

The same table shows why the order of conditioning matters. Among the 60
students who wear glasses, 30 play a sport, so $P(\text{sport} \mid
\text{glasses}) = 30/60 = 0.5$. That is a different number from
$P(\text{glasses} \mid \text{sport}) = 0.25$, because the two questions
restrict to different rows and columns of the table.

It also shows the law of total probability at work. The glasses-wearers come
from two rows, so $P(\text{glasses}) = P(\text{glasses} \mid
\text{sport})P(\text{sport}) + P(\text{glasses} \mid \text{no
sport})P(\text{no sport}) = 0.25 \times 0.6 + 0.375 \times 0.4 = 0.30$, which
matches the column total. Bayes' theorem recovers the other direction:
$P(\text{sport} \mid \text{glasses}) = 0.25 \times 0.6 / 0.30 = 0.5$. Every
formula in the core tier is a way of reading this one table.

## A second worked example: which bus made you late?

A student reaches school by one of three bus routes. From a term's records,
they take route X on 50% of days, route Y on 30%, and route Z on 20%. Each
route has its own rate of arriving late: 5% for X, 10% for Y, and 20% for Z.
One morning the student is late. Which route were they most likely on?

**Step 1: draw the tree.** The first branching is the route, with
probabilities 0.5, 0.3, and 0.2. From each route, a second branching splits
into late and on time, using that route's late rate.

**Step 2: multiply along each "late" path.**

$$P(X \cap \text{late}) = 0.5 \times 0.05 = 0.025$$

$$P(Y \cap \text{late}) = 0.3 \times 0.10 = 0.030$$

$$P(Z \cap \text{late}) = 0.2 \times 0.20 = 0.040$$

**Step 3: add the paths to get the total probability of being late.**

$$P(\text{late}) = 0.025 + 0.030 + 0.040 = 0.095$$

**Step 4: divide each path by the total.** Bayes' theorem gives

$$P(X \mid \text{late}) = \frac{0.025}{0.095} \approx 0.263, \quad P(Y \mid \text{late}) = \frac{0.030}{0.095} \approx 0.316, \quad P(Z \mid \text{late}) = \frac{0.040}{0.095} \approx 0.421$$

The three answers add to 1, which is a useful check.

**What the answer means.** Route Z is the route the student takes least
often, yet it is the most likely explanation for a late arrival, because its
late rate is four times route X's. Before the student was late, X was the best
guess at 50%. After, it is the worst at about 26%. The evidence did not merely
nudge the probabilities. It reversed their order.

## A third worked example: when a second test changes everything

A condition affects 2% of adults. A quick test detects it in 90% of people who
have it (sensitivity) and correctly clears 95% of people who do not
(specificity). An adult tests positive. What is the chance they have the
condition, and what changes if a second, independent test also comes back
positive?

Use 10,000 adults to keep the arithmetic visible.

**First test.**

- With the condition: $10{,}000 \times 0.02 = 200$ adults, of whom
  $200 \times 0.90 = 180$ test positive.
- Without it: $9{,}800$ adults, of whom $9{,}800 \times 0.05 = 490$ test
  positive by mistake.

That is $180 + 490 = 670$ positives, of which 180 are real:

$$P(\text{condition} \mid \text{one positive}) = \frac{180}{670} \approx 0.269$$

**Second test.** Only the 670 people who tested positive take it. Of the 180
with the condition, $180 \times 0.90 = 162$ test positive again. Of the 490
false positives, $490 \times 0.05 = 24.5$ test positive again on average.
Among those positive twice,

$$P(\text{condition} \mid \text{two positives}) = \frac{162}{162 + 24.5} = \frac{162}{186.5} \approx 0.869$$

**What the answer means.** One positive result moves the chance from 2% to
about 27%, which is still more likely wrong than right. A second positive
moves it to about 87%. The second test has the same accuracy, but it is applied
to a different group, the people already flagged once, where the condition is far
more common. The 27% from the first test acts as the starting point for the
second. That is why screening programmes follow a positive result with a
confirmation test before any treatment starts.

The second step assumed that the two tests make mistakes independently. If
the same thing that fooled the first test, such as a medicine the person is
taking, also fools the second, the second positive carries much less
information and 87% is too high.

## Try it yourself

Work these three before reading the answers after them.

1. Using the glasses table, find $P(\text{no sport} \mid \text{no glasses})$.
2. Two cards are drawn one after another without replacement from a pack of
   52. Find the probability the second is an ace given the first is an ace,
   and the probability both are aces.
3. In an inbox, 40% of emails are spam. The word "offer" appears in 25% of
   spam emails and in 2% of genuine emails. An email contains "offer". Find
   the probability it is spam.

**Answers.**

1. Restrict to the 140 students without glasses. Of them, 50 play no sport,
   so the probability is $50/140 = 5/14 \approx 0.357$.
2. After one ace is removed, 3 aces remain among 51 cards, so
   $P(\text{second ace} \mid \text{first ace}) = 3/51 = 1/17$. The
   multiplication rule gives $P(\text{both aces}) = (4/52)(3/51) = 1/221$.
3. The two paths ending in "offer" have probabilities $0.4 \times 0.25 = 0.1$
   for spam and $0.6 \times 0.02 = 0.012$ for genuine. So
   $P(\text{spam} \mid \text{offer}) = 0.1/0.112 \approx 0.893$. Spam filters
   combine many words this way, each word updating the probability left by
   the words before it.

## Confusions that catch strong students

**The Monty Hall problem.** A game show has three doors. A car is behind one
and goats are behind the other two. You pick door 1. The host, who knows where
the car is, opens one of the other doors to show a goat, and offers you the
chance to switch. Most people say the two closed doors are equally likely.
They are not.

Condition carefully. Your first pick is right in one game in three, whichever
door the host opens, because he can always show a goat. When your pick is
wrong, which happens in two games out of three, the host is forced to open the
only other goat door, and switching wins. So switching wins in two games out
of three. The key fact is the host's rule: he knows where
the car is and never opens it. If instead he opened a door at random and it
happened to show a goat, the two closed doors really would be equally likely.
The undergraduate deep tier works that version through.

**"At least one" is not "this one".** A family has two children, and you learn
that at least one is a girl. What is the chance both are girls? List the
equally likely families: girl-girl, girl-boy, boy-girl, boy-boy. The
information removes only boy-boy, leaving three families, of which one is
girl-girl. The answer is $1/3$. If instead you learn that the elder child is a
girl, only girl-girl and girl-boy remain, and the answer is $1/2$. The two
questions sound alike and condition on different events.

**Mixing up the direction.** "Almost every elephant has four legs" says
$P(\text{four legs} \mid \text{elephant})$ is close to 1. It says nothing
useful about $P(\text{elephant} \mid \text{four legs})$, which is tiny,
because four-legged animals are overwhelmingly not elephants. In the health
camp example of the core tier, a 99% sensitivity is the first kind of
statement and a 50% chance of having the condition is the second.

**Assuming draws are independent when they are not.** With replacement, each
draw from a bag starts from the same bag, and the draws are independent.
Without replacement, each draw changes the bag, and the multiplication rule
needs the conditional probability for the second draw, as in question 2 of
the exercises.

## Same test, different town

A test with 99% sensitivity and 99% specificity gives very different answers
in different groups, because the fraction who have the condition, the
**prevalence**, changes the size of the healthy crowd producing false alarms.
The following table uses 100,000 people in each group:

| Prevalence | True positives | False positives | $P(\text{condition} \mid \text{positive})$ |
|---|---|---|---|
| 0.1% | 99 | 999 | 0.090 |
| 1% | 990 | 990 | 0.500 |
| 10% | 9,900 | 900 | 0.917 |
| 50% | 49,500 | 500 | 0.990 |

The test is the same in every row. At a prevalence of 0.1%, the kind of rate a
rare condition has in the general public, fewer than one positive in ten is
real. At 10%, the kind of rate it might have among patients a doctor already
suspects, more than nine in ten are real. This is why doctors test people with
symptoms or risk factors first, and why the same positive result means more
from a specialist clinic than from a random screening camp. The table is
Bayes' theorem with the prior changed and everything else held fixed.

## Further reading

- [NCERT Mathematics Class 12 Part II, chapter 13: Probability](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The school text's treatment of conditional probability, the multiplication
  rule, total probability, and Bayes' theorem, with many solved tree-diagram
  problems in the style of the bus example.
- [MIT 18.05, Reading 3: Conditional probability, independence and Bayes' theorem](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class03-prep_pdf/).
  A clear first-university treatment that uses trees and tables throughout,
  including the base-rate problem and Monty Hall.
- [OpenIntro Statistics](https://www.openintro.org/book/os/), section 3.2.
  Conditional probability computed from real two-way tables of data, with
  exercises in the same style as the glasses survey.
- [Grinstead and Snell, Introduction to Probability](https://math.dartmouth.edu/~prob/prob/prob.pdf),
  chapter 4. A longer treatment of conditional probability with a careful
  discussion of Monty Hall and why the host's rule matters.
