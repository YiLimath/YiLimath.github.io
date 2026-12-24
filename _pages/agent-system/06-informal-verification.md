---
title: "Part 6: Informal Verification and Critique"
last_updated: 2026-12-24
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

Most research mathematics is not formalized yet. For a system to help on real proofs, it needs a **verification gate** for natural-language arguments—one that catches bluffs *and* preserves valid partial progress rather than throwing everything out and restarting from scratch.

![Adversarial verification and partial-admission loop](/images/agent-system/06-verify-refine-pipeline.svg)

*Figure 6: Huang–Yang style verification-and-refinement loop. Generation is isolated from a fresh cross-family referee that tags issues as CRITICAL or GAP, preserves valid partial steps on failure, and accepts only after $K$ consecutive clean passes.*

## 1. The generator–verifier gap and process supervision

Why does adding a separate checker help at all? Because in mathematics, checking a proposed argument is frequently easier than inventing one—the **generation–verification gap**:

* **Outcome verification.** Cobbe et al. ([arXiv:2110.14168](https://arxiv.org/abs/2110.14168)) trained verifiers to score candidate GSM8K solutions and showed that verification scales more effectively with additional data than fine-tuning the generator alone.
* **Process supervision.** Lightman et al., [*Let's Verify Step by Step*](https://arxiv.org/abs/2305.20050) (2023), compared outcome-only scoring against step-by-step scoring on MATH. Process supervision beat outcome supervision decisively, solving **78%** of a representative MATH test subset. They released **PRM800K** (800,000 step-level human labels).
* **Persistence across scale.** Song et al., [*Mind the Gap*](https://arxiv.org/abs/2412.02674) (*ICLR* 2025), formalized the generation–verification gap and showed a variant of it scales monotonically with pretraining FLOPs. Better generators still leave headroom for independent checking.

## 2. Why reflection fails without external signal

The naive version of verification is *"Are you sure? Review your answer and fix any mistakes."* The literature splits cleanly between *ungrounded* and *grounded* reflection:

* **No new signal: accuracy drops.** Huang et al., [*Large Language Models Cannot Self-Correct Reasoning Yet*](https://arxiv.org/abs/2310.01798) (*ICLR* 2024), asked models to revise their own reasoning with no external feedback:
  * GPT-4 on GSM8K fell **95.5% $\to$ 91.5% $\to$ 89.0%** over two rounds.
  * GPT-3.5 on GSM8K fell **75.9% $\to$ 75.1% $\to$ 74.7%**.
  * GPT-3.5 on CommonSenseQA plunged **75.8% $\to$ 38.1% $\to$ 41.8%**.
  * Earlier positive reports had relied on *oracle stopping labels* to stop right before the model talked itself out of a right answer.
* **With external signal: accuracy climbs.** [Reflexion](https://arxiv.org/abs/2303.11366) (*NeurIPS* 2023) lifted HumanEval pass@1 from **80%** to **91%** by revising after real unit-test errors. [Self-Refine](https://arxiv.org/abs/2303.17651) (*NeurIPS* 2023) averaged ~**20% absolute** gains across 7 tasks when structured critiques pinpointed concrete flaws.

**Design rule:** never run a revision round unless it brings in information the solver did not already have—compiler diagnostics, a computed counterexample, a fetched theorem statement, or a *fresh, separately prompted* referee who never saw the solver's scratchpad.

## 3. Evidence on LLM proof graders (and the $K$-pass rule)

* **Fine-grained rubrics beat binary judges.** Ma et al., [*ProofBench / ProofGrader*](https://arxiv.org/abs/2510.13888) (2025), had experts grade 435 solutions from Gemini-2.5-Pro, o3, and R1 across 145 competition problems (0–7 scale). ProofGrader achieved **MAE 0.926** against experts; selecting best-of-16 averaged **4.14/7**, versus **2.48** for a binary pass/fail judge and **4.62** for the human oracle—closing **78%** of the gap.
* **Step-wise scrutiny exposes bluffs.** [IneqMath](https://arxiv.org/abs/2506.07927) (NeurIPS 2025) combined 1 final-answer judge with 4 step-level judges across 29 LLMs: top models scored **under 10%** overall, dropping by up to **65.5 points** from final-answer accuracy.
* **Trained proof verifiers.** [DeepSeekMath-V2](https://arxiv.org/abs/2511.22570) (2025) trained an LLM proof verifier and used it as the reward model for the generator, rewarding the generator for finding and fixing its own flaws before finalizing. With scaled test-time compute it reports gold-level IMO 2025 and **118/120 on Putnam 2024**.
* **Model-agnostic multi-pass refereeing.** Huang & Yang ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)) raised Gemini 2.5 Pro, Grok-4, and GPT-5 from **31.6%, 21.4%, and 38.1%** (best-of-32) to **5 of 6** on IMO 2025 with six steps:
  1. Generate a rigor-focused solution.
  2. Self-improve once (extending the effective thinking budget past single-pass limits such as 32,768 tokens).
  3. Fresh referee writes a bug report, tagging **Critical Error** (breaks logic) vs. **Justification Gap** (unproved step; *assume and keep checking*).
  4. *(Optional)* Review the bug report and drop false alarms.
  5. Correct the proof using the report and loop back to step 3.
  6. **Accept after 5 consecutive clean verifications**; reject if a major issue persists for 10 iterations.

### Probabilistic intuition for $K$ consecutive passes

Suppose a referee misses a real flaw with probability $p$ on any single independent run. Under an **optimistic i.i.d. lower bound**, requiring $K$ consecutive passes drives the slip-through probability down to $p^K$ (if $p = 0.3$, then $K = 5$ gives $0.3^5 \approx 0.0024$).

**Two caveats matter in practice:**
1. *Errors are strongly correlated, not independent.* Repeated calls to the same model family on the same draft share blind spots—a persuasive bluff can pass 5/5 times, collapsing the $p^K$ bound. Decorrelate runs with a **different model family**, fresh context, and adversarial prompt framing.
2. *False alarms compound too.* If a pedantic referee flags a valid step with probability $q$ per run, the probability a *correct* proof survives $K$ consecutive runs is $(1-q)^K$ (at $q = 0.2$, $0.8^5 \approx 0.33$!). That is why Huang & Yang added optional Step 4 (*bug-report review*) and let the solver rebut false alarms explicitly rather than blindly rewriting good arguments.

Human experts remain the final reference point—even on Aletheia's FirstProof evaluation ([arXiv:2602.21201](https://arxiv.org/abs/2602.21201)), experts disagreed on Problem 8. An LLM referee *filters* bad drafts; it does not *certify* correctness.

## 4. Five common proof errors to hunt for (with geometry examples)

Generic advice ("be rigorous") catches surface typos. Aim the referee specifically at the five errors LLMs commit most often in research proofs:

| Error class | Concrete example | How the referee catches it |
|---|---|---|
| **Hand-waved descent / "hence"** | "$E_p = E_q$, hence $X \cong Y$" | flag every "hence / clearly / it follows" that changes the space or object |
| **Unchecked hypothesis** | applying Kodaira vanishing in char $p > 0$, or `0C5R` to 3-folds | list every cited theorem's hypotheses and check each against the Target Card |
| **Sign error in inequalities** | writing $E_q - E_p$ is $p$-nef with the wrong sign in the negativity lemma | substitute a concrete blowup ($\pi: \mathrm{Bl}_p \mathbb{P}^2 \to \mathbb{P}^2$, $E^2 = -1$) to check signs |
| **Quantifier swap / missing case** | forgetting $\mathbb{P}^2$ and ruled surfaces in "no $(-1)$-curves $\implies K_X$ nef" | ask the referee to build a counterexample to each intermediate claim |
| **Circular dependency** | assuming $f$ is a morphism to show $E_p = E_q$ gives a morphism | require numbered claims with explicit dependency lists |

## 5. Bottom-up chunked verification for multi-page proofs

Handing a 12-page proof to one referee call invites skimming. Instead, verify **bottom-up by lemma**:
1. Extract the dependency DAG of lemmas (`L1`, `L2`, ..., `Main`).
2. Verify each leaf lemma `Li` first with **only** the Target Card context and `Li`'s proof.
3. Verify each higher lemma with **only the statements** (not the proofs) of its already-checked dependencies plus its own proof.
4. Once all lemmas pass, run one final assembly check confirming the lemmas actually combine to prove the locked `target` (preventing target drift).

## 6. Copyable referee prompt & preserving partial results

Paste into a fresh chat (ideally a *different model family* from the solver):

```text
You are a strict referee for a research mathematics journal. You do NOT fix proofs;
you find what is wrong or missing.

Procedure:
1. Restate the theorem being proved. Flag immediately if the proof proves a weaker
   statement, drops a hypothesis, or changes quantifiers.
2. Split the proof into numbered claims. For each claim give:
   - dependencies (earlier claim numbers, cited theorems, assumptions),
   - status: OK / GAP (plausible or true, not justified here) / ERROR (false/invalid),
   - for GAP or ERROR: exact reason, and if possible a counterexample to the step.
3. For every cited theorem, state its hypotheses and verify each holds here.
4. For a GAP, assume the claim holds and keep checking the rest.
Do not comment on style. Do not praise.
End with exactly one line: VERDICT: PASS (no GAP, no ERROR) or VERDICT: FAIL.
```

**Preserve valid partial results.** On the minimal-surface sketch, a good referee returns:

| # | Claim | Status | Gate action |
|---|---|---|---|
| 1 | Smooth common resolution $p: W \to X, q: W \to Y$ exists | OK | **keep** (`Stacks 0C5H`) |
| 2 | $K_W = p^{\ast}K_X + E_p = q^{\ast}K_Y + E_q$, full exceptional supports | GAP | open obligation: `0C5R` + blowup induction |
| 3 | $E_p = E_q$ | GAP | open obligation: two signed negativity steps |
| 4 | $p$ and $q$ contract the same curves | OK given 2–3 | **keep conditional** on 2–3 |
| 5 | Hence $X \cong Y$ | **GAP (critical)** | open bounded descent obligation (`type: "descend"`, `0C5J`) |

You keep what worked and turn the failure into one sharply bounded task.

## Exercise 6a: referee the surface sketch (chat)

Paste the referee prompt from §6 into a fresh chat, then submit:

```text
THEOREM: Let X, Y be smooth projective surfaces over an algebraically closed field
with K_X, K_Y nef. Every birational map X --> Y is an isomorphism.

PROOF: Take a common resolution p: W -> X, q: W -> Y. Write K_W = p*K_X + E_p =
q*K_Y + E_q with E_p, E_q effective and exceptional. By the negativity lemma
E_p = E_q. Hence p and q contract the same curves, so X and Y are isomorphic.
```

Run it three times across two different model families. Count how often any model wrongly returns `VERDICT: PASS`.

## Exercise 6b: cross-family verify–refine loop

[`ex06_verify_refine.py`](/files/math-research-agent/ex06_verify_refine.py) implements the full loop with optional cross-provider refereeing and call counting:

```bash
echo "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X and K_Y nef. Prove that every birational map X --> Y is an isomorphism." > true.txt
echo "Let X be a smooth projective surface such that every irreducible curve C on X has C^2 >= 0. Prove that K_X is nef." > false.txt
python ex06_verify_refine.py true.txt --referee-provider anthropic --referee-model claude-opus-5-5 --out true_run.md
python ex06_verify_refine.py false.txt --referee-provider anthropic --referee-model claude-opus-5-5 --out false_run.md
```

Check whether `false.txt` is rejected (or falsely accepted!) and whether `true.txt` actually contains a complete descent step or Route B's $(-1)$-curve contradiction.

## Exercise 6c: measure your referee's recall on planted errors

Create `planted.jsonl` with pairs of clean proofs and one-error mutations (dropped hypothesis, sign flip, quantifier swap, hand-waved step, wrong dimension, missing exceptionality), then run:

```python
import json, re
from llm import complete

REFEREE = open("referee_prompt.txt", encoding="utf-8-sig").read()

def verdict(problem, proof, provider=None):
    report = complete(f"THEOREM:\n{problem}\n\nPROOF:\n{proof}", REFEREE, provider=provider)
    found = re.findall(r"VERDICT:\s*(PASS|FAIL)", report, flags=re.I)
    return found[-1].upper() if found else "NONE"

cases = [json.loads(line) for line in open("planted.jsonl", encoding="utf-8-sig") if line.strip()]
errs = [c for c in cases if c["has_error"]]
ok = [c for c in cases if not c["has_error"]]
tp = sum(verdict(c["problem"], c["proof"]) == "FAIL" for c in errs)
fp = sum(verdict(c["problem"], c["proof"]) == "FAIL" for c in ok)
print(f"recall (caught planted errors): {tp}/{len(errs)} | false alarms: {fp}/{len(ok)}")
```

Run it with `provider` matching the solver versus a *different* family, and measure which error classes from §4 slip through most often.

---

[← 5. Literature retrieval and provenance](/posts/2026/12/agent-system/literature/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [7. Formal verification with Lean 4 →](/posts/2026/12/agent-system/lean/)
