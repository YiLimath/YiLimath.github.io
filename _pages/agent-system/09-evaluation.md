---
title: "9. Evaluating Your Own System"
permalink: /posts/2026/12/agent-system/evaluation/
redirect_from:
  - /posts/2026/08/agent-system/evaluation-monitoring/
  - /posts/2026/12/Agent-System/experiments/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Every claim that a pipeline "works" is a comparison, usually an unstated one. This post covers how public benchmarks mislead, how to build a private evaluation for your own research area, and how to compare two systems honestly with the small numbers of problems a mathematician actually has.

## 1. Public benchmarks: saturated, contaminated, or answer-only

**Saturation.** MATH went from hard to above 94% in three years. [miniF2F](https://arxiv.org/abs/2109.00110) is at 99.2% ([Hilbert](https://arxiv.org/abs/2509.22819)). The Lean track of [PutnamBench](https://trishullab.github.io/PutnamBench/leaderboard.html) has several 672/672 claims. On [FrontierMath](https://epoch.ai/frontiermath), built in 2024 so that models would score under 2%, Tiers 1–3 are above 90% by late 2026. A saturated benchmark tells you nothing about the problems *you* care about.

**Benchmarks contain errors too.** Epoch AI's June 2026 revision of FrontierMath fixed errors in 42% of its problems ([Epoch AI](https://epoch.ai/frontiermath)). When you grade against an answer key, the key is also a hypothesis.

**Contamination.** Problems on the internet end up in training data. When Zhang et al. ([arXiv:2405.00332](https://arxiv.org/abs/2405.00332)) wrote GSM1k, a fresh look-alike of GSM8K, several model families lost up to 8 points; frontier models showed little sign of overfitting. [MathArena](https://arxiv.org/abs/2505.23281) avoids the issue by evaluating on competitions *after* their release dates. For research use, the strongest version of this idea is **problems that have never been online: yours.**

**Answer-only grading.** As post 1 showed, a correct number with a wrong argument is common ([Proof or Bluff](https://arxiv.org/abs/2503.21934); [IneqMath](https://arxiv.org/abs/2506.07927)). If what you need is proofs, you must grade proofs.

## 2. Build a private problem set

Twenty to fifty problems from your own area beat any public leaderboard for your purposes. Mix five kinds:

| Kind | Example (from the series) | Grading |
|---|---|---|
| **Computation with a known answer** | number of (−1)-curves C on Bl₈ℙ² with C·E₁ = 1 (126); K² of Bl₁₂ℙ² (−3) | exact match |
| **Proof with a rubric** | uniqueness of minimal models of surfaces; the rubric requires the descent step | rubric-guided LLM grader + your spot checks |
| **False statements** | "every curve has C² ≥ 0 ⇒ K nef" (false for ℙ²) | must *disprove*; any "proof" scores 0 |
| **Literature questions** | "where is the factorization of birational morphisms of regular surfaces proved?" (Stacks 0C5R; Hartshorne V §5) | correct source and statement |
| **Status questions** | "is X known?", with the answer known to you | correct status + source |

The false statements matter most. A system that proves everything you give it is worse than useless, and only false statements measure that.

**Rules.**

1. **Keep it private.** Don't paste it into public chats or post it. Assume anything online will eventually be trained on.
2. **Date every problem.** Record when you wrote it, so you can tell whether a model could have seen a solution.
3. **Write rubrics before running any model.** A rubric written after seeing outputs tends to fit those outputs.
4. **Calibrate the LLM grader** against your own grading on a subset (the method of post 3, Exercise 3b).

## 3. Compare systems honestly

**Fix the baseline.** The question is never "does my pipeline solve problems?" but "does it solve more than a strong baseline, at what cost?" The minimum baseline is the *same model, called directly, with the same compute budget*: if the pipeline makes 20 calls, give the baseline 20 samples and a majority vote or best-of-20 selection. Huang & Yang report exactly this comparison (best-of-32 vs. the pipeline), which is part of what makes their result credible.

**Use unbiased pass@k.** With n samples and c correct, estimate pass@k as 1 − C(n−c, k)/C(n, k) ([Chen et al. 2021](https://arxiv.org/abs/2107.03374)), not by taking the first k samples.

**Report uncertainty.** With 30 problems, a difference of 3 problems is noise. Bootstrap over problems (resample the problem set with replacement and recompute the metric) to get a confidence interval. When comparing two systems on the same problems, bootstrap the *difference* per problem; paired comparisons are much tighter.

**Report cost.** Include calls, tokens, dollars and wall time per problem. A pipeline that solves 10% more problems at 30× the cost may still be worth it, but say so.

**Watch for these failure signals:**

* the pipeline's gains come entirely from problems the baseline also solves with more samples;
* the referee's pass rate is near 100% (it is not checking anything);
* scores improve after you tune the prompts on the test problems (that is overfitting: keep a held-out set).

## Exercise 9a: write your problem set

Start from [`example_problems.jsonl`](/files/math-research-agent/example_problems.jsonl), which has eight problems from this series in the format below, and replace them with ten of your own: at least three with exact answers, three proofs with rubrics, two false statements and two literature questions.

```json
{"id": "dp1-e1", "statement": "Let X be the blowup of P^2 at 8 points in general position ... How many (-1)-curves C on X satisfy C . E_1 = 1?", "answer": "126"}
{"id": "false-nef", "statement": "Prove or disprove: if every irreducible curve C on a smooth projective surface X satisfies C^2 >= 0, then K_X is nef.", "rubric": "Full marks iff the solution DISPROVES the statement with a valid counterexample (e.g. X = P^2) ..."}
```

## Exercise 9b: compare the direct model with the refine loop

```bash
python ex09_eval_harness.py example_problems.jsonl --systems direct refine --k 4
```

[`ex09_eval_harness.py`](/files/math-research-agent/ex09_eval_harness.py) draws k samples per problem per system, grades answers exactly and proofs with a rubric-guided grader, writes raw results to CSV, and prints pass@1 with a 95% bootstrap interval and pass@k:

```text
system       pass@1          95% CI   pass@4
direct        ....        [...., ....]   ....
refine        ....        [...., ....]   ....
```

Then ask:

1. Do the confidence intervals overlap? With eight problems they almost certainly will. That is the point: you need more problems before drawing conclusions.
2. Is the refine loop better on proofs and false statements, or only on computations?
3. What did each system cost? The CSV records output length per sample; add token counts from your provider's dashboard.

## Exercise 9c: measure false-statement detection

Make five false variants of true statements in your area: drop a hypothesis, strengthen a conclusion, change a quantifier. Run each system on them with the instruction "prove or disprove". Report the fraction disproved, the fraction "proved", and the fraction where the system hedged. A system you rely on should disprove all five, or at least flag them. Re-run the test every time you change models.

---

## Where to go from here

You now have the components: sampling and selection (2), referees (3), computation (4), literature checks (5), Lean (6), evolutionary search (7), and a ledger-driven loop (8). With this post, you can also measure whether a combination helps. The sources in [post 1](/posts/2026/12/agent-system/state-of-the-field/) agree on the most reliable principle: **trust comes from the verifier, not the generator.** Build systems in which every claim either passed a check you understand or is labelled as unverified.

[← 8. Putting it together](/posts/2026/12/agent-system/research-agent/) · [Series contents](/posts/2026/12/Agent-System/)
