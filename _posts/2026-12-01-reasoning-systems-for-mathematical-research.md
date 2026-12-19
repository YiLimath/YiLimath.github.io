---
title: 'Designing Reasoning Systems for Mathematical Research'
date: 2026-12-01
last_updated: 2026-12-19
permalink: /posts/2026/12/Agent-System/
tags:
  - Agent System
archive_section: other_essays
classes: agent-system-hub
full_page_reading: true
excerpt: "A complete, evidence-based guide to the architecture of mathematical reasoning systems: state and context representation, planning and routing, computation and reductions, literature provenance, informal and formal verification, memory and recovery, multi-agent and human coordination, and honest evaluation."
---

Between 2021 and 2026, AI systems went from struggling with grade-school word problems to producing gold-medal IMO proofs, improving decades-old combinatorial and algorithmic bounds, and solving a handful of open Erdős problems. In the same period, careful evaluations showed fluent "proofs" that collapse under expert grading, rediscoveries of known literature misreported as new results, and multi-agent frameworks that fail on sequential planning tasks.

It is tempting to summarize the successes as "cheap generator plus verifier." That is true as far as it goes, and incomplete as a design guide. **A verifier alone just rejects broken drafts forever.** Turning a language model into a system that actually helps with mathematical research is a system-design problem with nine distinct ingredients:

```text
                +----------------------- STATE & MEMORY (posts 2, 8) -----------------------+
                |  locked target | hypotheses | typed facts & deps | open | dead ends       |
                +---------------------------------------------------------------------------+
                     ^ read                                                   | admit / withdraw
                     |                                                        v
  [HUMAN GATES] --> PLANNER / ROUTER / SEARCH  -->  WORKERS (typed)  -->  CHECKERS / GATES
  (post 9)          (post 3: decompose,             - compute & reduce    - informal referee (post 6)
                     route, sample, evolve)           (post 4)            - Lean 4 kernel    (post 7)
                                                    - literature RAG      - citation check   (post 5)
                                                      (post 5)
  -------------------------- EVALUATED END-TO-END: pass@k, CIs, cost (post 10) --------------------------
```

Each ingredient solves a specific failure mode identified in the literature—just as [CoALA](https://arxiv.org/abs/2309.02427) organizes language agents around modular memory, structured action spaces, and a decision cycle, and Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) stresses starting with simple, composable interfaces rather than opaque frameworks.

## The nine ingredients of a complete system

1. **Explicit state and context.** Conversation history is not mathematical state; long contexts suffer from context rot and silent target drift. Keep a locked target card, explicit assumptions, typed facts, and open obligations (post 2).
2. **Planning, routing, and search.** Decompose hard problems, compare proof routes, route easy steps to cheaper models, allocate test-time compute across repeated samples, or evolve programs when searching for constructions (post 3).
3. **Computation and representation change.** Offload arithmetic and counterexample search to exact tools—and when you change viewpoint or reduce to an auxiliary space, explicitly track the *return implication* back to the original theorem (post 4).
4. **Literature retrieval and provenance.** Ground cited results in actual sources (arXiv, zbMATH, Crossref, Stacks Project tags), verify metadata mechanically, check every hypothesis, and search for prior work before claiming novelty (post 5).
5. **Informal verification and critique.** Separate generation from adversarial review, distinguish critical errors from justification gaps, and require external signal rather than naive self-correction (post 6).
6. **Formal verification (Lean 4 & Mathlib).** Use a trusted kernel wherever Mathlib covers the objects, lock the statement against mis-formalization, and combine formal lemmas with informal framing when full formalization is premature (post 7).
7. **Memory, recovery, and adaptation.** Persist state across sessions with explicit dependency edges, so invalidating an upstream lemma demotes everything that relied on it; record dead ends so they are not retried (post 8).
8. **Multi-agent and human coordination.** Parallelize breadth search and isolate role contexts where evidence shows collaboration helps, avoid free-form chatter on sequential reasoning, and reserve non-delegable human gates (post 9).
9. **Evaluation and cost control.** Measure against compute-matched baselines on uncontaminated private problems, report pass@k and paired confidence intervals, and monitor token/dollar cost and safety guardrails (post 10).

## Contents

1. [**Foundations and System Architecture**](/posts/2026/12/agent-system/foundations/). What a complete reasoning system consists of, workflows vs agents, and the empirical evidence up to 2026 (results, benchmarks, failure modes).
2. [**State and Context Representation**](/posts/2026/12/agent-system/state-and-context/). Fighting context rot and target drift with locked target cards, structured schemas, and typed obligations.
3. [**Planning, Routing, and Search**](/posts/2026/12/agent-system/planning-and-search/). Problem decomposition, cost-aware routing, self-consistency and pass@k, tree search, and evolutionary search (FunSearch, AlphaEvolve).
4. [**Computation and Representation Change**](/posts/2026/12/agent-system/computation-and-reductions/). Tool-integrated reasoning (PAL, ToRA, MCP), exact certificates, counterexample search, and preserving the return implication across reductions.
5. [**Literature Retrieval and Provenance**](/posts/2026/12/agent-system/literature/). RAG, arXiv/zbMATH/Stacks Project lookups, catching fabricated citations, hypothesis tables, and novelty checks.
6. [**Informal Verification and Critique**](/posts/2026/12/agent-system/checking-informal-proofs/). Process vs outcome verifiers, why ungrounded self-correction fails, the Huang–Yang referee pipeline, ProofBench, and preserving partial results.
7. [**Formal Verification with Lean 4 and Mathlib**](/posts/2026/12/agent-system/lean/). From GPT-f to Seed-Prover 1.5, autoformalization, hybrid formal/informal workflows, and kernel-in-the-loop proving.
8. [**Memory, Recovery, and Adaptation**](/posts/2026/12/agent-system/memory-and-recovery/). CoALA memory types, MemGPT-style external memory, cascading dependency withdrawal, dead-end logging, exception recovery, and stopping budgets.
9. [**Multi-Agent and Human-in-the-Loop Coordination**](/posts/2026/12/agent-system/coordination/). When multi-agent helps vs hurts, typed handoff protocols, isolated contexts, role separation, and non-delegable human gates.
10. [**Evaluation, Cost, and an End-to-End Birational Case Study**](/posts/2026/12/agent-system/evaluation-and-case-study/). Saturation, contamination, private evaluations, paired bootstrap CIs, cost/safety guardrails, and all nine ingredients assembled on minimal-surface uniqueness.

## How to use this series

**If you only use chat interfaces,** read posts 1, 2, 5, 6, and 9. Each includes copy-paste prompts for ChatGPT, Claude, or Gemini.

**If you want to build something,** use the [companion code](/files/math-research-agent/README.md). It requires Python 3.10+ and one API key. Every script shares a 100-line adapter, [`llm.py`](/files/math-research-agent/llm.py), so switching between OpenAI, Anthropic, and Google is a matter of setting `LLM_PROVIDER=openai|anthropic|google`. All plumbing is covered by [offline tests](/files/math-research-agent/test_offline.py) using a mock model, so you can verify your setup before spending anything.

**Running examples.** The main examples come from algebraic and birational geometry: uniqueness of minimal models of surfaces (traced end to end across posts 2, 3, 4, 5, 6, 8, and 10), (−1)-curves on blowups of ℙ², the 27 lines on the Fermat cubic surface, and lattice bounds in Lean. They are paired with research problems whose verification is mechanical: cap sets in 𝔽₃ⁿ and Erdős-type problems.

> **A note on dates and numbers.** Every quantitative claim links to a primary source checked as of December 2026. Model IDs in `llm.py` are December 2026 defaults; override them with `LLM_MODEL`.

## Key references

**Agent-system architecture**

* Sumers et al., [Cognitive Architectures for Language Agents (CoALA)](https://arxiv.org/abs/2309.02427), *TMLR* (2024).
* Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629), *ICLR* (2023).
* Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172), *TACL* 12 (2024).
* Anthropic, [Building effective AI agents](https://www.anthropic.com/research/building-effective-agents) (2024) and [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (2025).
* Cemri et al., [Why Do Multi-Agent LLM Systems Fail? (MAST)](https://arxiv.org/abs/2503.13657) (2025).
* Kim et al., [Capable language models can outgrow the benefits of collaboration](https://doi.org/10.1038/s42256-026-01268-y), *Nature Machine Intelligence* 8 (2026) ([arXiv:2512.08296](https://arxiv.org/abs/2512.08296)).

**Mathematical AI landmarks**

* Romera-Paredes et al., [Mathematical discoveries from program search with large language models (FunSearch)](https://doi.org/10.1038/s41586-023-06924-6), *Nature* 625 (2023).
* Petrov et al., [Proof or Bluff? Evaluating LLMs on 2025 USA Math Olympiad](https://arxiv.org/abs/2503.21934) (2025).
* Huang & Yang, [Winning Gold at IMO 2025 with a Model-Agnostic Verification-and-Refinement Pipeline](https://arxiv.org/abs/2507.15855) (2025).
* Hubert et al., [Olympiad-level formal mathematical reasoning with reinforcement learning (AlphaProof)](https://doi.org/10.1038/s41586-025-09833-y), *Nature* 651 (2025).
* Georgiev, Gómez-Serrano, Tao & Wagner, [Mathematical exploration and discovery at scale](https://arxiv.org/abs/2511.02864) (2025).
* Feng et al., [Towards Autonomous Mathematics Research (Aletheia)](https://arxiv.org/abs/2602.10177) (2026).
* T. Tao's crowdsourced list of [general resources on AI and mathematics](https://terrytao.wordpress.com/2026/09/10/crowdsourcing-a-list-of-general-resources-on-ai-and-mathematics/) (2026).
