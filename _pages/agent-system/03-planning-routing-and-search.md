---
title: "3. Planning, Routing, and Search"
permalink: /posts/2026/12/agent-system/planning-and-search/
redirect_from:
  - /posts/2026/12/agent-system/generate-verify-refine/
  - /posts/2026/12/agent-system/evolutionary-search/
  - /posts/2026/08/agent-system/plan-and-execute/
  - /posts/2026/08/agent-system/exploration-and-discovery/
  - /posts/2026/08/agent-system/parallelization/
  - /posts/2026/08/agent-system/router/
  - /posts/2026/08/agent-system/prompt-chaining/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Once the target and state are explicit, the next design question is **control flow**: how do you break the problem into steps, pick which model or tool handles each step, and search over candidate proofs or constructions without wasting your compute budget?

## 1. Decomposition and comparing proof routes

**Least-to-Most Prompting.** Zhou et al. ([*ICLR* 2023](https://arxiv.org/abs/2205.10625)) separated *decomposition* (listing simpler subproblems) from *sequential solving* (passing earlier answers into later subproblems). On the SCAN length-generalization benchmark, GPT-3 `code-davinci-002` jumped from **16%** with chain-of-thought to **≥99%** with least-to-most prompting using 14 exemplars.

In research, decomposition is also **route selection**: different plans yield very different obligations. For minimal-surface uniqueness:

* **Route A (negativity + descent):** take any common resolution W, prove E_p = E_q via two signed negativity applications, deduce equal contracted curves, then descend via point blowups and [Stacks 0C5J](https://stacks.math.columbia.edu/tag/0C5J).
* **Route B (minimal common resolution + (−1)-curve):** choose W *minimal* among common resolutions. If p is not an isomorphism, its last blowup gives a (−1)-curve C. By 0C5J, q cannot contract C (contradicting minimality), so q(C) is a curve, giving −1 = K_W · C = q*K_Y · C + E_q · C ≥ 0—contradiction.

Route B skips the negativity lemma completely. A good planner generates **2–3 distinct strategies** before committing to one, rather than linearly expanding the first sketch it produces.

## 2. Control flow patterns and cost-aware routing

Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) catalogs the small set of workflows that cover most needs:

* **Prompt chaining:** fixed sequence of steps (extract target → retrieve theorems → draft proof → referee), with schema checks between stages.
* **Routing:** inspect an obligation's type and difficulty, then dispatch it to the right tool (SymPy for lattice arithmetic, Lean for a finite identity, cheap model for formatting, strong reasoning model for a hard lemma).
* **Parallelization:** run independent strategies or samples simultaneously (sectioning across sub-lemmas, or voting across candidates).

**Learned routing.** Ong et al., [RouteLLM](https://arxiv.org/abs/2406.18665) (*ICLR* 2025), trained lightweight routers to decide whether a prompt needs a strong model or a cheap one. It cut serving costs by **>2×** without losing quality—on MT Bench reaching **95% of GPT-4's score** using only **13.4% GPT-4 calls** (up to **75%** cost reduction vs. random routing). A simple math analogue is *agreement-based escalation*: draw cheap samples first and escalate to your strongest reasoning model only when they disagree (Exercise 3b).

## 3. Repeated sampling and test-time compute

A single call draws one sample from the model's distribution. Two metrics matter: **pass@1** (probability one sample succeeds) and **coverage / pass@k** (probability *at least one* of k samples succeeds). Using the unbiased estimator from Chen et al. ([arXiv:2107.03374](https://arxiv.org/abs/2107.03374)) for c correct out of n ≥ k samples:

$$
\text{pass@}k = 1 - \binom{n-c}{k}\Big/\binom{n}{k}.
$$

* **Self-consistency.** Wang et al. ([*ICLR* 2023](https://arxiv.org/abs/2203.11171)) sampled multiple [chain-of-thought](https://arxiv.org/abs/2201.11903) traces and took the majority final answer, gaining **+17.9 points** on GSM8K, **+12.2** on AQuA, and **+11.0** on SVAMP.
* **Coverage scales, voting plateaus.** Brown et al., [*Large Language Monkeys*](https://arxiv.org/abs/2407.21787) (2024), showed coverage scales log-linearly over 4 orders of magnitude of samples (DeepSeek-Coder-V2-Instruct on SWE-bench Lite rose from **15.9%** at 1 sample to **56%** at 250, beating the 43% single-sample SOTA). Crucially, *majority voting and weak reward models plateau* beyond a few hundred samples—the right answer is in the distribution, but picking it needs a stronger checker.
* **Adaptive test-time compute.** Snell et al. ([arXiv:2408.03314](https://arxiv.org/abs/2408.03314), 2024) showed that allocating search vs. revision per prompt is **>4× more efficient** than plain best-of-N and, FLOPs-matched, beats a **14× larger model** on problems where the smaller model has non-trivial success.

## 4. Tree search over intermediate states

When a problem branches into intermediate steps with partial feedback, linear sampling wastes effort regenerating shared prefixes.

* **Tree of Thoughts (ToT).** Yao et al. ([*NeurIPS* 2023](https://arxiv.org/abs/2305.10601)) explored branching partial states with BFS/DFS and self-evaluation, raising GPT-4 on Game of 24 from **4%** (CoT) to **74%**.
* **Language Agent Tree Search (LATS).** Zhou et al. ([*ICML* 2024](https://arxiv.org/abs/2310.04406)) unified Monte Carlo tree search with tool execution and reflection, reaching **92.7% pass@1** on HumanEval with GPT-4.

In mathematics, tree search pays off when you have a **dense intermediate signal**—a Lean tactic state, a partial symbolic simplification, or a graded sub-lemma—so dead branches can be pruned early.

## 5. Evolutionary program search for constructions

When the goal is a *construction* (a large cap set, a dense packing, a fast algorithm, a special configuration of curves), search over **programs that generate objects** rather than over raw objects:

* **FunSearch.** Romera-Paredes et al. ([*Nature* 625, 2023](https://doi.org/10.1038/s41586-023-06924-6); [code](https://github.com/google-deepmind/funsearch)) pairs a fixed skeleton with an LLM that mutates a scoring function (`priority(v)`). The default public config uses **10 islands**, **2 best-shot programs per prompt**, and periodic resets of the weakest islands. It produced a cap set of size **512** in 𝔽₃⁸ (previous best: 496) and improved online bin-packing heuristics.
* **AlphaEvolve.** Novikov et al. ([arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) evolved whole codebases with diff-based edits: **48** scalar multiplications for 4×4 complex matrix multiplication (first gain over Strassen in 56 years), kissing number **593** in dimension 11, and across 50+ open problems matching SOTA in **~75%** and improving in **~20%**. Georgiev, Gómez-Serrano, Tao & Wagner ([arXiv:2511.02864](https://arxiv.org/abs/2511.02864)) applied it to **67 problems**, sometimes generalizing finite constructions into all-n formulas proved with Deep Think and AlphaProof.
* **Open frameworks.** [OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) (`pip install openevolve`) implements MAP-Elites + islands over any OpenAI-compatible endpoint. [ShinkaEvolve](https://arxiv.org/abs/2509.19349) adds novelty rejection sampling and bandit model selection, reporting SOTA circle packing in **150 samples**.

Geometric constructions with cheap exact evaluators:

| Construction | Score | Exact check |
|---|---|---|
| plane curves of degree d with many nodes/cusps | count of prescribed singularities | Jacobian ideal over ℚ or 𝔽_p |
| degree-d surfaces in ℙ³ with many nodes | number of nodes | singular locus computation |
| line / conic arrangements | incidences or combinatorial invariant | exact linear algebra |
| lattice polytopes (toric geometry) | volume, lattice points, reflexivity | integer arithmetic |
| orthogonal families in Pic(Blᵣℙ²) | family size | exact intersection matrix |

## Exercise 3a: compare routes & test self-consistency (chat)

First ask a chat model for **3 distinct proof routes** for the minimal-surface uniqueness theorem before writing any proof, and score which route minimizes imported machinery.

Second, open five *fresh* chats and paste:

```text
Let X be the blowup of P^2 at 8 points in general position, with exceptional curves
E_1, ..., E_8. How many (-1)-curves C on X satisfy C . E_1 = 1? Reason carefully,
then give the final answer on its own line.
```

The exact answer is **126** (out of 240 (−1)-curves on this degree-1 del Pezzo surface; plausible wrong answers include 56 for C·E₁ = 0 and 240). Check whether the majority vote is right—and whether any wrong answer repeats across fresh chats.

## Exercise 3b: sampling, pass@k, and agreement-based routing

[`ex03_sample_and_route.py`](/files/math-research-agent/ex03_sample_and_route.py) computes the exact answer (126) by enumerating classes C = aH − ΣbᵢEᵢ with C² = K·C = −1 (Cauchy–Schwarz bounds a), reports the histogram and pass@1/4/8/16, and optionally routes low-agreement prompts to a stronger model:

```bash
python ex03_sample_and_route.py --n 16
python ex03_sample_and_route.py --n 8 --route --threshold 0.75 \
  --cheap-provider google --cheap-model gemini-4-hydrogen \
  --strong-provider anthropic --strong-model claude-opus-5-5
```

## Exercise 3c: a tiny FunSearch for cap sets

[`ex03_mini_evolve.py`](/files/math-research-agent/ex03_mini_evolve.py) keeps FunSearch's core (skeleton, top-2 best-shot prompting, subprocess evaluator with independent cap-set verification). A constant priority yields sizes **8, 16, 32, 64** for n = 3, 4, 5, 6; true maxima are **9, 20, 45, 112**.

```bash
python ex03_mini_evolve.py --n 5 --iterations 30
```

Watch how quickly evolution beats 32, read the discovered `priority(v, n)` code for mathematical structure, and compare against 30 pure resampling iterations with no previous programs in the prompt.

---

[← 2. State and context](/posts/2026/12/agent-system/state-and-context/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [4. Computation and representation change →](/posts/2026/12/agent-system/computation-and-reductions/)
