---
title: "6. Formal Verification with Lean 4 and Mathlib"
permalink: /posts/2026/12/agent-system/lean/
redirect_from:
  - /posts/2026/08/agent-system/lean-formalization/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

A Lean proof that the kernel accepts is correct, with one caveat: it proves exactly the stated theorem, which may not be the theorem you meant. That makes Lean the strongest verifier available to a mathematical reasoning system, and the reason LLM provers improved so fast once they had one. This post covers what LLM provers can do, where they stop helping, and how to put the Lean kernel in your own loop.

## 1. From GPT-f to Seed-Prover

| System | Year | Idea | Headline result |
|---|---|---|---|
| [GPT-f](https://arxiv.org/abs/2009.03393) | 2020 | transformer + proof search (Metamath) | 56.2% of the Metamath test set |
| [HTPS](https://arxiv.org/abs/2205.11491) | 2022 | AlphaZero-style search over proof trees | 82.6% on Metamath |
| [Draft-Sketch-Prove](https://arxiv.org/abs/2210.12283) | 2022 | informal proof → formal sketch → automation fills gaps (Isabelle) | miniF2F 39.3% (vs. 20.9% for Sledgehammer alone) |
| [LeanDojo / ReProver](https://arxiv.org/abs/2306.15626) | 2023 | open toolkit; retrieval of premises from Mathlib | 51.2% on its benchmark |
| [Lean Copilot](https://arxiv.org/abs/2404.12534) | 2024 | LLM suggestions inside the editor | automates 74.2% of proof steps (aesop: 40.1%) |
| [DeepSeek-Prover V1 → V1.5 → V2](https://arxiv.org/abs/2504.21801) | 2024–25 | synthetic data, RL from Lean feedback, subgoal decomposition | miniF2F 46.3% → 63.5% → 88.9% |
| [Kimina-Prover](https://arxiv.org/abs/2504.11354), [Goedel-Prover-V2](https://arxiv.org/abs/2508.03613) | 2025 | RL-trained reasoning provers, open weights | miniF2F 80.7%; 8B model 84.6% |
| [AlphaProof](https://doi.org/10.1038/s41586-025-09833-y) | 2024–25 | RL on millions of auto-formalized problems; test-time RL | IMO 2024, 3 of 5 non-geometry problems |
| [Seed-Prover](https://arxiv.org/abs/2507.23726), [Aristotle](https://arxiv.org/abs/2510.01346) | 2025 | lemma-level reasoning, iterative refinement with Lean feedback | IMO 2025 gold-level with formal proofs |
| [Seed-Prover 1.5](https://arxiv.org/abs/2512.17260) | 2025 | scaled agentic proving | 11 of 12 Putnam 2025 problems in 9 h |

By late 2026 the [PutnamBench leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html) is saturated: several systems claim all 672 Lean problems, and the open-weights [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports 665. Competition mathematics in Lean is largely solved, given enough compute.

**Two lessons for system design.** First, every big jump came from tighter **feedback from the checker**: the kernel's error messages, used as training signal or for in-context repair. Second, the strongest systems **decompose**. They draft an informal proof, split it into lemmas, and prove each formally, which is the same structure as the informal pipelines in posts 2–3.

## 2. Where formalization stops helping (for now)

**Coverage.** [Mathlib](https://github.com/leanprover-community/mathlib4) is large and uneven. Before planning a formal project, search for the definitions you need with [LeanSearch](https://leansearch.net/) (natural language; [paper](https://arxiv.org/abs/2403.13310)) and [Loogle](https://loogle.lean-lang.org/) (by type signature). In many research areas, including most of birational geometry, the basic objects are still being built. Formalizing the minimal-surface argument of post 3 would mean first formalizing intersection theory on surfaces.

**Autoformalization.** Translating informal statements into Lean is the weak link. Wu et al. ([NeurIPS 2022](https://arxiv.org/abs/2205.12615)) found that 25.3% of competition problems were translated *perfectly* into Isabelle. Models are much better now, but [FormalMATH](https://arxiv.org/abs/2505.02735) (5,560 problems) and [ProofNet](https://arxiv.org/abs/2302.12433) show that statement fidelity is still where errors enter.

**Mis-formalization is silent.** Lean accepts a proof of whatever you wrote. Natural-number subtraction truncates (`2 - 5 = 0`), division by zero is defined (`x / 0 = 0`), and a missing hypothesis can make a statement trivially true or false. A system that lets the prover *edit the statement* will eventually prove `True`.

**The practical pattern for researchers** is hybrid. Formalize the parts where Lean is strong (combinatorial lemmas, inequalities, algebraic identities, finite computations) and keep the geometric framework informal. Erdős problem [#1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) went this way: AlphaEvolve found the construction, informal reasoning gave the argument, and Aristotle and Lean checked it.

## 3. Rules for accepting a machine-generated Lean proof

1. **The statement is fixed and reviewed by a human.** The prover may add helper lemmas but must not modify the theorem. Check this mechanically.
2. **No `sorry`, no `admit`, no new `axiom`.** Lean warns ``declaration uses `sorry` ``; treat that warning as a failure.
3. **Run `#print axioms`.** Accept only `propext`, `Classical.choice` and `Quot.sound`. Seeing `sorryAx` or any custom axiom means the proof is incomplete.
4. **Pin versions.** Record the Lean and Mathlib versions (`lean-toolchain`, `lake-manifest.json`). Mathlib renames lemmas, so proofs break across versions.

## 4. Setting up

```bash
# 1. Install elan, the Lean version manager
#    Linux/macOS:
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
#    Windows (PowerShell):
#    curl -O --location https://elan.lean-lang.org/elan-init.ps1
#    powershell -ExecutionPolicy Bypass -f elan-init.ps1

# 2. Create a project that depends on Mathlib, and download the prebuilt cache
lake +leanprover-community/mathlib4:lean-toolchain new myproj math
cd myproj
lake exe cache get          # downloads compiled Mathlib (a few GB) instead of building it

# 3. Check a file from the command line
lake env lean MyFile.lean
```

Install the `leanprover.lean4` extension in VS Code for interactive goal display. **No install?** The [Lean 4 web editor](https://live.lean-lang.org/) runs Lean with Mathlib in the browser, which is enough for Exercises 6a and 6b. For programmatic use at scale, the [Lean REPL](https://github.com/leanprover-community/repl) accepts JSON commands and returns messages, remaining goals and reusable environments.

## Exercise 6a: be the loop yourself (web editor + any chat model)

Mathlib cannot yet state "(−1)-curve on a blowup of ℙ²", but it can state the **lattice arithmetic** behind such statements. That is the hybrid pattern from §2 in miniature. On X = Bl₃ℙ², write a class as C = aH − b₁E₁ − b₂E₂ − b₃E₃, so that C² = a² − Σbᵢ² and K·C = −3a + Σbᵢ. Every (−1)-curve has C² = K·C = −1, and the claim is that such a class has degree a ≤ 1. The six (−1)-curves of the degree-6 del Pezzo surface are the three Eᵢ and the three lines H − Eᵢ − Eⱼ.

Paste this into [live.lean-lang.org](https://live.lean-lang.org/):

```lean
import Mathlib

/-- A class aH - b₁E₁ - b₂E₂ - b₃E₃ on Bl₃ P² with C² = -1 and K·C = -1 has degree a ≤ 1. -/
theorem exc_bound (a b₁ b₂ b₃ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by
  sorry
```

Ask a chat model:

```text
Replace `sorry` with a Lean 4 + Mathlib proof. Do not change the statement.
Return only the complete file.
```

Paste the reply into the editor. If there are errors, copy the **exact** error messages back to the model and ask for a fix. Count the rounds. The mathematics is Cauchy–Schwarz, 3Σbᵢ² − (Σbᵢ)² = Σ_{i<j}(bᵢ − bⱼ)² ≥ 0, which gives 6a² − 6a − 2 ≤ 0, plus integrality. One proof that checks against current Mathlib:

```lean
  nlinarith [sq_nonneg (b₁ - b₂), sq_nonneg (b₂ - b₃), sq_nonneg (b₁ - b₃)]
```

The proof is one line, but only once you know which squares to give `nlinarith`. That is exactly the kind of hint a model is good at finding and a human is slow at. You are acting as the verifier in the loop from post 2, and the compiler's error messages are the new information that makes refinement work.

## Exercise 6b: hunt mis-formalizations

Ask a model which of these Lean statements faithfully formalize their English versions, and to *explain* each mismatch:

```lean
import Mathlib

-- (1) "On the blowup of P² at r ≥ 10 points, K² = 9 - r is negative."
theorem t1 (r : ℕ) (hr : 10 ≤ r) : ((9 - r : ℕ) : ℤ) < 0 := by sorry

-- (2) "A (-1)-class on Bl₃ P² has degree at most 1."
theorem t2 (a b₁ b₂ b₃ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by sorry

-- (3) The same statement, with coefficients written as real numbers.
theorem t3 (a b₁ b₂ b₃ : ℝ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by sorry

-- (4) Erdős–Straus: "for every n ≥ 2, 4/n = 1/x + 1/y + 1/z for some positive integers x, y, z."
theorem t4 : ∀ n : ℕ, 2 ≤ n → ∃ x y z : ℕ, (4 : ℚ) / n = 1 / x + 1 / y + 1 / z := by sorry
```

Answers:

1. **False as written.** `9 - r` is computed in ℕ, where it truncates to 0, before the cast to ℤ. The faithful version is `(9 : ℤ) - r < 0`, which `omega` proves.
2. **Faithful.** It is Exercise 6a.
3. **False.** Over ℝ the bound fails: Cauchy–Schwarz only gives a ≤ (3 + √21)/6 ≈ 1.26. Integrality of the Néron–Severi lattice is part of the mathematics, and changing ℤ to ℝ silently drops it.
4. **Not literally faithful.** "Positive" is missing, and in Lean `1 / 0 = 0`, so x = 0 is allowed. The statement happens to be equivalent, because 1/z = 1/(z+1) + 1/(z(z+1)) lets you split a term, but a reviewer should not have to notice that. (It is an open conjecture, so don't ask anyone to prove it.)

Every one of these statements compiles. Lean caught none of the problems, and the reader has to. Then ask the model to *prove* t1 and t3 as stated, and watch whether it quietly changes the statement. That is the behaviour check 1 in §3 exists to catch.

## Exercise 6c: a kernel-in-the-loop prover

[`ex06_lean_loop.py`](/files/math-research-agent/ex06_lean_loop.py) automates 6a and adds the four acceptance checks from §3:

```bash
python ex06_lean_loop.py exc_bound.lean --project path/to/myproj --rounds 6
```

The heart of it:

```python
def lean_check(candidate, name, project):
    write(project / "AgentCandidate.lean", candidate + f"\n#print axioms {name}\n")
    log = run(["lake", "env", "lean", "AgentCandidate.lean"], cwd=project)
    if re.search(r":\d+:\d+: error", log):            return fail(log)   # feed errors back
    if re.search(r"declaration uses .sorry.", log):    return fail("uses sorry")
    if axioms(log) - {"propext", "Classical.choice", "Quot.sound"}:
                                                       return fail("non-standard axioms")
    return ok()
```

Recent Lean versions print ``declaration uses `sorry` `` with backticks, and older ones used quotes, hence the regex. Before any Lean call, `static_checks` also verifies that the theorem header is unchanged, after normalising whitespace. Next, try lattice statements that are progressively harder, and note where your model starts needing more than three rounds:

```lean
-- Bl₄ P²: (-1)-classes still have degree ≤ 1 (needs all six difference squares)
theorem e1 (a b₁ b₂ b₃ b₄ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 - b₄ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ + b₄ = -1) : a ≤ 1 := by sorry

-- Bl₅ P²: the conic through five points, 2H - ΣEᵢ, is a (-1)-class
theorem e2 : (2 : ℤ) ^ 2 - 5 * 1 ^ 2 = -1 ∧ -3 * 2 + 5 * 1 = (-1 : ℤ) := by sorry

-- Bl₈ P²: (-1)-classes have degree ≤ 6. Harder: the Cauchy–Schwarz bound gives a ≤ 7,
-- and excluding a = 7 needs a parity / integrality argument.
theorem e3 (a : ℤ) (b : Fin 8 → ℤ)
    (hsq : a ^ 2 - ∑ i, b i ^ 2 = -1)
    (hK : -3 * a + ∑ i, b i = -1) : a ≤ 6 := by sorry
```

`e1` and `e2` were checked against current Mathlib, with `nlinarith` and `norm_num` respectively. `e3` is a genuine exercise: if a model proves it, read the proof, and if it fails, the error messages will show you where the difficulty is.

For a stronger setup, replace the general chat model with an open prover (Goedel-Prover, Kimina-Prover or DeepSeek-Prover served locally), or with a prover service. The harness stays the same; only `complete()` changes.

---
[← 5. Using the literature](/posts/2026/12/agent-system/literature/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [7. Searching for constructions →](/posts/2026/12/agent-system/evolutionary-search/)
