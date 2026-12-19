---
title: "4. Computation as a Verifier"
permalink: /posts/2026/12/agent-system/computation/
redirect_from:
  - /posts/2026/08/agent-system/tool-use/
  - /posts/2026/08/agent-system/cremona/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

A language model is unreliable at arithmetic and at case analysis. A computer is reliable at both. The obvious design is to make the model *write the computation* and let the computer *do* it. This post covers the evidence for that design, five ways to use computation in research, and the traps.

## 1. Evidence: let the model write code

* **PAL** (Gao et al., [arXiv:2211.10435](https://arxiv.org/abs/2211.10435), ICML 2023): the model writes a Python program and an interpreter computes the answer. This beat PaLM-540B chain-of-thought on GSM8K by 15 points.
* **Program of Thoughts** (Chen et al., [arXiv:2211.12588](https://arxiv.org/abs/2211.12588), TMLR 2023): about 12 points better than chain-of-thought on average across 8 datasets.
* **ToRA** (Gou et al., [arXiv:2309.17452](https://arxiv.org/abs/2309.17452), ICLR 2024): interleaves reasoning with calls to computation libraries and symbolic solvers. A 7B model reached 44.6% on MATH, 22 points above a 70B model without tools, and ToRA-Code-34B was the first open model above 50%.
* **MathPrompter** ([arXiv:2303.05398](https://arxiv.org/abs/2303.05398)): generates several independent algebraic or Python solutions and accepts only if they agree. On MultiArith this went from 78.7% to 92.5%.

Today every major chat product has a built-in code tool (ChatGPT, Claude and Gemini all run Python). The research question is no longer *whether* to compute but *what* to compute.

## 2. Five uses of computation in research

**(a) Check small cases before trying to prove anything.** This is the cheapest test there is. It refutes statements quickly, but it cannot confirm them, and sometimes the counterexamples are very far out. Pólya's conjecture that L(n) = Σ_{k≤n} λ(k) ≤ 0 for n ≥ 2 first fails at n = 906,150,257 (Tanaka, 1980). The integers n¹⁷ + 9 and (n+1)¹⁷ + 9 are coprime for every n below roughly 8.4 × 10⁵², where they first share a factor. In geometry the same trap looks like this: the blowup of ℙ² at r general points has finitely many (−1)-curves for r ≤ 8 (1, 3, 6, 10, 16, 27, 56, 240), and infinitely many for r ≥ 9.

**(b) Generate data and look for structure.** Compute the first terms of a sequence, then look them up in the [OEIS](https://oeis.org/); fit a formula; plot. FunSearch and AlphaEvolve (post 7) are this idea made automatic.

**(c) Search for counterexamples.** A model can quickly turn "every graph with property P has property Q" into a search script. Wagner's [cross-entropy method](https://arxiv.org/abs/2104.14516) refuted several published conjectures this way.

**(d) Ask for certificates, not claims.** Make the model output an object whose correctness is cheap to check:

| Claim | Certificate | Check |
|---|---|---|
| a surface contains a given configuration of curves | explicit equations or parametrizations | substitute and simplify |
| a variety is singular at a point | the point | evaluate the Jacobian there |
| f lies in an ideal | coefficients with f = Σ gᵢ fᵢ | expand |
| a quadratic form is positive semidefinite | a sum-of-squares decomposition | expand symbolically |
| n is composite | a factor d | n mod d = 0 |

**(e) Domain software.** In algebraic geometry, tools like [Macaulay2](https://macaulay2.com/), Singular and [SageMath](https://www.sagemath.org/) can compute intersection numbers, check smoothness, compute Gröbner bases and test birational invariants on examples. [PARI/GP](https://pari.math.u-bordeaux.fr/) and [Magma](http://magma.maths.usyd.edu.au/) do the same for number theory. LLMs write competent code for all of these. They are also wrong about API details often enough that the first run is usually a debugging session.

## 3. The traps

1. **The checker is model-written code, so it can be wrong.** Test it on cases you can verify by hand *before* trusting its verdict, including at least one case where the answer should be "false".
2. **Floating point.** For identities, inequalities near equality, or determinants, use exact arithmetic: Python `fractions`, SymPy `Rational`, or Sage's `QQ`.
3. **"No counterexample up to N" is evidence, not proof** (see Pólya, and the n¹⁷ + 9 example). Say so in your notes.
4. **The statement was translated wrongly.** The model's `check(n)` may test a different statement, for example ≤ instead of <, or the wrong range. Read the predicate.
5. **Running untrusted code.** Model-written code can delete files. Use a subprocess with a timeout at minimum, and a container for anything long-running.

## Exercise 4a: computation inside a chat (any model with a code tool)

```text
Before attempting any proof, use your Python tool.

Let X_r be the blowup of P^2 at r general points, and consider classes
C = aH - b_1 E_1 - ... - b_r E_r with C^2 = -1 and K.C = -1 (K = -3H + sum E_i).
1. For r = 1..8, enumerate all such classes with b_i >= 0 (except C = E_i).
   First prove from Cauchy-Schwarz that the degree a is bounded, so the search is
   exhaustive, and state the bound you use.
2. For r = 9, count the classes with a <= A for A = 5, 10, 20, 40.
Show your code, then explain what the numbers suggest and why.
```

For r ≤ 8 you should see 1, 3, 6, 10, 16, 27, 56, 240, the lines on del Pezzo surfaces. For r = 9 the counts keep growing with A: Cauchy–Schwarz gives (3a − 1)² ≤ 9(a² + 1), which no longer bounds a. A good answer connects this to the infinitely many sections of the rational elliptic surface. Check two things: does the model prove the degree bound, or just pick a cutoff? And for r = 9, does it claim "infinitely many" from the computation alone? It shouldn't. The computation suggests the claim; the elliptic-surface argument proves it.

## Exercise 4b: the model writes the checker, the computer decides

[`ex04_compute_check.py`](/files/math-research-agent/ex04_compute_check.py) asks the model only for a predicate `check(n) -> bool`. It runs the predicate in a separate process with a timeout and reports counterexamples. The model never sees the data it is judging.

```bash
# Erdős–Straus conjecture (open; verified far beyond this range in the literature)
python ex04_compute_check.py "4/n = 1/x + 1/y + 1/z has a solution in positive integers x, y, z" --from 2 --upto 5000
# false; the smallest counterexample is the Fermat pseudoprime 341 = 11 * 31
python ex04_compute_check.py "if 2^n = 2 (mod n) then n is prime" --from 2 --upto 2000
# true for every n you could ever test, and false
python ex04_compute_check.py "n^17 + 9 and (n+1)^17 + 9 are coprime" --from 1 --upto 100000
```

Read each generated predicate before trusting the result. For Erdős–Straus, check that the search really is exhaustive for each n, that is, that the model used a correct bound on x. A checker that gives up after trying a few values of x will report false "counterexamples". The third run is the Pólya lesson again: a clean result over 10⁵ values, for a statement that is false.

## Exercise 4c: certificates (27 lines on the Fermat cubic)

[`ex04_certificate_lines.py`](/files/math-research-agent/ex04_certificate_lines.py) asks the model for all lines on the Fermat cubic x₀³ + x₁³ + x₂³ + x₃³ = 0, each given by two points with coordinates in ℚ(ω). SymPy then verifies, exactly, that each line lies on the surface and that there are 27 distinct ones:

```python
def lies_on_surface(P, Q):
    s, t = sp.symbols("s t")
    restricted = FERMAT.subs({x: s*p + t*q for x, p, q in zip(X, P, Q)}, simultaneous=True)
    return sp.simplify(sp.expand(restricted)) == 0      # vanishes identically on the line

def line_key(P, Q):                                       # canonical form: row-reduced 2x4 matrix
    rref, pivots = sp.Matrix([P, Q]).rref(simplify=True)
    return None if len(pivots) < 2 else tuple(sp.nsimplify(sp.simplify(v)) for v in rref)
```

```bash
python ex04_certificate_lines.py
```

The model's reasoning may be confused: it may list some lines twice, or include lines that are not on the surface. The check is not affected by that. Then adapt the pattern to a claim from your own work. In algebraic geometry, the natural certificates are explicit equations of curves, sections or points, and Macaulay2 or Singular computations whose output can be re-checked. Whenever a claim has a witness, ask for the witness and verify it.

---

[← 3. Checking informal proofs](/posts/2026/12/agent-system/checking-informal-proofs/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [5. Using the literature →](/posts/2026/12/agent-system/literature/)
