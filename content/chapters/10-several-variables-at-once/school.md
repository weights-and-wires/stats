---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 4"
  - "Weiss ch. 4–5"
questions:
  - q: "Out of 40 students, 20 got Q1 right and, of those, 15 also got Q2 right. What is P(Y = 1 | X = 1), where X = 1 means Q1 correct and Y = 1 means Q2 correct?"
    a: "Divide the count in the X = 1 row that also has Y = 1 by the X = 1 row total: 15/20 = 0.75. This is a conditional probability, so you divide by the row total for X = 1, not by the overall total of 40. Dividing by 40 instead would give the joint probability P(X = 1, Y = 1) = 0.375, a different and smaller number."
  - q: "In the quiz table, P(X = 1) = 0.5 and P(Y = 1) = 0.675. If the two questions were independent, what would P(X = 1, Y = 1) equal, and how does that compare with the true value of 0.375?"
    a: "Independence would require P(X = 1, Y = 1) = P(X = 1) x P(Y = 1) = 0.5 x 0.675 = 0.3375. The actual joint probability read from the table is 0.375, which does not match 0.3375. The product rule fails, so the two questions are not independent: doing well on Q1 goes with a higher chance of doing well on Q2."
  - q: "A class average on Q1 is 0.5 marks and on Q2 is 0.675 marks. Is the average total score E[X + Y] equal to 0.5 + 0.675, even though the two questions are not independent?"
    a: "Yes. E[X + Y] = E[X] + E[Y] = 0.5 + 0.675 = 1.175 marks out of 2, and this holds whether or not the questions are independent. Independence is a separate property about how the variables are connected; it changes calculations such as the variance of the sum, but it never changes the fact that expectations of a sum add."
  - q: "Two friends both note their commute time to the same office on the same days, so a traffic jam slows both of them together. Is E(commute 1 + commute 2) still equal to E(commute 1) + E(commute 2)?"
    a: "Yes, for the same reason as the quiz example. The two commute times are dependent, because a shared traffic jam moves them together, but the expectation of their sum still equals the sum of their individual expectations. What the dependence changes is how much the total varies from day to day, not what it averages to."
---

Your teacher hands back a two-question quiz. You want to know two things at
once: how the class did on the first question, and whether doing well on the
first question says anything about the second. Looking at the two questions
separately answers the first want and misses the second one completely. To
see whether the questions are connected, you have to look at both together,
for every student, and that is what this chapter shows you how to do.

## The idea

Your class has 40 students. For each student, record two numbers: $X$, which
is 1 if they got Q1 right and 0 if not, and $Y$, which is 1 if they got Q2
right and 0 if not. Counting every student by their pair of answers gives a
two-way table.

The following table introduces the running example this chapter uses
throughout: the count of students in each of the four possible outcomes.

| | $Y = 0$ (Q2 wrong) | $Y = 1$ (Q2 right) | Row total |
|---|---|---|---|
| $X = 0$ (Q1 wrong) | 8 | 12 | 20 |
| $X = 1$ (Q1 right) | 5 | 15 | 20 |
| Column total | 13 | 27 | 40 |

Divide every count by 40 and you get the **joint distribution** of $X$ and
$Y$: the probability of every combination of outcomes, in one table. It
answers a question that $X$ alone and $Y$ alone cannot.

Add along a row or a column and you get back a **marginal distribution**: the
distribution of one variable on its own, ignoring the other. The row total for
$X = 1$ is 20 out of 40, so $P(X = 1) = 0.5$. That is exactly the answer you
would get by studying Q1 in isolation, which tells you something useful: the
marginal distribution is what earlier chapters computed all along, sitting
inside the joint table as its row and column sums.

Pick one row and you get a **conditional distribution**: the distribution of
$Y$ once you already know the value of $X$. Restrict attention to the 20
students with $X = 1$. Of those, 15 also got Q2 right, so
$P(Y = 1 \mid X = 1) = 15/20 = 0.75$. Compare that with the marginal
$P(Y = 1) = 27/40 = 0.675$: knowing a student got Q1 right raises your
estimate of their chance on Q2. That gap between 0.75 and 0.675 is what it
means for two variables to be connected.

If the gap were zero, meaning knowing $X$ told you nothing about $Y$, the two
variables would be **independent**. Independence has an exact test: $X$ and
$Y$ are independent only when the joint probability of every pair equals the
product of the two marginal probabilities. You do not have to guess; you
multiply and compare.

One more fact about this table matters more than it looks. The average total
score, $X + Y$, always equals the average of $X$ plus the average of $Y$, and
this is true whether or not the two questions are connected. Independence
changes plenty about a joint distribution. It never changes what an average of
a sum adds up to.

## The formulas you need

Write $x$ and $y$ for the values $X$ and $Y$ can take.

The joint probability, read straight from the table divided by the total
count $n$:

$$P(X = x, Y = y) = \frac{\text{count in that cell}}{n}$$

The marginal probability, found by adding across a row or down a column:

$$P(X = x) = \sum_{y} P(X = x, Y = y)$$

The conditional probability, found by restricting to one row and rescaling so
it sums to 1 again:

$$P(Y = y \mid X = x) = \frac{P(X = x, Y = y)}{P(X = x)}$$

The independence check, comparing the joint table against what it would look
like if the variables did not affect each other:

$$X \text{ and } Y \text{ are independent} \iff P(X = x, Y = y) = P(X = x)\, P(Y = y) \text{ for every } x, y$$

The expectation of a sum, which holds regardless of independence:

$$\mathbb{E}[X + Y] = \mathbb{E}[X] + \mathbb{E}[Y]$$

## A worked example

Use the quiz table above to find the class's average total score out of 2, and
to check whether the two questions behave independently.

**Step 1.** Convert every count to a probability by dividing by 40.

$$P(X{=}0,Y{=}0) = 0.200, \quad P(X{=}0,Y{=}1) = 0.300$$
$$P(X{=}1,Y{=}0) = 0.125, \quad P(X{=}1,Y{=}1) = 0.375$$

These sum to 1, which is a quick check that no student was miscounted.

**Step 2.** Find the marginal probabilities by adding across each row and down
each column.

$$P(X{=}1) = 0.125 + 0.375 = 0.5, \qquad P(Y{=}1) = 0.300 + 0.375 = 0.675$$

**Step 3.** Check independence. If the questions were independent,
$P(X{=}1, Y{=}1)$ would equal $0.5 \times 0.675 = 0.3375$. The table shows
$0.375$ instead, so the two questions are not independent.

**Step 4.** Compute the average score on each question.

$$\mathbb{E}[X] = 0(0.5) + 1(0.5) = 0.5, \qquad \mathbb{E}[Y] = 0(0.325) + 1(0.675) = 0.675$$

**Step 5.** Add the two averages, then check the answer directly against the
joint table.

$$\mathbb{E}[X] + \mathbb{E}[Y] = 0.5 + 0.675 = 1.175$$

Direct check using every cell of the joint table:

$$(0{+}0)(0.200) + (0{+}1)(0.300) + (1{+}0)(0.125) + (1{+}1)(0.375) = 0 + 0.300 + 0.125 + 0.750 = 1.175$$

The two calculations agree. The class averages 1.175 marks out of 2 in total,
and that figure is correct even though Step 3 showed the two questions are not
independent.

## Common mistakes

- **Dividing by the wrong total when finding a conditional probability.**
  $P(Y = 1 \mid X = 1)$ divides by the row total for $X = 1$, which is 20, not
  by the grand total of 40 and not by the column total for $Y = 1$.
- **Confusing a joint probability with a conditional one.** $P(X{=}1, Y{=}1)$
  and $P(Y{=}1 \mid X{=}1)$ answer different questions and are rarely equal;
  here they are 0.375 and 0.75.
- **Assuming independence instead of checking it.** Two questions on the same
  quiz look unrelated until you multiply the marginals and compare, and the
  quiz example shows the guess can be wrong.
- **Thinking that "the average of a sum adds up" means "everything about a sum
  adds up."** Dependence does not disturb the average of $X + Y$, but it does
  change how spread out the total score is from student to student, a fact a
  later chapter turns into a formula.
- **Misreading which variable a row or column belongs to.** Swap the roles of
  $X$ and $Y$ by accident and a conditional probability that should be 0.75
  turns into the wrong number entirely.

## Stepping up

This tier worked with a table because both variables took only two values. The
undergraduate tier replaces the table with a joint density or a joint
probability formula that can handle any number of values, including a
continuum of them, so summing across a row becomes integrating across a
region. It also proves the two facts this tier only asserted: that the
expectation of a sum always adds regardless of independence, using nothing but
linearity, and that independence needs the joint outcomes to form a rectangle
of possibilities, a condition a two-value table is too small to violate but a
continuous joint distribution can fail in a way that trips up almost everyone
the first time they see it.
