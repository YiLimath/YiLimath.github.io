---
title: "7. Formal Verification with Lean 4 and Mathlib"
permalink: /posts/2026/12/agent-system/lean/
redirect_from:
  - /posts/2026/08/agent-system/lean-formalization/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

A Lean proof accepted by the kernel is correct—with one caveat: it proves *exactly the stated theorem*, which may not be the theorem you meant. That makes Lean the strongest verifier available to a mathematical reasoning system, and explains why formal provers improved dramatically once tightly coupled to kernel feedback.

## 1. From GPT-f to Seed-Prover 1.5

| System | Year | Idea | Headline result |
|---|---|---|---|
| [GPT-f](https://arxiv.org/abs/2009.03393) | 2020 | transformer + proof search (Metamath) | 56.2% of the Metamath test set |
| [HTPS](https://arxiv.org/abs/2205.11491) | 2022 | AlphaZero-style search over proof trees | 82.6% on Metamath |
| [Draft-Sketch-Prove](https://arxiv.org/abs/2210.12283) | 2022 | informal proof → formal sketch → automation fills gaps (Isabelle) | miniF2F 39.3% (vs. 20.9% Sledgehammer alone) |
| [LeanDojo / ReProver](https://arxiv.org/abs/2306.15626) | 2023 | open toolkit; retrieval of premises from Mathlib | 51.2% on its benchmark |
| [Lean Copilot](https://arxiv.org/abs/2404.12534) | 2024 | LLM suggestions inside the editor | automates 74.2% of proof steps (aesop: 40.1%) |
| [DeepSeek-Prover V1 → V1.5 → V2](https://arxiv.org/abs/2504.21801) | 2024–25 | synthetic data, RL from Lean feedback, subgoal decomposition | miniF2F 46.3% → 63.5% → 88.9% |
| [Kimina-Prover](https://arxiv.org/abs/2504.11354), [Goedel-Prover-V2](https://arxiv.org/abs/2508.03613) | 2025 | RL-trained reasoning provers, open weights | miniF2F 80.7%; 8B model 84.6% |
| [AlphaProof](https://doi.org/10.1038/s41586-025-09833-y) | 2024–25 | RL on millions of auto-formalized problems; test-time RL | IMO 2024, 3 of 5 non-geometry problems |
| [Seed-Prover](https://arxiv.org/abs/2507.23726), [Aristotle](https://arxiv.org/abs/2510.01346) | 2025 | lemma-level reasoning, iterative refinement with Lean feedback | IMO 2025 gold-level with formal proofs |
| [Seed-Prover 1.5](https://arxiv.org/abs/2512.17260) | 2025 | scaled agentic proving | 11 of 12 Putnam 2025 problems in 9 h |

By late 2026 the [PutnamBench leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html) is saturated: several systems claim all 672 Lean problems, and open-weights [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports 665.

**Two system-design lessons:** every big jump came from tighter **feedback from the checker** (error messages used as training signal or in-context repair), and the strongest systems **decompose**—draft an informal proof, split into lemmas, prove each formally.

## 2. Where formalization stops helping (for now)

**Coverage.** [Mathlib](https://github.com/leanprover-community/mathlib4) is large but uneven. Search before starting with [LeanSearch](https://leansearch.net/) (natural language; [paper](https://arxiv.org/abs/2403.13310)) and [Loogle](https://loogle.lean-lang.org/) (type signature). In much of birational geometry, the foundational objects are not formalized yet.

**Autoformalization.** Translating informal statements into Lean is the fragile boundary. Wu et al. ([*NeurIPS* 2022](https://arxiv.org/abs/2205.12615)) found only **25.3%** of competition problems were translated *perfectly* into Isabelle. [FormalMATH](https://arxiv.org/abs/2505.02735) (5,560 Lean 4 problems) and [ProofNet](https://arxiv.org/abs/2302.12433) show statement fidelity remains critical.

**Mis-formalization is silent.** Lean checks whatever you wrote: `ℕ` subtraction truncates (`2 - 5 = 0`), division by zero returns `0` (`x / 0 = 0`), and dropping a hypothesis can turn a theorem into a triviality or a falsehood.

**The practical pattern is hybrid.** Formalize the parts where Lean shines (combinatorial lemmas, lattice arithmetic, inequalities, finite checks) and keep the geometric framework informal. Erdős problem [#1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) followed this exact pattern: AlphaEvolve found the construction, informal reasoning framed the proof, and Aristotle + Lean checked the formal argument.

## 3. Four rules for accepting a machine-generated Lean proof

1. **The statement is locked and human-reviewed.** The prover may add helper lemmas, never edit the theorem header. Enforce this mechanically.
2. **No `sorry`, no `admit`, no new `axiom`.** Treat Lean's warning ``declaration uses `sorry` `` as a hard failure.
3. **Run `#print axioms`.** Accept only `propext`, `Classical.choice`, and `Quot.sound`. `sorryAx` or custom axioms reject the proof.
4. **Pin versions.** Commit `lean-toolchain` and `lake-manifest.json` alongside every proof.

## 4. Setting up

```bash
# 1. Install elan (Lean version manager)
#    Linux/macOS:
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
#    Windows (PowerShell):
#    curl -O --location https://elan.lean-lang.org/elan-init.ps1
#    powershell -ExecutionPolicy Bypass -f elan-init.ps1

# 2. Create a Mathlib project and download prebuilt oleans
lake +leanprover-community/mathlib4:lean-toolchain new myproj math
cd myproj
lake exe cache get

# 3. Check a file from the command line
lake env lean MyFile.lean
```

Install the `leanprover.lean4` VS Code extension for interactive goals. **No local install?** The [Lean 4 web editor](https://live.lean-lang.org/) runs Lean with Mathlib in the browser—enough for Exercises 7a and 7b. For programmatic orchestration at scale, use the [Lean REPL](https://github.com/leanprover-community/repl) (JSON over stdin/stdout returning messages, goals, and pickled environments).

## Exercise 7a: be the loop yourself (web editor + any chat model)

Mathlib cannot yet state "(−1)-curve on Bl₃ℙ²", so formalize the **lattice arithmetic** underneath it—the hybrid pattern in miniature. For C = aH − b₁E₁ − b₂E₂ − b₃E₃ on Bl₃ℙ², C² = a² − Σbᵢ² and K·C = −3a + Σbᵢ.

Paste this into [live.lean-lang.org](https://live.lean-lang.org/):

```lean
import Mathlib

/-- A class aH - b₁E₁ - b₂E₂ - b₃E₃ on Bl₃ P² with C² = -1 and K·C = -1 has degree a ≤ 1. -/
theorem exc_bound (a b₁ b₂ b₃ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by
  sorry
```

Ask a chat model to replace `sorry` without changing the statement. Feed exact compiler errors back until it checks. One proof checked against current Mathlib:

```lean
  nlinarith [sq_nonneg (b₁ - b₂), sq_nonneg (b₂ - b₃), sq_nonneg (b₁ - b₃)]
```

## Exercise 7b: hunt mis-formalizations

Ask a model which of these Lean statements faithfully capture their English versions:

```lean
import Mathlib

-- (1) "On the blowup of P² at r ≥ 10 points, K² = 9 - r is negative."
theorem t1 (r : ℕ) (hr : 10 ≤ r) : ((9 - r : ℕ) : ℤ) < 0 := by sorry

-- (2) "A (-1)-class on Bl₃ P² has degree at most 1."
theorem t2 (a b₁ b₂ b₃ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by sorry

-- (3) Same statement over real numbers.
theorem t3 (a b₁ b₂ b₃ : ℝ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by sorry

-- (4) Erdős–Straus: "for every n ≥ 2, 4/n = 1/x + 1/y + 1/z for some positive integers x, y, z."
theorem t4 : ∀ n : ℕ, 2 ≤ n → ∃ x y z : ℕ, (4 : ℚ) / n = 1 / x + 1 / y + 1 / z := by sorry
```

Answers: (1) **false** (`9 - r` truncates to 0 in `ℕ` before casting; write `(9 : ℤ) - r < 0`, proved by `omega`). (2) **faithful**. (3) **false** (over ℝ, Cauchy–Schwarz allows a up to (3 + √21)/6 ≈ 1.26; dropping `ℤ` destroys the theorem). (4) **not literally faithful** (missing positivity, and `1 / 0 = 0` in Lean). All four compile cleanly—statement review is your job.

## Exercise 7c: a kernel-in-the-loop prover

[`ex07_lean_loop.py`](/files/math-research-agent/ex07_lean_loop.py) automates 7a and enforces all four acceptance checks from §3:

```bash
python ex07_lean_loop.py exc_bound.lean --project path/to/myproj --rounds 6
```

The checker regex matches both ``declaration uses `sorry` `` (newer Lean) and `'sorry'` (older Lean). Next try harder lattice statements:

```lean
-- Bl₄ P²: (-1)-classes still have degree ≤ 1 (needs all six difference squares)
theorem e1 (a b₁ b₂ b₃ b₄ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 - b₄ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ + b₄ = -1) : a ≤ 1 := by sorry

-- Bl₅ P²: the conic through five points, 2H - ΣEᵢ, is a (-1)-class
theorem e2 : (2 : ℤ) ^ 2 - 5 * 1 ^ 2 = -1 ∧ -3 * 2 + 5 * 1 = (-1 : ℤ) := by sorry

-- Bl₈ P²: (-1)-classes have degree ≤ 6 (Cauchy–Schwarz alone only gives ≤ 7; needs parity/integrality)
theorem e3 (a : ℤ) (b : Fin 8 → ℤ)
    (hsq : a ^ 2 - ∑ i, b i ^ 2 = -1)
    (hK : -3 * a + ∑ i, b i = -1) : a ≤ 6 := by sorry
```

`e1` and `e2` were checked against current Mathlib (`nlinarith` and `norm_num`). `e3` is a genuine test of where general chat models start needing multiple rounds or a dedicated prover.

---

[← 6. Informal verification and critique](/posts/2026/12/agent-system/checking-informal-proofs/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [8. Memory, recovery, and adaptation →](/posts/2026/12/agent-system/memory-and-recovery/)
