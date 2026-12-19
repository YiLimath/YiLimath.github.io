---
title: "3. Checking Informal Proofs"
permalink: /posts/2026/12/agent-system/checking-informal-proofs/
redirect_from:
  - /posts/2026/08/agent-system/verification-gate/
  - /posts/2026/08/agent-system/reflection/
  - /posts/2026/08/agent-system/birational-proof-workshop/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Most research mathematics will not be formalized soon. If an LLM system is going to help with real proofs, it needs some way to check **informal** arguments. This post covers what is known about LLMs as proof referees, how the strongest pipelines structure verification, and a referee design you can use today. It then works through a proof from birational geometry.

## 1. What the evidence says

**Graders agree with experts on average, but not on every proof.** Ma et al., ["Reliable Fine-Grained Evaluation of Natural Language Math Proofs"](https://arxiv.org/abs/2510.13888) (2025), built ProofBench: 145 competition problems and 435 model-written solutions, each graded 0–7 by experts. Their best LLM grader, ProofGrader, had a mean absolute error of 0.926 points against the experts. As a *selector*, choosing the best of 16 candidates, it averaged 4.14/7. A simple pass/fail judge averaged 2.48, and choosing with the experts' grades gave 4.62. The detailed grader therefore recovers most of the gap, and **fine-grained rubrics beat yes/no judgments**.

**Final-answer checking hides most errors.** [IneqMath](https://arxiv.org/abs/2506.07927) (NeurIPS 2025) graded inequality proofs with one final-answer judge and four step-level judges. Top models scored under 10% overall, a drop of up to 65.5 points from final-answer accuracy.

**Verification can be trained.** [DeepSeekMath-V2](https://arxiv.org/abs/2511.22570) (2025) trained a proof verifier and used it as the reward for the proof generator. The generator is rewarded for finding and fixing its own issues. With scaled test-time compute it reports 118/120 on Putnam 2024 and gold-level performance on IMO 2025.

**Human experts remain the reference point.** "Proof or Bluff" ([arXiv:2503.21934](https://arxiv.org/abs/2503.21934)), the IMO 2025 grading, and the Aletheia FirstProof evaluation ([arXiv:2602.21201](https://arxiv.org/abs/2602.21201)) all used human graders. In FirstProof the experts *disagreed* on one of the six problems counted as solved. An LLM referee filters out bad proofs; it does not certify good ones.

## 2. Anatomy of a good referee

Huang & Yang's verifier ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855), §2) sets out the essential ideas:

* **Separate the roles.** The verifier is a separate call that does not see the solver's reasoning, only the problem and the proof.
* **Classify the issues.** A *critical error* breaks the logical chain. A *justification gap* is a step that may be true but is not proved.
* **Don't stop at the first gap.** For a gap, assume the step and keep checking, so one report finds many issues.
* **Demand consistency.** Accept only after several consecutive clean reports. Their pipeline used five.

Practice, and the sources in post 1, add four more rules:

1. **Decompose before verifying.** A twelve-page proof checked in one pass gets a superficial review. Split it into lemmas, each with explicit hypotheses and conclusion, and verify each lemma separately with only the earlier lemma *statements* in context. A verifier with a smaller context is more careful.
2. **Use a referee from a different model family.** A model shares its own blind spots. Having a Gemini proof checked by Claude or GPT, or the other way round, is cheap.
3. **Ask for attacks, not opinions.** "For each non-trivial step, try to construct a counterexample to the step as stated" works better than "Is this correct?"
4. **Measure the referee.** Plant known errors in correct proofs and see how many it catches (Exercise 3b). A referee you haven't measured gives you no information.

## 3. A referee prompt you can copy

This works in any chat interface. Paste it as the first message, then the problem and proof.

```text
You are a strict referee for a research mathematics journal. You do not fix proofs;
you find what is wrong or missing.

Procedure:
1. Restate the theorem being proved in your own words. If the proof actually proves
   a different statement (weaker, special case, different quantifiers), say so first.
2. Split the proof into numbered steps. For each step give:
   - the claim,
   - what it depends on (earlier steps, cited results, hypotheses),
   - status: OK / GAP (true but not justified here) / ERROR (false or invalid),
   - for GAP or ERROR: the precise reason, and, if possible, a counterexample to the
     step as written.
3. For every cited theorem, state its hypotheses and check that each one holds here.
4. If you mark a step GAP, assume it and continue checking the rest.
Do not comment on style. Do not praise.
End with exactly one line: VERDICT: PASS (no GAP, no ERROR) or VERDICT: FAIL.
```

## 4. Worked example: uniqueness of minimal models of surfaces

This is the running example for the series, a classical theorem whose proof has the structure of a research argument.

> **Theorem.** Let X and Y be smooth projective surfaces over an algebraically closed field, with K_X and K_Y nef. Then every birational map φ: X ⇢ Y is an isomorphism.

(See e.g. Beauville, *Complex Algebraic Surfaces*, Ch. II–V; Hartshorne, *Algebraic Geometry*, Ch. V §5; or Birkar's [lecture notes](https://arxiv.org/abs/1210.2670) for the general MMP point of view.)

Here is a sketch of the kind a model typically produces:

> Take a common resolution p: W → X, q: W → Y. Write K_W = p\*K_X + E_p = q\*K_Y + E_q with E_p, E_q effective and exceptional. By the negativity lemma E_p = E_q. Hence p and q contract the same curves, so X ≅ Y.

Every sentence is roughly right, and the proof is incomplete. A good referee report looks like this:

| # | Claim | Status | Reason |
|---|---|---|---|
| 1 | A smooth W with birational morphisms p, q exists, with q = φ∘p | OK | elimination of indeterminacy for surfaces |
| 2 | K_W = p\*K_X + E_p, where E_p is effective and *every* p-exceptional curve appears with positive coefficient | GAP | needs p factored into point blowups and the blowup formula for K at each step |
| 3 | E_p = E_q | GAP | "by negativity" is not an argument; it needs the negativity lemma applied to E_q − E_p in *both* directions, with the nefness of K_X and K_Y used explicitly |
| 4 | p and q contract the same curves | OK given 2–3 | supports of E_p and E_q coincide |
| 5 | Hence X ≅ Y | **GAP (critical step)** | "contract the same curves ⇒ isomorphic" needs a descent argument: q must factor through p (rigidity or Zariski's main theorem), and the induced morphism X → Y must be shown to be an isomorphism compatible with φ |

Step 5 hides the real content. A complete argument avoids steps 3–4 entirely:

> Choose W *minimal* among common resolutions. If p is not an isomorphism, its last blowup has an exceptional (−1)-curve C ⊂ W. If C were also q-exceptional, q would factor through the contraction of C (Castelnuovo, plus the universal property of blowups), contradicting minimality. So q(C) is a curve. Then
> $$ -1 = K_W\cdot C = q^{*}K_Y\cdot C + E_q\cdot C \;\ge\; K_Y\cdot q_{*}C + 0 \;\ge\; 0, $$
> using that C ⊄ Supp E_q and that K_Y is nef. This is a contradiction, so p is an isomorphism; by symmetry so is q.

The referee's job was not to find this argument. It was to **refuse to accept "hence"**, and to point at the exact step where the work lies. With that report, the next request to the solver is a bounded one: "prove that q factors through p, or find a (−1)-curve argument". This is how verification drives the loop in practice.

## Exercise 3a: referee the sketch

Paste the referee prompt from §3 into a chat, then:

```text
THEOREM: Let X, Y be smooth projective surfaces over an algebraically closed field
with K_X, K_Y nef. Every birational map X --> Y is an isomorphism.

PROOF: Take a common resolution p: W -> X, q: W -> Y. Write K_W = p*K_X + E_p =
q*K_Y + E_q with E_p, E_q effective and exceptional. By the negativity lemma
E_p = E_q. Hence p and q contract the same curves, so X and Y are isomorphic.
```

Did the referee flag step 5? Run it three times and with two different models. **Count how often it says PASS.** Any PASS is a referee failure you have now measured.

## Exercise 3b: measure your referee's recall

Take correct proofs you trust, such as textbook proofs you can paste in. Make a copy of each with one planted error: drop a hypothesis, flip an inequality, swap ∀ and ∃, or claim "clearly" for a hard step. Then:

```python
import json, re
from llm import complete

REFEREE = open("referee_prompt.txt").read()   # the prompt from section 3

def verdict(problem, proof):
    report = complete(f"THEOREM:\n{problem}\n\nPROOF:\n{proof}", REFEREE)
    found = re.findall(r"VERDICT:\s*(PASS|FAIL)", report)
    return found[-1] if found else "NONE"

cases = [json.loads(l) for l in open("planted.jsonl")]  # {"problem","proof","has_error"}
tp = sum(c["has_error"] and verdict(c["problem"], c["proof"]) == "FAIL" for c in cases)
fp = sum(not c["has_error"] and verdict(c["problem"], c["proof"]) == "FAIL" for c in cases)
n_err = sum(c["has_error"] for c in cases)
print(f"caught {tp}/{n_err} planted errors; {fp} false alarms on correct proofs")
```

Ten pairs are enough to learn something. A hypothesis worth testing: local errors such as a flipped inequality are caught more often than a **missing hypothesis** (a theorem applied outside its scope), because spotting the second requires knowing the cited theorem precisely. Repeat with `LLM_PROVIDER` set to a different family for the referee than for the solver, and compare.

---

[← 2. The core loop](/posts/2026/12/agent-system/generate-verify-refine/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [4. Computation as a verifier →](/posts/2026/12/agent-system/computation/)
