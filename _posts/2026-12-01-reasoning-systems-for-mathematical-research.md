---
title: 'Designing Reasoning Systems for Mathematical Research'
date: 2026-12-01
last_updated: 2026-12-24
permalink: /posts/2026/12/Agent-System/
tags:
  - Agent System
archive_section: other_essays
classes: agent-system-hub
full_page_reading: true
excerpt: "A complete, evidence-based guide to the architecture of mathematical reasoning systems: state and context representation, planning and routing, computation and reductions, literature provenance, informal and formal verification, memory and recovery, multi-agent and human coordination, and honest evaluation — with 11 architecture diagrams and runnable code."
---

Between 2021 and 2026, AI systems went from struggling with grade-school word problems to producing gold-medal IMO proofs, improving decades-old combinatorial and algorithmic bounds, and solving a handful of open Erdős problems. In the same period, careful evaluations showed fluent "proofs" that collapse under expert grading, rediscoveries of known literature misreported as new results, and multi-agent frameworks that fail badly on sequential planning tasks.

It is tempting to summarize the successes as "cheap generator plus verifier." That is true as far as it goes, and incomplete as a design guide. **A verifier alone just rejects broken drafts forever.** Turning a language model into a system that actually helps with mathematical research is a system-design problem with nine distinct ingredients:

![Complete nine-ingredient mathematical reasoning system architecture](/images/agent-system/00-complete-system-overview.svg)

*Figure 0: Complete system architecture. Explicit state and memory sit at the top, human gates guard high-cost decisions on the left, typed workers and verification gates execute in the middle, and evaluation, cost tracking, and sandboxing govern the whole loop.*

Each ingredient solves a specific failure mode identified in the literature—just as [CoALA](https://arxiv.org/abs/2309.02427) organizes language agents around modular memory, structured action spaces, and a decision cycle, and Anthropic's [*Building effective AI agents*](https://www.anthropic.com/research/building-effective-agents) stresses starting with simple, composable interfaces rather than opaque frameworks.

## The nine ingredients of a complete system

1. **Explicit state and context.** Conversation history is not mathematical state; long contexts suffer from context rot and silent target drift. Keep a locked target card, explicit assumptions, typed facts, and open obligations ([post 2](/posts/2026/12/agent-system/state-and-context/)).
2. **Planning, routing, and search.** Decompose hard problems, compare proof routes, route easy steps to cheaper models, allocate test-time compute across repeated samples, or evolve programs when searching for constructions ([post 3](/posts/2026/12/agent-system/planning-and-search/)).
3. **Computation and representation change.** Offload arithmetic and counterexample search to exact tools—and when you change viewpoint or reduce to an auxiliary space, explicitly track the *return implication* back to the original theorem ([post 4](/posts/2026/12/agent-system/computation-and-reductions/)).
4. **Literature retrieval and provenance.** Ground cited results in actual sources (arXiv, zbMATH, Crossref, Stacks Project tags), verify metadata mechanically, check every hypothesis, and search for prior work before claiming novelty ([post 5](/posts/2026/12/agent-system/literature/)).
5. **Informal verification and critique.** Separate generation from adversarial review, distinguish critical errors from justification gaps, preserve valid partial results, and require external signal rather than naive self-correction ([post 6](/posts/2026/12/agent-system/checking-informal-proofs/)).
6. **Formal verification (Lean 4 & Mathlib).** Use a trusted kernel wherever Mathlib covers the objects, lock the statement against mis-formalization, and combine formal lemmas with informal framing when full formalization is premature ([post 7](/posts/2026/12/agent-system/lean/)).
7. **Memory, recovery, and adaptation.** Persist state across sessions with explicit dependency edges, so invalidating an upstream lemma demotes everything that relied on it; record dead ends so they are not retried ([post 8](/posts/2026/12/agent-system/memory-and-recovery/)).
8. **Multi-agent and human coordination.** Parallelize breadth search and isolate role contexts where evidence shows collaboration helps, avoid free-form chatter on sequential reasoning, and reserve non-delegable human gates ([post 9](/posts/2026/12/agent-system/coordination/)).
9. **Evaluation and cost control.** Measure against compute-matched baselines on uncontaminated private problems, report pass@k and paired confidence intervals, and monitor token/dollar cost and safety guardrails ([post 10](/posts/2026/12/agent-system/evaluation-and-case-study/)).

## How the nine ingredients work together

Consider our running birational-geometry theorem: *given smooth projective surfaces $X, Y$ over an algebraically closed field with $K_X, K_Y$ nef, every birational map $\phi: X \dashrightarrow Y$ extends to an isomorphism.* A bare LLM prompt often returns a fluent sketch: take a common resolution $W$, apply negativity lemma to get $E_p = E_q$, and declare "hence $X \cong Y$."

In a complete system, the **target card** locks the fixed map $\phi$ and hypotheses so the model cannot substitute a weaker claim; the **planner** compares the negativity lemma route against the minimal-resolution $(-1)$-curve route; **literature retrieval** pulls exact statements and hypotheses for Stacks tags `0C5H`, `0C5R`, and `0C5J`; the **referee** preserves valid steps while exposing "hence" as a bounded descent obligation; **Lean 4** checks the supporting lattice inequalities underneath blowups; **dependency memory** logs the stalled route in `dead_ends` and tracks `depends_on` edges for safe rollback; **human gates** approve the locked target and final proof; and a **private evaluation** verifies whether the whole setup beats a compute-matched standalone model. Post 10 walks through that entire trace step by step—including the dimension-3 flop stress test where the theorem fails.

## Failure-mode to deterministic-guard index

When diagnosing a broken mathematical reasoning loop, start from the failure mode rather than adding more agents:

| Disaster / failure mode | Root cause | Deterministic guard | Post |
|---|---|---|---|
| **Target drift & context rot** | Hypotheses or quantifiers mutate across long chat turns | Locked JSON Target Card + `target_sha256` + compacted working prompt | [2](/posts/2026/12/agent-system/state-and-context/) |
| **Auxiliary-space bluff ("hence")** | Result proved on $W$ or in $\mathrm{Pic}(X)$ without descending back | 4-tuple reduction record with explicit `return_obligation` | [4](/posts/2026/12/agent-system/computation-and-reductions/) |
| **Fabricated / misapplied citation or false novelty** | Model recalls unverified titles, drops hypotheses, or rediscovers prior work | Mechanical API lookup + verbatim quote + hypothesis table + novelty audit | [5](/posts/2026/12/agent-system/literature/) |
| **Correlated-judge bluffing** | Same-family judge rubber-stamps its own fluent errors across retries | Fresh cross-family referee + `CRITICAL`/`GAP` tags + $K$-pass streak | [6](/posts/2026/12/agent-system/checking-informal-proofs/) |
| **Silent mis-formalization** | Lean kernel proves a weaker or vacuous statement (`ℕ` sub, `0/0=0`, edited header) | Byte-unchanged header lock + human type review + `#print axioms` whitelist | [7](/posts/2026/12/agent-system/lean/) |
| **Poisoned-KB cascade & split-brain state** | Agent-derived lemma later fails while downstream facts stay `verified` | Two-tier provenance quarantine + explicit `depends_on` DAG + cascading BFS `withdraw` | [8](/posts/2026/12/agent-system/memory-and-recovery/) |
| **Multi-agent sequential regression** | Free-form chatter amplifies errors on tightly coupled proof steps | Single agent on sequential chains; typed JSON handoffs + 4 human gates | [9](/posts/2026/12/agent-system/coordination/) |
| **Benchmark mirage & train/eval leakage** | Saturated public scores or unequal compute hide real regressions | Private held-out set + compute-matched baseline + paired bootstrap CI | [10](/posts/2026/12/agent-system/evaluation-and-case-study/) |

## Contents

1. [**Foundations and System Architecture**](/posts/2026/12/agent-system/foundations/). What a complete reasoning system consists of, workflows vs. agents, variation points, and the empirical evidence up to 2026.
2. [**State and Context Representation**](/posts/2026/12/agent-system/state-and-context/). Fighting context rot and target drift with locked target cards, epistemic status machines, structured schemas, and typed obligations.
3. [**Planning, Routing, and Search**](/posts/2026/12/agent-system/planning-and-search/). Problem decomposition, route comparison, cost-aware routing, self-consistency and pass@k, tree search, evolutionary search, and the complete $\mathrm{Bl}_8 \mathbb{P}^2$ derivation.
4. [**Computation and Representation Change**](/posts/2026/12/agent-system/computation-and-reductions/). Tool-integrated reasoning (PAL, ToRA, MCP), exact certificates, counterexample search, proving the return implication, and a collinear-points counterexample.
5. [**Literature Retrieval and Provenance**](/posts/2026/12/agent-system/literature/). RAG, arXiv/zbMATH/Stacks Project API cookbook, citation verification, algebraic-geometry hypothesis checklists, and structured novelty audits.
6. [**Informal Verification and Critique**](/posts/2026/12/agent-system/checking-informal-proofs/). Process vs. outcome verifiers, why ungrounded self-correction fails, the Huang–Yang referee pipeline, error taxonomies, chunked proof review, and preserving partial results.
7. [**Formal Verification with Lean 4 and Mathlib**](/posts/2026/12/agent-system/lean/). From GPT-f to Seed-Prover 1.5, three prover architectures, tactic and REPL guide, mis-formalization traps, and verified Lean 4 lattice exercises.
8. [**Memory, Recovery, and Adaptation**](/posts/2026/12/agent-system/memory-and-recovery/). CoALA memory types, storage trade-offs, cascading dependency withdrawal, operational recovery playbook, episodic lesson compression, and stopping budgets.
9. [**Multi-Agent and Human-in-the-Loop Coordination**](/posts/2026/12/agent-system/coordination/). When multi-agent helps vs. hurts, MAST failure modes mapped to math bugs, four topologies compared, typed handoffs, and non-delegable human gates.
10. [**Evaluation, Cost, and an End-to-End Birational Case Study**](/posts/2026/12/agent-system/evaluation-and-case-study/). Saturation, contamination, statistical power on small private sets, cost–performance trade-offs, guardrails, and the full 9-ingredient birational-geometry trace (plus dimension-3 stress test).

## How to use this series

**If you only use chat interfaces,** read posts 1, 2, 5, 6, and 9. Each includes copy-paste prompts for ChatGPT, Claude, or Gemini.

**If you want to build something,** use the [companion code](/files/math-research-agent/README.md). It requires Python 3.10+ and one API key. Every script shares a 100-line adapter, [`llm.py`](/files/math-research-agent/llm.py), so switching between OpenAI, Anthropic, and Google is a matter of setting `LLM_PROVIDER=openai|anthropic|google`. All plumbing is covered by [offline tests](/files/math-research-agent/test_offline.py) using a mock model, so you can verify your setup before spending anything.

**Running examples.** The main examples come from algebraic and birational geometry: uniqueness of minimal models of surfaces (traced end to end across posts 2, 3, 4, 5, 6, 8, and 10), $(-1)$-curves on blowups of $\mathbb{P}^2$, the 27 lines on the Fermat cubic surface, and lattice bounds in Lean 4. They are paired with research problems whose verification is mechanical: cap sets in $\mathbb{F}_3^n$ and Erdős-type problems.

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

* Romera-Paredes et al., [Mathematical discoveries from program search with large language models (FunSearch)](https://doi.org/10.1038/s41586-023-06924-6), *Nature* 625 (2024; online Dec 2023).
* Petrov et al., [Proof or Bluff? Evaluating LLMs on 2025 USA Math Olympiad](https://arxiv.org/abs/2503.21934) (2025).
* Huang & Yang, [Winning Gold at IMO 2025 with a Model-Agnostic Verification-and-Refinement Pipeline](https://arxiv.org/abs/2507.15855) (2025).
* Hubert et al., [Olympiad-level formal mathematical reasoning with reinforcement learning (AlphaProof)](https://doi.org/10.1038/s41586-025-09833-y), *Nature* 651 (2026; online Nov 2025).
* Georgiev, Gómez-Serrano, Tao & Wagner, [Mathematical exploration and discovery at scale](https://arxiv.org/abs/2511.02864) (2025).
* Feng et al., [Towards Autonomous Mathematics Research (Aletheia)](https://arxiv.org/abs/2602.10177) (2026).
* T. Tao's crowdsourced list of [general resources on AI and mathematics](https://terrytao.wordpress.com/2026/09/10/crowdsourcing-a-list-of-general-resources-on-ai-and-mathematics/) (2026).
