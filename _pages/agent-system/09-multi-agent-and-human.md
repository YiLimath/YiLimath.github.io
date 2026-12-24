---
title: "Part 9: Multi-Agent and Human-in-the-Loop Coordination"
last_updated: 2026-12-24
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

It is tempting to draw a slide with six named personas ("Strategist", "Algebraist", "Geometer", "Referee", "Librarian", "Editor") debating freely in a chat room. The empirical evidence from 2023–2026 is much more disciplined: **multi-agent systems win big on decomposable breadth tasks and suffer steep regressions on tightly coupled sequential reasoning.** This post reviews that evidence, maps known multi-agent failure modes to real mathematical bugs, and defines a minimal typed-handoff orchestrator with four non-delegable human gates.

![Multi-agent scaling evidence and typed handoff orchestrator with human gates](/images/agent-system/09-coordination-and-human-gates.svg)

*Figure 9: Left — empirical scaling from Kim et al. (Nature Machine Intelligence 2026) showing +80.8% on decomposable tasks vs. −70.0% on sequential planning, plus Anthropic's token multiplier and MAST failure rates. Right — isolated typed handoffs with four human gates.*

## 1. Empirical evidence: when multi-agent helps vs. hurts

### Where collaboration helps

* **Multiagent debate.** Du et al. ([*ICML* 2024](https://arxiv.org/abs/2305.14325)) ran 3 agents for 2 rounds of critique. Versus a single agent, accuracy rose on Arithmetic (**67.0% $\to$ 81.8%**), Grade School Math (**77.0% $\to$ 85.0%**), Biographies (**66.0% $\to$ 73.8%**), and MMLU (**63.9% $\to$ 71.1%**), plus Chess Move Validity (**29.3% $\to$ 45.2%**).
* **Parallel research synthesis.** Anthropic's [*How we built our multi-agent research system*](https://www.anthropic.com/research/multi-agent-research-system) (Jun 2025) paired a Claude Opus 4 lead agent with parallel Sonnet 4 subagents. It beat single-agent Opus 4 by **90.2%** on Anthropic's internal research eval. Crucially, on BrowseComp, three factors explained **95%** of variance, with **token usage alone explaining 80%**—single agents burned **~4×** and multi-agent systems **~15×** more tokens than normal chat. Parallel subagents earned their cost because isolated contexts let the system spend more tokens cleanly without context rot.
* **Hypothesis tournaments.** Google's [AI co-scientist](https://arxiv.org/abs/2502.18864) (Gottweis et al., arXiv 2025) used specialized agents to generate, critique, rank (via tournament), and evolve hypotheses, improving quality with test-time compute (with AML drug-repurposing candidates validated in vitro).
* **Narrow-role research agents.** DeepMind's [Aletheia](https://arxiv.org/abs/2602.10177) (2026) kept roles crisp (generate, verify, revise, plus tools), reaching 6/10 on FirstProof by majority expert assessment and autonomous solutions to several open Erdős problems.

### Where collaboration hurts

* **Scaling laws of collaboration.** Kim et al., [*Capable language models can outgrow the benefits of collaboration*](https://doi.org/10.1038/s42256-026-01268-y) (*Nature Machine Intelligence* 8, 2026; [arXiv:2512.08296](https://arxiv.org/abs/2512.08296)), evaluated **260 configurations** across 6 benchmarks, 5 canonical architectures (single, independent, centralized, decentralized, hybrid), and 3 LLM families. Relative performance versus a single agent swung from **+80.8%** on decomposable financial reasoning down to **−70.0%** on sequential planning. Their predictive scaling model identified the best architecture on **87%** of held-out configurations.
* **Failure taxonomy (MAST).** Cemri et al., [*Why Do Multi-Agent LLM Systems Fail?*](https://arxiv.org/abs/2503.13657) (2025), annotated **1,642 traces** across 7 open-source multi-agent frameworks, observing **41% to 86.7%** failure rates. From 150 traces ($\kappa = 0.88$), they identified **14 failure modes** in arXiv v1 (expanded to 16 in the revised OpenReview version) across three categories: *system design issues*, *inter-agent misalignment*, and *task verification*.

## 2. Mapping MAST's failure categories to mathematical bugs

| MAST category | Concrete bug in a math system | Structural fix |
|---|---|---|
| **System design issues** | Ambiguous role boundaries: Planner starts writing half-proofs; Worker silently invents a new theorem target; no termination cap | Strict JSON schema per role, SHA-256 locked target (`ex02_state_card.py`), hard round & failure budgets (`ex08_memory_ledger.py`) |
| **Inter-agent misalignment** | Sign convention mismatch ($K_W = p^{\ast}K_X + E_p$ vs. $-E_p$); Worker ignores Referee's specific `[GAP]`; subagents overwrite shared notes | Explicit `context` conventions passed to every call; typed handoff packets; only the orchestrator writes to the ledger |
| **Task verification** | Same model family shares blind spots; Referee grades a paraphrased target; premature "all done!" before assembly step | Separate fresh cross-provider Referee (`--referee-provider`); pass locked `target` verbatim; require final assembly check |

Notice how none of these bugs are fixed by adding a *seventh* agent or writing "please collaborate carefully" in the prompt. They are fixed by deterministic **contracts and isolation**.

## 3. Four topologies compared

| Topology | Token multiplier | Best mathematical use case | Avoid when |
|---|---|---|---|
| **Single agent + tools** | ~1×–4× | tightly coupled sequential proof step, quick SymPy/Lean check | exploring many unrelated hypotheses or big literature sweeps |
| **Parallel breadth (independent)** | ~N× | sampling $k$ solutions, testing Route A vs. Route B, searching arXiv + zbMATH + Stacks in parallel | steps depend heavily on each other's exact notation |
| **Generator–referee separation** | ~3×–8× | informal proofs requiring adversarial scrutiny ([post 6](/posts/2026/12/agent-system/checking-informal-proofs/)) | problem has a direct exact checker (use the checker instead!) |
| **Centralized planner–workers–ledger** | ~10×–15×+ | multi-session research projects combining proofs, CAS, retrieval, and Lean | short, single-lemma questions |

**Typed handoff rule (not free-form chatter).** Remember Anthropic's context-engineering finding: subagents should spend tens of thousands of tokens internally if needed, and return a **1,000–2,000 token** structured artifact (`<json>`, `<status>`, or a Lean file + kernel log). Free-form conversation between agents leaks speculation downstream and makes audits impossible.

## 4. Cross-provider diversity and audit logging

When assigning roles, **mix model families** whenever budget allows: e.g., Gemini or GPT as Planner/Worker and Claude as Referee (or vice versa). Different pretraining mixtures and RL objectives reduce correlated blind spots at nearly zero engineering cost—`llm.complete(prompt, provider=..., model=...)` supports per-call switching out of the box.

Log every single handoff to disk: timestamp, role, provider, model ID, exact prompt hash or text, raw reply, verdict, and token/character count. When a "verified" fact later breaks, an audit log tells you *which* referee passed it so you can update your evaluation suite ([post 10](/posts/2026/12/agent-system/evaluation-and-case-study/)).

## 5. Four non-delegable human gates (and anti-rubber-stamp packets)

Terence Tao wrote in 2023 ([Microsoft AI Anthology](https://unlocked.microsoft.com/ai-anthology/terence-tao/)) that AI *"when integrated with tools such as formal proof verifiers, internet search, and symbolic math packages"* would by 2026, *"when used properly,"* be *"a trustworthy co-author in mathematical research."* Four decisions belong firmly with the mathematician:

1. **Gate 1 — Target lock.** Approve the exact theorem, hypotheses, and quantifiers before spending compute.
2. **Gate 2 — Informal fact admission.** Approve any unformalized `verified` lemma before other lemmas build on it.
3. **Gate 3 — Conceptual frame change.** When repeated dead ends stall progress, decide whether to introduce a new definition, invariant, or viewpoint.
4. **Gate 4 — Novelty & publication sign-off.** Verify prior literature searches and sign off on every claim in the final paper.

**Design human-gate packets so you don't rubber-stamp.** Asking a busy mathematician to read 8 pages of raw model prose invites skimming. Present a compact 10-line admission packet instead:

```text
[ADMISSION REQUEST -> F2]
Statement   : If W is minimal and p is not an isomorphism, the last (-1)-curve C of p
              is not contracted by q.
Depends on  : F1 (Stacks 0C5H, 0C5R)
External ref: Stacks Tag 0C5J (hypotheses checked: E exceptional of 1st kind, contraction exists)
Checks run  : Referee (cross-family) PASS; no counterexample on toy Bl_r P^2 cases
Load-bearing: Contradiction with minimality of W if q factors through contraction of C.
Action      : [a] admit as verified  [h] admit as human  [r] reject to dead_ends
```

## Exercise 9a: run the coordinated research loop

[`ex09_research_loop.py`](/files/math-research-agent/ex09_research_loop.py) wires together the dependency-aware ledger (`ex08_memory_ledger.py`), a planner with duplicate-dead-end protection, typed workers (`prove` and `compute` via `ex04_compute_check.py`), a cross-provider referee, and the `--interactive` human gate:

```bash
python ex09_research_loop.py init surfaces.json \
  --target "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X, K_Y nef. Every birational map phi: X --> Y is an isomorphism." \
  --context "Smooth integral projective surfaces. Cite Stacks tags where applicable."

python ex09_research_loop.py run surfaces.json --rounds 5 --interactive \
  --referee-provider anthropic --referee-model claude-opus-5-5
```

Approve or reject proposed splits, watch whether the referee stops a hand-waved descent step, and inspect `surfaces.json` after each round.

## Exercise 9b: cross-model adversarial protocol (no code)

In chat UIs, enforce isolation manually:
1. **Window A (Worker, e.g. GPT or Gemini):** solve one bounded obligation using *only* the trusted facts you paste in.
2. **Window B (Referee, e.g. Claude):** paste the locked obligation, trusted facts, Window A's argument, and the referee prompt from [post 6](/posts/2026/12/agent-system/checking-informal-proofs/). Never paste Window A's scratchpad or apologies.
3. **You (Human Gate):** on `FAIL`, paste only the bug report back into Window A. Admit to `LEDGER.md` only when you agree with the final proof.

## Exercise 9c: decomposable vs. sequential ablation

Following Kim et al. (2026), compare a **single strong prompt** against a **split multi-agent workflow** on two tasks from your own work:
* **Decomposable:** checking 5 independent special cases of a conjecture, or querying arXiv, zbMATH, and Stacks in parallel and merging results.
* **Sequential:** writing a 6-step proof where every step depends tightly on the previous step's notation and sign conventions.

Measure both correctness *and* total tokens spent. Expect context isolation to help clearly on the first and add friction (or regressions) on the second.

---

[← 8. Memory, recovery, and adaptation](/posts/2026/12/agent-system/memory-and-recovery/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [10. Evaluation and birational case study →](/posts/2026/12/agent-system/evaluation-and-case-study/)
