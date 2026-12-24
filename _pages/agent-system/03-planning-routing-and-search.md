---
title: "Part 3: Planning, Routing, and Search"
last_updated: 2026-12-24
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

Once the target and state are explicit, the next design question is **control flow**: how do you break a problem into steps, choose which model or tool handles each step, and allocate search compute across candidate proofs or constructions without burning your budget?

![Four planning, routing, and search topologies](/images/agent-system/03-search-and-routing-patterns.svg)

*Figure 3: Four control-flow topologies. Match the pattern to the feedback available: confidence-based routing saves cost on easy items, repeated sampling exploits coverage (pass@k), tree search prunes partial states, and evolutionary search optimizes programs against an exact evaluator.*

## 1. Decomposition and comparing proof routes

**Least-to-Most Prompting.** Zhou et al. ([*ICLR* 2023](https://arxiv.org/abs/2205.10625)) separated *decomposition* (listing simpler subproblems) from *sequential solving* (feeding earlier solutions into later subproblems). On the SCAN length-generalization split, GPT-3 `code-davinci-002` jumped from **16%** with chain-of-thought to **$\ge 99\%$** with least-to-most prompting using 14 exemplars—comparable to specialized neuro-symbolic models trained on more than 15,000 examples.

In research mathematics, decomposition is rarely linear; the real leverage lies in **route selection**. Before committing tokens to drafting a proof, ask the planner for 2–3 distinct routes and compare them explicitly. For uniqueness of minimal surfaces:

| Dimension | Route A: Negativity + descent | Route B: Minimal common resolution + $(-1)$-curve |
|---|---|---|
| **Core idea** | Any common resolution $W$; compare $K_W = p^{\ast}K_X + E_p = q^{\ast}K_Y + E_q$; get $E_p = E_q$; show equal contracted curves; descend | Choose $W$ *minimal*; take last $(-1)$-curve $C$ of $p$; show $q(C)$ is a curve via `0C5J`; contradict $-1 = K_W \cdot C \ge 0$ |
| **Imported theorems** | `0C5H`, `0C5R`, blowup formula, **negativity lemma** (twice), `0C5J`, inverse identity | `0C5H`, `0C5R`, `0C5J`, adjunction ($K_W \cdot C = -1$), projection formula |
| **LLM failure risk** | High: models routinely stop at $E_p = E_q$ and skip positivity & descent, or flip signs in negativity | Lower: shorter chain, direct contradiction from $K_W \cdot C = -1$ |
| **Length & modularity** | 5 linked lemmas | 3 short lemmas (`F1`, `F2`, `F3`) |
| **Generalizes to dim $\ge 3$?** | Partially (gives $p^{\ast}K_X = q^{\ast}K_Y$ and crepant birational equivalence, *not* isomorphism!) | No (requires smooth surface point-blowup factorization) |

Route B is faster and cleaner for surfaces; Route A explains *what survives* in higher dimensions (two minimal models are isomorphic in codimension 1 and have the same canonical pullback, even when flops prevent an isomorphism). A good planner keeps both options visible instead of blindly elaborating the first sketch it writes.

## 2. Control-flow patterns and cost-aware routing

Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) catalogs three simple workflows that cover most mathematical pipelines before any autonomous loop is needed:

* **Prompt chaining:** a fixed sequence of steps (extract target $\to$ retrieve theorems $\to$ draft proof $\to$ referee), with deterministic schema validation between stages.
* **Routing:** inspect each obligation's type and difficulty, then dispatch it to the right specialist (SymPy for lattice arithmetic, Lean for an inequality, a fast model for citation extraction, the strongest reasoning model for a hard lemma).
* **Parallelization:** run independent work concurrently—either *sectioning* (independent sub-lemmas or database queries) or *voting* (multiple independent attempts at the same problem).

**Learned routing.** Ong et al., [RouteLLM](https://arxiv.org/abs/2406.18665) (*ICLR* 2025), trained preference-based routers to send easy queries to a weak model and hard queries to a strong one. Serving costs dropped by **>2×** without losing quality; on MT Bench, Matrix Factorization routing achieved **95% of GPT-4's score** (8.8 vs. 9.3) using only **13.4%** GPT-4 calls—cutting costs by up to **75%** compared to random routing.

In math, a zero-training version works remarkably well: **agreement-based escalation** (`ex03_sample_and_route.py`). Draw $n$ cheap samples first; accept when majority agreement $\ge \tau$ (e.g. 0.75), and escalate to your strongest reasoning model only on split votes.

## 3. Repeated sampling and test-time compute

A single call draws one sample from the model's distribution. Two numbers distinguish *finding* an answer from *knowing* you found it:

* **pass@1 (selected accuracy)** — probability a single sample (or the single sample chosen by your verifier/voter) is correct.
* **oracle coverage (pass@k)** — probability *at least one* of $k$ independent samples is correct, assuming an exact oracle picks it. Never confuse generator coverage (`pass@k`) with end-to-end verified solve rate.

Given $n \ge k$ samples with $c$ correct, the unbiased estimator (Chen et al., [arXiv:2107.03374](https://arxiv.org/abs/2107.03374)) is

$$
\text{pass@}k = 1 - \binom{n-c}{k}\Big/\binom{n}{k}.
$$

Three empirical facts govern how to spend inference compute:

* **Self-consistency.** Wang et al. ([*ICLR* 2023](https://arxiv.org/abs/2203.11171)) sampled multiple [chain-of-thought](https://arxiv.org/abs/2201.11903) traces and took the majority answer, improving GSM8K by **+17.9%**, AQuA by **+12.2%**, SVAMP by **+11.0%**, StrategyQA by **+6.4%**, and ARC-challenge by **+3.9%**.
* **Coverage grows; voting plateaus.** Brown et al., [*Large Language Monkeys*](https://arxiv.org/abs/2407.21787) (2024), measured coverage across **4 orders of magnitude** of sample counts and found roughly log-linear scaling. On SWE-bench Lite, DeepSeek-Coder-V2-Instruct climbed from **15.9%** (1 sample) to **56%** (250 samples), surpassing the 43% single-sample SOTA. Yet *majority voting and weak reward models plateau* after a few hundred samples—systematic misconceptions attract more votes than subtle correct paths.
* **Adaptive allocation beats blind sampling.** Snell et al. ([arXiv:2408.03314](https://arxiv.org/abs/2408.03314), 2024) showed that choosing between *sequential revision* and *parallel search against a verifier* per prompt is **>4× more efficient** than best-of-$N$. In a FLOPs-matched comparison, a smaller model with optimal test-time compute beat a **14× larger model** on problems where the smaller model already had non-trivial success. (On impossible problems where pass@1000 is zero, extra sampling just wastes compute.)

## 4. Tree search over intermediate states

Linear sampling regenerates shared prefixes over and over. When intermediate states carry useful signal, search trees save work:

* **Tree of Thoughts (ToT).** Yao et al. ([*NeurIPS* 2023](https://arxiv.org/abs/2305.10601)) branched over partial thought steps with BFS/DFS and model-based evaluation, lifting GPT-4 on Game of 24 from **4%** (CoT) to **74%**.
* **Language Agent Tree Search (LATS).** Zhou et al. ([*ICML* 2024](https://arxiv.org/abs/2310.04406)) unified Monte Carlo tree search with environment feedback and reflection, hitting **92.7% pass@1** on HumanEval with GPT-4 and **75.9** on WebShop with GPT-3.5.

In mathematics, tree search is strongest when the *environment* scores each node—a Lean tactic state, an exact degree bound, or a symbolic residue—rather than asking an ungrounded LLM to guess which branch looks "promising."

## 5. Evolutionary program search for constructions

When a research question asks for an extremal object or explicit construction, do not ask the LLM to output the object point by point. **Evolve a short program that constructs it**, scored by an exact evaluator:

* **Why programs beat raw objects.** A 15-line scoring function can generate a cap set of 512 vectors in $\mathbb{F}_3^8$ and often generalizes cleanly to higher dimensions. Mathematicians can also *read* the symmetry or weight condition directly out of the code.
* **FunSearch.** Romera-Paredes et al. ([*Nature* 625, 2024](https://doi.org/10.1038/s41586-023-06924-6); online Dec 2023; [code](https://github.com/google-deepmind/funsearch)) runs a fixed greedy skeleton against an LLM-evolved `priority(v)`. Its public config defaults to **10 islands**, **2 best-shot programs per prompt**, **15 samplers / 140 evaluators**, and resetting the weakest islands every 4 hours to preserve diversity. It discovered a cap set of size **512** in $\mathbb{F}_3^8$ (previous best: 496), raised the cap-set capacity bound from 2.2180 to 2.2202, and beat first-fit/best-fit bin-packing heuristics.
* **AlphaEvolve.** Novikov et al. ([arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) generalized to whole codebases with diff-based edits: **48** scalar multiplications for $4\times 4$ complex matrix multiplication (first improvement over Strassen in this setting in 56 years), kissing number **593** in dimension 11 (up from 592), and on 50+ open problems matching SOTA in **~75%** and improving in **~20%**. Georgiev, Gómez-Serrano, Tao & Wagner ([arXiv:2511.02864](https://arxiv.org/abs/2511.02864)) applied it to **67 problems** across analysis, combinatorics, geometry, and number theory, turning several finite discoveries into all-$n$ formulas proved with Deep Think and AlphaProof.
* **Open tools.** [OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) (`pip install openevolve`) implements MAP-Elites + islands over any OpenAI-compatible API. [ShinkaEvolve](https://arxiv.org/abs/2509.19349) adds novelty rejection sampling and bandit LLM selection, hitting SOTA circle packing in **150 samples**.

**Anti-reward-hacking rules for evaluators.** Search will exploit any shortcut you leave open: always validate feasibility *independently* of the generated code (e.g., `is_cap(cap, n)` in `ex03_mini_evolve.py`), run in a subprocess with a timeout, use exact arithmetic whenever constraints are sharp, and test a deliberately broken candidate before starting a long run.

Geometric constructions suited to evolutionary search:

| Construction | Score to maximize/minimize | Exact check |
|---|---|---|
| plane curves of degree $d$ with many nodes/cusps | count of prescribed singularities | Jacobian ideal over $\mathbb{Q}$ or $\mathbb{F}_p$ |
| degree-$d$ surfaces in $\mathbb{P}^3$ with many nodes | number of nodes | singular locus computation |
| line / conic arrangements | incidences or combinatorial invariant | exact linear algebra |
| lattice polytopes (toric geometry) | volume, lattice points, reflexivity | integer arithmetic |
| disjoint/orthogonal families in $\mathrm{Pic}(\mathrm{Bl}_r \mathbb{P}^2)$ | family size | exact intersection matrix |

## 6. Worked derivation: counting $(-1)$-curves on $\mathrm{Bl}_8 \mathbb{P}^2$

Let $X = \mathrm{Bl}\_8 \mathbb{P}^2$ be the blowup of $\mathbb{P}^2$ at 8 points in general position (a del Pezzo surface of degree $K\_X^2 = 1$), with basis $H, E\_1, \dots, E\_8$, $H^2 = 1$, $E\_i^2 = -1$, and $K\_X = -3H + \sum\_{i=1}^8 E\_i$. Write $C = aH - \sum\_{i=1}^8 b\_i E\_i$. A $(-1)$-curve satisfies $C^2 = -1$ and $K\_X \cdot C = -1$:

$$
a^2 - \sum_{i=1}^8 b_i^2 = -1, \qquad -3a + \sum_{i=1}^8 b_i = -1.
$$

Thus $\sum b_i = 3a - 1$ and $\sum b_i^2 = a^2 + 1$. By Cauchy–Schwarz, $(\sum_{i=1}^8 b_i)^2 \le 8 \sum_{i=1}^8 b_i^2$, so

$$
(3a - 1)^2 \le 8(a^2 + 1) \iff a^2 - 6a - 7 \le 0 \iff (a - 7)(a + 1) \le 0.
$$

Hence $a \le 7$. At $a = 7$, equality holds in Cauchy–Schwarz, forcing $b_1 = \dots = b_8 = \frac{20}{8} = \frac{5}{2} \notin \mathbb{Z}$! Therefore $0 \le a \le 6$. Exact enumeration gives **240** $(-1)$-curves in total, with exact degree breakdown:

| Degree $a$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | Total |
|---|---|---|---|---|---|---|---|---|
| All $(-1)$-curves | $8$ | $28$ | $56$ | $56$ | $56$ | $28$ | $8$ | **240** |
| Those with $C \cdot E_1 = b_1 = 1$ | $0$ | $7$ | $35$ | $42$ | $35$ | $7$ | $0$ | **126** |

And the intersection distribution with $E_1$ is completely symmetric around $b_1 = 1$ (reflecting the Bertini involution, which acts on the $E_8$ root system): $b_1 = -1$ ($1$, namely $E_1$ itself), $0$ ($56$), $1$ (**$126$**), $2$ ($56$), $3$ ($1$, namely $6H - 3E_1 - 2\sum_{i\ge 2} E_i$). That symmetry gives an instant sanity check on any model's derivation!

## Exercise 3a: compare routes & test self-consistency (chat)

First ask a chat model for **3 distinct proof routes** for minimal-surface uniqueness before writing any proof, and score each against the Route A vs. B table in §1.

Second, open five *fresh* chats and paste:

```text
Let X be the blowup of P^2 at 8 points in general position, with exceptional curves
E_1, ..., E_8. How many (-1)-curves C on X satisfy C . E_1 = 1? Reason carefully,
then give the final answer on its own line.
```

The exact answer is **126**. Check whether the majority vote is right—and whether any wrong answer (like 56 or 240) repeats across fresh chats because of a shared shortcut.

## Exercise 3b: sampling, pass@k, and agreement-based routing

[`ex03_sample_and_route.py`](/files/math-research-agent/ex03_sample_and_route.py) implements the exact Cauchy–Schwarz enumeration from §6 (giving `126`), reports the answer histogram and pass@1/4/8/16, and optionally escalates low-agreement runs to a stronger model:

```bash
python ex03_sample_and_route.py --n 16
python ex03_sample_and_route.py --n 8 --route --threshold 0.75 \
  --cheap-provider google --cheap-model gemini-4-hydrogen \
  --strong-provider anthropic --strong-model claude-opus-5-5
```

## Exercise 3c: a tiny FunSearch for cap sets

[`ex03_mini_evolve.py`](/files/math-research-agent/ex03_mini_evolve.py) keeps FunSearch's core (skeleton, top-2 best-shot prompting, subprocess evaluator with independent `is_cap` verification). A constant priority gives sizes **8, 16, 32, 64** for $n = 3, 4, 5, 6$; true maxima are **9, 20, 45, 112**.

```bash
python ex03_mini_evolve.py --n 5 --iterations 30
```

Watch how quickly evolution beats 32, read the discovered `priority(v, n)` for readable mathematical structure (weight classes, coordinate symmetries, mod-3 invariants), and compare against 30 pure resampling iterations with no prior programs in the prompt.

---

[← 2. State and context](/posts/2026/12/agent-system/state-and-context/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [4. Computation and representation change →](/posts/2026/12/agent-system/computation-and-reductions/)
