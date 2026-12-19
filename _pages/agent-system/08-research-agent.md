---
title: "8. Putting It Together: A Research Agent"
permalink: /posts/2026/12/agent-system/research-agent/
redirect_from:
  - /posts/2026/08/agent-system/memory-management/
  - /posts/2026/08/agent-system/multiple-agent-cooperation/
  - /posts/2026/08/agent-system/math-research-case-study/
  - /posts/2026/08/agent-system/research-workflow/
  - /posts/2026/08/agent-system/human-in-the-loop/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Posts 2–7 each built one kind of verifier: a vote, a referee, a computation, a literature check, a kernel, an evaluator. A research agent is a loop that **decides which verifier to use next** and **remembers what has been established**. This post describes a minimal architecture, shows how it relates to published systems, and runs it on the surface problem from post 3.

## 1. What published research agents look like

* **Aletheia** (DeepMind, [arXiv:2602.10177](https://arxiv.org/abs/2602.10177)): a generator, a verifier and a reviser, all running on an advanced Gemini Deep Think model, with tool use including search. Its results (post 1) came with heavy human involvement in checking, and its Erdős case study ([arXiv:2601.22401](https://arxiv.org/abs/2601.22401)) devotes as much attention to literature identification as to proof.
* **AI co-scientist** (Google, [arXiv:2502.18864](https://arxiv.org/abs/2502.18864)): several specialised agents generate, critique, rank (by tournament) and evolve hypotheses. Quality improves with test-time compute.
* **Huang–Yang** ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)): the same pattern stripped to its minimum, one model in different roles.

T. Tao predicted in 2023 that AI "when integrated with tools such as formal proof verifiers, internet search, and symbolic math packages" would by 2026, "when used properly", be "a trustworthy co-author in mathematical research" ([Microsoft AI Anthology](https://unlocked.microsoft.com/ai-anthology/terence-tao/)). The important words are *integrated with tools* and *used properly*. The design below is one way to do both.

## 2. A minimal architecture

```text
                 +------------------- LEDGER (JSON, on disk, human-editable) -------------------+
                 |  target | context | facts (verified/human) | open | dead ends | sources       |
                 +-----------------------------------------------------------------------------+
                        ^ read                                   | update (after checks)
                        |                                        |
   PLANNER  -->  picks one obligation + approach  -->  WORKER  -->  REFEREE  -->  [HUMAN gate]
                                                       |  prove (post 2-3)
                                                       |  compute (post 4)
                                                       |  search literature (post 5)
                                                       |  formalize (post 6)
                                                       |  construct (post 7)
```

**The ledger is the state, not the chat history.** Conversation history mixes the target with discarded attempts, and long contexts degrade attention. A short structured record, with the exact target, the facts established so far and what supports each, what is still open, and what has failed and why, is what lets a fresh model, or you a week later, pick up the work. It also prevents the two most common failures: **target drift**, where the agent proves a nearby statement, and **retrying dead ends**.

**Each fact carries its status.** `verified` means it passed the referee; `human` means you vouched for it. A fact the worker merely *claims* never enters the ledger. Only verified or human facts can be used in later rounds.

**The planner picks a single obligation.** A bounded task ("show q factors through the contraction of C") gets a much better attempt than "prove the theorem".

**The referee is a separate call, preferably to a different model family** (post 3).

**There are human gates where errors are expensive:**

* approving the target statement (mis-statement makes everything downstream worthless);
* admitting facts into the ledger;
* any claim of novelty (post 5);
* the final proof.

**Budgets and stopping rules.** Set a maximum number of rounds and a maximum number of failures per obligation. Stop and think yourself when the dead-ends list starts repeating.

## 3. The reference implementation

[`ex08_research_loop.py`](/files/math-research-agent/ex08_research_loop.py) is about 200 lines. One round:

```python
plan     = planner(ledger)                         # JSON: obligation, approach, optional new sub-lemmas
argument = worker(plan, facts=verified(ledger))    # may only use verified/human facts
status   = tag(argument, "status")                 # PROVED / DISPROVED / STUCK
if status == "STUCK":
    ledger.dead_ends.append(plan + reason);  return
report   = referee(plan.obligation, argument, facts=verified(ledger))   # fresh call
if PASS(report) and human_approves():
    ledger.facts.append({statement, argument, report, status: "verified"})
else:
    ledger.dead_ends.append(plan + report)
save(ledger)                                       # after every round
```

It deliberately leaves out several things you will want for real work: tool-using workers (wire in `ex04`, `ex05`, `ex06` as worker types), parallel attempts, and different models for different roles. Each is a few lines once the ledger exists.

## 4. Case study: the minimal-surface theorem through the ledger

Initialise the ledger with the target and conventions:

```bash
python ex08_research_loop.py init surfaces.json \
  --target "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X, K_Y nef. Every birational map phi: X --> Y is an isomorphism." \
  --context "Surfaces are integral, smooth, projective. (-1)-curve = smooth rational curve C with C^2 = -1. Cite Stacks tags where possible."
python ex08_research_loop.py run surfaces.json --rounds 6 --interactive
```

Below is what a good run's ledger looks like after a few rounds, abridged. It is a *hand-written illustration of the intended state*, not the transcript of a particular model.

```json
{
  "target": "Let X, Y be smooth projective surfaces ... Every birational map phi: X --> Y is an isomorphism.",
  "facts": [
    {"id": "F1", "status": "human",
     "statement": "There is a smooth projective W with birational morphisms p: W -> X, q: W -> Y, q = phi o p, p a composition of point blowups.",
     "source": "Stacks 0C5H (resolution of indeterminacy), 0C5R (factorization)"},
    {"id": "F2", "status": "verified",
     "statement": "If W is chosen minimal and p is not an isomorphism, the exceptional curve C of the last blowup in p is not contracted by q.",
     "source": "Stacks 0C5J (a morphism contracting C factors through the contraction), contradicting minimality"},
    {"id": "F3", "status": "verified",
     "statement": "For C as in F2: K_W . C = -1 and q^*K_Y . C + E_q . C >= 0, where K_W = q^*K_Y + E_q.",
     "source": "C is a (-1)-curve; projection formula; K_Y nef; C not in Supp E_q"}
  ],
  "open": ["Assemble: F2 + F3 give a contradiction, so p is an isomorphism; by symmetry q is too."],
  "dead_ends": [
    {"obligation": "Show E_p = E_q via the negativity lemma, then conclude X = Y",
     "reason": "referee: equality of discrepancy divisors does not by itself give a morphism X -> Y; descent is missing (GAP at 'hence')."}
  ]
}
```

Three things to notice:

1. **The dead end is recorded with its reason.** The negativity route from post 3 is not wrong, but it is incomplete. Recording *why* stops the planner from proposing it again and points to what is missing: descent.
2. **Facts cite their sources by stable locator.** This is the hypothesis table from post 5, built into the state.
3. **The assembly step is small.** Once F2 and F3 are verified, the target is three lines. Most of the system's value went into finding the right decomposition: choose W minimal, look at the last (−1)-curve.

## 5. Practical advice

* **Mix model families across roles.** For example, use one provider as worker and another as referee. Set `LLM_PROVIDER` per call (the `complete()` function accepts `provider=` and `model=`).
* **Log everything.** Save prompts, model ids, dates and full outputs. When a "verified" fact turns out to be wrong, you need to find out which referee passed it.
* **Run independent attempts in parallel.** Huang–Yang and Aletheia both run several independent attempts. Cheap diversity beats one long chain.
* **Keep the ledger human-readable and edit it.** When you see the right idea before the agent does, add it as a `human` fact. The system is a collaborator, not an oracle.
* **Know when the agent is not the tool.** If the problem needs a new definition or a new viewpoint, the agent will search the space you gave it. That is valuable, but it is not the same as changing the space.

## Exercise 8a: run the loop

Run the case study above with `--interactive` and two different providers. Compare the ledgers. Which facts did each find? Did either propose the negativity route, and did the referee stop it? Edit the ledger by hand (add a `human` fact, or delete a bad one) and resume.

## Exercise 8b: a ledger in a chat project (no code)

In ChatGPT Projects, Claude Projects or a Gemini Gem, put this in the project instructions and keep the ledger as a project file you update after each session:

```text
You are my research collaborator. The file LEDGER.md is the single source of truth.
At the start of every session:
1. Restate the target from LEDGER.md verbatim. Never work on a different statement.
2. List the open obligations and propose ONE to work on, with an approach not listed
   under "Dead ends".
At the end of every session, output an updated LEDGER.md with sections:
Target | Context | Facts (each with status: verified / human / claimed, and source) |
Open | Dead ends (with reasons) | Sources (with stable locators).
Mark anything you have not verified as "claimed". Never upgrade "claimed" to "verified"
yourself; only a separate referee pass or I can do that.
```

Run a referee pass from post 3 in a *separate* chat before upgrading any fact.

## Exercise 8c: add a computational worker

Extend `ex08_research_loop.py` so that the planner can choose `"type": "compute"`. Route those obligations to `run_checker` from `ex04_compute_check.py` instead of the proof worker, and record the result as a fact with status `computed` and the code attached. Test it on an obligation from your own work that has a finite check: a small case, a lattice computation like those in post 4, or an explicit example.

---

[← 7. Searching for constructions](/posts/2026/12/agent-system/evolutionary-search/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [9. Evaluating your own system →](/posts/2026/12/agent-system/evaluation/)
