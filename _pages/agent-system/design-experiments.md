---
title: 'Design Experiments: What Makes a Mathematical Agent Better?'
permalink: /posts/2026/12/Agent-System/experiments/
classes: agent-system-page
full_page_reading: true
---

[Return to the series](/posts/2026/12/Agent-System/)

This is a notebook of experiments conducted while designing a mathematical research system. Each experiment starts with a practical question. Some are controlled comparisons; others are retrospective inspections of historical records. They should not be interpreted in the same way.

## 1. Should a system keep working on the same problem?

**Motivation.** A difficult proof may require several unsuccessful approaches before a useful idea appears. If an agent switches problems whenever it encounters an obstacle, it may repeatedly pay the cost of understanding a new question.

On the other hand, continuing a dead end indefinitely is wasteful. We need to distinguish a failed method, a missing reference and an actual obstruction to the conjecture.

**Design.** Keep a research record for each problem: the exact target, established claims, supporting evidence, unresolved steps, tried methods and reasons for abandoning them. A stopped program should be recoverable. A source-search failure should not be treated as a mathematical disproof.

This idea is related to Alan Bundy's [Proof Planning](https://cdn.aaai.org/AIPS/1996/AIPS96-033.pdf), in particular the use of methods and critics to reason about proof attempts, and Doyle's [A Truth Maintenance System](https://dspace.mit.edu/entities/publication/5377b306-4ecc-4687-b1f5-78cbb4a0543a), which represents reasons for conclusions. These are conceptual precedents, not empirical evidence for our implementation.

**Experiment (November 27, 2026).** A read-only audit selected 163 completed checkpoints with identifiable source notes. Consecutive checkpoints associated with the same source were grouped as episodes.

| Observation | Count |
| --- | ---: |
| Completed checkpoints | 163 |
| Distinct source notes | 58 |
| Source notes investigated at most twice | 41 |
| Consecutive source episodes | 59 |
| Source switches in the latest 20 checkpoints | 12 |
| Reviewer parking recommendations with a measured source audit | 26 |
| Of these, recommendations reporting missing source evidence | 22 |

These counts motivated a change in research scheduling: preserve progress and attempt another meaningful route when feasible rather than treating missing literature as exhaustion.

**Limit.** A source note can contain more than one question; a source switch is only a proxy for a problem switch. These are historical logs, not randomized comparisons. A longer episode might be more productive, or simply harder. We cannot conclude from these numbers that persistence improves solution rate.

## 2. Does adding more reviewers make a proof more reliable?

**Motivation.** Checking a proof involves two different questions: does the argument follow logically from its inputs, and do the cited results actually have the required hypotheses and conclusion? A natural idea is to assign these questions to different reviewers.

A typical geometric mistake is to show that a rational curve passes through a point of a subvariety $Z$, and then assert that the entire curve lies in $Z$. The distinction is substantial: a smooth plane cubic contains no rational curve, although lines can meet it.

**Design.** Compare one reviewer with two specialist reviewers (logical structure and source applicability) followed by a fresh synthesis. The underlying proof and source excerpts are the same. Use deliberately changed hypotheses to check whether reviewers identify a false inference.

**Experiment.** Three packets from one birational proof family were used: the original argument, a version missing a necessary boundary hypothesis, and a version replacing containment in the ambient space by containment in the subvariety. Every review used the same model family, GPT-6.2 Sol. The single reviewer used medium reasoning effort; the three-call workflow used low effort per call. The requested total output cap was 450 words per case for either workflow.

| Measure | Single reviewer | Specialists + synthesis |
| --- | ---: | ---: |
| Injected errors rejected | 2/2 | 2/2 |
| Correct attribution of supplied source statements | 6/6 | 6/6 |
| Total recorded tokens, including session context | 364,529 | 910,518 |
| Reasoning tokens (included in the output count) | 810 | 385 |

The multi-reviewer workflow made one unresolved source repair more explicit in its final verdict. Both workflows noticed the issue. The second workflow consumed about 2.50 times the total recorded tokens across these cases, despite using fewer recorded reasoning tokens.

**Limit.** The packets contained cues to both errors. There was only one run per case and architecture, and effort levels differed. Total recorded tokens included cached prompts and session context, excluded coordinator overhead, and are not a direct measure of billed cost. The experiment therefore does not isolate a causal architecture advantage. It is a useful warning against adding agents without testing whether they improve the mathematical outcome.

## 3. Can historical logs tell us which proof method is better?

**Motivation.** Suppose a research scheduler chooses what lemma to attempt next. We would like to compare it with a new scheduler using past outcomes, without doing all the mathematics again.

Consider a small example. An old scheduler attempted method A 90 times and succeeded 18 times; it attempted B 10 times and succeeded 6 times. The observed rates are 20% and 60%. If these rates were stable and the two methods were randomly assigned to comparable problems, a policy choosing the methods equally often would have an estimated success rate of 40%. But if easier problems were assigned to B, or if B had never been attempted on some types of problems, that estimate could be misleading.

**Experiment (historical research logs).** We compared two proposed ranking policies on 92 evaluable held-out rounds. In every round the log exposed only one historical assignment, not an actual choice between alternative obligations.

| Result | Policy A | Policy B |
| --- | ---: | ---: |
| Selections | 92 | 92 |
| Recorded central advances | 21 | 21 |
| Recorded non-advances | 68 | 68 |
| Unknown outcomes | 3 | 3 |
| Rounds with different selections | 0 | 0 |

Both policies necessarily selected the same assignment. The data establish equivalence on these records, not equivalence of the policies when alternatives are available. The proposed ranking strategy was never actually tested against a competing choice.

### A separate experiment with real decision data

To understand this problem more clearly, we used a public recommendation dataset, the [Open Bandit Dataset](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/33e75ff09dd601bbe69f351039152189-Abstract-round2.html) of Saito, Aihara, Matsutani and Narita (NeurIPS 2021). The data record recommendation impressions and clicks, with logged recommendation probabilities. This is an analogy for evaluating decisions, not a mathematics benchmark.

We retained 49,989 first-position impressions from the published random-policy log of the Men campaign, split chronologically into an earlier pool (29,993) and later holdout (19,996). The catalog contains 34 items. Every retained original record states probability $1/34$; observed item frequencies were not uniform, an unresolved diagnostic that limits interpretation.

To simulate an old policy that favors some decisions, we randomly removed records from the earlier pool at different item-specific rates. We simulated mild bias, severe bias and a case in which half the items could never appear. Each experiment used 30 random seeds.

If $p(a)$ is the target action probability and $q(a)$ the probability under the retained data policy, a standard correction is to weight the observation from action $a$ by $p(a)/q(a)$. But if $p(a)>0$ and $q(a)=0$, there are no observations to reweight for that action.

| Simulated log | Mean retained rows | What we observed |
| --- | ---: | --- |
| Mild imbalance | 22,536 | Weighted estimates had relatively small variation |
| Severe imbalance | 14,350 | Weighting variability grew markedly |
| Half the actions missing | 13,611 | All 30 trials declined to estimate the target rate |

The naive estimate actually had lower error against the later holdout in both nonzero-support scenarios than either weighted estimator. The earlier and later periods had different click rates (0.597% and 0.555%); sampling variability, time drift and the logged-probability discrepancy are possible limitations. The result does not establish that ignoring selection bias is generally preferable.

**Design consequence.** For future mathematical research rounds, record the available methods at decision time, the selection probability where defined, the chosen action, its mathematical outcome and its cost. Randomization is not always practical or desirable on hard open problems; where it is absent, acknowledge what cannot be identified.

## 4. Can a knowledge system find the right mathematical statement?

A theorem about projective varieties need not apply to arbitrary compact Kähler spaces. Searching for a familiar keyword is only the beginning: the system must find the actual statement, retain all of its hypotheses and distinguish a citation candidate from a justified application.

**Experiment (November 29, 2026).** We compared two versions of the statement-label parser on the same 1,223 PDF files. Both read identical page ranges (458 whole PDFs and 765 bounded scans). The second version used stricter rules for theorem labels, leaving the retrieval ranking unchanged.

| Measurement | Original | Stricter parser |
| --- | ---: | ---: |
| Raw candidates | 19,695 | 18,447 |
| Prespecified exact source anchors retained | 22/22 | 22/22 |
| Target queries finding the anchor in the first ten results | 18/22 | 19/22 |

The change removed about 6.3% of candidates without losing the selected anchors. A small hand audit of removed labels found mostly prose, headings or references. This is evidence about extraction and retrieval on this corpus; it does not establish that arbitrary theorems can be found or correctly applied.

A separate experiment used 101 existing theorem cards to test whether searching each step in a proof was better than searching only the original target. On two validation sets of four questions each, the simple baseline and step-based search both recovered all required groups of source cards. One more elaborate ranking method returned fewer cards on the second validation set, but taking shorter prefixes of the simple baseline worked equally well.

**Design consequence.** Keep precise source locators, version and hypothesis information, and avoid adding a complicated retrieval strategy when a simpler one already works. Neither experiment establishes that retrieval improves final theorem-solving success. That requires a matched proof-solving experiment with the same mathematical sources.

## 5. How can we test the whole system?

The previous experiments isolate particular failure modes. They do not yet show that a complete research architecture outperforms a capable standalone agent. A separate exploratory run on a known-result task produced equally correct answers from the direct and structured approaches; strict isolation and matching of compute were unavailable, so that run is not a decisive benchmark.

Our next comparison is designed as follows.

- Freeze unfamiliar mathematical problems, source materials, and a common grading rubric before running either system.
- Compare a strong standalone agent allowed to reason and revise with the actual structured system, using the same model and source access.
- Match time and attempted-call budgets, counting internal reviews, retries and synthesis. Only claim equal token or compute budgets if telemetry supports it.
- Grade anonymized mathematical outputs against the exact target. Accept valid alternative proofs and distinguish correct solutions, partial progress, invalid arguments and honest abstention.
- Report the paired outcomes and actual resource use, including uncertainty and failures. Do not claim novelty without a separate literature audit.

At the time of writing, the controlled whole-system comparison has not been completed; isolation has not yet been verified. It would be misleading to publish a win rate before both arms have run under comparable conditions.

## 6. Should we ask for extra assumptions whenever a proof is difficult?

A difficult conjecture need not be solved in its full generality at once. We might first study a standard special case, for example a smooth variety rather than a singular one, and then try to remove the extra assumption. The danger is that the system may quietly replace the original question with an easier one.

On November 30, 2026, we compared two prompts on four archived birational geometry problems. Both used GPT-6.1 Sol at high reasoning effort, the same problem-specific source excerpts, and the same independent review rubric. The second prompt explicitly requested a small sequence of increasingly restrictive assumptions; the first was a strong ordinary research prompt. There were eight solver and eight reviewer calls, with the order randomized.

| Measure | Ordinary prompt | Additional hypothesis refinement |
| --- | ---: | ---: |
| Reviewer score (maximum 12) | 8 | 8 |
| Partial results accepted by review | 4/4 | 4/4 |
| Original conjectures solved | 0/4 | 0/4 |
| Scope errors flagged by review | 0/4 | 0/4 |
| Total elapsed call time | 990 s | 1,250 s |

The two approaches produced different mathematical arguments, despite equal scores. The ordinary prompt already proposed special cases without being told to do so. The added instruction took about 26% more measured time. With four paired cases and one run per arm, no superiority can be established; the review labels are not formal or human verification, and token usage was unavailable.

**Design decision.** Use explicit hypothesis refinement selectively when a route is stuck, not in every round. Preserve the original target and separately label any theorem under stronger assumptions.

## 7. Can we represent a theorem in a formal structure automatically?

A structured mathematical statement can help a system compare assumptions and determine whether a theorem is applicable. But a correct-looking sentence is not automatically a valid formal object.

On November 30, we gave two encoders identical excerpts from three primary theorem families. One generated structured natural-language records; the other also had to construct an explicit quantified expression tree (an abstract syntax tree). Both used GPT-6.1 Sol high.

| Result | Structured language | Explicit expression tree |
| --- | ---: | ---: |
| Accepted by structural checks | 2/3 | 0/3 |
| Timed out | 1/3 | 0/3 |

All three expression-tree outputs failed the required data grammar. The planned paired semantic review was therefore never run. This is evidence that the interface was not sufficiently specified, not evidence that formal representations are mathematically worse. We retained the structured-language baseline, and the next test needs an explicit grammar and separate checks of mathematical meaning. This experiment did not measure proof correctness.

## 8. Can memory preserve a useful proof when the research becomes long?

Imagine proving three useful lemmas early in a project. Hundreds of later notes accumulate, and a new session sees only the ten most relevant-looking records. Can it still recover the earlier lemmas?

We replayed three historical crowded research packets under the same limit of ten claims and 30 KB. The target groups consisted of earlier arguments demonstrably used by later reviewed work. We compared the actual packets with two alternative selection rules.

| Selection rule | Complete earlier argument groups recovered |
| --- | ---: |
| Actual historical selection | 0/10 |
| Central claims and their dependencies | 8/10 |
| Recent anchors plus central claims | 7/10 |

On three additional, less-crowded historical theorem families, all three methods retained 13/13 target groups. These small retrospective controls do not establish general retrieval superiority or a causal effect on proof success.

**Design decision.** Rather than replace the ranking method outright, permit a bounded list of explicitly selected, source-checked claims to survive into the next research packet. An offline test suite passed, and the next live packet contained all four requested arguments without exceeding its existing limit. This verifies the retrieval mechanism, not that it solves harder mathematics.

## A note on reproducibility

These are preliminary internal engineering experiments, not peer-reviewed results. The dated local reports retain input packets, design choices, outputs and available measurements. The public article reports aggregate observations without reproducing unpublished mathematical research notes. The next step for external reproducibility is to release appropriately scoped, anonymized test packets, frozen protocols, raw outputs and scoring scripts where permitted. The public source references below establish the underlying concepts or dataset, not the experimental measurements above.

## References

1. A. Bundy, [Proof Planning](https://cdn.aaai.org/AIPS/1996/AIPS96-033.pdf), AIPS, 1996, pp. 261–262 (methods and proof critics).
2. J. Doyle, [A Truth Maintenance System](https://dspace.mit.edu/entities/publication/5377b306-4ecc-4687-b1f5-78cbb4a0543a), 1979 (reasons for beliefs and dependency-directed revision).
3. Y. Saito, S. Aihara, M. Matsutani and Y. Narita, [Open Bandit Dataset and Pipeline: Towards Realistic and Reproducible Off-Policy Evaluation](https://arxiv.org/abs/2008.07146), NeurIPS Datasets and Benchmarks, 2021. [Dataset](https://huggingface.co/datasets/zozonext/open-bandit).
4. Lean Language Reference, [Validating a Lean Proof](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) (kernel checking and axiom audits).

[Return to the series](/posts/2026/12/Agent-System/)
