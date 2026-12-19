---
title: "10. Evaluation, Cost, and an End-to-End Birational Case Study"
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

Every claim that an architecture "works" is an implicit comparison—usually against an unfair baseline. This final post covers honest evaluation, cost and safety guardrails, and then walks all **nine ingredients** from posts 1–9 through one complete birational-geometry case study.

## 1. Why public benchmarks mislead

* **Saturation.** MATH (>94%), [miniF2F](https://arxiv.org/abs/2109.00110) (99.2% by [Hilbert](https://arxiv.org/abs/2509.22819)), the Lean track of [PutnamBench](https://trishullab.github.io/PutnamBench/leaderboard.html) (multiple 672/672 claims), and [FrontierMath](https://epoch.ai/frontiermath) Tiers 1–3 (>90% by late 2026) no longer discriminate well on many research tasks.
* **Benchmark bugs.** Epoch AI's June 2026 update to FrontierMath fixed errors in **42%** of its problems. Always treat answer keys as fallible too.
* **Contamination.** Rewriting GSM8K as [GSM1k](https://arxiv.org/abs/2405.00332) dropped accuracy by up to **8 points** in several model families. [MathArena](https://arxiv.org/abs/2505.23281) evaluates on competitions immediately after release; for research, your strongest uncontaminated set is **private problems you wrote yourself**.
* **Answer-only blindness.** [*Proof or Bluff*](https://arxiv.org/abs/2503.21934) and [IneqMath](https://arxiv.org/abs/2506.07927) proved that correct final answers mask broken arguments.

## 2. Private evaluations, honest baselines, and guardrails

Build a private set of 20–50 problems mixing five types:

| Type | Example | Grading |
|---|---|---|
| **Exact computation** | (−1)-curves on Bl₈ℙ² with C·E₁ = 1 (`126`); K² of Bl₁₂ℙ² (`−3`) | exact match |
| **Proof with rubric** | uniqueness of minimal surfaces (must contain descent step) | rubric LLM grader + human spot check |
| **False statements** | "every curve has C² ≥ 0 ⇒ K nef" (false: ℙ²) | must *disprove*; any "proof" gets 0 |
| **Literature lookup** | where is regular-surface morphism factorization proved? (Stacks 0C5R) | locator + exact statement |
| **Status check** | is X known or open? | status + prior source |

**Rules for fair comparisons:**

1. **Compute-matched baselines.** Never compare a 20-call pipeline against 1 call. Compare against best-of-20 or majority-of-20 from the *same* base model (as Huang & Yang did against best-of-32).
2. **Unbiased pass@k** ([Chen et al. 2021](https://arxiv.org/abs/2107.03374)) rather than taking the first k samples.
3. **Paired bootstrap confidence intervals.** Resample problems with replacement and bootstrap the *difference* `(system B − system A)` per problem. With 20–30 problems, differences of 2–3 items are noise.
4. **Report cost alongside accuracy.** Track calls, tokens, dollars, and wall time per problem. Use agreement-based routing ([post 3](/posts/2026/12/agent-system/planning-and-search/); RouteLLM) to save budget on routine steps.
5. **Production guardrails.** Run model-written code inside containers or isolated subprocesses with hard timeouts; log prompts, model IDs, dates, and raw replies; never auto-publish unreviewed novelty claims; keep a held-out split so prompt tuning does not overfit your eval set.

## 3. End-to-end case study: all nine ingredients on minimal-surface uniqueness

Here is how the complete system handles our running theorem from start to finish:

> **Target.** Let X and Y be smooth projective surfaces over an algebraically closed field of characteristic zero, with K_X and K_Y nef. Given a birational map φ: X ⇢ Y, prove that φ extends to an isomorphism.

| # | Ingredient (post) | Concrete action on this problem |
|---|---|---|
| 1 | **State & context** ([2](/posts/2026/12/agent-system/state-and-context/)) | Locks exact `target` with SHA-256 fingerprint, records `smooth projective`, `alg. closed`, `char 0`, `K_X, K_Y nef`, and fixed map `φ`. Splits vague sketch into typed obligations (`retrieve`, `prove`, `descend`). |
| 2 | **Planning & routing** ([3](/posts/2026/12/agent-system/planning-and-search/)) | Generates two routes: **Route A** (negativity lemma + descent) and **Route B** (minimal common resolution W + last (−1)-curve C). Routes retrieval to web/Stacks, lattice checks to Python/Lean, hard lemmas to the strongest model. |
| 3 | **Computation & reduction** ([4](/posts/2026/12/agent-system/computation-and-reductions/)) | Records reduction `(target, reduced_target, forward_map, return_obligation)` when passing to W. Uses exact checks on toy blowups (Blᵣℙ², r = 1…9) to sanity-check K_W · C and E_p coefficients. |
| 4 | **Literature & provenance** ([5](/posts/2026/12/agent-system/literature/)) | Builds verified hypothesis table with stable locators: [Stacks 0C5H](https://stacks.math.columbia.edu/tag/0C5H) (resolution of indeterminacy), [0C5R](https://stacks.math.columbia.edu/tag/0C5R) (factorization into point blowups), [0C5J](https://stacks.math.columbia.edu/tag/0C5J) (universal property of (−1)-curve contraction). Verifies hypotheses hold for smooth projective surfaces. |
| 5 | **Informal verification** ([6](/posts/2026/12/agent-system/checking-informal-proofs/)) | Cross-family referee reviews Route A's sketch, preserves steps 1 and 4 (conditional), and flags **"hence X ≅ Y"** as a critical `GAP`—forcing a bounded `descend` obligation instead of waving it away. |
| 6 | **Formal verification** ([7](/posts/2026/12/agent-system/lean/)) | Keeps the geometric scheme framing informal (outside current Mathlib coverage), while formally checking supporting lattice inequalities on Blᵣℙ² (`exc_bound`, `e1`, `e2` in Lean 4). |
| 7 | **Memory & recovery** ([8](/posts/2026/12/agent-system/memory-and-recovery/)) | Stores Route A's stalled negativity-only attempt in `dead_ends` with its reason so the planner stops repeating it. Tracks `depends_on` edges so invalidating any lemma automatically demotes downstream conclusions to `needs_recheck`. |
| 8 | **Coordination & human gates** ([9](/posts/2026/12/agent-system/coordination/)) | Runs isolated contexts: planner emits JSON, worker sees only trusted facts + 1 obligation, referee sees only argument + obligation. Human approves target lock, admits `F1`, and signs off on final proof. |
| 9 | **Evaluation** ([10](/posts/2026/12/agent-system/evaluation-and-case-study/)) | Tests the assembled loop against a compute-matched standalone baseline on a private set of surface theorems, false statements, and lattice counts (`example_problems.jsonl`), reporting paired bootstrap CIs and call counts. |

Below is an **illustrative** abridged ledger (hand-written to show the intended state, not a model transcript) after Route B succeeds:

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

## Exercise 10a: customize your private benchmark

Start from [`example_problems.jsonl`](/files/math-research-agent/example_problems.jsonl) (8 problems from this series: del Pezzo counts, Fermat cubic lines, Bl₁₂ℙ² K², cap set in 𝔽₃⁴, a false nefness claim, and minimal-surface uniqueness). Add 10 private problems from your own research—mixing exact answers, rubric-graded proofs, false statements, and literature checks.

## Exercise 10b: compare direct vs. refine with paired CIs and cost

[`ex10_eval_harness.py`](/files/math-research-agent/ex10_eval_harness.py) runs each system `k` times per problem, grades exact answers automatically and proofs with a rubric grader, writes a CSV including API call count and output length, and reports both individual and **paired bootstrap** 95% confidence intervals:

```bash
python ex10_eval_harness.py example_problems.jsonl --systems direct refine --k 4
```

Check three things: (1) does the paired CI for `refine − direct` stay above zero? (2) how many extra calls per sample did `refine` consume? (3) inspect every disagreement by hand to catch rubric-grader mistakes.

## Exercise 10c: false-statement regression suite

Whenever a new model releases, run it on 5 false variants of true theorems in your field (dropped hypothesis, reversed quantifier, missing integrality/smoothness) with *"prove or disprove."* Track the fraction disproved, falsely "proved", and hedged. A model that proves false theorems confidently cannot be trusted inside an autonomous loop.

---

## Closing principle

No single trick makes an LLM trustworthy for mathematical research. Reliability comes from **architecture**: explicit locked state, thoughtful search and routing, exact computation with preserved return implications, verified literature provenance, adversarial critique, formal checking where coverage allows, dependency-aware memory, disciplined coordination with human gates, and honest evaluation. Build only the components whose cost your own measurements justify—and keep every unverified claim clearly labeled as such.

[← 9. Multi-agent and human coordination](/posts/2026/12/agent-system/coordination/) · [Series contents](/posts/2026/12/Agent-System/)
