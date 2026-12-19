---
title: "9. Multi-Agent and Human-in-the-Loop Coordination"
permalink: /posts/2026/12/agent-system/coordination/
redirect_from:
  - /posts/2026/12/agent-system/research-agent/
  - /posts/2026/08/agent-system/multiple-agent-cooperation/
  - /posts/2026/08/agent-system/inter-agent-communication/
  - /posts/2026/08/agent-system/human-in-the-loop/
  - /posts/2026/08/agent-system/research-workflow/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

It is easy to draw a diagram with six named agents ("Strategist", "Algebraist", "Verifier", "Librarian", "Writer", "Manager") chatting in a loop. The empirical literature from 2023–2026 is much more sober: **multi-agent systems deliver huge gains on decomposable breadth tasks and suffer catastrophic regressions on sequential reasoning.** This post reviews that evidence and gives a minimal coordination protocol that actually earns its cost.

## 1. Empirical evidence: when multi-agent helps vs. hurts

### Where collaboration helps

* **Multiagent debate.** Du et al. ([*ICML* 2024](https://arxiv.org/abs/2305.14325)) ran 3 agents for 2 rounds of critique. Versus a single agent, accuracy rose on Arithmetic (**67.0% → 81.8%**), Grade School Math (**77.0% → 85.0%**), Biographies (**66.0% → 73.8%**), and MMLU (**63.9% → 71.1%**).
* **Parallel research synthesis.** Anthropic's [*How we built our multi-agent research system*](https://www.anthropic.com/research/multi-agent-research-system) (Jun 2025) paired an Opus 4 lead agent with parallel Sonnet 4 subagents. It outperformed single-agent Opus 4 by **90.2%** on their internal research eval. Critically, on BrowseComp, token usage alone explained **80%** of variance—multi-agent systems burned **~15×** more tokens than chat (single agents used **~4×**). The gain came largely from spending more parallel tokens cleanly inside isolated contexts.
* **Hypothesis tournaments.** Google's [AI co-scientist](https://arxiv.org/abs/2502.18864) (*Nature* 2026) ran specialized agents to generate, critique, rank (via tournament), and evolve hypotheses, improving quality with test-time compute.
* **Generate–verify–revise research agents.** DeepMind's [Aletheia](https://arxiv.org/abs/2602.10177) (2026) kept roles narrow and tool-grounded, producing accepted solutions on FirstProof (6/10 by majority expert assessment) and several open Erdős problems.

### Where collaboration hurts

* **Scaling laws of agent collaboration.** Kim et al., [*Capable language models can outgrow the benefits of collaboration*](https://doi.org/10.1038/s42256-026-01268-y) (*Nature Machine Intelligence* 8, 2026; [arXiv:2512.08296](https://arxiv.org/abs/2512.08296)), tested **260 configurations** across 6 benchmarks, 5 architectures (single, independent, centralized, decentralized, hybrid), and 3 LLM families. Relative to a single agent, multi-agent systems ranged from **+80.8%** on decomposable financial reasoning down to **−70.0%** on sequential planning. Their predictive model identified the best architecture on **87%** of held-out configurations.
* **How multi-agent frameworks fail.** Cemri et al., [*Why Do Multi-Agent LLM Systems Fail? (MAST)*](https://arxiv.org/abs/2503.13657) (2025), analyzed **1,642 annotated traces** across 7 open-source frameworks and observed **41% to 86.7%** failure rates. From 150 traces (κ = 0.88), they cataloged **14 failure modes** in three groups: *system design issues*, *inter-agent misalignment*, and *task verification*.

**Takeaway:** do not split one tight, sequential proof step across five chattering personas. Do parallelize *independent* subtasks (exploring Route A vs. Route B, searching arXiv while running SymPy, sampling k candidates) and *separate* the referee from the solver.

## 2. Typed handoff protocols (not free-form chatter)

Free-form agent-to-agent conversation leaks speculation into later steps and hides responsibility. Replace it with **isolated contexts and typed JSON handoffs** (remember Anthropic's observation that subagents burn tens of thousands of tokens internally while returning **1,000–2,000 token** summaries):

```text
LEDGER (shared source of truth on disk)
   |
   +--> PLANNER  --[JSON: {obligation, type, approach, depends_on}]-->
   |
   +--> WORKER   (sees ONLY context + trusted facts + 1 obligation; NO chat history)
   |             type = prove   -> proof draft + <status>
   |             type = compute -> Python check -> exact result
   |             type = retrieve-> source quote + hypothesis table
   |             type = formalize-> Lean file -> kernel log
   |
   +--> REFEREE  (fresh call, ideally different model family; sees obligation + argument)
   |             returns bug report + VERDICT: PASS | FAIL
   |
   +--> [HUMAN GATE] --> update LEDGER (admit fact with depends_on, or record dead end)
```

Every boundary is explicit, inspectable, and replaceable. You can swap the worker model, upgrade the referee to another provider, or replace a proof worker with a Lean prover without rewriting the loop.

## 3. Four non-delegable human gates

As Terence Tao wrote in 2023 ([Microsoft AI Anthology](https://unlocked.microsoft.com/ai-anthology/terence-tao/)), AI *"when integrated with tools such as formal proof verifiers, internet search, and symbolic math packages"* can become a trustworthy research collaborator *"when used properly."* In practice, four decisions stay with the mathematician:

1. **Target approval.** Confirming the statement, hypotheses, and quantifier order before any search begins (prevents target drift and mis-formalization).
2. **Admitting informal facts.** Signing off before an unformalized `verified` proof step becomes a trusted foundation for later lemmas.
3. **Changing the conceptual frame.** When dead ends repeat, deciding to introduce a new definition, invariant, or viewpoint—something current agents rarely invent reliably inside a fixed ledger.
4. **Novelty and publication sign-off.** Confirming prior literature searches ([post 5](/posts/2026/12/agent-system/literature/)) and checking every claim in the final manuscript.

The hybrid success of [Erdős #1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) followed this exact division of labor: machines explored constructions, drafted arguments, and checked Lean proofs; humans steered, verified framing, and judged the final contribution.

## Exercise 9a: run the coordinated research loop

[`ex09_research_loop.py`](/files/math-research-agent/ex09_research_loop.py) connects the typed ledger (`ex08_memory_ledger.py`), a planner that skips duplicate dead ends, typed workers (`prove` and `compute` via `ex04_compute_check.py`), a cross-provider referee, and an `--interactive` human approval gate:

```bash
python ex09_research_loop.py init surfaces.json \
  --target "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X, K_Y nef. Every birational map phi: X --> Y is an isomorphism." \
  --context "Smooth integral projective surfaces. Cite Stacks tags where applicable."

python ex09_research_loop.py run surfaces.json --rounds 5 --interactive \
  --referee-provider anthropic --referee-model claude-opus-5-5
```

Watch the handoffs: approve or reject proposed sub-lemmas, check whether the referee blocks a hand-waved descent step, and inspect `surfaces.json` after each round.

## Exercise 9b: cross-model adversarial protocol (no code)

When working in chat UIs, enforce context isolation manually:
1. **Window A (Worker, e.g. GPT or Gemini):** solve one bounded obligation using only the trusted facts you paste in.
2. **Window B (Referee, e.g. Claude):** paste the obligation, trusted facts, and Window A's argument—plus the referee prompt from [post 6](/posts/2026/12/agent-system/checking-informal-proofs/). Never paste Window A's scratch thoughts or excuses.
3. **You (Gate):** if Window B returns `FAIL`, paste only the bug report back into Window A. Admit to `LEDGER.md` only after you agree with the final argument.

## Exercise 9c: decomposable vs. sequential ablation

Following Kim et al. (2026), test **one** multi-agent split versus a single strong prompt on two tasks of your own:
* a **decomposable** task (e.g. checking 5 independent special cases of a conjecture, or searching arXiv + zbMATH + Stacks in parallel), and
* a **sequential** task (e.g. a 6-step proof where each step depends tightly on the previous one).

Measure correctness *and* total tokens. Expect multi-agent isolation to shine on the first and add friction on the second.

---

[← 8. Memory, recovery, and adaptation](/posts/2026/12/agent-system/memory-and-recovery/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [10. Evaluation and birational case study →](/posts/2026/12/agent-system/evaluation-and-case-study/)
