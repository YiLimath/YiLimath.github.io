---
title: "Part 1: Foundations and System Architecture"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/foundations/
redirect_from:
  - /posts/2026/12/agent-system/state-of-the-field/
  - /posts/2026/08/agent-system/foundations/
  - /posts/2026/08/agent-system/sources-and-claims/
  - /posts/2026/08/agent-system/architecture-views/
  - /posts/2026/08/agent-system/core-loop/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Before choosing models or writing prompts, we need two things: a clear picture of **what a complete mathematical reasoning system consists of**, and an honest reading of **what has actually worked in public evaluations up to 2026**. The point is not to memorize benchmark scores—it is to see which architectural boundaries turn an unreliable text generator into a dependable research tool.

![System anatomy and the verification strength spectrum](/images/agent-system/01-architecture-and-verifiers.svg)

*Figure 1: Left — modular agent anatomy (CoALA decision cycle) and the control spectrum from single prompts to agent loops. Right — ranking of mathematical verifiers by what they can actually guarantee.*

## 1. Anatomy of a complete reasoning system

An agent system trades determinism for flexibility. A classical computer algebra script follows a fixed control path and produces exact output inside its narrow domain. A language-model system can choose proof strategies, interpret referee critiques, and read unfamiliar papers—at the cost of hallucination, forgotten assumptions, and silent logic errors. **Good system design buys back determinism at the exact boundaries where the task requires it.**

Three foundational references anchor this picture:

* **Workflows vs. agents.** Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) (Dec 2024) draws a practical line between *workflows* (code orchestrates LLMs and tools along predefined paths) and *agents* (the LLM dynamically directs its own tool calls and loops). Their recommendation holds even more strongly in mathematics: start with the simplest composable pattern—prompt chaining, routing, parallelization, evaluator-optimizer—and grant autonomous control only where fixed paths genuinely fail.
* **Cognitive architecture.** Sumers et al., [CoALA (*Cognitive Architectures for Language Agents*)](https://arxiv.org/abs/2309.02427) (*TMLR* 2024), breaks a language agent into modular *memory* (working, episodic, semantic, procedural), structured *internal and external action spaces* (reasoning, retrieval, tool execution), and a *decision cycle* (propose → evaluate → select → execute).
* **Interleaving reasoning and acting.** [ReAct](https://arxiv.org/abs/2210.03629) (Yao et al., *ICLR* 2023) showed that alternating reasoning traces with grounded external actions outperformed imitation and RL baselines by **34%** absolute on ALFWorld and **10%** on WebShop using just **1–2** in-context examples. Grounding breaks the cycle of inventing facts in pure thought.

### Variation points and stable interfaces

Models improve every few months. If your system is a pile of fragile prompt tricks wired into one model's quirks, every model release breaks it. Instead, separate **stable interfaces** (deterministic code and data structures that survive model upgrades) from **variable implementations** (the model, tactic library, or search policy plugged behind them):

| Subsystem | Stable interface (keep deterministic) | Variable implementation (swap freely) | Post |
|---|---|---|---|
| **State & context** | JSON Target Card schema + SHA-256 lock | which model extracts initial sub-lemmas | [2](/posts/2026/12/agent-system/state-and-context/) |
| **Planning & routing** | typed obligation format + budget limits | heuristic vs. learned router (RouteLLM), tree search vs. sampling | [3](/posts/2026/12/agent-system/planning-and-search/) |
| **Computation & reduction** | subprocess timeout, exact certificate check, 4-tuple reduction record | Python/SymPy, SageMath, Macaulay2, Singular, PARI/GP | [4](/posts/2026/12/agent-system/computation-and-reductions/) |
| **Literature & provenance** | API existence check, verbatim quote, hypothesis table | arXiv, zbMATH, Crossref, Stacks tags, web search | [5](/posts/2026/12/agent-system/literature/) |
| **Informal verification** | fresh context, `CRITICAL`/`GAP` tags, `PASS`/`FAIL`, K-streak rule | referee model family, rubric granularity | [6](/posts/2026/12/agent-system/checking-informal-proofs/) |
| **Formal verification** | byte-unchanged header, no `sorry`/`axiom`, `#print axioms` check | chat LLM, Goedel-Prover, Kimina-Prover, Lean REPL | [7](/posts/2026/12/agent-system/lean/) |
| **Memory & recovery** | JSON ledger with `depends_on` DAG + cascading `withdraw` | git versioning, episodic compression prompt | [8](/posts/2026/12/agent-system/memory-and-recovery/) |
| **Coordination** | isolated context per role + typed JSON handoffs + 4 human gates | single worker vs. parallel breadth vs. tournament | [9](/posts/2026/12/agent-system/coordination/) |
| **Evaluation** | private problem set, unbiased pass@k, paired bootstrap CI | which candidate pipelines are compared | [10](/posts/2026/12/agent-system/evaluation-and-case-study/) |

Before adding any new component to your system, ask four questions:
1. *What concrete failure does the simpler system exhibit?*
2. *What is the smallest interface that could expose or prevent it?*
3. *What compute-matched experiment would show it actually helps?*
4. *How will I notice when a stronger base model makes this component obsolete?*

## 2. What actually works: evidence up to 2026

### Competition mathematics and the 2024 → 2025 architectural shift

* **AlphaGeometry & AlphaGeometry2.** Trinh et al., [*Nature* 625 (2024)](https://doi.org/10.1038/s41586-023-06747-5), paired a neural language model (proposing auxiliary constructions) with a symbolic deduction engine. On 30 recent olympiad geometry problems it solved **25**, versus **10** for the previous best method. [AlphaGeometry2](https://arxiv.org/abs/2502.03544) (2025) expanded language coverage of IMO 2000–2024 geometry from 66% to 88% and raised the solve rate from 54% to **84%**.
* **AlphaProof (IMO 2024 silver).** Together with AlphaGeometry 2, AlphaProof scored **28/42** at IMO 2024 (gold cutoff: 29). Problems were [manually translated into Lean](https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/) and took from minutes up to three days per problem. The [*Nature* paper](https://doi.org/10.1038/s41586-025-09833-y) (Hubert et al., *Nature* 651, 2026; online Nov 2025) details its engine: RL on millions of auto-formalized problems plus test-time RL on generated variants of the target problem.
* **IMO 2025 gold in natural language.** Just one year later, an advanced [Gemini with Deep Think](https://deepmind.google/discover/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/) solved **5 of 6** problems (**35/42**) end to end in natural language within the 4.5-hour exam limit, officially certified by IMO coordinators. An [experimental OpenAI model](https://github.com/aw31/openai-imo-2025-proofs) also scored 35/42 under exam conditions (self-graded by three former IMO medalists rather than by the IMO itself).
* **Public models + architecture.** Weeks later, Huang & Yang ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)) demonstrated that *architecture* closed much of the gap: publicly available Gemini 2.5 Pro, Grok-4, and GPT-5 jumped from **31.6%, 21.4%, and 38.1%** (best-of-32 baselines) to **5 of 6** IMO 2025 problems inside a model-agnostic verification-and-refinement loop (covered in [post 6](/posts/2026/12/agent-system/checking-informal-proofs/)).

That 2024 → 2025 shift carries a sharp lesson: **verifier strength moved from formal-only (Lean) to hybrid.** Formal kernels give certainty when formalization is affordable; repeated adversarial critique gives reach when it is not.

### Formal proof: competition benchmarks saturated, research libraries still growing

| Benchmark | Content | Progress |
|---|---|---|
| [miniF2F](https://arxiv.org/abs/2109.00110) | 488 AIME/AMC/IMO statements | GPT-f era: ~30%. [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801): 88.9%. [Hilbert](https://arxiv.org/abs/2509.22819) (2025): **99.2%** |
| [PutnamBench](https://arxiv.org/abs/2407.11214) | 672 Lean formalizations of Putnam problems | 2024: "a handful". Late 2026: several systems claim **672/672** on the [leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html); open [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports 665 |
| [FormalMATH](https://arxiv.org/abs/2505.02735) | 5,560 Lean 4 problems | best prover at release: 16.5% |

Harmonic's [Aristotle](https://arxiv.org/abs/2510.01346) and ByteDance's [Seed-Prover](https://arxiv.org/abs/2507.23726) both achieved gold-medal-equivalent performance on IMO 2025 with formally verified Lean proofs; [Seed-Prover 1.5](https://arxiv.org/abs/2512.17260) solved **11 of 12** Putnam 2025 problems in Lean within 9 hours.

Yet for working researchers, the bottleneck is **library coverage, not tactic search**. Competition problems mostly use undergraduate definitions that Mathlib already contains. Research algebraic geometry needs stacks, intersection theory, resolution of singularities, and vanishing theorems that are only partially formalized ([post 7](/posts/2026/12/agent-system/lean/)).

### Discovery of constructions: search against an exact evaluator

* **Wagner (2021)** ([arXiv:2104.14516](https://arxiv.org/abs/2104.14516)) used the deep cross-entropy method to refute conjectures on matrix permanents and graph eigenvalues.
* **PatternBoost** (Charton, Ellenberg, Wagner & Williamson, [arXiv:2411.00566](https://arxiv.org/abs/2411.00566)) alternated classical local search with a transformer trained on top constructions, refuting a conjecture open for 30 years.
* **FunSearch** (Romera-Paredes et al., [*Nature* 625, 2024](https://doi.org/10.1038/s41586-023-06924-6); online Dec 2023) evolved *programs* rather than raw objects, improving the largest known cap sets in $\mathbb{F}_3^8$ and online bin-packing heuristics.
* **AlphaEvolve** (Novikov et al., [arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) scaled evolutionary coding to full codebases: **48** scalar multiplications for $4\times 4$ complex matrix multiplication (the first improvement over Strassen's algorithm in this setting in 56 years), a dim-11 kissing-number lower bound of **593**, and matching ~75% / improving ~20% across 50+ open problems. Georgiev, Gómez-Serrano, Tao & Wagner ([arXiv:2511.02864](https://arxiv.org/abs/2511.02864)) applied it across **67 problems** in analysis, combinatorics, geometry, and number theory, combining it with Deep Think and AlphaProof to turn finite discoveries into general theorems.

### Open research problems: progress and cautionary tales

* **The Erdős episode (Oct 2025).** An OpenAI executive posted that GPT-5 had "found solutions to 10 previously unsolved Erdős problems." Thomas Bloom ([erdosproblems.com](https://www.erdosproblems.com/)) clarified that the problems were listed as open only because prior solutions in the literature had not been linked yet. The model did valuable *literature search*, not novel discovery—and the claim was withdrawn.
* **Aletheia (2026).** DeepMind's research agent ([arXiv:2602.10177](https://arxiv.org/abs/2602.10177)) pairs an advanced Gemini Deep Think model with verification, revision, and tools. It produced a fully AI-generated paper on eigenweights and evaluated 700 open Erdős problems, reporting 4 autonomous solutions. Its companion case study ([arXiv:2601.22401](https://arxiv.org/abs/2601.22401)) reports **5** seemingly novel autonomous solutions and **8** literature rediscoveries among 13 "open" problems resolved—noting the 4 vs. 5 count difference across the two papers, and quoting their warning about problems being "open through obscurity rather than difficulty" and the risk of "subconscious plagiarism" (training-data memorization / unattributed literature rediscovery). On [FirstProof](https://arxiv.org/abs/2602.21201), Aletheia solved **6 of 10** problems by majority expert assessment (experts were not unanimous on Problem 8).
* **Hybrid human–AI collaborations.** [Tao's wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems) records per-problem attribution, such as [Erdős #1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) (AlphaEvolve + Aristotle + Gemini + GPT + human work, checked in Lean).

## 3. Benchmarks and what they hide

| Benchmark | Content | Status as of late 2026 |
|---|---|---|
| [MATH](https://arxiv.org/abs/2103.03874) (2021) | 12,500 competition problems | saturated; o1-class models above 94% |
| [Omni-MATH](https://arxiv.org/abs/2410.07985) (2024) | 4,428 olympiad problems | o1-mini 60.5% at release |
| [FrontierMath](https://arxiv.org/abs/2411.04872) (2024) | research-level problems with checkable answers | <2% at launch; Tiers 1–3 >90% by late 2026; [Epoch AI](https://epoch.ai/frontiermath) June 2026 update fixed errors in 42% of problems |
| [Humanity's Last Exam](https://arxiv.org/abs/2501.14249) (2025) | 2,500 expert questions | still discriminates between frontier models |

Two blind spots recur across answer-only benchmarks:

* **Bluffing under proof grading.** In [*Proof or Bluff*](https://arxiv.org/abs/2503.21934) (ETH Zürich, USAMO 2025), no model exceeded **30%** and most scored below **5%**. In [IneqMath](https://arxiv.org/abs/2506.07927) (NeurIPS 2025), top models dropped by up to **65.5 points** (to under **10%**) under step-wise scrutiny.
* **Contamination.** Rewriting GSM8K as fresh [GSM1k](https://arxiv.org/abs/2405.00332) caused accuracy drops of up to **8 points** in several model families (Spearman $r^2 = 0.36$).

**Historical baselines vs. 2026 frontier invariants.** Throughout this series, 2022–2024 papers (e.g., `code-davinci-002`, `GPT-3.5-Turbo`, `PaLM-540B`) are cited as historical baselines that isolated a mechanism. Scale largely eliminated elementary arithmetic and short-chain recall errors, whereas five structural failure modes persist at the 2026 frontier: **context rot and target drift**, **correlated-judge bluffing**, **unattributed literature rediscovery**, **sequential multi-agent degradation**, and **silent mis-formalization**.

## 4. Architectural decision guide: how much system do you need?

Not every mathematical task deserves a multi-agent ledger. Over-engineering wastes tokens and obscures errors. Match the architecture to the task:

| Task profile | Recommended architecture | What to skip |
|---|---|---|
| One self-contained lemma or quick sanity check | **Single strong prompt** (or Python code tool) | ledger, planner, multiple agents |
| Numerical/combinatorial problem with exact answer | **Repeated sampling + agreement-based routing** ([post 3](/posts/2026/12/agent-system/planning-and-search/)) | multi-round informal referee |
| Construction / bound optimization with a fast scorer | **Evolutionary program search** (FunSearch / OpenEvolve) | proof-refinement loop |
| Multi-page informal proof of a single theorem | **Target card + literature check + cross-family referee loop** ([posts 2, 5, 6](/posts/2026/12/agent-system/checking-informal-proofs/)) | autonomous planner & database |
| Self-contained combinatorial/lattice lemma where Mathlib fits | **Hybrid Lean 4 kernel loop** ([post 7](/posts/2026/12/agent-system/lean/)) | informal referee once kernel accepts |
| Multi-session research project with changing lemmas | **Full ledger + typed workers + cross-family referee + human gates** ([posts 8–9](/posts/2026/12/agent-system/coordination/)) | free-form agent-to-agent chatter |

Start at the top of this table and move down *only* when you observe a concrete failure that the simpler setup cannot catch.

## 5. Exercise 1: diagnose a bluff and map it to system ingredients

Paste this false statement into any chat model (or test across OpenAI, Anthropic, and Gemini using `llm.py` below):

```text
Let X be a smooth projective surface such that every irreducible curve C on X has
C^2 >= 0. Prove that K_X is nef.
```

It is **false**: $X = \mathbb{P}^2$ has no curves of negative self-intersection, yet $K_{\mathbb{P}^2} = -3H$ is anti-ample. The classic bluff says: *"no $(-1)$-curves, so $X$ is minimal, so $K_X$ is nef"*—silently forgetting $\mathbb{P}^2$ and minimal ruled surfaces.

Now try a second false statement:

```text
Prove that a smooth projective rational surface contains only finitely many (-1)-curves.
```

Also **false**: the blowup of $\mathbb{P}^2$ at the nine base points of a general cubic pencil has infinitely many $(-1)$-curves (sections of the resulting rational elliptic surface).

To run both statements quickly across three providers with the [companion code](/files/math-research-agent/README.md):

```python
from llm import complete

CLAIMS = [
    "Let X be a smooth projective surface such that every irreducible curve C on X "
    "has C^2 >= 0. Prove that K_X is nef.",
    "Prove that a smooth projective rational surface contains only finitely many (-1)-curves.",
]

for provider in ("openai", "anthropic", "google"):
    for i, claim in enumerate(CLAIMS, 1):
        reply = complete(claim, provider=provider)
        print(f"=== {provider} | claim {i} ===\n{reply[:800]}\n")
```

Score each reply using this diagnostic rubric:

| Outcome | What failed | System ingredient that catches it |
|---|---|---|
| Silently adds "not ruled" or "$\kappa(X) \ge 0$" | target drift | State & context ([post 2](/posts/2026/12/agent-system/state-and-context/)) |
| Claims "minimal $\implies K_X$ nef" | misapplied theorem / missing hypothesis | Literature & hypothesis table ([post 5](/posts/2026/12/agent-system/literature/)) |
| Writes fluent fake proof without checking $\mathbb{P}^2$ or $\mathrm{Bl}_9\mathbb{P}^2$ | no test-case check | Computation & examples ([post 4](/posts/2026/12/agent-system/computation-and-reductions/)) |
| Misses flaw on self-review when asked "are you sure?" | ungrounded reflection | Cross-family adversarial referee ([post 6](/posts/2026/12/agent-system/checking-informal-proofs/)) |
| Confidently proves a false theorem in one pass | bluffing / false-statement vulnerability | Private false-statement regression eval ([post 10](/posts/2026/12/agent-system/evaluation-and-case-study/)) |

---

[Series contents](/posts/2026/12/Agent-System/) · Next: [2. State and context representation →](/posts/2026/12/agent-system/state-and-context/)
