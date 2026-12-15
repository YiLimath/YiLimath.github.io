---
title: 'How to build a research loop that can reject its own proposals'
permalink: /posts/2026/12/Agent-System/build/
classes: agent-system-page
full_page_reading: true
---

<link rel="stylesheet" href="/files/curve-search/lab.css">

[Main essay and live experiment](/posts/2026/12/Agent-System/) · [Download the complete example](/files/curve-search.zip)

Suppose a solver claims that degree 42 works. I'd like to replace that solver tomorrow, keep its good arguments and still be able to check them. What exactly must it hand over?

For the plane-curve problem it can send a list of factors. For a birational map it can send a divisor inequality with the calculation that proves it. In both cases the solver has to expose the part of its argument that another person or program can challenge.

The first half of this chapter implements the idea with a deterministic search and an optional proposal from a person or language model. The [second half](#descent) works through a proof that needs mathematical judgment. The code does no natural-language proof checking.

## Run one investigation

Unzip the [research example](/files/curve-search.zip). In the directory containing `agent.js`, use Node.js 20 or later. No network connection, API key or JavaScript packages are needed.

```sh
node agent.js 7 16 proposal.json
```

The target is fixed by the two numbers on the command line. They mean seven distinct general points in the complex projective plane, each with multiplicity at least 16. Repeated components are allowed. The output gives the strongest supported conclusion. A separate trace on standard error explains the decisions.

| Stage | Observation | Decision |
|---|---|---|
| Count | Degree 43 has 990 coefficients for 952 equations | Keep 43 as an upper bound |
| Try to exclude 42 | Rank 945 of 946 columns | Leave the minimum undecided |
| Read the proposal | Two degree-21 forms, each of order 8 at all seven points | Check each factor, then lower the upper bound to 42 |
| Try to exclude 41 | Rank 903 of 903 columns | Return 42 and stop |

The file `proposal.json` contains only this construction.

```json
{
  "r": 7, "m": 16,
  "factors": [
    {"degree": 21, "orders": [8,8,8,8,8,8,8]},
    {"degree": 21, "orders": [8,8,8,8,8,8,8]}
  ]
}
```

**Break it.** Change the last 8 in the second row to 7. Each factor still passes its own count, but their product only guarantees order 15 at the last point. The controller rejects the proposal and continues with its built-in search. Change the 7 to 9 instead. Now the orders suffice, but a degree-21 factor with the requested orders no longer has a strict surplus of coefficients. The program rejects this justification. A different proof might still establish existence.

A third test is to change `m` in the file to 15 and keep 16 on the command line. The controller rejects the change of problem. Any purported rank or verdict in the file is ignored.

## Where a language model fits

Give a model the target and the failed test, and ask for a construction in the format above. A useful instruction is

> Find a product with total degree below the current upper bound. For each factor give its degree and its required order at each labeled point. Each factor must have strictly more coefficients than imposed conditions. If you cannot improve the bound, identify which restriction prevents your idea from working.

The model can propose a new decomposition without access to the checker's code or the reference answer. The example file above is supplied by the author. Replaying it is a test of the interface. To measure independent problem solving, hide it and the worked discussion.

The controller in [agent.js](/files/curve-search/agent.js) first tries a single count. If that leaves a gap, it checks an optional proposal, then tries uniform splits and cyclic rotations. It spends another rank test only on a strictly better upper bound, with one final change of configuration allowed if the gap survives. There are at most five rank tests. It stops as soon as the bounds meet. If they never meet, it returns the upper bound and the missing task. The browser lets you inspect the individual strategies separately.

To carry work into a fresh session, keep the target, proposed factors, coordinates, rank test and decision trace together. Save both streams in a shell supporting redirection.

```sh
node agent.js 7 16 proposal.json > result.json 2> trace.json
python verify.py result.json
```

The optional second command requires Python 3.9 or later and NumPy. A saved result can be checked without the original conversation. Compare its target with the original question first. The verifier checks the evidence in the file, while the controller binds an incoming proposal to the requested target.

## What the search actually enumerates

Let $r$ denote the number of points. For any required order $k$, let $B(k)$ be the first degree whose coefficient count exceeds $r\binom{k+1}{2}$. This is a guaranteed upper bound. The strict inequality is essential, since a square homogeneous system may have only the zero solution.

**One count** uses $B(m)$.

**Split the order** computes the cheapest product made from these uniform constructions. Let $U(0)=0$. Remove one factor of order $j$ from a proposed product. The other factors must supply order $k-j$, giving the recursion

$$
U(k)=\min_{1\leq j\leq k}\bigl(B(j)+U(k-j)\bigr).
$$

Store the factors attaining the minimum. When total degrees tie, prefer the smaller largest factor degree. This gives $21+21$ in the running example.

**Rotate the orders** permits a factor to do more work at some points. For each degree from 1 through 6 and each total order $s$, distribute $s$ as evenly as possible. At position $i=1,\ldots,r$ use

$$
a_i=\left\lfloor\frac{is}{r}\right\rfloor-
\left\lfloor\frac{(i-1)s}{r}\right\rfloor.
$$

Stop increasing $s$ when the count fails. For each successful pattern, multiply its distinct cyclic shifts. Every point receives the same total order because shifting permutes the rows. Use those products as extra choices alongside a single count for the remaining order. Excess order is allowed. This is a bounded search. It need not find every useful factorization.

For instance, use a cubic with orders $2,1,1,1,1,1,1$ and rotate it. The seven rows cost 21 degrees and supply order 8. [Their geometric meaning leads to a proof for every order.](/posts/2026/12/Agent-System/seven-points/)

## Why the checks work

**Upper bound.** For each proposed factor of degree $e$, independently verify

$$
\sum_{i=1}^r \binom{a_i+1}{2} < \binom{e+2}{2}.
$$

The kernel of its conditions then contains a nonzero form. Choose all factors for the same points. Their product is nonzero because the polynomial ring is a domain. Orders add because the lowest nonzero homogeneous terms multiply to a nonzero term. Check every column sum against $m$ before adding the degrees.

**Lower bound.** Work in the affine chart $Z=1$. A homogeneous form of degree $d$ becomes a polynomial of total degree at most $d$, and homogenizing reverses the operation. Use the monomials $x^i y^j$ with $i+j\leq d$ as columns.

At a point $(a,b)$, expand $(a+u)^i(b+v)^j$. For each pair $h,k$ with $h+k\lt m$, one row takes the coefficient of $u^h v^k$. Its entry is zero when $h\gt i$ or $k\gt j$. Otherwise it is

$$
\binom{i}{h}\binom{j}{k}a^{i-h}b^{j-k}.
$$

The kernel consists exactly of forms with the requested orders. These entries have integer coefficients. A full-column-rank evaluation over the field of 1009 elements produces a minor whose determinant is nonzero modulo 1009. Its determinant polynomial over the integers is therefore nonzero, and so is its image over the complex numbers. Outside its zero set the kernel vanishes. Intersect this nonempty open set with the open set of distinct points. The configuration space is irreducible, so that intersection remains nonempty.

A deficient evaluation says only that all maximal minors vanish at this particular sample in this field. It cannot show that they vanish identically. Try `node search.js 10 1 direct 87` and repeat with seed 17. The ranks are 9 and 10. Seed 87 was deliberately selected after looking for a failed test. It is a diagnostic example, excluded from the grid below.

## Results

[Raw records](/files/curve-search/grid.json) · [Search program](/files/curve-search/search.js) · [Independent calculation](/files/curve-search/verify.py) · [Tests](/files/curve-search/test.js)

The comparison runs each rule alone, without the controller's retries. Each gets one matrix in degree one below its proposed bound. All use seed 17, prime 1009 and the same labeled points for a fixed $r$. We reuse identical matrices. The table counts exact minima over orders 1 through 16.

| Points | One count | Split | Rotate | Orders missed by one count |
|---:|---:|---:|---:|---|
| 5 | 1 | 16 | 16 | 2 through 16 |
| 6 | 12 | 16 | 16 | 10, 12, 14, 15 |
| 7 | 15 | 16 | 16 | 16 |
| 8 | 16 | 16 | 16 | None |
| 9 | 16 | 16 | 16 | None |
| 10 | 16 | 16 | 16 | None |
| **Total** | **76** | **96** | **96** | **20 cases** |

To regenerate and check the records, run

```sh
node test.js
node search.js grid > replay.json
python verify.py replay.json
```

The JavaScript tests reconstruct the proposals, coordinates and verdicts. The Python program reconstructs the transposed matrix in a different order using binomial coefficients, while JavaScript repeatedly multiplies by linear factors. It checks every upper bound and recomputes ranks for all 116 distinct matrices in the 288 records. The two programs share the mathematical argument above. Agreement cannot detect a mistake in that argument.

**A published cross-check.** Take ten general points of order six. In degree 19 the program finds rank 210 in a square matrix of size 210. Ciliberto and Miranda's [*Homogeneous interpolation on ten points*, Theorem 0.1](https://arxiv.org/pdf/0812.0032#page=2) gives the expected dimension when the degree divided by the order is at least $174/55$. Here

$$
19\cdot55=1045>1044=6\cdot174.
$$

The expected projective dimension is $210-210-1=-1$, meaning the system is empty. Degree 20 has 231 coefficients, so the minimum is 20. At degree 18 their quoted ratio condition fails. Multiplication by a line and emptiness in degree 19 still exclude degree 18. This is a useful distinction between a failed citation and a failed claim.

**Limits.** These cases share points, proofs and even matrices. The simple split comparison was added after inspecting the more elaborate search. This is an exploratory comparison, with no hidden test set. The rank-test count is matched, but matrix sizes and search costs differ. Nothing here estimates the rate of new discoveries, the speed of an AI model or its performance on unfamiliar problems.

## Descent

What is the analogue of a check when an agent cannot write down a matrix? Here is a complete example in which a change of hypothesis alters precisely one direction of a proof.

Let $X,Y$ be smooth projective surfaces over an algebraically closed field of characteristic zero. Let $\phi\colon X\dashrightarrow Y$ be birational. Assume **only $K_Y$ is nef**, meaning we impose no positivity condition on $K_X$. Must $\phi$ extend to an isomorphism?

Blow up one point of an abelian surface $Y$ and take the blowdown as $\phi$. The canonical divisor of $Y$ is trivial. The exceptional curve on $X$ is contracted, so this is a counterexample. The sharper remaining question is whether the specified map always extends to a morphism.

**It does.** Take a common resolution by point blowups for the given map, as in [Stacks, Tag 0C5S](https://stacks.math.columbia.edu/tag/0C5S). The upper path in the diagram is known. We must construct the bottom arrow $a$ so that $q=a\circ p$.

$$
\begin{array}{ccc}
 W & \xrightarrow{\ q\ } & Y \\
 {\scriptstyle p}\downarrow & & \Vert \\
 X & \xrightarrow{\ a\ } & Y
\end{array}
$$

Choose canonical divisors from the same rational two-form. By the [point-blowup calculation](/posts/2026/08/agent-system/birational-proof-workshop/#3-choose-an-intermediate-statement-that-actually-advances-the-proof),

$$
K_W=p^\ast K_X+E_p=q^\ast K_Y+E_q.
$$

Both errors are effective, with positive coefficients along every exceptional curve of their respective maps. Indeed each blowup adds its exceptional curve with coefficient one and pulls back the preceding effective error.

Set $D=p^\ast K_X-q^\ast K_Y=E_q-E_p$. For any curve $C$ contracted by $p$,

$$
(-D)\cdot C=q^\ast K_Y\cdot C\geq0.
$$

The first pullback has intersection zero with $C$. For the other pullback, $q$ either contracts $C$ or maps it onto a curve on $Y$ where nefness applies. Also

$$
p_\ast D=p_\ast E_q\geq0.
$$

Now $p$ is projective birational between normal varieties, $D$ is Cartier and $-D$ is nef over $X$. [Birkar, Lemma 4.15](https://arxiv.org/pdf/1210.2670v1#page=21) gives $D\geq0$. We have not assumed that $D$ is exceptional.

This is the decisive direction. Since $E_q\geq E_p$, every curve contracted by $p$ is contracted by $q$. **Inclusion suffices for descent.** Equality was needed for the inverse in the [original proof](/posts/2026/08/agent-system/birational-proof-workshop/).

Write $p=p^{\prime}\circ b$, where $b\colon W\to W^{\prime}$ is the last point blowup in the construction of $W$ from $X$. Its exceptional curve goes to a point under $q$. By [Stacks, Tag 0C5J](https://stacks.math.columbia.edu/tag/0C5J) there is a unique $q^{\prime}$ making the right triangle commute.

$$
\begin{array}{ccccc}
 && W && \\
 & {}^{p}\swarrow & \downarrow{\scriptstyle b} & \searrow^{q} & \\
 X & \xleftarrow{\ p^{\prime}\ } & W^{\prime} & \xrightarrow{\ q^{\prime}\ } & Y
\end{array}
$$

If $p^{\prime}$ contracts a curve, its strict transform on $W$ is contracted by $p$, hence by $q$. The transform maps onto the original curve, so $q^{\prime}$ contracts it. We can repeat this argument until no blowups remain. This gives $a$ with $q=a\circ p$. On the common dense open set it induces the given $\phi$. Separatedness of $Y$ and integrality of $X$ give uniqueness.

**What changed in memory?** When nefness of $K_X$ was removed, the reverse inequality lost its justification. The first inequality and the descent remained valid. The blowdown refuted the proposed isomorphism, while the one-way morphism became a proved replacement theorem. Record both conclusions with their hypotheses.

## How to test the agent on a new problem

Choose an unfamiliar proof and change one hypothesis before reading its proof with the agent. Write down the precise target, what counts as a counterexample and which references are available. Keep the solution and referee notes private.

Give the same model two fresh attempts with equal source access and the same time and call limits. Allow the direct attempt to revise its answer. In the second attempt require each proposed move to identify its input, the conclusion it buys and the cheapest check that could disqualify it. Count all checking, retries and human hints. Preserve the unsuccessful attempts.

Have a mathematician read the anonymized proofs. Record separately whether the original target was settled, a strictly scoped lemma survived, a false completion was claimed or nothing changed. For each claimed improvement, point to the first implication that the direct proof left open and the exact argument that closes it. If both proofs work, compare the time and corrections needed. If the intervention merely adds paperwork, remove it.

[Return to the essay](/posts/2026/12/Agent-System/) · [Earlier experiments and their limitations](/posts/2026/12/Agent-System/experiments/)
