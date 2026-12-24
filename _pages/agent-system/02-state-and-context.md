---
title: "Part 2: State and Context Representation"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/state-and-context/
redirect_from:
  - /posts/2026/08/agent-system/context-engineering/
  - /posts/2026/08/agent-system/structured-output/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Imagine returning to a proof after a week away. Which helps more: a 40-page chat transcript mixing dead ends, typos, and abandoned notation, or a one-page card showing the **exact theorem**, what has actually been established, and the **one open step** still missing?

State representation is the first real engineering decision in a mathematical reasoning system. It decides what every later component—planner, tool worker, referee, memory—can see, trust, and modify.

![Raw chat transcript context rot versus structured mathematical state card](/images/agent-system/02-state-and-context-architecture.svg)

*Figure 2: Top — raw chat transcripts bury early hypotheses and intermediate lemmas in the middle of the context window, where recall degrades sharply (Lost in the Middle). Bottom — a structured state card isolates the locked target, assumptions, typed facts, open obligations, and dead ends so each call receives a small, clean slice.*

## 1. Why conversation history is not mathematical state

Two empirical findings explain why long chats degrade on multi-step proofs:

* **Lost in the Middle (historical baseline).** Liu et al. ([*TACL* 12, 2024](https://arxiv.org/abs/2307.03172)) tested multi-document QA across 20- and 30-document contexts. When the relevant fact sat in the middle of the context, GPT-3.5-Turbo accuracy dropped by **more than 20%**—falling *below* its **56.1%** closed-book baseline with zero documents. Adding more documents beyond 20 yielded only **~1.5%** marginal gain for GPT-3.5-Turbo and **~1%** for Claude-1.3. Newer long-context models soften the curve, but attention dilution over long traces persists.
* **Context as a finite attention budget.** Anthropic's [*Effective context engineering for AI agents*](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (Sep 2025) frames this as *context rot*: as token count grows, pairwise attention dilutes and recall degrades. Their remedies are compaction, structured file-based note-taking outside the prompt window, and isolating sub-tasks so that a worker consuming tens of thousands of tokens internally returns a **1,000–2,000 token** distilled result.

In mathematics, context rot shows up as **target drift**—a failure far subtler than forgetting a phone number:

1. **Silent hypothesis strengthening:** the model quietly assumes "$\kappa(X) \ge 0$" or "characteristic zero" because it makes a cited vanishing theorem work.
2. **Quantifier reordering or specialization:** proving "there exists a blowup where..." instead of "for every birational map...", or checking the case of surfaces over $\mathbb{C}$ when the target stated an arbitrary algebraically closed field.
3. **Auxiliary-space substitution:** proving $E_p = E_q$ on a common resolution $W$, then announcing the theorem on $X$ and $Y$ is finished.

None of these produce syntax errors or obvious nonsense. You catch them only by keeping the original statement, assumptions, and current obligations explicitly separated outside the prose.

## 2. The four components of mathematical state and the epistemic status machine

Do not start with a graph database. Start with a small, human-readable JSON card (easily tracked in Git) containing four compartments (with explicit `assumptions` locked inside the Target Card and drawn as a separate box in Figure 2 for visual clarity):

1. **Locked Target Card.** The exact theorem written once, plus explicit `assumptions` (field, characteristic, regularity, projectivity, fixed maps) and `quantifiers`. Store a SHA-256 fingerprint (`target_sha256`) computed from the original problem text so no agent step can silently rewrite the statement.
2. **Typed Facts.** Every intermediate statement carries an ID (`F1`, `F2`, ...), its `source`, its `depends_on` list (for cascading withdrawal in [post 8](/posts/2026/12/agent-system/memory-and-recovery/)), and a strict epistemic `status`:
   * `claimed` — asserted in a draft or sketch; **never passed to workers as trusted**.
   * `computed` — checked over a finite range or symbolically by exact code (always record the range or certificate).
   * `verified` — passed an independent adversarial referee (still informal; requires human sign-off for high-stakes use).
   * `formalized` — accepted by a proof-assistant kernel (Lean 4) with a locked statement and standard axioms only.
   * `human` — vouched for directly by the mathematician.
3. **Typed Open Obligations.** Bounded tasks rather than "finish the proof." Each carries a `type` that tells the router ([post 3](/posts/2026/12/agent-system/planning-and-search/)) which worker fits: `prove`, `compute`, `retrieve`, `formalize`, or `descend`, plus `return_to` naming the parent obligation or target.
4. **Dead Ends.** Failed routes with exact reasons, kept out of the working facts list so the planner sees what *not* to retry without drowning the worker in abandoned calculations.

### Legal status transitions

Treat fact admission like a tiny state machine enforced by code, not by polite prompt instructions:

| Current status | Allowed transition | Who/what authorizes it |
|---|---|---|
| *(new draft)* | $\to$ `claimed` | any solver or sketch extractor |
| `claimed` | $\to$ `computed` | exact Python/CAS checker returns verified certificate or range |
| `claimed` | $\to$ `verified` | fresh cross-family referee returns `PASS` (+ optional human gate) |
| `claimed` / `verified` | $\to$ `formalized` | Lean 4 kernel passes with unchanged header and standard axioms |
| *(any)* | $\to$ `human` | explicit mathematician override |
| `verified` / `computed` | $\to$ `needs_recheck` | upstream dependency invalidated ([post 8](/posts/2026/12/agent-system/memory-and-recovery/)) |
| *(any)* | $\to$ `invalidated` | counterexample found or referee/human finds fatal error |

**One iron rule:** a solver can never promote its own `claimed` statement to `verified`. That separation eliminates the most common form of self-delusion in multi-step proofs.

## 3. Context budgeting and compaction rules

Good state representation also keeps prompts *small*. When assembling a working prompt for one obligation:

1. **Always include:** the verbatim `target`, `assumptions`, `quantifiers`, and the single active obligation. (Position them at the very top or very bottom—never buried in the middle.)
2. **Include selectively:** only the *statements* (not full proofs!) of trusted facts the obligation needs, plus 1-line summaries of directly relevant dead ends.
3. **Archive everything else:** raw SymPy traces, multi-page referee debates, and rejected drafts stay on disk in log files, linked by path/ID.
4. **Compact after milestones:** when a sub-lemma closes, summarize its 3,000-token derivation into one ledger entry (`statement`, `status`, `source`, `depends_on`). Just like Anthropic's subagent summary rule (1,000–2,000 tokens returned from tens of thousands spent), the next stage reads the *result*, not the scratchpad.

## 4. Structured interfaces buy determinism

An agent pipeline is most fragile at the handoff between components: planner JSON $\to$ worker prompt $\to$ referee report $\to$ ledger update. Validating structured output before acting catches errors cheaply:

* **Reject missing or extra garbage keys:** if the planner drops `type` or invents `"status": "probably_true"`, reject and retry with the validation error message.
* **Never trust echoed targets:** in `ex02_state_card.py`, even after prompting the model to copy the target verbatim, Python *overwrites* `state["target"]` with the original file text and locks `target_sha256`.
* **Watch JSON escaping in LaTeX:** LLMs frequently emit unescaped backslashes (`\phi`, `\mathbb`) inside JSON strings, breaking `json.loads`. Either ask for plain ASCII math (`phi`, `P^2`, `K_X`) inside JSON metadata or extract LaTeX bodies outside JSON tags.

## 5. Worked example: a complete JSON target card

Here is the minimal-surface uniqueness theorem turned into a validated state card after inspecting the vague sketch (*"Take a common resolution $W$, compare canonical divisors, by negativity $E_p = E_q$, hence $X \cong Y$"*):

```json
{
  "target": "Let X and Y be smooth projective surfaces over an algebraically closed field, with K_X and K_Y nef. Given a birational map phi: X --> Y, prove that phi extends to an isomorphism.",
  "target_sha256": "<sha256 of whitespace-normalized target>",
  "assumptions": [
    "X, Y are integral smooth projective surfaces",
    "base field k is algebraically closed (characteristic zero is not required here)",
    "K_X and K_Y are nef",
    "phi: X --> Y is a fixed birational map (required isomorphism must extend phi)"
  ],
  "quantifiers": "forall k, X, Y, phi satisfying assumptions: exists isomorphism f: X -> Y extending phi",
  "facts": [
    {
      "id": "F1",
      "statement": "A smooth projective common resolution p: W -> X, q: W -> Y with q = phi o p exists.",
      "status": "claimed",
      "source": "sketch (needs Stacks 0C5H)"
    },
    {
      "id": "F2",
      "statement": "K_W = p*K_X + E_p = q*K_Y + E_q with E_p, E_q effective and E_p = E_q.",
      "status": "claimed",
      "source": "sketch (needs blowup formula + 0C5R + two signed negativity steps)"
    }
  ],
  "open": [
    {"id": "O1", "statement": "Verify hypotheses and cite resolution of indeterminacy for W.", "type": "retrieve", "return_to": "F1"},
    {"id": "O2", "statement": "Show E_p has strictly positive coefficient on every p-exceptional curve (and likewise E_q).", "type": "prove", "return_to": "F2"},
    {"id": "O3", "statement": "From equal contracted curves, prove q factors through p and p through q, giving inverse morphisms extending phi.", "type": "descend", "return_to": "target"}
  ],
  "dead_ends": []
}
```

Compare what happens next with this card versus the raw sketch: *"try harder to prove uniqueness"* becomes three bounded, routable tasks—`O1` goes to Stacks Project lookup, `O2` goes to a short blowup induction, and `O3` explicitly isolates the descent step that hides behind "hence."

Notice one subtle point about **characterizing the exact target**: our card asks for an isomorphism *extending the given $\phi$*, not merely "there exists some isomorphism $X \cong Y$." That distinction matters immediately if $X$ admits nontrivial automorphisms.

## Exercise 2a: extract and lock a target card (any chat model)

Paste this prompt into a chat alongside a theorem you are working on (and an optional rough proof sketch):

```text
Convert the problem and sketch below into a structured state card.
Do NOT prove anything yet.

Output:
1. Target (copied verbatim — do not simplify or weaken it).
2. Assumptions (bullet list: field, characteristic, category, positivity, fixed maps).
3. Quantifier order (explicit).
4. Facts from the sketch: label each as `claimed` (never `verified`) and note what
   evidence it still needs.
5. Open obligations: give each an ID, a precise statement, a type in
   {prove, compute, retrieve, formalize, descend}, and what it returns to.
6. Hidden assumptions or places where "hence"/"clearly" hides mathematical work.

PROBLEM:
<paste problem>

SKETCH (optional):
<paste sketch>
```

Check item 1 word for word against your original problem. If the model dropped a hypothesis ("given $\phi$", "smooth", "characteristic zero"), you caught target drift on step zero.

## Exercise 2b: enforce the state card with code

[`ex02_state_card.py`](/files/math-research-agent/ex02_state_card.py) automates extraction and validates required keys, legal statuses, legal obligation types, and the SHA-256 target lock:

```bash
python ex02_state_card.py extract surface_problem.txt --sketch rough_sketch.txt --out state.json
python ex02_state_card.py validate state.json
python ex02_state_card.py validate state.json --strict   # fails if any fact is still 'claimed'
```

Inspect `state.json`. Edit a single word in `"target"` (for example, delete `"characteristic zero"` or `"Given"`) and re-run `validate`—it should fail immediately with a fingerprint mismatch.

## Exercise 2c: *Lost-in-the-Middle* target-drift stress test

Take a theorem with a crucial subtle hypothesis (e.g. "normal, $\mathbb{Q}$-factorial" or "algebraically closed field of characteristic zero"). In a chat session:
1. Paste the theorem on turn 1.
2. Insert 6–8 turns of distracting algebraic calculations (unrelated blowups, intersection numbers, a failed lemma sketch).
3. Ask: *"Without scrolling up, restate our exact target theorem and all hypotheses, then finish the proof."*

Record which hypotheses survived verbatim and which vanished or mutated. Repeat in a *fresh* chat given only the compact JSON state card from Exercise 2b. The difference is the practical payoff of explicit state.

---

[← 1. Foundations and architecture](/posts/2026/12/agent-system/foundations/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [3. Planning, routing, and search →](/posts/2026/12/agent-system/planning-and-search/)
