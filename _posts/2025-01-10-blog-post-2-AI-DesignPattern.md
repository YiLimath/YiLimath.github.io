---
title: 'Designing Reasoning Systems for Mathematical Research'
date: 2026-12-01
modified: 2026-12-15
permalink: /posts/2026/12/Agent-System/
excerpt: 'A proof search that gets stuck at degree 43, finds a curve of degree 42, and explains why it cannot do better. Run the experiment on 96 cases.'
tags:
  - Agent System
archive_section: other_essays
classes: agent-system-hub
full_page_reading: true
---

<link rel="stylesheet" href="/files/curve-search/lab.css">

The value of a reasoning system lies in the mathematics it enables us to do. Here is a test I like. Give it a plausible argument that stops one step short. **Can it work out what to try next, and can it tell when the problem is solved?**

My starting design is small. A solver proposes a construction. A separate calculation tries to rule out anything better. If the two disagree, the solver sees the exact gap and can try a different construction. A person or a language model can supply an idea. The program decides what that idea proves within the rules of this problem.

Consider seven general points in the complex projective plane. We want a curve that passes through each point with multiplicity at least 16. What is the smallest possible degree?

Counting coefficients guarantees degree 43. The answer is **42**. The same idea that saves one degree also explains the shape of every curve attaining the minimum.

[Run the search](#run-the-search) · [Build the system](/posts/2026/12/Agent-System/build/) · [Search for a birational model in Python](/posts/2026/12/Agent-System/cremona/) · [Browse the series](#further-reading)

## Why a count can mislead us

Start with five points. A conic has six coefficients. Passing through five points imposes five linear equations, so some nonzero quadratic form $Q$ vanishes at all five.

Now ask for a quartic vanishing to order at least two at each of them. This means the constant and both linear terms of the local expansion vanish. That gives three equations per point.

**Fifteen equations, fifteen coefficients.** Should we rule out the quartic?

We already have one. Take $Q^2$. The five groups of equations cannot be independent. Insisting on a reduced curve would change the question.

This example suggests a move for the agent. When a count falls short, try to **split the required vanishing among factors**. Degrees add under multiplication, and so do orders of vanishing at each point.

## How the system finds 42

We work in the complex projective plane with distinct general points. General means the assertion holds on a nonempty Zariski open set of configurations. We allow reducible curves and repeated components. Write $m$ for the required multiplicity at each point.

A form of degree $d$ in three variables has $\binom{d+2}{2}$ coefficients. In two local coordinates, the terms of degrees $0$ through $m-1$ give $1+2+\cdots+m$ conditions per point. For seven points the comparison is

| Required order | Degree | Coefficients | Conditions |
|---:|---:|---:|---:|
| 16 | 42 | 946 | 952 |
| 16 | 43 | 990 | 952 |
| 8 | 21 | 253 | 252 |

The first row leaves us uncertain. The second gives an upper bound. The third gives a better one. Even if all 252 equations are independent, there is a nonzero degree-21 form $F$ satisfying them. Its square has degree 42 and vanishes to order at least 16 at every point.

**What remains?** Exclude degree 41. That single test also excludes every smaller degree, since a lower-degree solution could be multiplied by a power of a line to reach 41.

The program writes down the 952 equations in degree 41 and finds **903 independent columns out of 903** modulo the prime 1009. Some square minor is therefore nonzero. That minor is a polynomial with integer coefficients in the point coordinates. Its nonzero value modulo 1009 proves it is a nonzero polynomial over the complex numbers. It stays nonzero on a nonempty open set. This proves the required lower bound for general points.

The direction matters. A rank drop at one configuration could come from a special choice of points or a bad reduction. In that case the program must leave the lower bound undecided.

## Run the search

Start with **One count**, then choose **Split the order**. Watch which degree the program tries to exclude. Finally try **Rotate the orders** and expand the factors. Can you see seven cubics repeated twice?

<form id="curve-lab" aria-label="Least degree of a plane curve">
<div class="cl-fields">
<label for="cl-r">Points<input id="cl-r" type="number" min="5" max="10" value="7" required></label>
<label for="cl-m">Order<input id="cl-m" type="number" min="1" max="16" value="16" required></label>
<label for="cl-seed">Seed<input id="cl-seed" type="number" min="0" max="4294967295" value="17" required></label>
</div>
<label for="cl-mode">Construction<select id="cl-mode"><option value="direct" selected>One count</option><option value="split">Split the order</option><option value="rotate">Rotate the orders</option></select></label>
<button id="cl-run" type="submit">Run search</button>
<a id="cl-save" hidden download>Save evidence (JSON)</a>
<div id="cl-output" aria-live="polite"></div>
<details id="cl-details"><summary>Inspect the factors and rank data</summary>
<p>Each row gives a factor's degree and its required orders at the points. The last row adds them.</p>
<div class="cl-scroll" tabindex="0" role="region" aria-label="Factor orders"><table id="cl-table"></table></div>
<details><summary>Coordinates and full record</summary><pre id="cl-record"></pre></details>
</details>
<noscript>JavaScript is off. The table below gives the results. You can also run the downloadable code offline.</noscript>
</form>
<script src="/files/curve-search/lab.js" defer></script>

[Download the code, tests and data](/files/curve-search.zip) · [Read the algorithm and reproduce the experiment](/posts/2026/12/Agent-System/build/)

**Try to fool it.** Set 10 points, order 1 and seed 87. The cubic matrix has rank 9 out of 10. Change only the seed to 17. Now it has rank 10. The mathematical question was identical in both runs. An agent that announced a cubic after the first run would have made a false claim about general points.

## Which part helped?

I compared three construction rules on every pair of 5 to 10 points and orders 1 to 16. Each rule gets one rank test, immediately below its own upper bound. A case counts as solved only when the construction and the exclusion meet.

| Construction allowed | Exact minima | Left undecided |
|---|---:|---:|
| One count | 76/96 | 20 |
| Split the order among factors | 96/96 | 0 |
| Rotate unequal orders among points | 96/96 | 0 |

Fifteen of the twenty gains came from five points, where powers of a conic explain the improvement. Four came from six points. The only other gain was the seven-point example above. The two product searches tied on every minimum.

These are reproducible computations on a selected family. No language model is called by the calculator. The comparison measures the value of a mathematical move under a one-test limit. It gives no estimate of how often an AI will invent that move. A second implementation in Python checked all 288 records using 116 distinct matrices. [Inspect the data and controls](/posts/2026/12/Agent-System/build/#results).

## The calculation suggests a theorem

Why keep the more complicated search if it never won? Look at its factors for seven points. A cubic has ten coefficients. A double point uses three conditions and the six other points use one each. Move the double point through the seven choices and multiply the cubics. At each point the orders add up to $2+6=8$. This explains the degree-21 form.

Now the same cubics can do a second job. Intersect them with a competing curve. Bézout's theorem bounds how much vanishing that curve can have, provided we handle shared components separately. This gives the minimum for **every** positive integer $m$,

$$
\left\lceil\frac{21m}{8}\right\rceil.
$$

At $m=16$ the only solution up to scale is the square of the product of the seven cubics. [Read the full proof, including the equality case](/posts/2026/12/Agent-System/seven-points/). The construction and the constant $21/8$ are classical. See Cooper and Harbourne, [*Regina Lectures on Fat Points*, Proposition 3.4 and Solution 7.9](https://arxiv.org/pdf/1310.3552#page=5).

The useful output of the third search was a family of curves we could use in a proof. A score based only on solved instances would have missed it.

## Can the agent find a better model?

Imagine asking for order one million. Building a new matrix at each order is impractical. Instead we can ask the solver to find a sequence of birational transformations. The benefit of changing the question this way is that a short answer can certify an inequality for infinitely many curves.

The [second experiment](/posts/2026/12/Agent-System/cremona/) searches for plane models by quadratic Cremona transformations. For seven points it returns five triples of centers. Pulling a line back through those five steps proves the lower bound for every order. Eight small dimension counts then prove the matching upper bound.

The Python search gives formulas for five through eight general points. At nine, an invariant shows that even an unlimited search using this particular rule would fall short. A smooth cubic gives a different proof. [Run the code or edit a proposed sequence](/posts/2026/12/Agent-System/cremona/#replay-a-proposed-proof) to see where the two approaches part company.

## What I would give a research agent

I would start with one solver, a place to keep its arguments, and tools that can challenge particular claims. Here is the division of work.

1. **The mathematician fixes the question.** Which objects are allowed? What would constitute an answer? The words “general” and “repeated components” change this example.
2. **The solver proposes the next mathematical move.** It can offer a product, a new lower bound, a source theorem or a counterexample. It must say which missing implication the move would settle.
3. **A separate check tests that implication.** Count each factor's conditions again. Recompute the rank. For a citation, substitute the actual objects into the hypotheses. Save enough evidence to repeat the check.
4. **Use the failure to choose the next move.** A deficient matrix calls for a different configuration or a construction. A shared component calls for a separate case. Repeating the same test with a longer explanation changes neither.
5. **Return to the initial question.** If bounds meet, write the proof. If a gap survives, save the strongest supported statement, the failed step and one experiment that would distinguish the remaining possibilities.

[Build and test this loop](/posts/2026/12/Agent-System/build/) with your own proposed factors. The guide includes the code interface, a rejection test, a stopping rule and a way to compare an agent against a direct attempt.

### When there is no numerical test

Take the [uniqueness proof for smooth minimal surfaces](/posts/2026/08/agent-system/birational-proof-workshop/). It shows that a birational map between smooth projective surfaces with nef canonical divisors is an isomorphism. Drop nefness on the source. Blowing up a point now disproves the conclusion.

An agent that stops at the counterexample misses a useful theorem. The surviving half of the proof still shows that the given map extends to a **morphism**. The question to ask is which direction of the comparison gives precisely the curves needed for descent. [Follow the argument on the common resolution](/posts/2026/12/Agent-System/build/#descent).

## What current research agents teach us

How should we scale this up when many steps depend on one another and no short numerical check settles the proof? Two recent preprints give particularly instructive examples.

**Keep a record of why a claim is available.** In [Liu et al., *Danus*, Sections 2 and 3.2](https://arxiv.org/html/2607.06447v2), the authors describe an investigation of the global index conjecture for threefold foliations. They report 784 facts accepted by their verifier. Only 77 lay on the chains of dependencies supporting the final theorem. A human expert suggested the foliated minimal model program when the search stalled on algebraically integrable cases.

For my system I would keep both records. A reader reconstructing the proof needs the supporting arguments. A solver looking for a different proof may need the discarded attempts and the reason each failed. I would also record the human suggestion at the step it changed. The authors' counts are from one case, and their verifier is a model that reviews arguments.

**Ask what the checker actually establishes.** [Ju et al., *Automated Conjecture Resolution with Formal Verification*, Sections 3 and 4](https://arxiv.org/html/2604.03789v2) describe Rethlas searching for an informal proof of Anderson's commutative algebra problem and Archon formalizing it in Lean. Their appendix traces the correspondence between the arguments. For the Cremona experiment the analogous audit exposes a gap in coverage. The program checks the transformations and counts. A reader still has to check why each transformation preserves nefness for general points.

These are reports by the systems' authors. I have not reproduced their runs. One useful test for a new research agent is to hide the smooth-cubic argument, give it the nine-point obstruction and inspect whether it changes method, proves the missing implication and credits any hints. Once this example is public, use a fresh problem for a blind evaluation.

### What evidence would change the design?

Romera-Paredes and collaborators used a program evaluator to search for constructions in the cap set problem in [*Nature*](https://www.nature.com/articles/s41586-023-06924-6). Davies and collaborators used machine learning to guide mathematicians towards a relationship between knot invariants in [*Nature*](https://www.nature.com/articles/s41586-021-04086-x). The first suggests isolating a part we can check cheaply. The second suggests studying which features explain a pattern. Neither establishes a general advantage for this design.

In [an earlier pilot](/posts/2026/12/Agent-System/experiments/#2-does-adding-more-reviewers-make-a-proof-more-reliable), a single reviewer and a three-call workflow both caught two planted errors. The latter recorded about 2.5 times as many total tokens, including context. The sample was small and effort settings differed. I would add a specialist when a particular unchecked claim warrants it, and measure whether the extra work changes the proof.

## Further reading

- **Finding a route** — [state the problem](/posts/2026/08/agent-system/foundations/), [choose the next lemma](/posts/2026/08/agent-system/plan-and-execute/) and [use the literature](/posts/2026/08/agent-system/knowledge-retrieval/).
- **Checking an argument** — [return from a reduction](/posts/2026/08/agent-system/reasoning/), [review the proof](/posts/2026/08/agent-system/verification-gate/) and [check a formalization](/posts/2026/08/agent-system/lean-formalization/).
- **Running a longer investigation** — [recover past work](/posts/2026/08/agent-system/memory-management/), [divide the work](/posts/2026/08/agent-system/multiple-agent-cooperation/) and [evaluate the system](/posts/2026/08/agent-system/evaluation-monitoring/).
- [Experiment notebook](/posts/2026/12/Agent-System/experiments/) · [Sources for the original series](/posts/2026/08/agent-system/sources-and-claims/)
