---
title: "6. Informal Verification and Critique"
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

Most research mathematics is not formalized yet. For a system to help on real proofs, it needs a reliable **verification gate** for natural-language arguments—one that catches bluffs *and* preserves valid partial progress rather than throwing everything away.

## 1. The generator–verifier gap and process supervision

* **Outcome verification.** Cobbe et al. ([arXiv:2110.14168](https://arxiv.org/abs/2110.14168)) trained verifiers to rank candidate GSM8K solutions and showed verification scales more effectively with data than fine-tuning the generator alone.
* **Process supervision.** Lightman et al., [*Let's Verify Step by Step*](https://arxiv.org/abs/2305.20050) (2023), showed that checking *each step* beats checking only the final answer: their process reward model solved **78%** of a representative MATH test subset. They released **PRM800K** (800,000 step-level human labels).
* **Formalizing the gap.** Song et al. ([*ICLR* 2025](https://arxiv.org/abs/2412.02674)) showed the generation–verification gap persists across compute scales—selection and verification pay off whenever spotting a mistake is easier than generating a flaw-free proof.

## 2. Why reflection fails without external signal

A common mistake is prompting a model *"Are you sure? Check your answer and fix any errors."* The evidence splits sharply:

* **Intrinsic self-correction (no new signal) hurts.** Huang et al., [*Large Language Models Cannot Self-Correct Reasoning Yet*](https://arxiv.org/abs/2310.01798) (*ICLR* 2024), tested ungrounded self-review on GSM8K: GPT-4 dropped **95.5% → 91.5% → 89.0%** over two rounds, and GPT-3.5 on CommonSenseQA plunged **75.8% → 38.1% → 41.8%**. Earlier positive reports had quietly relied on oracle labels to stop at the right round.
* **Feedback-grounded refinement helps.** [Reflexion](https://arxiv.org/abs/2303.11366) jumped from **80%** to **91%** pass@1 on HumanEval by revising after real unit-test errors. [Self-Refine](https://arxiv.org/abs/2303.17651) averaged ~**20% absolute** gains across 7 tasks when structured critiques supplied concrete discrepancies.

**Design rule:** never run a revision round unless it brings in new information—compiler output, a counterexample, a fetched theorem statement, or a *separately prompted* adversarial referee who does not share the solver's reasoning chain.

## 3. Evidence on LLM proof graders

* **Fine-grained rubrics beat binary judges.** Ma et al., [*ProofBench / ProofGrader*](https://arxiv.org/abs/2510.13888) (2025), graded 435 model-written solutions to 145 competition problems on a 0–7 scale. ProofGrader reached **MAE 0.926** against experts; selecting best-of-16 averaged **4.14/7**, versus **2.48** for a binary pass/fail judge and **4.62** for the human oracle.
* **Step-wise scrutiny exposes bluffs.** [IneqMath](https://arxiv.org/abs/2506.07927) (NeurIPS 2025) paired one final-answer judge with four step-level judges: top models fell by up to **65.5 points** (under **10%** overall).
* **Trained proof verifiers.** [DeepSeekMath-V2](https://arxiv.org/abs/2511.22570) (2025) trained an LLM verifier as reward model for a proof generator, achieving gold-level IMO 2025 and **118/120 on Putnam 2024**.
* **Multi-pass refereeing.** Huang & Yang ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)) lifted Gemini 2.5 Pro, Grok-4, and GPT-5 from **21.4%–38.1%** (best-of-32) to **5 of 6** on IMO 2025 via:
  1. Generate a rigor-focused solution.
  2. Self-improve once (extending the effective thinking budget).
  3. Fresh referee writes a bug report tagging each issue as **Critical Error** (breaks the chain) or **Justification Gap** (unproved step; assume and keep checking).
  4. *(Optional)* Review the bug report to drop false positives.
  5. Fix the proof from the report and loop back to step 3.
  6. **Accept only after 5 consecutive clean reports**; reject if a major issue persists for 10 iterations.

Even at the frontier, human experts remain the gold standard—on Aletheia's FirstProof evaluation ([arXiv:2602.21201](https://arxiv.org/abs/2602.21201)), experts themselves disagreed on one problem. An LLM referee *filters* broken proofs; it does not *certify* correct ones.

## 4. A copyable referee prompt (and preserving partial results)

Paste this into a fresh chat (ideally a *different model family* from the solver):

```text
You are a strict referee for a research mathematics journal. You do NOT fix proofs;
you find what is wrong or missing.

Procedure:
1. Restate the theorem being proved. Flag immediately if the proof proves a weaker
   statement, drops a hypothesis, or changes quantifiers.
2. Break the proof into numbered claims. For each give:
   - dependencies (earlier claims, cited results, assumptions),
   - status: OK / GAP (true or plausible, not justified here) / ERROR (false/invalid),
   - for GAP or ERROR: exact reason and, if possible, a counterexample to that step.
3. For every cited theorem, state its hypotheses and check each one holds here.
4. For a GAP, assume the claim holds and keep checking the rest of the proof.
Do not comment on style or praise.
End with exactly one line: VERDICT: PASS (no GAP, no ERROR) or VERDICT: FAIL.
```

**Preserve valid partial results.** On the surface uniqueness sketch from [post 2](/posts/2026/12/agent-system/state-and-context/), a good referee marks:

| # | Claim | Status | Action |
|---|---|---|---|
| 1 | Smooth common resolution p: W → X, q: W → Y exists | OK | keep (`Stacks 0C5H`) |
| 2 | K_W = p\*K_X + E_p = q\*K_Y + E_q, full exceptional supports | GAP | retrieve `0C5R` + prove blowup induction |
| 3 | E_p = E_q | GAP | write both signed negativity applications |
| 4 | p and q contract the same curves | OK given 2–3 | keep conditional on 2–3 |
| 5 | Hence X ≅ Y | **GAP (critical)** | create bounded `descend` obligation (`Stacks 0C5J`) |

Rather than discarding the entire proof, the gate upgrades step 1 and isolates step 5 as the exact missing bridge. (Alternatively, Route B from [post 3](/posts/2026/12/agent-system/planning-and-search/) avoids steps 3–4 altogether by choosing W *minimal* and contradicting −1 = K_W · C ≥ 0 for the last (−1)-curve C.)

## Exercise 6a: referee the surface sketch (chat)

Run the prompt from §4 in a fresh chat on the four-sentence sketch:

```text
THEOREM: Let X, Y be smooth projective surfaces over an algebraically closed field
with K_X, K_Y nef. Every birational map X --> Y is an isomorphism.

PROOF: Take a common resolution p: W -> X, q: W -> Y. Write K_W = p*K_X + E_p =
q*K_Y + E_q with E_p, E_q effective and exceptional. By the negativity lemma
E_p = E_q. Hence p and q contract the same curves, so X and Y are isomorphic.
```

Test it three times across two different model families. Count how often the referee wrongly returns `VERDICT: PASS`.

## Exercise 6b: cross-family verify–refine loop

[`ex06_verify_refine.py`](/files/math-research-agent/ex06_verify_refine.py) implements the Huang–Yang loop with optional cross-provider refereeing (`--referee-provider`, `--referee-model`) and tracks total API calls:

```bash
echo "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X and K_Y nef. Prove that every birational map X --> Y is an isomorphism." > true.txt
echo "Let X be a smooth projective surface such that every irreducible curve C on X has C^2 >= 0. Prove that K_X is nef." > false.txt
python ex06_verify_refine.py true.txt --referee-provider anthropic --referee-model claude-opus-5-5 --out true_run.md
python ex06_verify_refine.py false.txt --referee-provider anthropic --referee-model claude-opus-5-5 --out false_run.md
```

Check whether the false statement is rejected or falsely accepted, and whether the true statement actually contains a valid descent step.

## Exercise 6c: measure your referee's recall

Take 10 proofs you trust and inject one subtle error into each copy (drop a hypothesis, flip an inequality, swap ∀ and ∃, or hide a gap behind "clearly"). Run the referee prompt over all 20 items and compute recall (errors caught / 10) and false alarms (clean proofs marked FAIL / 10). Test whether using a *different* model family as referee improves recall.

---

[← 5. Literature retrieval and provenance](/posts/2026/12/agent-system/literature/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [7. Formal verification with Lean 4 →](/posts/2026/12/agent-system/lean/)
