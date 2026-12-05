---
title: 'Designing Reasoning Systems for Mathematical Research'
date: 2026-12-01
permalink: /posts/2026/12/Agent-System/
tags:
  - Agent System
classes: agent-system-hub
full_page_reading: true
---

Can we design a system that helps a language model do better mathematics, rather than simply asking a more powerful model to think for longer?

This series is a research notebook about that question, with examples from birational geometry. I want to explain the mathematical motivation for each design choice, show how it works on a small example, and then test whether it actually helps. The aim is to make the design and experiments understandable to mathematicians who are not specialists in artificial intelligence.

## A motivating example

Suppose we want to prove that a birational map between two smooth projective surfaces with nef canonical divisors is an isomorphism. An agent takes a common resolution, compares the canonical divisors and invokes the negativity lemma. It then writes: "Hence the original surfaces are isomorphic."

There are two different tasks here. First we must establish equality of the exceptional divisors, with the correct sign in each application of the negativity lemma. Then we must descend the maps from the common resolution and establish the inverse identities. The second task does not disappear because the first one has been completed.

If an agent returns to the problem tomorrow, what should we give it? A long transcript might contain the entire calculation but obscure the missing step. A useful mathematical record says what has been proved, which theorem was used, and exactly what remains to be shown. This is the starting point for the system.

The full worked example is in the [surface uniqueness workshop](/posts/2026/08/agent-system/birational-proof-workshop/).

## Three complementary systems

I am exploring three related research systems. Their roles are different.

| System | Main question |
| --- | --- |
| Problem-solving system | Given a conjecture, can we find and verify a proof or a useful obstruction? |
| Knowledge system | Can we retrieve precise mathematical statements, their hypotheses, sources and dependencies when needed? |
| Theory builder | Can we recognize a recurring mathematical phenomenon and formulate concepts that explain it across examples? |

The first two are experimental systems; the third is still an engineering prototype. These are research directions, not claims that an automated system has already achieved reliable mathematical discovery.

## The basic design

A research cycle consists of a few steps:

1. Specify the exact statement, including its hypotheses.
2. Identify a missing mathematical step and choose a method.
3. Inspect the relevant literature and attempt the argument.
4. Review the argument against the original statement.
5. Save justified conclusions, open gaps and failed approaches before choosing the next step.

We should be able to stop the process and resume without losing the proven intermediate mathematics. We should also preserve the distinction between a theorem that is true in a more restrictive setting and one established in the requested setting.

The ideas have older roots: [proof planning](https://cdn.aaai.org/AIPS/1996/AIPS96-033.pdf) organizes reasoning through methods and their prerequisites, and [truth maintenance](https://dspace.mit.edu/entities/publication/5377b306-4ecc-4687-b1f5-78cbb4a0543a) tracks the support for conclusions when assumptions change. Our question is how to adapt such ideas to language-model-assisted research, where many intermediate arguments are informal and some are wrong.

## What have we learned so far?

The initial experiments have been useful precisely because some did **not** demonstrate an improvement.

- A historical analysis of 163 research checkpoints found frequent switching between problems. This motivated more persistent research programs, but does not establish that persistence solves more conjectures.
- An experiment comparing a single reviewer with separate logic and source reviewers found that both rejected two deliberately flawed mathematical statements. The multi-reviewer workflow used substantially more recorded tokens in this small test.
- A theorem-label parser retrieved 19 of 22 selected primary-source anchors in its first ten results, compared with 18 before the change. This measures retrieval, not proof correctness.
- A retrospective comparison of two proof-search scheduling policies could not identify a difference: the old logs recorded no competing choices in the 92 evaluable held-out rounds. This exposed a limitation of our experimental data.

Three further experiments tested explicit hypothesis refinement (equal review scores, about 26% more time), automatic structured formalization (all three expression-tree outputs failed structural validation), and research memory (8/10 previously used argument groups recovered by a retrospective selection rule, compared with 0/10 in the original crowded packets). These are narrow findings, not evidence of overall mathematical superiority.

[**Read the design experiments and their limitations**](/posts/2026/12/Agent-System/experiments/). Each experiment includes its question, setup, measurements and what can reasonably be concluded.

## Outline of the posts

The following posts develop the design in more detail, using a common mathematical example where helpful.

1. [**Represent the mathematics**](/posts/2026/08/agent-system/foundations/) — keep the target, assumptions, and unresolved obligations precise.
2. [**Plan and search**](/posts/2026/08/agent-system/plan-and-execute/) — compare proof routes and choose the next useful task.
3. [**Use the literature**](/posts/2026/08/agent-system/knowledge-retrieval/) — retrieve the right theorem and justify its application.
4. [**Preserve the implication back**](/posts/2026/08/agent-system/reasoning/) — close the gap between a reduction and the original problem.
5. [**Review and admit results**](/posts/2026/08/agent-system/verification-gate/) — locate proof gaps and determine what can be reused.
6. [**Formalize and check**](/posts/2026/08/agent-system/lean-formalization/) — understand Lean, formal specifications, and the limits of a checked declaration.
7. [**Remember and recover**](/posts/2026/08/agent-system/memory-management/) — preserve valid work when hypotheses or sessions change.
8. [**Coordinate the work**](/posts/2026/08/agent-system/multiple-agent-cooperation/) — divide tasks only when it improves the result or cost.
9. [**Evaluate the system**](/posts/2026/08/agent-system/evaluation-monitoring/) — compare capability and resource use at the same proof quality.

## What counts as success?

There are two main objectives: establish a mathematical result that a comparable direct attempt did not establish, or obtain an equally sound result with less measured work. Both require checking the mathematics first. Count all relevant work, including source retrieval, preparation, unsuccessful branches, specialist reviews, retries and mathematical hints.

The long-term aim is autonomous proof construction with mechanically checkable evidence. A proof assistant can check an encoded statement relative to its definitions, dependencies and axioms; whether that statement faithfully represents the intended theorem is a separate question. See the official [Lean proof validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/).

For a genuinely open problem, a correct new lemma, a counterexample to a proposed method, or a precise remaining obstruction can be valuable even if the main theorem is still open. A hundred rounds of activity are not evidence of a hundred mathematical advances.

## References and evidence

The [primary-source map](/posts/2026/08/agent-system/sources-and-claims/) distinguishes established mathematics, reported systems, and proposed workflows. The [experiment notebook](/posts/2026/12/Agent-System/experiments/) distinguishes actual measurements from interpretations and planned evaluations. Neither a reference to an existing system nor a small successful test establishes that our system outperforms a strong standalone model.
