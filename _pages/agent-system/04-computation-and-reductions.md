---
title: "4. Computation and Representation Change"
permalink: /posts/2026/12/agent-system/computation-and-reductions/
redirect_from:
  - /posts/2026/12/agent-system/computation/
  - /posts/2026/08/agent-system/tool-use/
  - /posts/2026/08/agent-system/reasoning/
  - /posts/2026/08/agent-system/cremona/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

A language model is unreliable at arithmetic, Gröbner bases, and case analysis; a computer is reliable at all three. Equally important in research mathematics is **representation change**: moving from a hard geometric problem to an easier statement on a resolution, a lattice, or a finite field. Both moves share the same obligation—you have to verify what the tool computed, and you have to **prove the implication back to the original target**.

## 1. Evidence for tool-integrated reasoning

* **PAL.** Gao et al. ([*ICML* 2023](https://arxiv.org/abs/2211.10435)) had the model generate Python programs executed by an interpreter, beating PaLM-540B chain-of-thought on GSM8K by **15 points**.
* **Program of Thoughts.** Chen et al. ([*TMLR* 2023](https://arxiv.org/abs/2211.12588)) averaged **~12 points** over CoT across 8 math and financial datasets.
* **ToRA.** Gou et al. ([*ICLR* 2024](https://arxiv.org/abs/2309.17452)) interleaved natural-language steps with symbolic solvers and Python libraries. ToRA-7B reached **44.6%** on MATH (**+22** over WizardMath-70B), and ToRA-Code-34B was the first open model above **50%**.
* **MathPrompter.** Imani et al. ([arXiv:2303.05398](https://arxiv.org/abs/2303.05398)) generated multiple algebraic and Python expressions and cross-checked agreement, lifting MultiArith from **78.7%** to **92.5%**.

**Uniform tool interfaces.** Today, chat interfaces ship built-in Python sandboxes. When building your own system across multiple tools—SymPy, [SageMath](https://www.sagemath.org/), [Macaulay2](https://macaulay2.com/), Singular, [PARI/GP](https://pari.math.u-bordeaux.fr/), [Magma](http://magma.maths.usyd.edu.au/), or Lean—the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/specification) (released Nov 2024, JSON-RPC 2.0) provides one standard host/client/server interface so tool schemas stay decoupled from model providers.

## 2. Five uses of computation in research (and five traps)

1. **Test small cases before proving.** Cheap and decisive for refutation—and deceptive for confirmation. Pólya's conjecture L(n) = Σ_{k≤n} λ(k) ≤ 0 first fails at n = 906,150,257 (Tanaka, 1980). The blowup Blᵣℙ² of ℙ² at r general points has finitely many (−1)-curves for r ≤ 8 (1, 3, 6, 10, 16, 27, 56, 240) and infinitely many for r ≥ 9.
2. **Generate data and detect patterns.** Compute sequences and check the [OEIS](https://oeis.org/), fit formulas, inspect invariants.
3. **Search for counterexamples.** Turn a universal claim into an automated search script (as in Wagner's [cross-entropy method](https://arxiv.org/abs/2104.14516)).
4. **Demand exact certificates, not claims.** When a statement has a witness, ask for the witness and check it independently:

| Claim | Certificate | Independent check |
|---|---|---|
| a surface contains a given configuration of curves | explicit equations or parametrizations | substitute and simplify |
| a variety is singular at a point | the point coordinates | evaluate Jacobian there |
| f lies in an ideal | coefficients with f = Σ gᵢ fᵢ | expand symbolically |
| a quadratic form is positive semidefinite | sum-of-squares decomposition | expand symbolically |
| n is composite | a factor d | n mod d = 0 |

5. **Domain algebra systems.** Macaulay2, Singular, and SageMath compute intersection numbers, singularities, and Gröbner bases—expect to iterate on API syntax, and re-verify key outputs over ℚ (not floats).

**Five traps:** (1) model-written checkers can have bugs—test them on known true *and* false cases first; (2) floating-point noise breaks exact identities—use `fractions`, SymPy `Rational`, or `QQ`; (3) "no counterexample up to N" is evidence, not proof; (4) `check(n)` may encode a slightly wrong quantifier or range—read the predicate; (5) executing model-written code requires isolation (subprocess + timeout at minimum; container for unattended runs).

## 3. Representation change: preserve the return implication

A change of viewpoint is often the heart of a proof: passing from X and Y to a common resolution W, moving from curves to numerical classes in Pic(Blᵣℙ²), or working over 𝔽_p and lifting to ℚ. **The classic failure of LLM systems is solving the easier problem on the new space and silently assuming the original problem is solved.**

Represent every reduction explicitly as a four-tuple:

```text
original_target    : what we actually must prove (e.g. phi: X --> Y extends to an isomorphism)
reduced_target     : the easier statement (e.g. E_p = E_q on common resolution W)
forward_map        : how we got here (resolution p: W -> X, q: W -> Y with q = phi o p)
return_obligation  : what must STILL be proved to return (descent of q through p and p through q)
```

On the minimal-surface problem, two signed negativity applications give p\*K_X = q\*K_Y, hence **E_p = E_q on W**. That is genuine progress—and it is *not* an isomorphism X ≅ Y. To preserve the return implication:

1. Prove positivity of coefficients on the full exceptional supports (factoring p and q into point blowups via [Stacks 0C5R](https://stacks.math.columbia.edu/tag/0C5R), applying the blowup formula inductively), so E_p = E_q implies p and q contract the exact same curves.
2. Descend one contraction at a time using the universal property of exceptional curves of the first kind ([Stacks 0C5J](https://stacks.math.columbia.edu/tag/0C5J)) to factor q through p (and symmetrically p through q), yielding mutually inverse morphisms extending φ.

A lattice calculation has the same return obligation: finding an integer vector C = aH − ΣbᵢEᵢ with C² = −1 and K·C = −1 proves a *numerical class* exists, not an *irreducible curve*. That return step holds for r ≤ 8 general points on ℙ²—and can fail in special position or for r ≥ 9 unless checked geometrically.

Until `return_obligation` is discharged, leave `original_target` open in the state card ([post 2](/posts/2026/12/agent-system/state-and-context/)).

## Exercise 4a: lattice search + return-implication audit (chat with code tool)

```text
Before attempting any proof, use your Python tool.

Let X_r be the blowup of P^2 at r general points, and consider classes
C = aH - b_1 E_1 - ... - b_r E_r with C^2 = -1 and K.C = -1 (K = -3H + sum E_i).
1. For r = 1..8, enumerate all such classes with b_i >= 0 (except C = E_i).
   First prove from Cauchy-Schwarz that the degree a is bounded, so the search is
   exhaustive, and state the bound you use.
2. For r = 9, count the classes with a <= A for A = 5, 10, 20, 40.
3. Explicitly state the RETURN IMPLICATION: what extra fact turns a numerical class
   (a, b_1, ..., b_r) into an actual irreducible (-1)-curve on X_r, and why does
   that fail if the points are not in general position?
```

For r ≤ 8 you should get `1, 3, 6, 10, 16, 27, 56, 240`. For r = 9, Cauchy–Schwarz gives (3a − 1)² ≤ 9(a² + 1), which no longer bounds a; the counts keep growing with A. Check that the model proves the bound rather than picking an arbitrary cutoff, and does not claim "infinitely many" from the finite table alone.

## Exercise 4b: the model writes the checker, the computer decides

[`ex04_compute_check.py`](/files/math-research-agent/ex04_compute_check.py) asks the model only for `check(n) -> bool`, executes it in a subprocess with a timeout, and reports counterexamples:

```bash
# Erdős–Straus conjecture (open; verified far beyond this range in the literature)
python ex04_compute_check.py "4/n = 1/x + 1/y + 1/z has a solution in positive integers x, y, z" --from 2 --upto 5000
# false; smallest counterexample is the Fermat pseudoprime 341 = 11 * 31
python ex04_compute_check.py "if 2^n = 2 (mod n) then n is prime" --from 2 --upto 2000
```

Read every generated predicate before trusting it. For Erdős–Straus, verify that the search bound on x is mathematically valid—a truncated loop produces fake "counterexamples".

## Exercise 4c: exact certificates (27 lines on the Fermat cubic)

[`ex04_certificate_lines.py`](/files/math-research-agent/ex04_certificate_lines.py) asks the model for all 27 lines on x₀³ + x₁³ + x₂³ + x₃³ = 0 in ℙ³ over ℚ(ω) as pairs of points, then checks in SymPy—exactly—that every line lies on the surface and all 27 are distinct (via row-reduced 2×4 matrices):

```bash
python ex04_certificate_lines.py
```

Adapt this certificate pattern to your own area: explicit curves, Jacobian singularities, Gröbner-basis cofactors, or Macaulay2 witnesses.

---

[← 3. Planning, routing, and search](/posts/2026/12/agent-system/planning-and-search/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [5. Literature retrieval and provenance →](/posts/2026/12/agent-system/literature/)
