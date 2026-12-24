---
title: "Part 8: Memory, Recovery, and Adaptation"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/memory-and-recovery/
redirect_from:
  - /posts/2026/08/agent-system/memory-management/
  - /posts/2026/08/agent-system/exception-recovery/
  - /posts/2026/08/agent-system/learning-and-adaptation/
  - /posts/2026/08/agent-system/goal-monitoring/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Real mathematical projects span days, weeks, or months. You close the laptop, return next Tuesday, spot a missing hypothesis in Lemma 2, and immediately need to know **which downstream results just collapsed**. A stateless chat loop cannot do that. This post covers memory architecture, storage choices, cascading dependency withdrawal, operational recovery, episodic adaptation, and stopping budgets.

![Four-tier CoALA memory and cascading dependency withdrawal DAG](/images/agent-system/08-memory-and-withdrawal.svg)

*Figure 8: Left — CoALA's four memory tiers mapped to mathematical research artifacts. Right — explicit `depends_on` edges let `ex08_memory_ledger.py` invalidate `F1` and transitively demote `F2` and `F3` to `needs_recheck`, while leaving unrelated fact `F4` untouched.*

## 1. Four kinds of memory (CoALA)

Sumers et al. ([CoALA, *TMLR* 2024](https://arxiv.org/abs/2309.02427)) organize language-agent memory into four distinct tiers. Each maps directly onto a mathematical research artifact:

| Memory tier | Analogy | Concrete research artifact | Lifetime |
|---|---|---|---|
| **Working** | RAM / active prompt | locked target + 1 active obligation + needed trusted statements | one LLM call |
| **Semantic** | curated textbook | `facts` ledger (`status`, `source`, `depends_on`) + verified papers | whole project |
| **Episodic** | lab notebook | `dead_ends` entries + archived run transcripts & referee reports | whole project |
| **Procedural** | toolbox | prompt templates, `ex04`/`ex07` scripts, proven Lean tactic patterns | across projects |

Dumping all four tiers into one rolling chat window guarantees context rot ([post 2](/posts/2026/12/agent-system/state-and-context/)). Separating them keeps working prompts tiny and makes every project artifact auditable.

## 2. External memory beats fixed context windows

* **MemGPT.** Packer et al. ([arXiv:2310.08560](https://arxiv.org/abs/2310.08560)) treated the LLM context window like RAM and external storage like disk, explicitly paging information in and out. On Deep Memory Retrieval (Multi-Session Chat), accuracy leaped from **38.7% $\to$ 66.9%** (GPT-3.5 Turbo), **32.1% $\to$ 92.5%** (GPT-4), and **35.3% $\to$ 93.4%** (GPT-4 Turbo).
* **Structured note-taking.** Anthropic's [*Effective context engineering for AI agents*](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (Sep 2025) highlights external file-based note-taking and periodic compaction as the most reliable mechanism for sustaining long-horizon tasks.

### Storage engineering comparison: pick the simplest tool that tracks dependencies

| Storage option | Good for | Blind spot |
|---|---|---|
| **Git-versioned JSON / Markdown** (`ex08_memory_ledger.py`) | small-to-medium projects (<500 facts); diffs, human editing, exact `depends_on` DAG | not ideal for searching 10,000 papers |
| **SQLite + FTS5** | thousands of notes, structured queries by MSC class, tag, or status | requires tiny schema/migration script |
| **Vector store (embeddings)** | fuzzy retrieval across thousands of PDFs/notes when wording differs | **cannot compute logical dependency closure!** |

**Rule:** use embeddings *only* to find candidate papers or related notes (semantic recall). Use an **exact directed acyclic graph** (`depends_on` IDs in JSON or SQLite) for proof truth and invalidation.

## 3. Operational recovery playbook

Long runs hit predictable operational faults. Handle them deterministically in code instead of hoping the LLM recovers gracefully:

| Failure | Cause | Deterministic recovery |
|---|---|---|
| Malformed JSON / missing `<json>` tag | unescaped LaTeX `\phi`, truncation | re-prompt once with exact parse error; if still bad, skip round & log |
| Rate limit / transient HTTP 5xx | API burst or network blip | exponential backoff with jitter (`llm.py` retries 3 times) |
| Subprocess timeout / OOM | runaway SymPy Gröbner basis or Lean `simp` loop | kill process after hard timeout (`60–600 s`), record as failed candidate |
| Mid-run crash / laptop sleep | lost connection or user abort | **persist ledger to disk after every single round** |
| Model silently edits target | prompt drift | SHA-256 lock (`ex02_state_card.py`) aborts immediately |
| Duplicate failed proposal | planner forgets previous dead end | `difflib` similarity guard ($\ge 0.80$) skips retry & notifies human |
| Upstream lemma refuted later | missing hypothesis noticed post-hoc | **cascading BFS withdrawal** (`withdraw_fact` below) |

## 4. Cascading dependency withdrawal

Suppose `F1` (*"smooth common resolution $W$ exists"*) supports `F2` (*"$E_p = E_q$ on $W$"*), which supports `F3` (*"$X \cong Y$"*). If you later discover a hypothesis failed in `F1`, deleting `F1` alone leaves `F2` and `F3` sitting in your ledger falsely labeled `verified`!

`withdraw_fact(ledger, fact_id, reason)` in [`ex08_memory_ledger.py`](/files/math-research-agent/ex08_memory_ledger.py) runs a breadth-first traversal over reversed `depends_on` edges:
1. Mark `F1` as `invalidated` with the withdrawal reason.
2. Visit every transitive dependent (`F2`, `F3`, ...).
3. Demote each dependent to `needs_recheck` (automatically excluded from `trusted_facts(ledger)`!) and push its statement back into `open`.
4. Leave independent facts (`F4`) untouched as `verified`.

Also watch for **cycles**: if a worker ever creates a circular argument (`F2` depends on `F3` and `F3` depends on `F2`), reject the write immediately rather than admitting it.

**Provenance quarantine invariant (preventing poisoned-KB cascades).** Never merge *agent-derived informal lemmas* (`status: "verified"`) into the same trust tier as *verified external literature* or *Lean-checked theorems* (`status: "formalized"`). Tag every fact with an explicit provenance tier (`literature_verified`, `kernel_checked`, `human_admitted`, or `agent_informal_passed`) so that a single slipped informal lemma cannot silently masquerade as ground truth across future autonomous sessions.

## 5. Adaptation from failure and stopping budgets

Without fine-tuning model weights, a system still adapts by curating its **episodic memory**:

* **Verbal reinforcement (Reflexion).** Shinn et al. ([*NeurIPS* 2023](https://arxiv.org/abs/2303.11366)) stored short natural-language post-mortems in episodic memory across retries, raising HumanEval pass@1 from **80%** to **91%**.
* **Database evolution.** FunSearch and [ShinkaEvolve](https://arxiv.org/abs/2509.19349) adapt by preserving top-scoring programs and reusing them as few-shot prompts ([post 3](/posts/2026/12/agent-system/planning-and-search/)).

### Before/after episodic lesson compression

Never stuff a 4,000-token failed transcript back into the planner's prompt. Compress it into a 3-line dead-end record:

* *Raw transcript (bad):* 3 pages of attempted canonical comparison, two wrong signs in the negativity lemma, referee report, aborted rewrite...
* *Compressed dead end (good):*
  * `obligation:` Conclude $X \cong Y$ from $E_p = E_q$
  * `approach:` Negativity lemma without explicit blowup descent
  * `reason:` Referee flagged missing descent step (`Stacks 0C5J`); retry only if choosing a minimal $W$ or proving full exceptional supports (`0C5R`) first.

### Stopping budgets & reset policies

Autonomous loops happily burn dollars circling one hard gap. Enforce three hard limits:
1. **Session round cap:** e.g. 5–10 rounds per run, forcing a checkpoint review.
2. **Per-obligation failure cap:** after 2–3 failed approaches on the same obligation, pause and escalate to **Human Gate 3** (frame change, [post 9](/posts/2026/12/agent-system/coordination/)).
3. **Novelty/progress check:** if two consecutive rounds neither close an obligation nor add a verified fact or new diagnostic counterexample, stop and rethink the decomposition.

## Exercise 8a: cross-session `LEDGER.md` in a chat project (no code)

In ChatGPT Projects, Claude Projects, or a Gemini Gem, upload a `LEDGER.md` file with sections `Target`, `Assumptions`, `Facts (ID, status, depends_on, source)`, `Open`, and `Dead ends`, and add:

```text
LEDGER.md is the single source of truth. At the start of every session:
1. Restate Target verbatim. Never substitute a weaker statement.
2. Check if any dead end covers the approach you want to try; if so, pick another.
3. Propose ONE open obligation and list which fact IDs it depends on.
At the end of every session, output the updated LEDGER.md. Mark new claims as
`claimed` (never `verified`). If an existing fact turns out to be wrong, mark it
`invalidated` and demote every fact that lists it in `depends_on` to `needs_recheck`.
```

Test it across two fresh sessions: deliberately invalidate a fact in session 1 and check whether session 2 correctly refuses to use its downstream dependents.

## Exercise 8b: cascading withdrawal in code

[`ex08_memory_ledger.py`](/files/math-research-agent/ex08_memory_ledger.py) implements the persistent JSON ledger, duplicate-approach guard, and transitive `withdraw`:

```bash
python ex08_memory_ledger.py init surfaces.json \
  --target "Every birational map between smooth projective surfaces with nef K is an isomorphism."
python ex08_memory_ledger.py add-fact surfaces.json \
  --statement "Smooth common resolution W exists" --status human --source "Stacks 0C5H"
python ex08_memory_ledger.py add-fact surfaces.json \
  --statement "E_p = E_q on W" --status verified --depends-on F1
python ex08_memory_ledger.py add-fact surfaces.json \
  --statement "X and Y are isomorphic" --status verified --depends-on F2
python ex08_memory_ledger.py add-fact surfaces.json \
  --statement "Unrelated lemma about cubic surfaces" --status verified

python ex08_memory_ledger.py withdraw surfaces.json F1 --reason "missing regularity check"
python ex08_memory_ledger.py status surfaces.json
```

Verify that `F1` is `invalidated`, `F2` and `F3` drop to `needs_recheck` and re-appear in `open`, and `F4` stays `verified`.

## Exercise 8c: test episodic adaptation

Take a stalled run transcript from [post 6](/posts/2026/12/agent-system/checking-informal-proofs/), compress it into one 3-line dead end, and run the planner in [`ex09_research_loop.py`](/files/math-research-agent/ex09_research_loop.py) *with* versus *without* that entry in `dead_ends`. Notice whether the planner switches strategies (e.g., from Route A to Route B) or re-proposes the same stalled step.

---

[← 7. Formal verification with Lean 4](/posts/2026/12/agent-system/lean/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [9. Multi-agent and human coordination →](/posts/2026/12/agent-system/coordination/)
