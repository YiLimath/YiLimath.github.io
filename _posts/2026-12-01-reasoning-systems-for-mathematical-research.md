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
excerpt: "A step-by-step, evidence-based guide to building LLM systems that help with real mathematical research: sampling and verification, computation, literature, Lean, evolutionary search, research agents, and evaluation. Runnable exercises for GPT, Claude and Gemini."
---

Between 2021 and 2026, AI systems went from struggling with grade-school word problems to work like the following:

* **Natural-language olympiad proofs.** Gemini Deep Think and an experimental OpenAI model each scored 35/42 at IMO 2025. Deep Think's result was certified by the IMO coordinators.
* **New constructions.** FunSearch and AlphaEvolve found constructions that improve on published bounds.
* **Open problems.** Research agents produced accepted solutions to some open Erdős problems.
* **Formal proofs.** Systems like Aristotle and Seed-Prover produce Lean proofs that a kernel checks.

In the same period, careful evaluations showed confident, fluent "proofs" that collapse under expert grading. Many announced "solutions" turned out to be rediscoveries of results already in the literature.

This series is about the gap between those two facts. The question is practical: **what should a working mathematician build, and how should they use it, so that an LLM-based system actually helps with research?** Every design choice below is tied to a published result, and every post ends with an exercise you can run against GPT, Claude or Gemini.

## The central idea

Almost every success listed above has the same shape:

$$
\text{cheap, unreliable generator} \;+\; \text{reliable verifier} \;+\; \text{search that exploits the gap between them.}
$$

The generator is a language model. The verifier varies:

* the Lean kernel (AlphaProof, Aristotle, Seed-Prover);
* a program that scores a construction (FunSearch, AlphaEvolve);
* exact computation;
* repeated, adversarial LLM review backed by human experts (the IMO 2025 pipelines, Aletheia).

How much you can trust the output depends almost entirely on the verifier. The series is organised around that idea: first understand what verifiers exist and what they guarantee, then compose them into a system.

## Contents

1. [**What actually works: the evidence up to 2026**](/posts/2026/12/agent-system/state-of-the-field/). Results, benchmarks and failures, with numbers and sources.
2. [**The core loop: generate, verify, refine**](/posts/2026/12/agent-system/generate-verify-refine/). Chain of thought, self-consistency, verifiers, test-time compute, and why self-correction without feedback fails.
3. [**Checking informal proofs**](/posts/2026/12/agent-system/checking-informal-proofs/). LLM referees, the Huang–Yang pipeline, ProofBench, and how to stop a referee from waving errors through.
4. [**Computation as a verifier**](/posts/2026/12/agent-system/computation/). Program-aided reasoning, counterexample search, and exact arithmetic.
5. [**Using the literature without inventing it**](/posts/2026/12/agent-system/literature/). Retrieval, fabricated citations, the "already in the literature" problem, and checking that a theorem applies.
6. [**Formal verification with Lean 4 and Mathlib**](/posts/2026/12/agent-system/lean/). LLM provers from GPT-f to Seed-Prover, autoformalization, and a kernel-in-the-loop prover.
7. [**Searching for constructions: FunSearch and AlphaEvolve**](/posts/2026/12/agent-system/evolutionary-search/). Evolving programs against an evaluator, plus a cap-set exercise.
8. [**Putting it together: a research agent**](/posts/2026/12/agent-system/research-agent/). A proof ledger, planner, worker and referee, human checkpoints, and a case study in birational geometry.
9. [**Evaluating your own system**](/posts/2026/12/agent-system/evaluation/). Contamination, saturation, pass@k, private problem sets, and honest comparisons.

## How to use this series

**If you only want to use chat interfaces,** read posts 1–3 and 5. Each has copy-paste prompts that work in ChatGPT, Claude or Gemini.

**If you want to build something,** download the [companion code](/files/math-research-agent/README.md). It needs Python 3.10+ and one API key. All the code shares a 100-line adapter, [`llm.py`](/files/math-research-agent/llm.py), so switching providers is a matter of setting `LLM_PROVIDER=openai|anthropic|google`. The plumbing is covered by [offline tests](/files/math-research-agent/test_offline.py) that use a fake model, so you can check your setup before spending anything.

**Running examples.** The examples come mainly from algebraic and birational geometry: (−1)-curves on blowups of ℙ², lines on cubic surfaces, and lattice computations with exceptional classes. They are complemented by research problems where checking is mechanical, such as cap sets and Erdős-type problems. One theorem runs through posts 3, 5, 6 and 8, the uniqueness of minimal models of surfaces. It is classical enough to check, but its proof has the structure of real research: a reduction to a common resolution, a negativity argument, and a descent step that is easy to wave away.

> **A note on dates and numbers.** This field moves monthly. Every quantitative claim links to its source and is stated as of that source's date. Model names in the code are December 2026 defaults; override them with `LLM_MODEL`.

## Key references

The individual posts give full references. These are the ones to start with:

* Romera-Paredes et al., [Mathematical discoveries from program search with large language models](https://doi.org/10.1038/s41586-023-06924-6), *Nature* 625 (2023). This is FunSearch.
* Huang & Yang, [Winning Gold at IMO 2025 with a Model-Agnostic Verification-and-Refinement Pipeline](https://arxiv.org/abs/2507.15855) (2025).
* Petrov et al., [Proof or Bluff? Evaluating LLMs on 2025 USA Math Olympiad](https://arxiv.org/abs/2503.21934) (2025).
* Hubert et al., [Olympiad-level formal mathematical reasoning with reinforcement learning](https://doi.org/10.1038/s41586-025-09833-y), *Nature* (2025). This is AlphaProof.
* Georgiev, Gómez-Serrano, Tao & Wagner, [Mathematical exploration and discovery at scale](https://arxiv.org/abs/2511.02864) (2025).
* Feng et al., [Towards Autonomous Mathematics Research](https://arxiv.org/abs/2602.10177) (2026). This is Aletheia.
* T. Tao's crowdsourced list of [general resources on AI and mathematics](https://terrytao.wordpress.com/2026/09/10/crowdsourcing-a-list-of-general-resources-on-ai-and-mathematics/) (2026).
