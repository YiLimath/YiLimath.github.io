---
title: "8. Memory, Recovery, and Adaptation"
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

Real mathematical projects span days, weeks, or months. You close the laptop, return next Tuesday, discover a missing hypothesis in Lemma 2, and need to know **which later results still stand**. A stateless prompt loop cannot do that. This post covers memory architecture, cascading withdrawal, exception recovery, adaptation from failure, and stopping budgets.

## 1. Four kinds of memory (CoALA)

Sumers et al. ([CoALA, *TMLR* 2024](https://arxiv.org/abs/2309.02427)) organize agent memory into four types. In mathematical research, each maps to a distinct artifact:

| Memory type | Role in research | Concrete representation |
|---|---|---|
| **Working memory** | Active obligation, needed facts, current error log | the current prompt (small, curated) |
| **Episodic memory** | Past attempts, failed routes, referee critiques | `dead_ends` list + archived run transcripts |
| **Semantic memory** | Established facts, verified citations, definitions | `facts` ledger with provenance & `depends_on` + retrieved papers |
| **Procedural memory** | Reusable tactics, prompts, helper scripts, Lean templates | prompt templates, `ex04`/`ex07` scripts, Lean lemma snippets |

Mixing all four into one chat thread guarantees context rot ([post 2](/posts/2026/12/agent-system/state-and-context/)). Separating them lets each worker receive only the small slice it actually needs.

## 2. External memory beats fixed context windows

* **MemGPT.** Packer et al. ([arXiv:2310.08560](https://arxiv.org/abs/2310.08560)) treated the LLM context window like RAM and external storage like disk, paging facts in and out explicitly. On Deep Memory Retrieval (Multi-Session Chat), accuracy jumped from **38.7% → 66.9%** (GPT-3.5 Turbo), **32.1% → 92.5%** (GPT-4), and **35.3% → 93.4%** (GPT-4 Turbo).
* **Structured note-taking.** Anthropic's [*Effective context engineering for AI agents*](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (Sep 2025) highlights external file-based note-taking and compaction as the most reliable way to sustain multi-hour runs without degrading recall.

**Why a structured ledger beats vector-only RAG for proofs.** Vector similarity can retrieve *"a lemma that sounds related to E_p = E_q"*. It cannot answer the logical question *"which admitted facts depend on F1?"* For proof dependencies, explicit `depends_on` IDs in a JSON file outperform embeddings.

## 3. Dependency withdrawal and exception recovery

Every real system hits two kinds of failure: **operational** and **mathematical**.

**Operational failures (handle deterministically in code):**
* malformed JSON or missing `<json>` tag → re-prompt once with the validation error, then skip the round;
* API rate limits or transient network errors → exponential backoff (`llm.py` retries 3 times);
* runaway SymPy/Lean/checker subprocess → hard timeout (e.g. 60–600 s), treated as a failed candidate;
* crashes mid-run → save the ledger to disk **after every round**.

**Mathematical failures (cascading withdrawal):**
Suppose `F1` ("common resolution W exists") supports `F2` ("E_p = E_q on W"), which supports `F3` ("X ≅ Y"). Now suppose you notice an assumption was missing in `F1`. Deleting `F1` alone leaves `F2` and `F3` masquerading as `verified`!

A dependency-aware ledger runs **BFS/DFS withdrawal**:
1. Mark `F1` as `invalidated` with the reason.
2. Walk all downstream edges `depends_on` transitively (`F2`, `F3`).
3. Demote every dependent fact to `needs_recheck` and re-insert its statement into `open`.
4. Leave unrelated facts (`F4`) untouched as `verified`.

## 4. Adaptation and goal monitoring (knowing when to stop)

Without fine-tuning weights, a system can still *adapt* across attempts:

* **Verbal reinforcement (episodic adaptation).** [Reflexion](https://arxiv.org/abs/2303.11366) (*NeurIPS* 2023) stored concise natural-language failure summaries in episodic memory, improving HumanEval pass@1 from **80%** to **91%**. In our ledger, every failed attempt records `(obligation, approach, reason)` in `dead_ends`, and the planner checks similarity before re-proposing it.
* **Evolutionary adaptation.** FunSearch and [ShinkaEvolve](https://arxiv.org/abs/2509.19349) adapt by keeping the highest-scoring programs in a persistent database and feeding them back as few-shot examples ([post 3](/posts/2026/12/agent-system/planning-and-search/)).

**Goal monitoring & termination rules.** Autonomous loops easily burn tokens circling the same gap. Set three hard stops before starting:

1. **Round budget:** max iterations per session (e.g. 5–10 rounds).
2. **Per-obligation failure cap:** after 2–3 failed approaches on the same obligation, pause and ask the mathematician for a hint or a better decomposition.
3. **Duplicate-approach guard:** if a newly proposed `(obligation, approach)` closely resembles a recorded dead end, skip or escalate instead of running it again.

## Exercise 8a: a cross-session `LEDGER.md` in a chat project (no code)

In ChatGPT Projects, Claude Projects, or a Gemini Gem, upload a `LEDGER.md` file with sections `Target`, `Assumptions`, `Facts (ID, status, depends_on, source)`, `Open`, and `Dead ends`, and add these project instructions:

```text
LEDGER.md is the single source of truth. At the start of every session:
1. Restate Target verbatim. Never substitute a weaker statement.
2. Check if any dead end covers the approach you want to try; if so, pick another.
3. Propose ONE open obligation to work on and list which fact IDs it depends on.
At the end of every session, output the updated LEDGER.md. Mark new claims as
`claimed` (never `verified`). If an existing fact turns out to be wrong, mark it
`invalidated` and demote every fact that lists it in `depends_on` to `needs_recheck`.
```

Test it across two separate sessions: intentionally break a fact in session 1 and verify session 2 catches its downstream dependents.

## Exercise 8b: cascading withdrawal in code

[`ex08_memory_ledger.py`](/files/math-research-agent/ex08_memory_ledger.py) implements the persistent JSON ledger, duplicate-approach checking, and transitive `withdraw`:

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

Confirm that `F1` becomes `invalidated`, `F2` and `F3` drop to `needs_recheck` and return to `open`, and `F4` stays `verified`.

## Exercise 8c: turn a failure into reusable episodic memory

After any failed run from [post 6](/posts/2026/12/agent-system/checking-informal-proofs/), ask a model to compress the entire transcript into one 3-line dead-end entry (`obligation`, `approach`, `why it failed`). Compare re-running the planner *with* vs. *without* that entry in `dead_ends`—does it pick a genuinely different route (e.g. Route B with a minimal common resolution)?

---

[← 7. Formal verification with Lean 4](/posts/2026/12/agent-system/lean/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [9. Multi-agent and human coordination →](/posts/2026/12/agent-system/coordination/)
