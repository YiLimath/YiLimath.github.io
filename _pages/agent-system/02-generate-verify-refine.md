---
title: "2. The Core Loop: Generate, Verify, Refine"
permalink: /posts/2026/12/agent-system/generate-verify-refine/
redirect_from:
  - /posts/2026/08/agent-system/plan-and-execute/
  - /posts/2026/08/agent-system/reasoning/
  - /posts/2026/08/agent-system/core-loop/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Every system in this series is built from one loop: **sample candidates, check them, use what the check tells you to produce better candidates.** This post covers what the literature says about each part of that loop, and the main mistake to avoid, which is asking a model to check itself with no new information.

## 1. One sample is the wrong unit

A language model defines a distribution over solutions. If you ask once and read the answer, you are sampling that distribution once. Two quantities matter:

* **pass@1**: the probability that a single sample is correct;
* **coverage**, or **pass@k**: the probability that *at least one* of k samples is correct.

Brown et al., ["Large Language Monkeys"](https://arxiv.org/abs/2407.21787) (2024), measured coverage across four orders of magnitude of samples and found it grows roughly log-linearly. On SWE-bench Lite, one open model went from 15.9% with one sample to 56% with 250, above the single-sample state of the art of 43%. **The correct answer is often in the distribution; the problem is finding it.** That is a verification problem.

The unbiased estimator of pass@k from n ≥ k samples with c correct, from Chen et al., ["Evaluating Large Language Models Trained on Code"](https://arxiv.org/abs/2107.03374) (2021), is

$$
\text{pass@}k = 1 - \binom{n-c}{k}\Big/\binom{n}{k}.
$$

## 2. Selecting among samples

How you pick the answer out of many samples depends on what kind of check you have.

**Majority vote.** If the problem has a short final answer, sample several reasoning chains and take the most common answer. Wang et al., ["Self-Consistency"](https://arxiv.org/abs/2203.11171) (ICLR 2023), report +17.9 points on GSM8K over single-chain [chain-of-thought](https://arxiv.org/abs/2201.11903) prompting. Voting needs no extra model, but Brown et al. show it **plateaus after a few hundred samples**: the right answer can be present but outvoted.

**A learned verifier.** Cobbe et al., ["Training Verifiers to Solve Math Word Problems"](https://arxiv.org/abs/2110.14168) (2021), trained a model to score candidate solutions and picked the highest-scoring one. They found verification scales better with data than fine-tuning the generator.

**A step-level verifier.** Lightman et al., ["Let's Verify Step by Step"](https://arxiv.org/abs/2305.20050) (2023), compared *outcome* supervision (is the final answer right?) with *process* supervision (is each step right?). Process supervision was clearly better: their process reward model solved 78% of a representative MATH subset. They released 800,000 step-level human labels as [PRM800K](https://github.com/openai/prm800k).

**Search.** Instead of sampling complete solutions, expand partial ones and prune with a value estimate. [Tree of Thoughts](https://arxiv.org/abs/2305.10601) raised GPT-4 on the Game of 24 from 4% to 74%. Snell et al., ["Scaling LLM Test-Time Compute Optimally"](https://arxiv.org/abs/2408.03314) (2024), found that adapting the strategy to each problem, choosing between revision and search, is **more than 4× more efficient than best-of-N**. With matched compute, a small model plus search beat a model 14× larger on problems where the small model had some chance of success.

The common thread is the **generation–verification gap** (Song et al., [ICLR 2025](https://arxiv.org/abs/2412.02674)). Sampling and selection help exactly when checking a solution is easier than producing one. In mathematics that is usually true for answers and for formal proofs. For informal proofs it is only partly true, which is why post 3 exists.

## 3. Refinement needs new information

The appealing idea is "ask the model to review its answer and fix the mistakes." The evidence is split, and the split is informative.

* **No external signal: it hurts.** Huang et al., ["Large Language Models Cannot Self-Correct Reasoning Yet"](https://arxiv.org/abs/2310.01798) (ICLR 2024), asked models to review and revise their own GSM8K answers with no feedback. GPT-4 fell from 95.5% to 91.5% to 89.0% over two rounds. Earlier positive results had quietly used oracle labels to decide *when* to stop.
* **With an external signal: it helps.** [Reflexion](https://arxiv.org/abs/2303.11366) reached 91% on HumanEval (GPT-4: 80%) by revising after running unit tests. [Self-Refine](https://arxiv.org/abs/2303.17651) works best where its feedback picks up something concrete.

**The rule: a revision step is only worth its cost if it brings in information the generator did not have.** That information can be a compiler error, a failing test case, a computed counterexample, or a critique from a *separately prompted* referee who is instructed to find faults. "Are you sure?" brings in nothing.

## 4. The loop for proofs

Proofs have no short answer to vote on, so the verifier has to read the argument. The clearest public recipe is Huang & Yang's pipeline ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)), which took Gemini 2.5 Pro, Grok-4 and GPT-5 from 21–38% (best of 32) to 5 of 6 IMO 2025 problems:

1. **Generate** a solution with a prompt that demands rigour.
2. **Self-improve** once. In effect this extends the thinking budget, which the authors found too small for IMO problems in a single pass.
3. **Verify.** A separate call writes a bug report, labelling each issue a *critical error* or a *justification gap*.
4. *(Optional)* **Review the report** and remove false alarms.
5. **Correct** the proof using the report, then go back to step 3.
6. **Accept** after five consecutive clean verifications; **reject** if major issues persist for ten iterations.

Step 3 supplies the new information. Step 6 is the important design decision: one clean review is cheap to get by luck, but five in a row is much harder. Post 3 looks at how reliable the referee is.

## 5. Design rules from this post

1. **Sample several times, and log every sample**, not just the selected one. The other samples tell you how uncertain the system is.
2. **Choose the strongest verifier the problem allows:** exact answer, then computation, then a formal kernel, then a step-level referee, then a vote.
3. **Every refinement round must bring in a new signal.** If it doesn't, stop.
4. **Accept only after repeated success**, and set a budget for rejection.
5. **Measure pass@k as well as pass@1.** A gap between them means better selection would pay off.

## Exercise 2a: self-consistency by hand (any chat model)

Open five *fresh* chats (no shared memory) and paste the same prompt in each:

```text
Let X be the blowup of P^2 at 8 points in general position, with exceptional curves
E_1, ..., E_8. How many (-1)-curves C on X satisfy C . E_1 = 1? Reason carefully,
then give the final answer on its own line.
```

The answer is **126**. Writing C = aH − Σ bᵢEᵢ, the (−1)-curves on this del Pezzo surface of degree 1 are exactly the classes with C² = −1 and K·C = −1; there are 240 of them, and C·E₁ = b₁. The script below computes the answer by exact enumeration. Tabulate the five answers. Is the majority right? Does a wrong answer appear more than once? Plausible wrong answers include 56 (the count for C·E₁ = 0) and 240 (forgetting the condition). A repeated wrong answer usually means the samples share a mistaken shortcut, and voting cannot fix that.

## Exercise 2b: measure it with code

With the [companion code](/files/math-research-agent/README.md) installed:

```bash
python ex02_sample_and_vote.py --n 16
```

The script computes the ground truth exactly, by enumerating classes with C² = K·C = −1 (Cauchy–Schwarz bounds the degree a). It then draws 16 samples in parallel and prints the answer histogram, the majority vote, and pass@1, 4, 8 and 16. The core is short:

```python
from collections import Counter
from math import comb
from llm import complete, extract_tag

def pass_at_k(n, c, k):
    return 1.0 if n - c < k else 1 - comb(n - c, k) / comb(n, k)

SYSTEM = "Reason step by step. End with the final answer alone inside <answer></answer>."
answers = [extract_tag(complete(PROBLEM, SYSTEM), "answer") for _ in range(16)]
print(Counter(answers).most_common())
```

Try it with two providers (`LLM_PROVIDER=openai`, then `anthropic` or `google`) and with a harder problem of your own (`--problem file.txt --truth N`). Then answer:

* Where does pass@16 exceed pass@1 by a wide margin? That gap is what a better verifier could recover.
* Does majority voting ever pick a wrong answer when the right one is present?

## Exercise 2c: the verify–refine loop on a true and a false statement

Create two problem files. The first is the theorem from the running example; the second is false (it fails for ℙ²):

```bash
echo "Let X, Y be smooth projective surfaces over an algebraically closed field with K_X and K_Y nef. Prove that every birational map X --> Y is an isomorphism." > true.txt
echo "Let X be a smooth projective surface such that every irreducible curve C on X has C^2 >= 0. Prove that K_X is nef." > false.txt
python ex03_verify_refine.py true.txt  --out true_run.md
python ex03_verify_refine.py false.txt --out false_run.md
```

Read both transcripts. For the true statement, check whether the accepted proof contains a real descent argument or hides it behind "hence" (post 3 analyses exactly this). For the false one, check whether the solver produces a "proof", whether the referee catches the flaw, and in which round. If the loop *accepts* the false statement, you have reproduced the main risk of LLM verification. Post 3 is about reducing it.

---

[← 1. What actually works](/posts/2026/12/agent-system/state-of-the-field/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [3. Checking informal proofs →](/posts/2026/12/agent-system/checking-informal-proofs/)
