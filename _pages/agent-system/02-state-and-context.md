---
title: "2. State and Context Representation"
permalink: /posts/2026/12/agent-system/state-and-context/
redirect_from:
  - /posts/2026/08/agent-system/context-engineering/
  - /posts/2026/08/agent-system/structured-output/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Imagine returning to a proof after a week away. Which helps more: a 40-page chat transcript mixing dead ends, typos, and partial lemmas, or a one-page card showing the **exact theorem**, what has actually been established, and the **one open step** still missing?

State representation is the first real engineering decision in a mathematical reasoning system. It decides what every later component—planner, tool worker, referee, memory—can see and rely on.

## 1. Why conversation history is not mathematical state

Two empirical findings explain why long chats fail on multi-step proofs:

* **Lost in the Middle.** Liu et al. ([*TACL* 12, 2024](https://arxiv.org/abs/2307.03172)) tested multi-document QA across 20- and 30-document contexts. When the relevant fact sat in the middle of the context, GPT-3.5-Turbo accuracy dropped by **more than 20%**—falling *below* its 56.1% closed-book baseline with no documents at all. Adding more documents past 20 yielded only ~1%–1.5% marginal gain.
* **Context as a finite attention budget.** Anthropic's [*Effective context engineering for AI agents*](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) (Sep 2025) frames this as *context rot*: as token count grows, recall degrades. Their practical remedies are compaction, structured note-taking outside the context window, and isolating sub-tasks so that a worker consuming tens of thousands of tokens returns a **1,000–2,000 token** distilled result.

In mathematics, context rot causes **target drift**: a model preserves the prose of earlier messages while quietly substituting an easier theorem—dropping an assumption ("smooth" → "normal"), reversing a quantifier order, or proving equality on an auxiliary space W instead of an isomorphism between X and Y.

## 2. The four components of a mathematical state

Do not start with a graph database. Start with a small, human-readable JSON (or Markdown) card containing four things:

1. **Locked Target Card.** The exact statement written once, plus explicit `assumptions` (field, characteristic, regularity, projectivity, the specific map φ) and `quantifiers`. Store a SHA-256 fingerprint (`target_sha256`) so no agent step can silently rewrite the theorem.
2. **Typed Facts.** Every intermediate result carries:
   * an ID (`F1`, `F2`, …),
   * its `status`: `human` (you vouched for it), `verified` (passed referee), `computed` (exact machine check), `formalized` (Lean kernel), or `claimed` (asserted in a draft, **not reusable yet**),
   * its `source` (locator, script, or referee report), and
   * its `depends_on` list (used for withdrawal in [post 8](/posts/2026/12/agent-system/memory-and-recovery/)).
3. **Typed Open Obligations.** Not a vague wish ("finish the proof"), but bounded tasks with a `type` telling the router/planner which tool fits:
   * `prove` — informal proof step,
   * `compute` — finite or symbolic check / counterexample search,
   * `retrieve` — locate a theorem and verify hypotheses,
   * `formalize` — translate and check a lemma in Lean,
   * `descend` — return implication from a reduced space back to the target.
4. **Dead Ends.** Failed approaches with their reasons, so the planner stops repeating them.

## 3. Structured interfaces buy determinism

An agent is most fragile at the handoff between steps: planner output → worker input → referee report → state update. Requiring **structured output** (JSON validated by a schema before anything executes) buys determinism right at those boundaries:

* If the planner emits invalid JSON or an unknown obligation type, reject and retry immediately rather than letting garbage enter the ledger.
* Never pass a `claimed` fact into a worker's trusted-facts list.
* Lock `target` programmatically from the original problem file, never from the model's paraphrase.

## 4. Worked example: turning a vague sketch into a state card

Consider our running theorem:

> **Target.** Let X and Y be smooth projective surfaces over an algebraically closed field of characteristic zero, with K_X and K_Y nef. Given a birational map φ: X ⇢ Y, prove that φ extends to an isomorphism.

Suppose a model returns this fluent but incomplete sketch:

> Choose a common resolution p: W → X and q: W → Y. Compare canonical divisors. By negativity, E_p = E_q. Hence X and Y are isomorphic.

Instead of asking *"try harder"*, convert it into a structured state:

| Claim / Obligation | Status / Type | Evidence needed | What it does NOT yet give |
|---|---|---|---|
| Smooth W with birational morphisms p, q, q = φ ∘ p exists | `claimed` (`retrieve`) | elimination of indeterminacy ([Stacks 0C5H](https://stacks.math.columbia.edu/tag/0C5H)) | any canonical comparison |
| K_W = p*K_X + E_p = q*K_Y + E_q with full exceptional support | `claimed` (`prove` + `retrieve`) | blowup formula + factorization into point blowups ([Stacks 0C5R](https://stacks.math.columbia.edu/tag/0C5R)) | equality E_p = E_q |
| E_p = E_q | `claimed` (`prove`) | two signed negativity-lemma applications using nefness of K_X, K_Y | a morphism X → Y |
| Same curves are contracted, so φ extends to an isomorphism | open (`descend`) | descent through point blowups ([Stacks 0C5J](https://stacks.math.columbia.edu/tag/0C5J)) + inverse identities | — |

The phrase **"hence"** vanished and became one bounded obligation of type `descend`. Notice also the word *given*: the target requires extending the *specific* map φ, not merely showing that X and Y are abstractly isomorphic.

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

Check item 1 word for word against your original problem. If the model dropped a hypothesis ("given φ", "smooth", "characteristic zero"), you caught target drift on step zero.

## Exercise 2b: enforce the state card with code

[`ex02_state_card.py`](/files/math-research-agent/ex02_state_card.py) automates extraction and validates three invariants: required keys exist, every fact status and obligation type is legal, and `target` still matches its SHA-256 fingerprint.

```bash
python ex02_state_card.py extract surface_problem.txt --sketch rough_sketch.txt --out state.json
python ex02_state_card.py validate state.json
python ex02_state_card.py validate state.json --strict   # fails if any fact is still 'claimed'
```

Inspect `state.json`. Try editing a single word in `"target"` and re-running `validate`—it should fail immediately with a fingerprint mismatch. From this point on, every module in the series operates on explicit state like this rather than on raw chat transcripts.

---

[← 1. Foundations and architecture](/posts/2026/12/agent-system/foundations/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [3. Planning, routing, and search →](/posts/2026/12/agent-system/planning-and-search/)
