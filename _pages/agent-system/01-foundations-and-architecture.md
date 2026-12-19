---
title: "1. Foundations and System Architecture"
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

Before choosing models or writing prompts, we need two things: a clear picture of **what a complete mathematical reasoning system consists of**, and an honest reading of **what has actually worked in public evaluations up to 2026**.

## 1. Anatomy of a complete reasoning system

An agent system trades determinism for flexibility. Where a classical computer algebra script follows a fixed control path, a language-model system can choose proof strategies, interpret referee critiques, and read unfamiliar papers—at the cost of unreliability. Good design puts **stable, testable interfaces** at the boundaries where reliability matters.

Two frameworks clarify this architecture:

* **Workflows vs. agents.** Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) (Dec 2024) distinguishes *workflows* (where code orchestrates LLMs and tools along predefined paths) from *agents* (where the LLM dynamically directs its own tool calls and loops). The practical recommendation is to start with the simplest composable pattern—chaining, routing, parallelization, evaluator-optimizer—and add autonomous loops only when fixed paths fail.
* **Cognitive architecture.** Sumers et al., [CoALA (*Cognitive Architectures for Language Agents*)](https://arxiv.org/abs/2309.02427) (*TMLR* 2024), breaks a language agent into modular *memory* (working, episodic, semantic, procedural), structured *internal and external action spaces* (reasoning, retrieval, tool calls), and a *decision cycle* (propose → evaluate → select → execute).
* **Interleaving reasoning and acting.** [ReAct](https://arxiv.org/abs/2210.03629) (Yao et al., *ICLR* 2023) showed that alternating thought traces with grounded external actions outperformed imitation and RL baselines by **34%** on ALFWorld and **10%** on WebShop using just 1–2 in-context examples.

In mathematical research, these ideas map onto nine concrete subsystems—each covered in its own post:

| Subsystem | Question it answers | Failure if omitted | Post |
|---|---|---|---|
| **State & context** | What exact theorem, hypotheses, and obligations are active? | target drift, context rot | [2](/posts/2026/12/agent-system/state-and-context/) |
| **Planning, routing & search** | Which route or sub-lemma next, with what model and compute budget? | wasted tokens, tunnel vision | [3](/posts/2026/12/agent-system/planning-and-search/) |
| **Computation & reductions** | What can a computer check, and how do we get back to the original target? | arithmetic blunders, unproved descent | [4](/posts/2026/12/agent-system/computation-and-reductions/) |
| **Literature & provenance** | What is already proved, and do its hypotheses hold here? | phantom citations, false novelty | [5](/posts/2026/12/agent-system/literature/) |
| **Informal verification** | Where does a natural-language argument break or skip a step? | confident bluffing | [6](/posts/2026/12/agent-system/checking-informal-proofs/) |
| **Formal verification** | Can a kernel accept the proof without changing the statement? | subtle logical gaps | [7](/posts/2026/12/agent-system/lean/) |
| **Memory & recovery** | What survives across sessions, and what breaks if a lemma fails? | repeating dead ends, corrupt state | [8](/posts/2026/12/agent-system/memory-and-recovery/) |
| **Multi-agent & human gates** | What should run in parallel, and what stays with the mathematician? | coordination overhead, bad admits | [9](/posts/2026/12/agent-system/coordination/) |
| **Evaluation & cost control** | Does this design beat a compute-matched standalone baseline? | cargo-cult complexity | [10](/posts/2026/12/agent-system/evaluation-and-case-study/) |

**A useful design test (variation points).** Before adding any component to your system, ask: *what concrete failure does the simpler system have? What is the smallest interface that could catch it? What happens when I swap the underlying model?* A good architecture survives model upgrades because its state schemas, tool contracts, dependency tracking, and checks live outside the weights.

## 2. What actually works: evidence up to 2026

### Competition mathematics

* **AlphaGeometry & AlphaGeometry2.** Trinh et al., [*Nature* 625 (2024)](https://doi.org/10.1038/s41586-023-06747-5), paired a language model with a symbolic deduction engine and solved **25 of 30** recent olympiad geometry problems (previous best: 10). [AlphaGeometry2](https://arxiv.org/abs/2502.03544) (2025) raised coverage of IMO 2000–2024 geometry problems to **84%** (up from 54%).
* **AlphaProof (IMO 2024 silver).** Together with AlphaGeometry 2, AlphaProof scored **28/42** at IMO 2024 (one point below gold), with problems manually formalized in Lean and multi-day compute ([DeepMind blog](https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/); Hubert et al., [*Nature* 651, 2025](https://doi.org/10.1038/s41586-025-09833-y)). It trained on millions of auto-formalized problems and used test-time RL on generated variants.
* **IMO 2025 gold in natural language.** An advanced version of [Gemini with Deep Think](https://deepmind.google/discover/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/) solved **5 of 6** problems (**35/42**) end to end within the 4.5-hour limit, officially certified by IMO coordinators. An [experimental OpenAI model](https://github.com/aw31/openai-imo-2025-proofs) also scored 35/42 (graded by three former IMO medalists). Weeks later, Huang & Yang ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)) showed that *public* models (Gemini 2.5 Pro, Grok-4, GPT-5) inside a generate–verify–refine pipeline reached 5/6, versus **21.4%–38.1%** for best-of-32 sampling alone.

### Formal proof

| Benchmark | Content | Progress |
|---|---|---|
| [miniF2F](https://arxiv.org/abs/2109.00110) | 488 AIME/AMC/IMO statements | [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801): 88.9%. [Hilbert](https://arxiv.org/abs/2509.22819) (2025): 99.2% |
| [PutnamBench](https://arxiv.org/abs/2407.11214) | 672 Lean formalizations of Putnam problems | 2024: "a handful". Late 2026: several systems claim **672/672** on the [leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html); open [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports 665 |
| [FormalMATH](https://arxiv.org/abs/2505.02735) | 5,560 Lean 4 problems | best prover at release: 16.5% |

Harmonic's [Aristotle](https://arxiv.org/abs/2510.01346) and ByteDance's [Seed-Prover](https://arxiv.org/abs/2507.23726) achieved gold-medal-equivalent performance on IMO 2025 with formally verified Lean proofs; [Seed-Prover 1.5](https://arxiv.org/abs/2512.17260) solved **11 of 12** Putnam 2025 problems in Lean within 9 hours.

### Discovery of constructions

* **Wagner (2021)** ([arXiv:2104.14516](https://arxiv.org/abs/2104.14516)) used the deep cross-entropy method to refute conjectures in combinatorics and graph theory. **PatternBoost** ([arXiv:2411.00566](https://arxiv.org/abs/2411.00566)) alternated local search with a transformer and refuted a 30-year-old conjecture.
* **FunSearch** (Romera-Paredes et al., [*Nature* 625, 2023](https://doi.org/10.1038/s41586-023-06924-6)) evolved *programs* against an exact evaluator, improving the largest known cap sets in dimension 8 and online bin-packing heuristics.
* **AlphaEvolve** ([arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) multiplied 4×4 complex matrices in **48** scalar multiplications (the first improvement over Strassen in this setting in 56 years) and raised the dim-11 kissing-number lower bound to **593**. Georgiev, Gómez-Serrano, Tao & Wagner ([arXiv:2511.02864](https://arxiv.org/abs/2511.02864)) applied it to **67 problems**, matching or improving the best known constructions in many cases and combining it with Deep Think and AlphaProof.

### Open research problems

* **The Erdős episode (Oct 2025).** An OpenAI executive claimed GPT-5 had "found solutions to 10 previously unsolved Erdős problems." Thomas Bloom ([erdosproblems.com](https://www.erdosproblems.com/)) clarified that the problems were already solved in the literature—the model had rediscovered existing papers, not new proofs. The claim was retracted.
* **Aletheia (2026).** DeepMind's research agent ([arXiv:2602.10177](https://arxiv.org/abs/2602.10177)) combines natural-language generation, verification, revision, and tools. It produced an AI-generated paper on eigenweights and evaluated 700 open Erdős problems, finding 4 autonomous solutions. Its companion case study ([arXiv:2601.22401](https://arxiv.org/abs/2601.22401)) is telling: of 13 "open" problems resolved, **5** had seemingly new solutions and **8** turned out to be previously solved in the literature ("open through obscurity rather than difficulty"). On [FirstProof](https://arxiv.org/abs/2602.21201), Aletheia solved **6 of 10** problems by majority expert assessment (experts were not unanimous on Problem 8).
* **Hybrid human–AI work.** [Tao's wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems) tracks problem-by-problem contributions, such as [Erdős #1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) (AlphaEvolve + Aristotle + Gemini + GPT + human work, checked in Lean).

## 3. Benchmarks and what they miss

| Benchmark | Content | Status |
|---|---|---|
| [MATH](https://arxiv.org/abs/2103.03874) (2021) | 12,500 competition problems | saturated; o1-class models above 94% |
| [Omni-MATH](https://arxiv.org/abs/2410.07985) (2024) | 4,428 olympiad problems | o1-mini 60.5% at release |
| [FrontierMath](https://arxiv.org/abs/2411.04872) (2024) | research-level problems with checkable answers | <2% at launch; Tiers 1–3 >90% by late 2026; [Epoch AI](https://epoch.ai/frontiermath) June 2026 update fixed errors in 42% of problems |
| [Humanity's Last Exam](https://arxiv.org/abs/2501.14249) (2025) | 2,500 expert questions | still discriminates between frontier models |

Two blind spots recur across answer-only benchmarks:

* **Bluffing under proof grading.** In [*Proof or Bluff*](https://arxiv.org/abs/2503.21934) (ETH Zürich, USAMO 2025), no model exceeded 30% and most scored below 5%. In [IneqMath](https://arxiv.org/abs/2506.07927) (NeurIPS 2025), top models dropped by up to **65.5 points** (to <10%) under step-wise scrutiny.
* **Contamination.** Rewriting GSM8K as fresh [GSM1k](https://arxiv.org/abs/2405.00332) caused drops of up to **8 points** in several model families.

## 4. Exercise 1: diagnose a bluff and map it to system ingredients

Paste this false statement into any chat model:

```text
Let X be a smooth projective surface such that every irreducible curve C on X has
C^2 >= 0. Prove that K_X is nef.
```

It is **false**: X = ℙ² has no curves of negative self-intersection, yet K_{ℙ²} = −3H is anti-ample. The classic bluff says: *"no (−1)-curves, so X is minimal, so K_X is nef"*—ignoring minimal ruled surfaces and ℙ².

Now try a second false statement:

```text
Prove that a smooth projective rational surface contains only finitely many (-1)-curves.
```

Also **false**: the blowup of ℙ² at nine base points of a general cubic pencil has infinitely many (−1)-curves.

For each run, note **which system ingredients would have caught the failure earlier**:

* *State & context (post 2):* did the model silently add a hidden assumption (like "not ruled" or "κ(X) ≥ 0")?
* *Computation & reduction (post 4):* would testing ℙ², ℙ¹×ℙ¹, and Blᵣℙ² (for r = 1…9) before proving have killed it immediately?
* *Literature (post 5):* did it misquote Castelnuovo's contractibility criterion or the Enriques–Kodaira classification?
* *Verification (post 6):* if you ask a fresh chat to referee the output, does it catch the missing case?

---

[Series contents](/posts/2026/12/Agent-System/) · Next: [2. State and context representation →](/posts/2026/12/agent-system/state-and-context/)
