---
tier: school
minutes: 11
sources:
  - "12.pdf ch. 8"
  - "Weiss ch. 8"
questions:
  - q: "You toss a coin 12 times and get 8 heads. A friend tosses the same coin 12 times, gets a different sequence, but also gets 8 heads. Do the two sequences give different evidence about the coin's chance of heads?"
    a: "No. The probability of any particular sequence of 12 tosses with 8 heads and 4 tails works out to $p^8(1-p)^4$ for a coin with heads-chance $p$, and multiplication does not care about the order of the factors. Any sequence with 8 heads out of 12 gives the same value of $p^8(1-p)^4$. The count of heads carries all the evidence; the order carries none."
  - q: "A shop counts customers arriving in five separate hours: 4, 6, 3, 5, and 2. What single number could you keep instead of all five, if all you want is to estimate the average arrival rate?"
    a: "The total, 20 customers. The chance of seeing counts 4, 6, 3, 5, and 2 in that order, for a hidden average rate, works out to an expression that depends on the five counts only through their sum. Any other five hourly counts that add up to 20 share that same dependence on the rate through the total; they differ only by a factorial factor with no $\\lambda$ in it. So the sum is a sufficient statistic for the rate and the hour-by-hour pattern adds nothing to that estimate."
  - q: "Why is 'a sufficient statistic' not the same idea as 'a large enough sample size'?"
    a: "They answer different questions. A sample size is large enough when it makes your standard error acceptably small. A statistic is sufficient when it keeps every piece of evidence a sample of that size has to offer about a specific parameter, however large or small the sample is. You can have a sufficient statistic from a tiny sample, and an insufficient one, such as only the first observation, from a huge sample."
  - q: "A café owner keeps only the total number of customers over a week and throws away the daily counts. Has she definitely lost no information worth having?"
    a: "Only about the average daily rate, and only if the arrivals genuinely follow the same hidden rate every day. The total is a sufficient statistic for that rate. It is not sufficient for a different question, such as whether Mondays are busier than Fridays, because the daily breakdown is exactly what that second question needs. Sufficiency is always sufficiency for one particular unknown, not a general licence to discard detail."
---

Suppose you toss a coin ten times to find out how biased it is, and you write
down the full sequence: heads, tails, heads, heads, tails, and so on. Once
someone tells you that six of the ten tosses came up heads, does the exact
order the heads and tails came in tell you anything more about the coin? It
does not, and this chapter shows why. You can throw away the sequence and
keep only the count, and your guess about the coin loses nothing in the
trade.

## The idea

Call the coin's unknown chance of landing heads $p$. Ten tosses produce a
sequence such as H, T, H, H, T, H, T, H, T, H — six heads and four tails, in
that particular order.

The chance of seeing exactly this sequence, for a given value of $p$, is a
product of ten factors, one per toss: $p$ for every head, and $1-p$ for every
tail. Multiplying six copies of $p$ and four copies of $1-p$ gives

$$P(\text{this exact sequence}) = p^6(1-p)^4$$

Now look at a completely different sequence with the same six heads and four
tails, say H, H, H, H, H, H, T, T, T, T. Multiply out its probability the
same way, one factor per toss, and the answer is $p^6(1-p)^4$ again — the
identical expression. Every arrangement of six heads and four tails among ten
tosses gives this same probability, because multiplying numbers together does
not depend on the order you multiply them in.

That is the whole idea. Once you know how many heads there were, the order
the tosses came in adds nothing to what the data says about $p$. Two
sequences that share the same count of heads are indistinguishable as
evidence about the coin, however different they look written out.

Statisticians have a name for a summary of the data that keeps every scrap of
information the full data has to offer about a parameter. It is called a
**sufficient statistic**. The count of heads, $x$, is a sufficient statistic
for $p$ in this experiment. You already know a statistic is a number computed
from a sample; sufficiency asks a sharper question about a statistic: does it
capture everything the sample has to say about a particular unknown, or does
it throw part of that away?

The same pattern reappears whenever an experiment counts things. A café owner
counts customers arriving in four separate hours: 3, 5, 2, and 4. She wants
to estimate a hidden average arrival rate. As with the coin, if you multiply
out the chance of seeing counts 3, 5, 2, and 4 in that hour-by-hour order,
the arithmetic collapses to an expression that depends on the four counts
only through their sum, 14. Two different four-hour patterns that add up to
14 customers share that same dependence on the rate $\lambda$ through the
total, and differ only by the factorial $1/(x_1!\cdots x_4!)$, which does
not involve $\lambda$. The total number of customers is a sufficient
statistic for the arrival rate; the hour-by-hour breakdown is not needed to
estimate it.

## The formulas you need

Write $n$ for the number of tosses and $x$ for the number of heads among
them.

The chance of one exact sequence of $n$ tosses containing $x$ heads, for a
coin with heads-chance $p$:

$$P(\text{sequence}) = p^{x}(1-p)^{n-x}$$

This expression depends on the sequence only through the count $x$, not on
which tosses landed heads.

The estimate of $p$ built from that count:

$$\hat p = \frac{x}{n}$$

For counting problems such as the café's hourly arrivals, write
$x_1, x_2, \ldots, x_n$ for the counts recorded in $n$ separate periods, each
governed by the same hidden average rate $\lambda$:

$$P(x_1,\ldots,x_n) = e^{-n\lambda}\,\frac{\lambda^{\,x_1+\cdots+x_n}}{x_1!\,x_2!\cdots x_n!}$$

Every part of this expression except the total $T = x_1 + \cdots + x_n$ is a
fixed number once the individual counts are known, and none of it changes if
$\lambda$ changes except through $T$.

The estimate of $\lambda$ built from that total:

$$\hat\lambda = \frac{T}{n}$$

## A worked example

You toss a coin ten times and record six heads and four tails. You want to
check a candidate value, $p = 0.6$, against two different sequences that both
contain six heads.

**Step 1.** Take sequence A: H, T, H, H, T, H, T, H, T, H. Its chance under
$p = 0.6$ is

$$P(A) = 0.6^6 \times 0.4^4$$

Work out $0.6^6$ first: $0.6^2 = 0.36$, $0.6^3 = 0.216$, and
$0.6^6 = 0.216^2 = 0.046656$. Then $0.4^4$: $0.4^2 = 0.16$, so
$0.4^4 = 0.16^2 = 0.0256$. Multiplying, $P(A) = 0.046656 \times 0.0256 \approx
0.001194$.

**Step 2.** Take sequence B: H, H, H, H, H, H, T, T, T, T — the same six
heads and four tails, in a different order. Its chance under $p = 0.6$ is
built from exactly the same six factors of $0.6$ and four factors of $0.4$,
so

$$P(B) = 0.6^6 \times 0.4^4 \approx 0.001194$$

the identical number.

**Step 3.** Read what that means. Whichever of the two sequences you
actually observed, a candidate value of $p$ gets the same probability
assigned to it. The count $x = 6$ carries the full weight of the evidence,
and $\hat p = 6/10 = 0.6$ is your estimate regardless of which arrangement of
heads and tails you happened to see. Knowing the sequence, once you know the
count, tells you nothing more about the coin.

## Common mistakes

- **Assuming the mean or total is automatically sufficient for whatever you
  want to know.** The total is sufficient for the arrival rate in the café
  example, but it says nothing about which hour was busiest, because that is
  a different question with a different answer built from different
  information.
- **Confusing "a sufficient statistic" with "a sufficient sample size".** The
  two sentences use the same word for unrelated ideas: one is about whether a
  summary keeps all the evidence, the other is about whether you have enough
  data for a precise estimate.
- **Believing that throwing away data always costs you something.** Data
  reduction usually does lose information. Sufficiency identifies the
  specific, provable exceptions, and only for the exact statistic the theory
  points to.
- **Treating sufficiency as a property of the number itself.** The count of
  heads is sufficient for the coin's bias in a coin-tossing model. The same
  number, taken out of that model, is not automatically sufficient for
  anything else.
- **Checking sufficiency by trying one or two sequences and stopping.**
  Sequences that happen to agree by coincidence prove nothing. The argument
  in this chapter works because the algebra shows every sequence with the
  same count gives the same probability, not because a couple of examples
  matched.

## Stepping up

This tier showed sufficiency by multiplying out probabilities one
distribution at a time, and left the definition as "the order does not
matter." The undergraduate tier makes that phrase precise: a statistic is
sufficient when the conditional distribution of the full sample, given the
statistic, does not depend on the parameter at all. It also gives you the
factorisation theorem, a shortcut that spots a sufficient statistic straight
from the probability formula rather than by comparing sequences by hand, and
shows what a sufficient statistic can do beyond bookkeeping: turn any honest
but crude guess into one that is never worse.
