---
title: Collecting data
subtitle: Which people do you ask, and how do you ask them, so that the answers mean something?
notes: |
  Today is about the decisions made before any number is written down: where the data comes from, who is in the sample, what can go wrong, and when you have to run an experiment instead of watching.
---

# Introduction

No formula can repair data that was collected badly.

Note:
This section sets up the question with one school survey that we carry through the whole session, and lays out the route.

### Which 40 students? {#hook book=s-the-idea}

- The principal is thinking of a school bus service
- 800 students; time to ask about 40
- Ask 40 students at the town bus stop, and the answer is settled before you start
- Which 40, and with what question?

> [!KEY]
> A biased sample gives a precise estimate of the wrong number.

Note:
Open with the scenario from the tier file. Ask the room where they would stand to find 40 students. Someone will suggest the bus stop or the canteen. Let them, then ask who is missing from that group. The last chapter showed that a random sample makes its error predictable, but it never said how to draw one or how to ask its members anything. That is today's job.

### The road ahead {#roadmap}

The session follows the order in which you make the decisions.

```mermaid
flowchart LR
  A["Where data comes from"] --> B["Drawing a sample"]
  B --> C["Watching or intervening"]
  C --> D["The bus survey, worked"]
  D --> E["Summary"]
```

Note:
First we sort data by where it comes from and decide between a census and a sample. Then we learn the standard ways of drawing a sample and the errors each one invites. Then we ask what changes when the question is about cause. Finally we work the bus survey with real numbers: a systematic sample, a stratified sample, and a convenience sample for contrast.

# Where data comes from

Note:
This section separates data you collect from data you reuse, shows what makes a good question, and decides when to count everyone.

### Primary or secondary {#primary-secondary book=s-the-idea}

- **Primary data:** you collect it for your own question
- **Secondary data:** someone else collected it, and you reuse it
- Census of India: counts every household about once a decade
- NSSO: runs large sample surveys on employment and spending

> [!QUESTION] Is secondary data second-rate?
> No. It is cheap and fast. Check how it was collected and whether its definitions match your question.

Note:
The same numbers can be primary to one person and secondary to another: NSSO figures are primary to the NSSO and secondary to a student who uses them. Primary data comes from interviews or questionnaires. A personal interview gets the fullest answers but takes time. A posted or online questionnaire is cheap, but many people never reply. The next slide is about the question itself.

### Asking a good question {#good-question book=s-the-idea}

| Leading | Neutral |
|---|---|
| "Wouldn't a school bus make your mornings easier?" | "Would you use a school bus? Yes / No / Not sure" |

- Short, and asks one thing
- Words everyone reads the same way
- No hint of the answer you hope for
- Test it first in a **pilot survey**

Note:
Read both questions aloud and ask which one a student would find easier to say yes to. The leading version builds the answer in. Also mention double-barrelled questions, such as asking about a longer lunch break and more sports periods together, which leaves no honest answer for someone who wants one but not the other. A pilot survey on five or six people catches confusing wording before it costs you the whole survey.

### Census or sample {#census-sample book=s-the-idea}

- **Census:** every member of the population
- **Sample survey:** part of the population
- A census suits a small population, or a count where every member matters
- A sample is cheaper, faster, and can be more accurate
- You need a **sampling frame**: here, the register of 800 names

> [!QUESTION] How can a sample beat a census?
> The effort goes into fewer, better measurements, while a rushed census collects errors at scale.

Note:
Link back to the last chapter, which made this point with standard errors. A census is right for a voter list, where every person matters individually. A sample is right for destructive testing, such as how long light bulbs last, and for any average over a large population. The sampling frame is the list you draw from, and whatever the list leaves out, the sample leaves out too.

# Drawing a sample

Note:
This section covers four random designs, three non-random ones, and the two kinds of error that every survey carries.

## Random designs

### Simple random sampling {#srs book=s-the-idea}

Every possible group of 40 has the same chance. Number students 001 to 800, then read three digits at a time.

| Read | 582 | 739 | 104 | 630 | 815 | 722 |
|---|---|---|---|---|---|---|
| Decision | keep | keep | keep | keep | skip | keep |

Skip 000, anything above 800, and repeats.

> [!QUESTION] Doesn't skipping numbers make it unfair?
> No. Skipped numbers name no student, and every label stays equally likely.

Note:
Work through the row from the tier file on the board: 58273 91046 30815 72290. Read it as 582, 739, 104, 630, 815, 722. The number 815 is above 800, so it names nobody and you skip it. A repeat is skipped so the sample is 40 different students. Drawing slips from a box, the lottery method, does the same job. Each student's chance of being picked is n over N, 40 out of 800.

### Systematic sampling {#systematic book=s-the-idea}

- Random start from 1 to $k$, then every $k$th name
- Here $k = 800/40 = 20$
- Quick to carry out on a list

> [!WARNING]
> If the list repeats in a pattern that matches $k$, every unit chosen can be the same kind.

Note:
A good example of the warning: a housing colony numbered so that every tenth flat is a large corner flat. A systematic sample with interval 10 that starts at 10 picks only corner flats, and overstates income. Shuffling the list first, or stratifying by flat type, fixes it. For a school register in alphabetical order there is usually no such pattern, so a systematic sample works well.

### Stratified or cluster {#strat-cluster book=s-the-idea}

**Stratified:** some members from every group. **Cluster:** every member of some groups.

```mermaid
flowchart TD
  P["800 students"] --> S["Strata: Classes 9 to 12"]
  S --> S2["Random sample from every class"]
  P --> C["Clusters: 20 sections"]
  C --> C2["Pick 2 sections; ask everyone in them"]
```

Note:
This is the pair students mix up most. Strata are groups whose members are alike, and you sample from every one, so every class is guaranteed a place. Clusters are groups you pick whole, at random, and most of them contribute nobody. Clusters are cheaper, because you visit two classrooms instead of twenty, but the estimate depends heavily on which two the draw happens to pick.

## Non-random designs

### Convenience, quota, voluntary {#non-random book=s-the-idea}

- **Convenience:** whoever is easy to reach
- **Quota:** fixed numbers per group, but the interviewer chooses who
- **Voluntary response:** people decide for themselves whether to answer

> [!QUESTION] If the quotas match the school, isn't the sample fair?
> No. A person chose whom to ask, so the sample tilts towards the handy, the willing, and the angry.

Note:
None of these uses chance to choose people, and that is the whole problem. The tilt has a direction, but nothing in the data tells you how large it is. A radio phone-in poll with thousands of callers is a voluntary response sample: the people who call are the ones with strong feelings. A quota sample looks balanced on paper, ten per class, but within each class the interviewer picks friends or people nearby.

### Two kinds of error {#two-errors book=s-the-idea}

```mermaid
flowchart TD
  E["Gap between sample and population"] --> S["Sampling error: chance alone"]
  E --> N["Non-sampling error: how data was collected"]
  S --> S1["Shrinks as n grows; zero in a census"]
  N --> N1["Does not shrink; a census has it too"]
```

Note:
Sampling error is the luck of the draw: which 40 students happened to be chosen. It gets smaller with a bigger sample and disappears in a census. Non-sampling errors come from the way the data was collected. They appear even in a census, and a larger sample collected in the same way repeats them. The next slide names the four that matter most.

### Non-sampling errors {#non-sampling book=s-the-idea}

- **Undercoverage:** the frame misses part of the population
- **Non-response:** chosen people do not answer
- **Response bias:** people answer untruthfully, to look good or to please
- **Wording:** the question pushes people towards one answer

> [!KEY]
> A bigger sample fixes none of these.

Note:
Give one school example of each. Undercoverage: students who joined after the register was printed. Non-response: absent students never fill in the form. Response bias: students say they study more than they do. Wording: the leading bus question from earlier. Then ask the room which of these a census would remove. The answer is none of them; a census removes only sampling error.

# Watching or intervening

Note:
This section asks what changes when the question is about cause, and lists the design principles of an experiment.

### Observational study or experiment {#obs-vs-exp book=s-the-idea}

- **Observational study:** records what people already do
- **Experiment:** assigns a treatment and measures the response
- Does a daily ten-minute maths drill raise test scores?
- Comparing students who chose the drill mixes the drill with motivation

> [!QUESTION] Why not compare students who already use the drill?
> Motivated students choose it. Motivation is a confounder, and it raises scores on its own.

Note:
The chapter on causal questions, later in the book, names this kind of variable a confounder. Here the point is practical: if students choose their own treatment, the comparison measures the choosing as much as the treatment. An experiment takes the choice away from the students. The next slide lists what a well-designed experiment needs.

### The principles of an experiment {#principles book=s-the-idea}

- **Control group:** students without the drill, to compare against
- **Random assignment:** chance decides who gets the drill
- **Replication:** enough students per group for chance differences to average out
- **Placebo:** the control group does a similar-looking activity
- **Blinding:** the marker does not know who was in which group

Note:
Each principle closes a different gap. The control group answers "compared with what?". Random assignment makes the groups alike on average in everything else, measured or not. Replication means one or two students per group are not enough. The placebo gives both groups the same sense of being treated. Blinding stops the marker from grading drilled students more generously, even without meaning to.

### Blocking and matched pairs {#blocking book=s-the-idea}

Group similar units first, then randomise inside each group.

```mermaid
flowchart TD
  A["Students"] --> B9["Block: Class 9"]
  A --> B10["Block: Class 10"]
  B9 --> R9["Random: drill or no drill"]
  B10 --> R10["Random: drill or no drill"]
```

**Matched pairs:** pair students with similar past scores; a coin decides within each pair.

Note:
Class 10 students may score higher than Class 9 students whatever the drill. Blocking by class removes that difference from the comparison, so a modest drill effect is easier to see. Matched pairs push the same idea to its limit: each block is two students who started alike. Randomisation still happens inside each block, so it still protects against everything you did not think of.

### Random sampling or random assignment {#sampling-vs-assignment book=s-common-mistakes}

| | What chance decides | What it lets you claim |
|---|---|---|
| Random sampling | Who is in the study | Results generalise to the population |
| Random assignment | Who gets which treatment | The treatment caused the difference |

> [!QUESTION] Can a study have one without the other?
> Yes. Most experiments use volunteers: they show cause, but only for people like the volunteers.

Note:
This distinction is examined every year, and students merge the two. A survey with a random sample but no assigned treatment can describe the population but cannot show cause. An experiment on volunteers can show cause but cannot generalise beyond people like them. A study with both supports both claims; a study with neither supports neither.

# The bus survey, worked

Note:
This section puts five formulas to work on the bus survey, and compares a fair sample with the bus-stop sample.

### The formulas {#formulas book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Chance of being chosen (SRS) | $n/N$ |
| Sampling interval | $k = N/n$ |
| Proportional allocation | $n_h = n \times N_h/N$ |
| Response rate | $r/n$ |

$$\hat p = \sum_h \frac{N_h}{N}\,\hat p_h$$

Note:
Here N is the population size and n the sample size. For stratum h, N sub h is its size, n sub h how many you draw from it, and p-hat sub h the proportion saying yes in it. The stratified estimate weights each stratum's proportion by its share of the population, not by how many you happened to sample there. The response rate is r, the number who answered, out of the n you chose.

### Systematic and stratified samples {#worked-allocation book=s-a-worked-example}

The school: 240 in Class 9, 200 in Class 10, 200 in Class 11, 160 in Class 12.

- **Systematic:** $k = 800/40 = 20$; start 13 gives 13, 33, 53, …, $13 + 39 \times 20 = 793$
- **Stratified, proportional:**

$$n_9 = 12, \quad n_{10} = 10, \quad n_{11} = 10, \quad n_{12} = 8$$

Note:
Steps one and two of the worked example. The systematic sample has 40 students because 13 plus 39 intervals of 20 reaches 793, the last one. For the stratified sample, each class gets the same share of the sample as it has of the school: 40 times 240 over 800 is 12, and so on. Check that 12 plus 10 plus 10 plus 8 is 40.

### The estimate, and the bus-stop sample {#worked-estimate book=s-a-worked-example}

Yes answers: 9 of 12, 6 of 10, 4 of 10, 2 of 8.

$$\hat p = 0.30(0.75) + 0.25(0.60) + 0.25(0.40) + 0.20(0.25) = 0.525$$

```mermaid
xychart-beta
  title "Share who would use the bus"
  x-axis ["Stratified sample", "Bus-stop sample"]
  y-axis "Proportion" 0 --> 1
  bar [0.525, 0.85]
```

Note:
Steps three and four. The stratified estimate is 0.525, which predicts about 420 riders out of 800. Because the allocation was proportional, it equals the plain sample proportion, 21 out of 40. At the bus stop, 34 of 40 say yes, which is 0.85. A gap of 0.325 is far too large to be chance; it is bias. Ask the room what happens with 400 students at the bus stop: the bar stays at about 0.85.

# Summary

Note:
We close with the ideas to keep, the mistakes to avoid, and where the next chapter picks up.

### Key ideas {#key-ideas book=s-the-idea}

- A census measures everyone; a sample measures part, through a sampling frame
- Random designs: simple random, systematic, stratified, cluster
- Non-random designs tilt the sample, by an amount you cannot measure
- Sampling error shrinks with $n$; non-sampling errors do not
- Only an experiment, with random assignment, can show cause

Note:
These five lines are the chapter. If students remember one, make it the fourth: a bigger sample cures chance error and nothing else. The fifth sets up the later chapter on causal questions, which explains why random assignment works even for confounders nobody measured.

### Common mistakes {#mistakes book=s-common-mistakes}

- Swapping stratified and cluster sampling
- Calling a quota or convenience sample random
- Expecting a bigger sample to fix non-sampling errors
- Believing a census is error-free
- Mixing up random sampling and random assignment

Note:
Every mistake on this list came up earlier in the session, so use it as a quick recap. Ask the room to attach an example to each: classes against sections, the interviewer picking friends, the radio phone-in, absent students in a census, and volunteers in an experiment.

### What's next {#whats-next book=s-stepping-up}

- The next chapter: the answers arrive as an unsorted pile, so how do you organise them into tables and charts?
- At undergraduate level, Survey sampling measures each design's precision, with the correction $1 - n/N$
- Design of experiments turns blocking and random assignment into analysis of variance

Note:
Today we named the designs but never measured how precise each one is. That is what the undergraduate chapters add. The next school chapter starts from the pile of 40 answers and asks how to sort them into frequency tables and charts a reader can take in at a glance.
