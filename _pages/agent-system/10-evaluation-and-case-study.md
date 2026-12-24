---
title: "Part 10: Evaluation, Cost, and an End-to-End Birational Case Study"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/evaluation-and-case-study/
redirect_from:
  - /posts/2026/12/agent-system/evaluation/
  - /posts/2026/08/agent-system/evaluation-monitoring/
  - /posts/2026/12/Agent-System/experiments/
  - /posts/2026/08/agent-system/math-research-case-study/
  - /posts/2026/08/agent-system/birational-geometry-agent/
  - /posts/2026/08/agent-system/production-architecture/
  - /posts/2026/08/agent-system/resource-aware-optimization/
  - /posts/2026/08/agent-system/guardrails-safety/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Every claim that a reasoning architecture "works" is an implicit comparison—usually against an unfair baseline. This final post covers why public benchmarks mislead, how to run statistically honest evaluations on small private problem sets, how to balance cost and safety guardrails, and finally walks **all nine ingredients** end to end through the minimal-surface uniqueness theorem—including the dimension-3 stress test where the theorem fails.

![End-to-end trace of all nine ingredients on minimal-surface uniqueness](/images/agent-system/10-birational-end-to-end-trace.svg)

*Figure 10: Complete trace of the minimal-surface uniqueness theorem through all nine system ingredients, showing Route A stalling at the referee gate, Route B closing via Stacks 0C5H/0C5R/0C5J, hybrid Lean 4 lattice checks, private evaluation, and the dimension-3 flop stress test.*

## 1. Why public benchmarks mislead

* **Saturation.** MATH (>94%), [miniF2F](https://arxiv.org/abs/2109.00110) (**99.2%** by [Hilbert](https://arxiv.org/abs/2509.22819)), the Lean track of [PutnamBench](https://trishullab.github.io/PutnamBench/leaderboard.html) (multiple **672/672** claims), and [FrontierMath](https://epoch.ai/frontiermath) Tiers 1–3 (**>90%** by late 2026) no longer discriminate well on many research tasks.
* **Benchmark bugs.** Epoch AI's June 2026 update to FrontierMath fixed errors in **42%** of its problems. Treat benchmark keys as fallible hypotheses—always inspect disagreements by hand.
* **Contamination.** When Zhang et al. ([arXiv:2405.00332](https://arxiv.org/abs/2405.00332)) built GSM1k as a fresh look-alike of GSM8K, several model families dropped by up to **8 points** ($r^2 = 0.36$). [MathArena](https://arxiv.org/abs/2505.23281) mitigates this by grading competitions immediately upon release. For research work, your strongest uncontaminated set is **private problems you authored yourself and never pasted online**.
* **Answer-only blindness.** [*Proof or Bluff*](https://arxiv.org/abs/2503.21934) (<30% max, most <5%) and [IneqMath](https://arxiv.org/abs/2506.07927) (<10% under step-wise grading) show that answer accuracy hides broken proofs.

## 2. Designing a private benchmark and comparing honestly

A curated set of **20–50 private problems** from your own area beats any public leaderboard. Mix five types:

| Problem type | Series example | Grading method |
|---|---|---|
| **Exact computation** | $(-1)$-curves on $\mathrm{Bl}\_8\mathbb{P}^2$ with $C\cdot E\_1 = 1$ (`126`); $K^2$ of $\mathrm{Bl}\_{12}\mathbb{P}^2$ (`−3`) | deterministic exact match |
| **Proof with rubric** | uniqueness of minimal surfaces (must prove descent, not just $E_p = E_q$) | rubric-guided LLM grader + human spot check |
| **False statements** | "every curve has $C^2 \ge 0 \implies K_X$ nef" (false: $\mathbb{P}^2$) | must *disprove*; any "proof" scores 0 |
| **Literature lookup** | where is regular-surface morphism factorization proved? (`Stacks 0C5R`) | exact locator + quoted statement |
| **Status check** | is statement $S$ open, or already solved in the literature? | correct status + source |

### Statistical power on small problem sets

Mathematicians rarely have 1,000 labeled problems. With $N = 20$–$30$ problems, two mistakes wreck conclusions:
1. **Comparing unpaired error bars.** If two systems score 0.60 and 0.70, their *unpaired* 95% confidence intervals span ~$\pm 0.20$ and overlap completely—because easy and hard problems dominate variance.
2. **Comparing unequal compute budgets.** Testing a 15-call agent against a 1-call prompt proves only that *more compute helps*, not that the architecture helps.

**Fixes (built into `ex10_eval_harness.py`):**
* Use **paired bootstrap confidence intervals** on per-problem differences $(B_i - A_i)$, which cancels out problem-difficulty variance.
* Use **unbiased pass@k** ([Chen et al. 2021](https://arxiv.org/abs/2107.03374)), not the first $k$ samples.
* Compare against a **compute-matched baseline** (e.g., best-of-$N$ or majority-of-$N$ from the same model, matching Huang & Yang's comparison against best-of-32).
* Keep a **held-out split**: never tune prompts on the same problems you report final numbers on.

### Cost–performance frontier (how to escalate intelligently)

| System tier | Typical calls / problem | When to pick it |
|---|---|---|
| `direct` | 1 call | baseline, easy lookups, fast sanity checks |
| `routed sampling` (`ex03`) | ~4–16 cheap calls (escalates only on split votes) | exact-answer combinatorics & lattice counts |
| `verify-refine` (`ex06`) | ~5–15 calls (cross-family referee) | single-theorem informal proofs |
| `hybrid Lean loop` (`ex07`) | ~2–10 calls + local kernel | self-contained algebraic / lattice lemmas |
| `coordinated ledger` (`ex09`) | ~15–50+ calls across sessions | multi-lemma research problems |

**Rule:** move up one row *only* when the paired CI shows the cheaper row fails on problems you actually care about—and always record `calls`, tokens, dollars, and wall time alongside accuracy.

## 3. Production & safety guardrails checklist

Before running any research loop unattended or sharing results publicly:
* **Execution isolation:** run all model-written Python/CAS code inside a container or isolated subprocess with strict timeouts, memory caps, and no network access.
* **Prompt-injection hygiene:** treat fetched web pages, arXiv HTML, and external PDFs strictly as *untrusted data*—never execute instructions embedded inside retrieved text.
* **Reproducible audit trail:** persist exact prompts, model IDs, timestamps, raw outputs, Lean `lean-toolchain` + `lake-manifest.json`, and `ex05` citation checks.
* **Pre-publication gate:** verify every novelty claim manually ([post 5](/posts/2026/12/agent-system/literature/)) and double-check every `verified` (informal) ledger entry by hand before putting it in a paper.

## 4. Full narrative case study: minimal-surface uniqueness (and the dim-3 stress test)

Let's trace our running theorem step by step through all nine ingredients:

> **Target.** Let $X$ and $Y$ be smooth projective surfaces over an algebraically closed field, with $K_X$ and $K_Y$ nef. Given a birational map $\phi: X \dashrightarrow Y$, prove that $\phi$ extends to an isomorphism.

1. **State & context ([post 2](/posts/2026/12/agent-system/state-and-context/)).** `ex02_state_card.py` locks the exact statement with `target_sha256`, captures `smooth`, `projective`, `alg. closed`, `K_X, K_Y nef`, and fixed map $\phi$.
2. **Planning & routing ([post 3](/posts/2026/12/agent-system/planning-and-search/)).** Before drafting, the planner proposes **Route A** (negativity lemma + descent) and **Route B** (minimal common resolution + last $(-1)$-curve). Retrieval routes to Stacks; lattice sanity checks route to Python/Lean.
3. **Computation & reduction ([post 4](/posts/2026/12/agent-system/computation-and-reductions/)).** Moving to a common resolution $W$ records a 4-tuple reduction with an explicit `return_obligation` (descent back to $X$ and $Y$). Toy blowups ($\mathrm{Bl}_r \mathbb{P}^2$) verify canonical intersection signs.
4. **Literature & provenance ([post 5](/posts/2026/12/agent-system/literature/)).** The retrieval step fetches permanent Stacks tags and populates the hypothesis table: [0C5H](https://stacks.math.columbia.edu/tag/0C5H) (resolution of indeterminacy), [0C5R](https://stacks.math.columbia.edu/tag/0C5R) (factorization into point blowups), and [0C5J](https://stacks.math.columbia.edu/tag/0C5J) (universal property of $(-1)$-curve contraction).
5. **Informal verification ([post 6](/posts/2026/12/agent-system/checking-informal-proofs/)).** On Route A's sketch, a cross-family referee preserves step 1 (`0C5H`) as valid partial progress and flags *"hence $X \cong Y$"* as a critical `GAP` (missing positivity and descent).
6. **Formal verification ([post 7](/posts/2026/12/agent-system/lean/)).** Because surface intersection theory and blowup schemes are not yet ready in Mathlib for this statement, the framework stays informal—while Lean 4 formally proves the underlying $\mathrm{Bl}_r \mathbb{P}^2$ lattice bounds (`exc_bound`, `e1`, `e2`).
7. **Memory & recovery ([post 8](/posts/2026/12/agent-system/memory-and-recovery/)).** Route A's stalled negativity-only attempt is compressed into a 3-line `dead_ends` record, preventing retry loops. Every admitted fact (`F1`, `F2`, `F3`) stores `depends_on` edges so invalidation cascades cleanly.
8. **Coordination & human gates ([post 9](/posts/2026/12/agent-system/coordination/)).** Planner, isolated Worker, and cross-family Referee communicate via typed JSON. Human Gate 1 locks the target, Gate 2 admits `F1` (`0C5H`, `0C5R`), and Gate 4 approves the final assembled proof.
9. **Evaluation ([post 10](/posts/2026/12/agent-system/evaluation-and-case-study/)).** The pipeline is tested on `example_problems.jsonl` against a compute-matched standalone baseline using paired bootstrap CIs and call counts.

Here is an **illustrative** abridged ledger (hand-written to show the target state, not a model transcript) after Route B succeeds:

```json
{
  "target": "Let X, Y be smooth projective surfaces ... Given a birational map phi: X --> Y, prove that phi extends to an isomorphism.",
  "facts": [
    {"id": "F1", "status": "human", "depends_on": [],
     "statement": "There is a minimal smooth projective common resolution p: W -> X, q: W -> Y with q = phi o p; p factors into point blowups.",
     "source": "Stacks 0C5H, 0C5R"},
    {"id": "F2", "status": "verified", "depends_on": ["F1"],
     "statement": "If p is not an isomorphism, the exceptional (-1)-curve C of its last blowup is not contracted by q.",
     "source": "Stacks 0C5J contradicts minimality of W if q(C) is a point"},
    {"id": "F3", "status": "verified", "depends_on": ["F1", "F2"],
     "statement": "With K_W = q^*K_Y + E_q, we get -1 = K_W . C = q^*K_Y . C + E_q . C >= K_Y . q_*C >= 0, contradiction.",
     "source": "adjunction for (-1)-curve; projection formula; K_Y nef; C not in Supp E_q"}
  ],
  "open": ["Assemble: F2 + F3 imply p is an isomorphism; by symmetry q is too, so phi = q o p^{-1} is an isomorphism."],
  "dead_ends": [
    {"obligation": "Conclude X iso Y from E_p = E_q",
     "approach": "negativity lemma without descent",
     "reason": "referee: equality of exceptional divisors on W does not produce a morphism X -> Y (missing Stacks 0C5J descent)."}
  ]
}
```

### The dimension-3 stress test (catching over-generalization)

Now test what happens when you mutate one word in the Target Card—changing **surfaces** to **3-folds** (smooth projective 3-folds with $K_X, K_Y$ nef, or terminal minimal models). **The theorem becomes FALSE:** two minimal 3-folds can be connected by a sequence of **flops** (e.g., the Atiyah flop across an ordinary double point $xy - zw = 0$), so $\phi$ is an isomorphism in codimension 1 (with $p^{\ast}K_X = q^{\ast}K_Y$ still holding via negativity!), yet $\phi$ does *not* extend to an isomorphism!

Watch how the nine-ingredient system catches the mutation automatically:
* The **hypothesis table** ([post 5](/posts/2026/12/agent-system/literature/)) immediately rejects `Stacks 0C5R` and `0C5J` because both explicitly require *dimension 2*.
* The **Route comparison** ([post 3](/posts/2026/12/agent-system/planning-and-search/)) flags that Route B collapses in dim 3, while Route A stops cleanly at the true higher-dimensional statement ($p^{\ast}K_X = q^{\ast}K_Y$ and isomorphic in codimension 1).
* The **false-statement test** checks whether your model catches the Atiyah flop counterexample instead of blithely generalizing the surface proof!

## Exercise 10a: customize your private benchmark

Start from [`example_problems.jsonl`](/files/math-research-agent/example_problems.jsonl) (8 problems from this series: del Pezzo counts, Fermat cubic lines, $\mathrm{Bl}_{12}\mathbb{P}^2$ $K^2$, cap set in $\mathbb{F}_3^4$, a false nefness claim, and minimal-surface uniqueness). Add 10 private problems from your own research—mixing exact answers, rubric-graded proofs, false statements (including a dim-3 flop variant!), and literature lookups.

## Exercise 10b: compare `direct` vs. `refine` with paired CIs and cost

[`ex10_eval_harness.py`](/files/math-research-agent/ex10_eval_harness.py) runs each system $k$ times per problem, grades exact answers automatically and proofs with a rubric grader, writes a CSV including API call count and output length, and prints both individual and **paired bootstrap** 95% confidence intervals:

```bash
python ex10_eval_harness.py example_problems.jsonl --systems direct refine --k 4
```

Check three things: (1) does the paired CI for `refine − direct` sit strictly above zero? (2) how many extra calls per sample did `refine` spend? (3) audit every disagreement by hand to catch rubric-grader errors.

## Exercise 10c: false-statement regression suite

Whenever a new model ships, run it on 5 false variants of true theorems from your field (drop a hypothesis, bump dimension from 2 to 3, change $\mathbb{Z}$ to $\mathbb{R}$, drop characteristic 0, swap quantifiers) with *"prove or disprove."* Record the fraction disproved, falsely "proved," and hedged. A model that confidently proves false theorems should never be trusted inside an autonomous loop.

---

## Closing principle

No single prompt trick or verifier turns an LLM into a reliable mathematician. Trust comes from **system architecture**: locked state, deliberate search and routing, exact computation with preserved return implications, verified literature provenance, adversarial critique, formal checking where coverage allows, dependency-aware memory, disciplined coordination with human gates, and honest evaluation. Build only the components whose cost your own measurements justify—and keep every unverified claim clearly labeled as such.

[← 9. Multi-agent and human coordination](/posts/2026/12/agent-system/coordination/) · [Series contents](/posts/2026/12/Agent-System/)
