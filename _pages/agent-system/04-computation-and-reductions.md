---
title: "Part 4: Computation and Representation Change"
last_updated: 2026-12-24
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

A language model is unreliable at arithmetic, Gröbner bases, and case analysis; a computer is reliable at all three. Equally central in mathematical research is **representation change**: moving from a hard geometric statement to an easier problem on a common resolution, a Picard lattice, or a finite field. Both moves carry the exact same duty—verify what the tool computed, and **prove the implication back to the original target**.

![Representation change and preserving the return implication](/images/agent-system/04-reduction-and-return-bridge.svg)

*Figure 4: Commutative structure of a reduction. Forward reductions move into an auxiliary or computational space where the calculation is tractable; the return obligation (bottom bar) must stay open until positivity, descent, or effectiveness brings the conclusion back to the original space.*

## 1. Evidence for tool-integrated reasoning

* **PAL.** Gao et al. ([*ICML* 2023](https://arxiv.org/abs/2211.10435)) had the model write Python executed by an interpreter instead of calculating in text, beating PaLM-540B chain-of-thought on GSM8K by **15 points** absolute.
* **Program of Thoughts.** Chen et al. ([*TMLR* 2023](https://arxiv.org/abs/2211.12588)) averaged roughly **+12%** over CoT across 8 math and financial QA datasets.
* **ToRA.** Gou et al. ([*ICLR* 2024](https://arxiv.org/abs/2309.17452)) interleaved natural-language reasoning with Python and symbolic solvers, gaining **+13–19 points** across 10 datasets. ToRA-7B hit **44.6%** on MATH (**+22** over WizardMath-70B), and ToRA-Code-34B became the first open model above **50%**.
* **MathPrompter.** Imani et al. ([arXiv:2303.05398](https://arxiv.org/abs/2303.05398)) generated multiple algebraic and Python solutions and checked that they agreed, boosting MultiArith from **78.7%** to **92.5%**.

### Uniform tool interfaces with MCP

In a real research environment you rarely stop at Python. Algebraic geometry relies on [SageMath](https://www.sagemath.org/), [Macaulay2](https://macaulay2.com/), Singular, [PARI/GP](https://pari.math.u-bordeaux.fr/), and [Magma](http://magma.maths.usyd.edu.au/). Rather than writing bespoke wrappers for each provider, the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/specification) (released Nov 2024, JSON-RPC 2.0 across Hosts, Clients, and Servers) defines one standard schema so a SymPy or Macaulay2 tool server plugs straight into OpenAI, Anthropic, or Gemini clients.

A minimal tool contract for any math CAS server returns **structured status, exact output, warnings, and timing**—never just a raw stdout blob:

```json
{
  "tool": "sympy_verify_lines",
  "ok": true,
  "exact": true,
  "result": {"given": 27, "invalid": [], "distinct_valid": 27},
  "warnings": [],
  "elapsed_ms": 412
}
```

## 2. Five uses of computation, certificates, and five traps

1. **Test small cases before proving.** Cheap and decisive for refutation—and treacherous for confirmation. Pólya's conjecture $L(n) = \sum_{k \le n} \lambda(k) \le 0$ first fails at $n = 906{,}150{,}257$ (Tanaka, 1980). The integers $n^{17} + 9$ and $(n+1)^{17} + 9$ are coprime for every $n$ below roughly $8.4 \times 10^{52}$, where they first share a factor. In geometry, $\mathrm{Bl}_r \mathbb{P}^2$ has finitely many $(-1)$-curves for $r \le 8$ (`1, 3, 6, 10, 16, 27, 56, 240`) and infinitely many for $r \ge 9$.
2. **Generate data and spot structure.** Enumerate small invariants and look up sequences in the [OEIS](https://oeis.org/).
3. **Search for counterexamples.** Convert universal claims into search scripts (as in Wagner's [cross-entropy method](https://arxiv.org/abs/2104.14516)).
4. **Ask for exact certificates, not confident assertions.** Positive and negative witnesses verify in milliseconds:

| Claim | Certificate (witness) | Independent check |
|---|---|---|
| a surface contains 27 lines | 27 pairs of points in $\mathbb{Q}(\omega)$ | substitute into $F(sP+tQ) \equiv 0$; compare RREF |
| a variety is singular at $p$ | coordinates of $p$ | evaluate $F(p)$ and Jacobian $\nabla F(p) = 0$ |
| $f \in (f_1, \dots, f_m)$ | cofactors $g_1, \dots, g_m$ | expand $f - \sum g_i f_i = 0$ |
| $f \notin I$ (non-membership) | reduced Gröbner basis $G$ of $I$ | check $\mathrm{rem}_G(f) \neq 0$ |
| a quadratic form is PSD | sum-of-squares decomposition | expand symbolically over $\mathbb{Q}$ |
| $n$ is composite | nontrivial factor $d$ | $1 < d < n$ and $n \bmod d = 0$ |

5. **Domain CAS prototyping.** Working over $\mathbb{F}_p$ first in Macaulay2 or Singular is dramatically faster than $\mathbb{Q}$ for spotting candidate ideals or singular loci, provided you lift back to $\mathbb{Q}$ (or prove semicontinuity) before claiming a characteristic-0 result.

**Five traps:** (1) model-written checkers can contain bugs—validate them on known true *and* false inputs first; (2) floating point ruins exact identities—use `fractions.Fraction`, SymPy `Rational`, or Sage's `QQ`; (3) "no counterexample up to $N$" is evidence, never proof; (4) `check(n)` may mis-encode a quantifier or loop bound (e.g., truncating the search in Erdős–Straus creates fake counterexamples); (5) executing model-written code needs isolation (subprocess + timeout at minimum; container for unattended runs).

## 3. Representation change: proving the return implication

A change of viewpoint is often where a hard proof becomes easy—moving from $X$ and $Y$ to a common resolution $W$, from curves to vectors in $\mathrm{Pic}(\mathrm{Bl}_r \mathbb{P}^2)$, or from $\mathbb{Q}$ to $\mathbb{F}_p$. **The signature LLM failure is solving the easier problem in the auxiliary space and silently assuming the original theorem follows.**

Force every reduction in your state card ([post 2](/posts/2026/12/agent-system/state-and-context/)) to carry four fields:

```text
original_target    : phi: X ---> Y extends to an isomorphism X ~= Y
reduced_target     : E_p = E_q on a smooth common resolution W
forward_map        : resolve indeterminacy p: W -> X, q: W -> Y (q = phi o p)
return_obligation  : positivity of E_p, E_q + equal contracted curves + descent (0C5J)
```

### Worked return implication (minimal surfaces, Route A)

Suppose two signed negativity applications have already given $p^{\ast}K_X = q^{\ast}K_Y$, hence $E_p = E_q$ on $W$. Why does that force $X \cong Y$ extending $\phi$?

1. **Positivity on full exceptional supports.** By [Stacks 0C5R](https://stacks.math.columbia.edu/tag/0C5R), $p: W \to X$ factors as a sequence of closed-point blowups $W = W_m \xrightarrow{\pi_m} W_{m-1} \to \dots \xrightarrow{\pi_1} W_0 = X$. For one point blowup $\pi_i$, the canonical formula gives $K_{W_i} = \pi_i^{\ast} K_{W_{i-1}} + E_i$ (coefficient $1 > 0$). By induction on $m$, every previously created exceptional curve pulls back effectively, and the new exceptional curve enters with coefficient $+1$; therefore $E_p$ is effective and **$\operatorname{Supp}(E_p) = \operatorname{Exc}(p)$** (no exceptional curve can accidentally receive coefficient $0$). By the same argument, $\operatorname{Supp}(E_q) = \operatorname{Exc}(q)$.
2. **Equal contracted curves.** Since $E_p = E_q$, we get $\operatorname{Exc}(p) = \operatorname{Exc}(q)$.
3. **One-step descent and induction on $\rho(W) - \rho(X)$.** If $p$ is not an isomorphism, its last blowup $\pi_m: W \to W_{m-1}$ contracts a $(-1)$-curve $C \subset \operatorname{Exc}(p) = \operatorname{Exc}(q)$. Thus $q(C)$ is a point. By [Stacks 0C5J](https://stacks.math.columbia.edu/tag/0C5J), $q$ factors uniquely through $\pi_m$ as $q = q_{m-1} \circ \pi_m$, where $q_{m-1}: W_{m-1} \to Y$ is again a proper birational morphism between smooth projective surfaces. Repeating $m$ times factors $q$ through $p$, yielding a birational morphism $f: X \to Y$ extending $\phi$.
4. **Symmetry & inverse identities.** Factoring $p$ through $q$ yields $g: Y \to X$ extending $\phi^{-1}$. Since $g \circ f = \mathrm{id}_X$ and $f \circ g = \mathrm{id}_Y$ on dense open sets and $X, Y$ are separated, they are identities everywhere—so $f$ is an isomorphism extending $\phi$.

Writing out that return bridge makes crystal clear *why* a bare sentence *"by negativity $E_p = E_q$, hence $X \cong Y$"* hides half the proof.

### Counterexample when the return implication fails ($\mathrm{Bl}_5 \mathbb{P}^2$)

Representation change into a lattice fails silently whenever a geometric hypothesis is dropped. On $X = \mathrm{Bl}_5 \mathbb{P}^2$, the conic class

$$
C = 2H - E_1 - E_2 - E_3 - E_4 - E_5
$$

satisfies $C^2 = 4 - 5 = -1$ and $K_X \cdot C = -6 + 5 = -1$. Now suppose the 5 points $p_1, \dots, p_5$ are **not** in general position—specifically, suppose $p_1, p_2, p_3$ are **collinear** on a line $L$. Then the strict transform $\widetilde{L}$ has class $H - E_1 - E_2 - E_3$ ($\widetilde{L}^2 = -2$), and the numerical $(-1)$-class splits as a **reducible** curve:

$$
2H - \sum_{i=1}^5 E_i \;=\; (H - E_1 - E_2 - E_3) \;+\; (H - E_4 - E_5).
$$

The lattice equations $C^2 = -1$ and $K_X \cdot C = -1$ still hold identically—yet *there is no irreducible $(-1)$-curve in that class*! The return implication ("numerical $(-1)$-class $\implies$ irreducible $(-1)$-curve") depends on general position, and breaks silently if you only look at $\mathbb{Z}^{1,r}$.

## Exercise 4a: lattice search + return-implication audit (chat with code tool)

```text
Before attempting any proof, use your Python tool.

Let X_r be the blowup of P^2 at r general points, and consider classes
C = aH - b_1 E_1 - ... - b_r E_r with C^2 = -1 and K.C = -1 (K = -3H + sum E_i).
1. For r = 1..8, enumerate all such classes with b_i >= 0 (except C = E_i).
   First prove from Cauchy-Schwarz that a is bounded, so the search is exhaustive.
2. For r = 9, count the classes with a <= A for A = 5, 10, 20, 40.
3. Explicitly state the RETURN IMPLICATION: what extra fact turns a numerical class
   into an actual irreducible (-1)-curve on X_r, and give an explicit collinearity
   counterexample when points are NOT in general position.
```

Expect `1, 3, 6, 10, 16, 27, 56, 240` for $r = 1\dots 8$, unbounded growth at $r = 9$, and the collinear splitting above for item 3.

## Exercise 4b: the model writes the checker, the computer decides

[`ex04_compute_check.py`](/files/math-research-agent/ex04_compute_check.py) asks the model only for `check(n) -> bool`, executes it in a subprocess with a timeout, and reports counterexamples:

```bash
# Erdős–Straus conjecture (open; verified far beyond this range in the literature)
python ex04_compute_check.py "4/n = 1/x + 1/y + 1/z has a solution in positive integers x, y, z" --from 2 --upto 5000
# false; smallest counterexample is the Fermat pseudoprime 341 = 11 * 31
python ex04_compute_check.py "if 2^n = 2 (mod n) then n is prime" --from 2 --upto 2000
```

Read every generated predicate before trusting it—and test it on a hand-verified `True` case and `False` case.

## Exercise 4c: exact certificates (27 lines on the Fermat cubic)

[`ex04_certificate_lines.py`](/files/math-research-agent/ex04_certificate_lines.py) asks the model for all 27 lines on $x_0^3 + x_1^3 + x_2^3 + x_3^3 = 0$ in $\mathbb{P}^3$ over $\mathbb{Q}(\omega)$ as pairs of points, then verifies *exactly* in SymPy that every line lies on the surface and all 27 are distinct (via row-reduced $2 \times 4$ matrices):

```bash
python ex04_certificate_lines.py
```

Adapt this certificate pattern to your own area: explicit curves, Jacobian singularities, Gröbner-basis cofactors, or Macaulay2 witnesses.

---

[← 3. Planning, routing, and search](/posts/2026/12/agent-system/planning-and-search/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [5. Literature retrieval and provenance →](/posts/2026/12/agent-system/literature/)
