---
tier: school
minutes: 14
sources:
  - "NCERT Mathematics XI ch. 6"
  - "NCERT Mathematics XI ch. 14"
  - "12.pdf ch. 4"
questions:
  - q: "In how many ways can the letters of the word BANANA be arranged, and why is the answer not 6! = 720?"
    a: "BANANA has 6 letters, with A three times, N twice, and B once. If all six letters were different there would be 6! = 720 arrangements. Swapping the three A's among themselves, or the two N's, gives back the same word, so each distinct word was counted 3! × 2! = 12 times among the 720. The number of distinct arrangements is 720 / 12 = 60."
  - q: "Eight friends sit round a circular table. Why are there 7! seatings rather than 8!, and how many seatings keep two particular friends, Asha and Ravi, apart?"
    a: "Round a table only the neighbours matter, so turning everyone one seat to the left gives the same seating. Fix one person in a seat to remove the turning, and arrange the other 7 in 7! = 5040 ways. To count seatings with Asha and Ravi together, glue them into one unit: 7 units round a table give 6! = 720 seatings, and the pair can sit in 2 orders, so 1440 seatings have them together. Subtracting, 5040 − 1440 = 3600 seatings keep them apart."
  - q: "What is the difference between nPr and nCr, and how are they related?"
    a: "nPr counts arrangements of r objects chosen from n distinct objects, where order matters: picking a captain then a vice-captain. nCr counts selections of r objects where order does not matter: picking two people for a team. Each selection of r objects can be put in order in r! ways, so nPr = r! × nCr. For n = 5 and r = 2, 5P2 = 20 and 5C2 = 10, and 20 = 2! × 10."
  - q: "A committee of 5 is chosen at random from 6 boys and 4 girls. Why do you compute P(at least 2 girls) as 1 − P(0 girls) − P(1 girl)?"
    a: "At least 2 girls covers the three separate cases 2, 3, and 4 girls, while its complement covers only two cases, 0 girls and 1 girl, and those are quick to count. There are 10C5 = 252 committees in all. With no girls there are 6C5 = 6, and with one girl there are 4C1 × 6C4 = 4 × 15 = 60. So P(at least 2 girls) = 1 − 66/252 = 186/252 = 31/42, about 0.738."
---

Your school's drama club has 10 members, 6 boys and 4 girls, and the teacher
needs a committee of 5 for the annual play. If the names go into a hat, how
likely is it that the committee has at least two girls? The previous chapter
says to count the committees with at least two girls, count all committees,
and divide. There are 252 possible committees, too many to list by hand,
and this chapter counts them in a few lines.

## The idea

### The multiplication and addition principles

Suppose the play needs a director and then a stage manager, and one person
cannot do both jobs. There are 10 choices for director. Whoever is chosen,
9 people remain for stage manager. So there are $10 \times 9 = 90$ ways to fill
the two jobs. This is the **multiplication principle**: if a task is done in
steps, and step one can be done in $m$ ways and step two in $n$ ways whatever
happened at step one, the whole task can be done in $m \times n$ ways.

The **addition principle** covers separate cases: if the director comes from
3 named boys or 2 named girls, there are $3 + 2 = 5$ choices. Multiply across
steps, and add across cases that cannot overlap.

### Factorials and arrangements

All 10 members line up for a photograph. The first place has 10 choices, the
next 9, and so on down to 1. The product
$10 \times 9 \times \cdots \times 1$ is written $10!$, read "10 factorial", and
equals 3,628,800. By agreement $0! = 1$.

An arrangement of $r$ objects chosen from $n$ distinct objects is a
**permutation**. The number of them is written ${}^nP_r$. Filling the director
and stage-manager jobs is a permutation of 2 from 10, and ${}^{10}P_2 = 90$.

### Identical objects

The club's name board spells ORANGE, and the six letter tiles get mixed up. All
six letters differ, so there are $6! = 720$ orders. Now suppose the tiles spell
BANANA. Swapping the three A tiles gives back the same word, and so does
swapping the two N tiles. Each distinct word appears $3! \times 2! = 12$ times
among the 720 orders, so BANANA has $720 / 12 = 60$ distinct arrangements.

### Restrictions

For **always together**, glue the objects into one block, arrange the block
with the rest, then arrange inside the block. For **never together**, subtract
the "together" count from the total. For a **fixed position**, place that
object first and arrange the rest.

### Circular arrangements

The committee will meet round a circular table. Turning everyone one seat to
the left changes no one's neighbours, so it is the same seating. Fix one person
in a seat and arrange the other $n - 1$ in a row: $n$ people round a table can
sit in $(n-1)!$ ways. A necklace of different beads can also be flipped over,
which halves the count to $(n-1)!/2$.

### Selections, where order does not matter

The committee of 5 has no first or last member. Order the 5 chosen people in
every possible way and you get ${}^{10}P_5$ arrangements, and each committee
appears $5!$ times among them. So the number of committees is
${}^{10}P_5 / 5!$. This is a **combination**, written ${}^nC_r$ or
$\binom{n}{r}$. Here $\binom{10}{5} = 30240 / 120 = 252$.

Choosing 5 people to sit on the committee is the same as choosing the 5 who
stay off it, so $\binom{n}{r} = \binom{n}{n-r}$. Split the committees by
whether one named student, Meera, is on them. Those with Meera need 4 more from
9, and those without her need all 5 from 9. This gives **Pascal's rule**,
$\binom{10}{5} = \binom{9}{4} + \binom{9}{5} = 126 + 126$.

### From counts to probabilities

Drawn from a hat, all 252 committees are equally likely, so every probability
about them is a ratio of counts. "At least" and "at most" conditions split
into separate cases that you add. When the unwanted cases are fewer, count the
complement instead.

## The formulas you need

Write $n$ for the number of distinct objects available and $r$ for how many
you use.

$$n! = n \times (n-1) \times \cdots \times 2 \times 1, \qquad 0! = 1$$

This is the number of ways to arrange all $n$ objects in a row.

$${}^nP_r = \frac{n!}{(n-r)!}$$

This is the number of arrangements of $r$ objects chosen from $n$, order
mattering.

$$\frac{n!}{p!\,q!\,r!}$$

This is the number of arrangements of $n$ objects in a row when $p$ of them are
alike of one kind, $q$ alike of a second kind, $r$ alike of a third, and the
rest are all different.

$$(n-1)!$$

This is the number of ways to seat $n$ people round a circular table.

$${}^nC_r = \binom{n}{r} = \frac{n!}{r!\,(n-r)!}$$

This is the number of selections of $r$ objects from $n$, order not mattering.
It satisfies ${}^nP_r = r! \times {}^nC_r$.

$$\binom{n}{r} + \binom{n}{r-1} = \binom{n+1}{r}$$

This is Pascal's rule, which builds each row of Pascal's triangle from the row
before it.

## A worked example

**Part 1.** The club's tiles spell ORANGE. In how many arrangements are the
three vowels O, A, and E not all together?

**Step 1.** All six letters are different, so the total is $6! = 720$.

**Step 2.** Glue O, A, and E into one block. The block and R, N, G make 4
units, arranged in $4! = 24$ ways. Inside the block the vowels have $3! = 6$
orders. So $24 \times 6 = 144$ arrangements keep the vowels together.

**Step 3.** Subtract: $720 - 144 = 576$ arrangements do not have all three
vowels together.

**Part 2.** A committee of 5 is drawn at random from the 6 boys and 4 girls.
Find the probability that it has at least 2 girls.

**Step 1.** The total number of committees is
$\binom{10}{5} = 252$, all equally likely.

**Step 2.** Count the complement. No girls means 5 boys from 6:
$\binom{6}{5} = 6$. Exactly one girl means 1 girl from 4 and 4 boys from 6:
$\binom{4}{1}\binom{6}{4} = 4 \times 15 = 60$.

**Step 3.** Subtract from 1:

$$P(\text{at least 2 girls}) = 1 - \frac{6 + 60}{252} = \frac{186}{252} = \frac{31}{42} \approx 0.738$$

About three committees in four drawn from this hat have two or more girls,
even though girls are only 40% of the club.

## Common mistakes

- **Using ${}^nP_r$ for a selection.** If swapping two chosen people gives the
  same outcome, as in a committee, order does not matter and you need
  ${}^nC_r$. Using ${}^nP_r$ overcounts by a factor of $r!$.
- **Forgetting to divide for identical objects.** BANANA has 60 arrangements,
  not 720. Every group of alike objects divides the count by its factorial.
- **Confusing "not all together" with "no two together".** In ORANGE, 576
  arrangements keep the three vowels from forming one block. Only 144 keep
  every pair of vowels apart. To count those, arrange the 3 consonants in
  $3! = 6$ ways, then place the vowels in 3 of the 4 gaps, ${}^4P_3 = 24$ ways.
- **Overcounting "at least" by choosing the minimum first.** Picking 2 girls,
  then any 3 of the other 8, counts a 3-girl committee three times. Split into
  exact cases, or use the complement.

## Stepping up

This tier counted arrangements and selections of distinct people and letters.
The undergraduate tier names the four ways to sample, ordered or not, with
replacement or without, and shows that one of them breaks the equally likely
rule. It counts ways to put identical balls into boxes, extends the BANANA
formula to multinomial coefficients, and proves identities such as Pascal's
rule by counting one set two ways. It uses inclusion–exclusion to find the
chance that no letter reaches its own envelope, and approximates huge
factorials with Stirling's formula when exact counts are out of reach.
