---
title: "Part 7: Formal Verification with Lean 4 and Mathlib"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/lean/
redirect_from:
  - /posts/2026/08/agent-system/lean-formalization/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

A Lean proof accepted by the kernel is correct—with one crucial caveat: it proves *exactly the theorem you wrote*, which may not be the theorem you meant. That makes Lean the strongest verifier available to a mathematical reasoning system, and explains why formal provers surged once tightly coupled to kernel feedback.

![Hybrid informal-formal Lean 4 verification workflow](/images/agent-system/07-hybrid-lean-workflow.svg)

*Figure 7: Hybrid workflow. High-level algebraic geometry stays informal while self-contained lattice, combinatorial, and algebraic lemmas are exported, human-reviewed for statement fidelity, checked by static guards and the Lean 4 kernel, and admitted back into the ledger.*

## 1. Three generations of neural theorem provers

| Generation | Representative systems | Core mechanism | Headline results |
|---|---|---|---|
| **1. Tactic tree search** | [GPT-f](https://arxiv.org/abs/2009.03393) (2020), [HTPS](https://arxiv.org/abs/2205.11491) (2022), [LeanDojo / ReProver](https://arxiv.org/abs/2306.15626) (2023), [Lean Copilot](https://arxiv.org/abs/2404.12534) (2024) | expand proof tree one tactic at a time, retrieve Mathlib premises | Metamath 56.2% $\to$ 82.6%; ReProver 51.2% random split; Lean Copilot automates 74.2% of steps (aesop: 40.1%) |
| **2. Whole-proof & RL from kernel** | [DeepSeek-Prover V1–V2](https://arxiv.org/abs/2504.21801) (2024–25), [Kimina-Prover](https://arxiv.org/abs/2504.11354) (2025), [Goedel-Prover-V2](https://arxiv.org/abs/2508.03613) (2025), [AlphaProof](https://doi.org/10.1038/s41586-025-09833-y) (*Nature* 651, 2026; online Nov 2025) | synthetic data, RL on Lean feedback, subgoal decomposition, test-time RL | miniF2F 46.3% $\to$ 63.5% $\to$ **88.9%** (V2); Goedel-V2 8B **84.6%**; AlphaProof IMO 2024 3/5 non-geometry problems |
| **3. Sketch-driven agentic provers** | [Draft-Sketch-Prove](https://arxiv.org/abs/2210.12283) (2022), [Seed-Prover](https://arxiv.org/abs/2507.23726) & [1.5](https://arxiv.org/abs/2512.17260) (2025), [Aristotle](https://arxiv.org/abs/2510.01346) (2025), [Hilbert](https://arxiv.org/abs/2509.22819) (2025) | informal proof $\to$ formal lemma decomposition $\to$ iterative Lean repair + geometry solvers | miniF2F **99.2%** (Hilbert); IMO 2025 formal gold-equivalent (Seed-Prover, Aristotle); Putnam 2025 **11/12** in 9 h (Seed-Prover 1.5) |

By late 2026, [PutnamBench](https://trishullab.github.io/PutnamBench/leaderboard.html) (672 Lean formalizations) is saturated: several systems claim **672/672** on the leaderboard, and the open-weights [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports **665/672** at pass@4. Meanwhile, [FormalMATH](https://arxiv.org/abs/2505.02735) (5,560 Lean 4 problems) reminds us that broader undergraduate and research-adjacent statements remain harder (16.5% at release).

**Two engineering lessons:** every breakthrough came from tighter **kernel feedback** (turning compiler errors into reward or repair context), and the strongest systems **decompose**—informal reasoning plans the lemmas; formal search closes each one.

## 2. Where formalization stops helping (and the hybrid pattern)

* **Mathlib coverage.** [Mathlib](https://github.com/leanprover-community/mathlib4) grows daily, yet remains uneven across research areas. Search *before* planning a formal project with [LeanSearch](https://leansearch.net/) (natural language; [paper](https://arxiv.org/abs/2403.13310)) and [Loogle](https://loogle.lean-lang.org/) (type patterns). Full birational geometry—resolution of singularities, Kawamata–Viehweg vanishing, minimal model induction—is largely not in Mathlib yet.
* **Autoformalization fidelity.** Wu et al. ([*NeurIPS* 2022](https://arxiv.org/abs/2205.12615)) found only **25.3%** of competition problems were translated *perfectly* into Isabelle. [ProofNet](https://arxiv.org/abs/2302.12433) (371 undergraduate problems) and FormalMATH confirm that statement translation remains the weakest link.
* **The hybrid pattern for working mathematicians.** Keep the scheme-theoretic framework informal, and export every self-contained algebraic, combinatorial, or lattice inequality to Lean 4. Erdős problem [#1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/) followed exactly this split: AlphaEvolve found the construction, informal reasoning structured the argument, and Aristotle + Lean checked the formal core.

## 3. Six-item catalog of silent mis-formalization traps

Lean accepts any well-typed proof of *whatever you actually wrote*. Check every generated statement against these six recurring traps:

| Trap | Broken Lean fragment | Why it silently fails | Faithful version |
|---|---|---|---|
| **1. `ℕ` truncating subtraction** | `((9 - r : ℕ) : ℤ) < 0` | `9 - 10 = 0` in `ℕ` | `(9 : ℤ) - r < 0` |
| **2. Division by zero = 0** | `∀ x : ℝ, x / x = 1` | `0 / 0 = 0` in Mathlib | `∀ x : ℝ, x ≠ 0 → x / x = 1` |
| **3. Wrong scalar ring** | `a b₁ b₂ b₃ : ℝ` instead of `: ℤ` | drops lattice integrality! | keep `: ℤ` explicitly |
| **4. Missing positivity** | `∃ x y z : ℕ, 4 / n = 1/x + ...` | allows `x = 0` (`1/0 = 0`) | add `0 < x ∧ 0 < y ∧ 0 < z` |
| **5. Vacuous hypothesis** | `∀ X, (X ≠ X) → P X` | implies anything trivially | confirm non-emptiness / witness |
| **6. Edited theorem header** | prover changes `a ≤ 6` to `a ≤ 7` | proves weaker statement | enforce byte-unchanged header (`ex07_lean_loop.py`) |

## 4. Practical Lean 4 setup, tactics, and REPL usage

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
lake exe cache get          # downloads compiled Mathlib instead of building from source

# 3. Check a single file
lake env lean MyFile.lean
```

**No local install?** Use the [Lean 4 web editor](https://live.lean-lang.org/) (Mathlib preloaded) for Exercises 7a–7b.

**High-leverage tactics for lattice & algebraic lemmas:**

| Tactic | Best for |
|---|---|
| `omega` | linear integer & natural-number arithmetic (including `ℕ` casts) |
| `linarith` / `nlinarith` | linear and quadratic inequalities (pass hints like `[sq_nonneg (b₁ - b₂)]`) |
| `ring` / `field_simp` | polynomial and rational identities |
| `norm_num` | concrete numerical checks (`e2` below) |
| `positivity` | showing expressions are $\ge 0$ or $> 0$ |
| `simp` / `aesop` | rewriting and general automated search |

**Fast programmatic checking with Lean REPL.** Running `lake env lean` repeatedly re-imports Mathlib each round. For larger searches, use [`leanprover-community/repl`](https://github.com/leanprover-community/repl): send JSON lines (`{"cmd": ..., "env": N}` or `{"tactic": ..., "proofState": N}`), pickle the base `import Mathlib` environment once with `pickleTo`, and evaluate hundreds of candidate proofs per minute.

## 5. Four rules for accepting a machine-generated proof

1. **Human-reviewed, locked statement.** Prover may add helper lemmas, never touch the theorem header.
2. **Zero `sorry`, `admit`, or new `axiom`.** Treat ``declaration uses `sorry` `` (or `'sorry'` on older Lean) as a hard failure.
3. **Verify `#print axioms`.** Accept *only* `propext`, `Classical.choice`, and `Quot.sound`. Seeing `sorryAx` or custom axioms rejects the proof.
4. **Pin versions.** Commit `lean-toolchain` and `lake-manifest.json` alongside every accepted `.lean` file.

## Exercise 7a: be the loop yourself (web editor + any chat model)

Formalize the lattice arithmetic behind $(-1)$-curves on $\mathrm{Bl}_3 \mathbb{P}^2$, where $C = aH - b_1E_1 - b_2E_2 - b_3E_3$ satisfies $C^2 = a^2 - \sum b_i^2 = -1$ and $K \cdot C = -3a + \sum b_i = -1$. Paste into [live.lean-lang.org](https://live.lean-lang.org/):

```lean
import Mathlib

/-- A class aH - b₁E₁ - b₂E₂ - b₃E₃ on Bl₃ P² with C² = -1 and K·C = -1 has degree a ≤ 1. -/
theorem exc_bound (a b₁ b₂ b₃ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by
  sorry
```

Ask a chat model to replace `sorry` without modifying the statement. Paste exact compiler messages back until it compiles. One verified solution on current Mathlib:

```lean
  nlinarith [sq_nonneg (b₁ - b₂), sq_nonneg (b₂ - b₃), sq_nonneg (b₁ - b₃)]
```

Finding the right `sq_nonneg` hints for `nlinarith` is exactly the kind of tedious step LLMs handle well and the kernel checks instantaneously.

## Exercise 7b: hunt mis-formalizations

Ask a model which of these Lean statements faithfully formalize their English descriptions, and explain every discrepancy:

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

Answers: (1) **false** (`ℕ` truncation); faithful version `(9 : ℤ) - r < 0` checks via `omega`. (2) **faithful**. (3) **false** (over $\mathbb{R}$, Cauchy–Schwarz permits $a \le (3 + \sqrt{21})/6 \approx 1.26$). (4) **not literally faithful** (missing positivity, and `1 / 0 = 0`).

## Exercise 7c: a kernel-in-the-loop prover

[`ex07_lean_loop.py`](/files/math-research-agent/ex07_lean_loop.py) automates 7a and enforces all four checks from §5:

```bash
python ex07_lean_loop.py exc_bound.lean --project path/to/myproj --rounds 6
```

Next try three progressively harder lattice targets:

```lean
-- Bl₄ P²: (-1)-classes still have degree ≤ 1 (needs all six difference squares)
theorem e1 (a b₁ b₂ b₃ b₄ : ℤ)
    (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 - b₄ ^ 2 = -1)
    (hK : -3 * a + b₁ + b₂ + b₃ + b₄ = -1) : a ≤ 1 := by sorry

-- Bl₅ P²: the conic through five points, 2H - ΣEᵢ, is a (-1)-class
theorem e2 : (2 : ℤ) ^ 2 - 5 * 1 ^ 2 = -1 ∧ -3 * 2 + 5 * 1 = (-1 : ℤ) := by sorry

-- Bl₈ P²: (-1)-classes have degree ≤ 6
theorem e3 (a : ℤ) (b : Fin 8 → ℤ)
    (hsq : a ^ 2 - ∑ i, b i ^ 2 = -1)
    (hK : -3 * a + ∑ i, b i = -1) : a ≤ 6 := by sorry
```

`e1` and `e2` are verified against current Mathlib (`nlinarith` and `norm_num`). **Mathematical hint for `e3`:** Cauchy–Schwarz gives $8 \sum b_i^2 - (\sum b_i)^2 = \sum_{i < j} (b_i - b_j)^2 \ge 0$, which simplifies to $(7 - a)(a + 1) \ge 0$, so $a \le 7$. At $a = 7$, equality forces all $b_i$ equal, giving $8 b_0 = 3(7) - 1 = 20$—impossible for $b_0 \in \mathbb{Z}$!

---

[← 6. Informal verification and critique](/posts/2026/12/agent-system/checking-informal-proofs/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [8. Memory, recovery, and adaptation →](/posts/2026/12/agent-system/memory-and-recovery/)
