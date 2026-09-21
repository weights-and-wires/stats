# Causal inference, experimentation, and the reproducibility crisis

This note surveys eight open areas in causal inference and experimental methodology as they stand in 2026. Each section names the open question, points to specific papers, and describes how a researcher reasons about the problem. Use it as a starting point, not as a substitute for reading the primary sources.

## 1. Potential outcomes versus structural causal models

### The open question

Two formal languages dominate causal inference: Rubin's potential-outcomes framework, which defines causal effects as comparisons between outcomes a unit would show under different treatments, and Pearl's structural causal models, which define causal effects through systems of structural equations and graphs. Researchers have argued for decades over whether these frameworks are equivalent, complementary, or genuinely different in what they let you express and identify. The disagreement matters in practice: it shapes whether you reach for a graph or potential-outcomes notation when you plan an identification strategy, and what counts as a valid assumption.

### Work to read

- Lucas de Lara, ["A clarification on the links between potential outcomes and do-interventions"](https://arxiv.org/abs/2309.05997) (2023, revised 2024) specifies exactly when structural counterfactual outcomes and potential outcomes coincide, diverge, or fail to correspond at all.
- Tetiana Gorbach, Xavier de Luna, Juha Karvanen, and Ingeborg Waernbaum, ["Complementary strengths of the Neyman-Rubin and graphical causal frameworks"](https://arxiv.org/abs/2512.09130) (2025) works through cases where directed acyclic graphs struggle and the Neyman-Rubin framework succeeds, and cases involving M-bias or front-door structures where graphical methods do better.
- Linbo Wang, Thomas Richardson, and James Robins, ["Causal Inference: A Tale of Three Frameworks"](https://arxiv.org/abs/2511.21516) (2025) compares potential outcomes, structural equation models, and directed acyclic graphs side by side and shows how to move between them on the same problem.
- Peng Wu and Linbo Wang, ["A Distributional Perspective on Pearl's Causal Hierarchy: From Marginal to Joint and Individualized Potential Outcomes"](https://arxiv.org/abs/2601.20405) (2026) reframes Pearl's causal hierarchy in potential-outcomes language and classifies estimands by whether they need marginal distributions, joint cross-world distributions, or individual-level counterfactuals.

### How researchers think about it

Most practitioners no longer treat this as a war between camps, and instead pick the notation suited to the task in front of them. When the question is which variables to condition on, a directed acyclic graph plus the backdoor criterion answers it quickly, because the graph makes conditional independencies visible. When the question is what a randomization or an instrument identifies, potential-outcomes notation states the estimand and the assumption (ignorability, exclusion, monotonicity) directly, without committing to a full causal graph over every variable in the system.

The genuine disagreements survive at the edges: cross-world counterfactuals (comparing what would have happened under two different treatments for the same unit) are natural in structural models but require extra assumptions to even state in potential-outcomes language, and mediation analysis is where this shows up most sharply. A careful researcher treats the two frameworks as complementary proof techniques for the same causal object and translates the final result into whichever language the reader's field prefers.

## 2. Identification: confounding, backdoor and frontdoor, instruments, RD, and DiD

### The open question

Identification asks whether a causal effect is recoverable from the data you have, before you worry about estimation. The classical tools (backdoor adjustment, frontdoor adjustment, instrumental variables, regression discontinuity) each rely on an assumption you cannot fully test. The active question is not whether these tools work in theory but how to make their untestable assumptions more credible, and how to fix estimators that turn out to be biased under treatment-effect heterogeneity, which is what happened to difference-in-differences under staggered treatment timing.

### Work to read

- Andrew Goodman-Bacon, ["Difference-in-differences with variation in treatment timing"](https://doi.org/10.1016/j.jeconom.2021.03.014), *Journal of Econometrics* 225(2) (2021), shows that the standard two-way fixed effects estimator is a weighted average of every possible two-group, two-period comparison, including comparisons between two already-treated groups, and that these "forbidden comparisons" bias the estimate when treatment effects change over time.
- Liyang Sun and Sarah Abraham, ["Estimating dynamic treatment effects in event studies with heterogeneous treatment effects"](https://arxiv.org/abs/1804.05785), *Journal of Econometrics* 225(2) (2021), shows that event-study coefficients get contaminated by effects from other periods under staggered timing and proposes an estimator free of that contamination.
- Brantly Callaway and Pedro H. C. Sant'Anna, ["Difference-in-Differences with multiple time periods"](https://arxiv.org/abs/1803.09015), *Journal of Econometrics* 225(2) (2021), replaces the single treatment-effect parameter with group-time average treatment effects, `ATT(g,t)`, indexed by cohort and calendar time, and shows how to aggregate them without forbidden comparisons.
- Matias D. Cattaneo, Nicolas Idrobo, and Rocio Titiunik, ["A Practical Introduction to Regression Discontinuity Designs: Extensions"](https://arxiv.org/abs/2301.08958) (2023) extends the sharp regression discontinuity design to fuzzy designs, discrete running variables, and multiple dimensions, and lays out a local-randomization alternative to the standard continuity-based framework.

### How researchers think about it

Identification work starts from a question, not a dataset: what has to be true about the world for this comparison to isolate a causal effect? For confounding, you draw the graph, find every backdoor path between treatment and outcome, and ask whether you can block each path by conditioning on observed variables; if you can't, you look for a frontdoor structure, an instrument, or a discontinuity that substitutes for the unobserved randomization you don't have. Each tool exchanges one untestable assumption (unconfoundedness) for another (exclusion restriction, continuity at the cutoff, parallel trends), so picking a tool means picking which assumption you can defend in your setting.

The staggered-adoption correction to difference-in-differences is the clearest recent lesson in this area: an estimator that looked routine for twenty years turned out to be silently biased whenever treatment effects vary across cohorts or over time, because two-way fixed effects implicitly uses already-treated units as controls. The practical response is now close to a default: report group-time average treatment effects or an equivalent staggered-robust estimator alongside, or instead of, a two-way fixed effects regression.

## 3. Double and debiased machine learning

### The open question

Estimating a causal effect usually requires estimating nuisance functions first, such as the propensity score or the outcome regression, and flexible machine learning models estimate those nuisances with more bias and slower convergence than classical parametric models. Plugging a machine learning nuisance estimate directly into a causal estimator carries that bias into your final estimate. The open engineering and theoretical question is how to combine flexible nuisance estimation with valid, root-n consistent inference on the causal parameter you actually care about.

### Work to read

- Victor Chernozhukov, Denis Chetverikov, Mert Demirer, Esther Duflo, Christian Hansen, Whitney Newey, and James Robins, ["Double/Debiased Machine Learning for Treatment and Structural Parameters"](https://arxiv.org/abs/1608.00060), *The Econometrics Journal* 21(1) (2018), introduces Neyman-orthogonal moment conditions and cross-fitting as the general recipe for using machine learning nuisance estimates inside a root-n consistent estimator.
- Achim Ahrens, ["An Introduction to Double/Debiased Machine Learning"](https://arxiv.org/abs/2504.08324) (2025) walks through the Neyman-orthogonality and cross-fitting machinery with worked examples and connects it to the influence-function view of semiparametric efficiency.
- Abhinandan Dalal, Patrick Blöbaum, Shiva Kasiviswanathan, and Aaditya Ramdas, ["Anytime-Valid Inference for Double/Debiased Machine Learning of Causal Parameters"](https://arxiv.org/abs/2408.09598) (2024) removes the fixed-sample-size restriction from double machine learning, so you can monitor an estimate as data arrives and stop at a data-dependent time without inflating error rates.
- ["Ill-Conditioned Orthogonal Scores in Double Machine Learning"](https://arxiv.org/abs/2512.07083) (2025) studies what happens to orthogonal-score estimators when the score's Jacobian is close to singular because the treatment has little residual variation after removing what covariates predict, a failure mode standard rate conditions don't rule out.

### How researchers think about it

The core idea is a robustness property, not a bias-elimination trick: a Neyman-orthogonal score is a moment condition whose expected value stays close to zero even when the nuisance functions plugged into it are wrong, as long as the errors are small in a mean-squared sense. That lets a nuisance model converge at a slower, machine-learning-typical rate (such as `n^(-1/4)`) while the causal parameter from the orthogonalized score still converges at the parametric `n^(-1/2)` rate. Cross-fitting, fitting nuisances on one fold and evaluating the score on another, removes the overfitting bias that would otherwise appear when the same data trains the nuisance model and estimates the effect.

A practitioner treats double machine learning as a template rather than a single algorithm: choose an estimand, write down its efficient influence function, plug in flexible estimators for each nuisance piece, cross-fit, and average. The remaining judgment calls are diagnostic: whether the propensity model produces extreme weights, whether the residualized treatment has enough variation for the score to stay well conditioned, and whether the nuisance models meet the convergence-rate conditions the theorem assumes.

## 4. Heterogeneous treatment effects

### The open question

An average treatment effect can hide the fact that a treatment helps some units and harms others. The question is how to estimate a conditional average treatment effect as a function of covariates, using flexible models, while still getting honest confidence intervals and, ultimately, a rule for whom to treat.

### Work to read

- Stefan Wager and Susan Athey, ["Estimation and Inference of Heterogeneous Treatment Effects using Random Forests"](https://doi.org/10.1080/01621459.2017.1319839), *Journal of the American Statistical Association* 113(523) (2018), introduces the causal forest, which adapts random forests to target treatment-effect heterogeneity and yields asymptotically normal, honest confidence intervals for the conditional average treatment effect.
- Susan Athey and Stefan Wager, ["Policy Learning with Observational Data"](https://doi.org/10.3982/ECTA15732), *Econometrica* 89(1) (2021), turns a doubly robust estimate of treatment effects into a treatment-assignment policy under budget or fairness constraints and bounds the regret of the resulting policy.
- Patrick Rehill, ["How do applied researchers use the Causal Forest? A methodological review of a method"](https://arxiv.org/abs/2404.13356) (2024) reviews 133 published applications of the causal forest and separates emerging good practice, such as reporting the distribution of individual-level effects and variable importance, from habits that undercut the method's guarantees.
- Yuta Saito, Jihan Yao, and Thorsten Joachims, ["POTEC: Off-Policy Learning for Large Action Spaces via Two-Stage Policy Decomposition"](https://arxiv.org/abs/2402.06151) (2024) extends policy learning beyond binary or small discrete treatments to large action spaces by clustering actions and combining policy-gradient and regression-based learning across the two stages.

### How researchers think about it

Two families dominate practice: direct methods that build a single flexible model targeted at the treatment-effect function itself, such as the causal forest, and meta-learner approaches that decompose the problem into separate regression or classification steps (the S-, T-, X-, and R-learners are the common names) and combine them afterward. Neither family is a default choice independent of the data: a direct method tends to do better when treatment effects are simple relative to the outcome surface, and a meta-learner built around a doubly robust or R-learner objective tends to be more forgiving when the propensity score is easier to estimate than the outcome.

The step past estimation is policy learning: once you have a credible estimate of who benefits, you convert it into an assignment rule, and the interesting content is in the constraints (budgets, fairness requirements, a shallow decision tree for simplicity) rather than in the underlying effect estimates. Researchers now treat honest confidence intervals, sample-splitting between estimation and rule evaluation, and reporting effect heterogeneity across meaningful subgroups as standard practice, following the failure modes Rehill's review documents in published applications.

## 5. Sequential experimentation

### The open question

Online experimentation platforms want to look at results continuously and stop early, run many armed bandit variants, and run experiments where one user's assignment affects another user's outcome. Classical hypothesis testing assumes a fixed sample size decided in advance and independent units, and violating either assumption invalidates the test. The open work is building inference procedures that stay valid under continuous monitoring, under adaptive allocation, and under interference between units.

### Work to read

- Steven R. Howard, Aaditya Ramdas, Jon McAuliffe, and Jasjeet Sekhon, ["Time-uniform, nonparametric, nonasymptotic confidence sequences"](https://arxiv.org/abs/1810.08240), *The Annals of Statistics* 49(2) (2021), builds confidence sequences that stay valid at every point in time simultaneously, which is the mathematical object that makes "peek whenever you want" testing safe.
- Abhinandan Dalal, Patrick Blöbaum, Shiva Kasiviswanathan, and Aaditya Ramdas, ["Anytime-Valid Inference for Double/Debiased Machine Learning of Causal Parameters"](https://arxiv.org/abs/2408.09598) (2024), covered above, applies the same always-valid idea directly to causal effect estimates rather than to simple means.
- Ramesh Johari, Hannah Li, Anushka Murthy, and Gabriel Y. Weintraub, ["When Does Interference Matter? Decision-Making in Platform Experiments"](https://arxiv.org/abs/2410.06580) (2024) shows that when a treatment's effect direction is consistent across inventory states, a naive difference-in-means estimator keeps a correct false-positive rate under interference and can even beat a debiased estimator on power, while sign-inconsistent treatments break that guarantee.
- Sadegh Shirani and Mohsen Bayati, ["Causal Message Passing for Experiments with Unknown and General Network Interference"](https://arxiv.org/abs/2311.08340), *Proceedings of the National Academy of Sciences* (2024), estimates the total treatment effect under general, unknown network interference by modeling how effects propagate through a network over multiple periods instead of assuming a specific interference structure.
- Aleksander Fabijan, Jayant Gupchup, Somit Gupta, Jeff Omhover, Wen Qin, Lukas Vermeer, and Pavel Dmitriev, ["Diagnosing Sample Ratio Mismatch in Online Controlled Experiments: A Taxonomy and Rules of Thumb for Practitioners"](https://doi.org/10.1145/3292500.3330722), *KDD* (2019), gives the taxonomy of causes behind sample ratio mismatch, a symptom that the observed split between arms differs from the assigned split and a sign that something upstream of the statistics is broken.

### How researchers think about it

An experimenter who wants to monitor a metric continuously reaches for an always-valid or anytime-valid method: a sequential test or confidence sequence built from a test martingale (often phrased as a "betting" strategy against the null), which controls the false-positive rate uniformly over every possible stopping time. This replaces the older, more fragile practice of computing a p-value at a fixed horizon and hoping nobody peeked early.

Interference gets handled by first asking whether it biases the estimator's sign or only its magnitude; sign-preserving interference is often safe to ignore for decision-making even though it biases the point estimate, while sign-flipping interference is not, which is why the Johari-Li-Murthy-Weintraub result reframes interference as a decision problem rather than only a bias-correction problem. Network and marketplace interference beyond simple two-sided spillover gets handled with cluster or switchback designs when the network is known, and with message-passing or exposure-mapping approaches when it isn't. Before trusting any of these estimates, a practitioner runs a sample-ratio-mismatch check on the raw assignment counts, because a mismatch there means the experiment's data-generating process is broken in a way no downstream correction can fix.

## 6. Multiple testing, false discovery rate, and selective inference

### The open question

Running many hypothesis tests at once inflates the chance that at least one comes back significant purely by chance. Controlling the familywise error rate is often too conservative when you expect many true discoveries, so most modern work controls the false discovery rate instead, and the open questions are how to do that under dependence between tests, how to select variables with a guarantee instead of a heuristic, and how to make the guarantee hold even when you choose your significance threshold after seeing the data.

### Work to read

- Yoav Benjamini and Yosef Hochberg, ["Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing"](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x), *Journal of the Royal Statistical Society: Series B* 57(1) (1995), defines the false discovery rate and the step-up procedure that still anchors the field.
- Rina Foygel Barber and Emmanuel Candès, ["Controlling the false discovery rate via knockoffs"](https://arxiv.org/abs/1404.5609), *The Annals of Statistics* 43(5) (2015), constructs synthetic "knockoff" copies of each variable so you can control the false discovery rate in variable selection without knowing the noise distribution.
- Ruodu Wang and Aaditya Ramdas, ["False discovery rate control with e-values"](https://arxiv.org/abs/2009.02824), *Journal of the Royal Statistical Society: Series B* 84(3) (2022), replaces p-values with e-values (nonnegative statistics with expectation at most one under the null) and shows the resulting e-BH procedure controls the false discovery rate under arbitrary dependence, with no correction factor.
- Zhimei Ren and Rina Foygel Barber, ["Derandomized knockoffs: leveraging e-values for false discovery rate control"](https://arxiv.org/abs/2205.15461), *Journal of the Royal Statistical Society: Series B* (2023), observes that the knockoff filter is itself an e-BH procedure and uses that to average out randomness across repeated knockoff draws while keeping the guarantee.
- ["A generalized e-value feature detection method with FDR control at multiple resolutions"](https://arxiv.org/abs/2409.17039) (2024) extends e-value-based control to settings where you want discoveries reported at several resolutions at once.

### How researchers think about it

A researcher running many tests picks a target error rate first: familywise error rate if a single false claim anywhere in the family is costly, false discovery rate if you can tolerate a controlled fraction of false claims among your discoveries. The Benjamini-Hochberg procedure remains the default for the latter, but its guarantee assumes a specific dependence structure between test statistics, and practitioners increasingly reach for e-value-based procedures because e-BH controls the false discovery rate under arbitrary, unknown dependence, at some cost in power when Benjamini-Hochberg's assumptions do hold.

Knockoffs solve a related but different problem: variable selection with a false discovery rate guarantee that doesn't depend on knowing the correct model for the outcome, by constructing decoy variables that mimic the correlation structure of the real ones and only differ in having no true effect. The recent shift toward e-values is a shift toward statistics that combine safely: you can average, multiply, or otherwise merge e-values from different analyses or repeated randomized procedures and still get a valid guarantee, which is what makes the derandomized knockoff filter and multi-resolution discovery methods work. The underlying discipline is the same one selective inference is about generally: decide what error rate you are controlling before you look at the data, and confirm the procedure was built for the timing and dependence structure of your test.

## 7. The replication crisis

### The open question

A large fraction of published, statistically significant findings in psychology and other social sciences fail to replicate, and the mechanisms behind that failure are now well understood: p-hacking, the garden of forking paths (many defensible analysis choices, any one of which changes the result), and publication bias toward significant findings. The open question by 2026 is less "is there a crisis" and more "which reforms actually reduced false discoveries versus which ones became rituals," and whether abandoning the vocabulary of statistical significance changed practice or just changed the words researchers use.

### Work to read

- Open Science Collaboration, ["Estimating the reproducibility of psychological science"](https://doi.org/10.1126/science.aac4716), *Science* 349(6251) (2015), attempted to replicate 100 published psychology studies; 97% of the originals reported a statistically significant result, and only 36% of the replications did.
- Colin F. Camerer et al., ["Evaluating the replicability of social science experiments in Nature and Science between 2010 and 2015"](https://doi.org/10.1038/s41562-018-0399-z), *Nature Human Behaviour* 2 (2018), replicated 21 social science experiments published in *Nature* and *Science*, successfully replicated 13, and found that replicated effect sizes averaged about half the size of the original ones.
- Ronald L. Wasserstein, Allen L. Schirm, and Nicole A. Lazar, ["Moving to a World Beyond 'p < 0.05'"](https://doi.org/10.1080/00031305.2019.1583913), *The American Statistician* 73(sup1) (2019), an American Statistical Association editorial, states that it is time to stop using the phrase "statistically significant" altogether.
- Valentin Amrhein, Sander Greenland, Blake McShane, and coauthors including Andrew Gelman, ["Abandon Statistical Significance"](https://doi.org/10.1080/00031305.2018.1527253), *The American Statistician* 73(sup1) (2019), argues that thresholds on p-values, confidence intervals, and Bayes factors alike fail to fix the underlying problem, and proposes reporting effect sizes and uncertainty without a bright-line cutoff.
- Paul C. Bogdan, ["One Decade Into the Replication Crisis, How Have Psychological Results Changed?"](https://doi.org/10.1177/25152459251323480), *Advances in Methods and Practices in Psychological Science* (2025), tracks p-values published in psychology from before the crisis (2004-2011) to 2024 and finds the share of results in the statistically fragile range near the 0.05 threshold fell from about 32% to about 26%, and that this fragility measure predicts replication success.

### How researchers think about it

The garden of forking paths reframes p-hacking as a problem that doesn't require any dishonesty: even a researcher who commits to a hypothesis before collecting data faces a large number of defensible choices in operationalizing variables, excluding outliers, and specifying models, and the p-value from whichever path the data happen to make attractive is not the p-value of a single pre-specified test. Preregistration is the main structural response, because it forces the analysis plan to exist before the data do, but the field has also grown more skeptical of preregistration as a badge of quality rather than a substantive constraint, since a vague or unenforced preregistration can leave nearly as much room to maneuver.

Practically, the field has moved toward reporting effect sizes and their uncertainty rather than a binary significant or not-significant verdict, treating a single study's p-value as weak evidence on its own, and expecting direct replication or a well-powered multi-lab study before a finding gets treated as established. Bogdan's tracking result is evidence that this shift produced a measurable change and not just rhetoric: the fraction of published p-values sitting in the fragile range near the conventional threshold has fallen over the decade since the Open Science Collaboration's replication project, and that fragility measure predicts whether a finding will replicate.

## 8. Causal questions inside machine learning and LLM research

### The open question

Interpretability researchers want to know whether a specific internal component of a neural network, such as a layer's activation or an attention head, is responsible for a specific behavior, and that is a causal question, not a correlational one: does intervening on this component change the output the way the hypothesis predicts? The open work is building a rigorous causal vocabulary for these interventions and making the resulting claims about "using a feature" or "implementing a circuit" precise enough to be falsified.

### Work to read

- Atticus Geiger, Duligur Ibeling, Amir Zur, and coauthors, ["Causal Abstraction: A Theoretical Foundation for Mechanistic Interpretability"](https://arxiv.org/abs/2301.04709) (2023, revised through 2025) formalizes causal abstraction as the unifying theory behind activation patching, causal mediation analysis, causal scrubbing, circuit analysis, and concept erasure, treating each as a way of testing whether a high-level causal variable is implemented by a low-level set of neurons.
- Kevin Meng, David Bau, Alex Andonian, and Yonatan Belinkov, ["Locating and Editing Factual Associations in GPT"](https://arxiv.org/abs/2202.05262), *NeurIPS* (2022), uses causal tracing, a form of activation patching, to localize where a factual association lives in a transformer's feed-forward layers, then edits that location directly with rank-one model editing.
- Fred Zhang and Neel Nanda, ["Towards Best Practices of Activation Patching in Language Models: Metrics and Methods"](https://arxiv.org/abs/2309.16042) (2023, revised 2024) shows that the corruption method and evaluation metric you choose for an activation-patching experiment change which components look causally important, which means published circuit claims depend on methodological choices that aren't always reported.

### How researchers think about it

Activation patching (also called an interchange intervention, causal tracing, or resample ablation depending on the subfield) is a direct application of the potential-outcomes and do-calculus machinery from earlier sections to a single forward pass: run the model once on a clean input and once on a corrupted input, then splice an activation from one run into the other and see whether the output moves toward the clean or corrupted answer. That is an intervention in Pearl's sense, and the causal abstraction framework makes the analogy explicit by treating the network's actual computation as a low-level structural causal model and the human-proposed explanation (a "circuit" or a "feature") as a high-level structural causal model that the low-level one is supposed to abstract.

Reading a mechanistic interpretability claim carefully means checking what counts as the intervention, what counts as the outcome metric, and what the corrupted or counterfactual input was, because Zhang and Nanda's result shows those choices are not incidental: two reasonable-looking activation-patching setups on the same model and the same claimed circuit can disagree about which components matter. Researchers are converging on treating "this component is used for this behavior" as a causal claim that needs the rigor a randomized experiment would: a clearly specified intervention, a clearly specified counterfactual, and a check that the result generalizes past the specific prompts used to find it.
