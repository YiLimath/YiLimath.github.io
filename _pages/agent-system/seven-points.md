---
title: 'Seven points and the cubics that force the answer'
permalink: /posts/2026/12/Agent-System/seven-points/
classes: agent-system-page
full_page_reading: true
---

<link rel="stylesheet" href="/files/curve-search/lab.css">

[Return to the experiment](/posts/2026/12/Agent-System/#run-the-search)

The computation found a curve of degree 42 with multiplicity 16 at each of seven general points. It also found a way to make that curve using only cubics. Can the same cubics explain why no curve of smaller degree works?

**Yes.** Intersect a competing curve with the cubics. The only difficulty is that the competing curve might contain one of them. We will check the inequality one irreducible component at a time so we can see exactly when this happens.

## The statement

Let $P_1,\ldots,P_7$ be distinct points of the complex projective plane, with no three collinear and no six on a conic. We allow reducible and nonreduced curves. For $m$ a positive integer, let $\alpha(m)$ be the least degree of a nonzero homogeneous form vanishing to order at least $m$ at each point. Then

$$
\alpha(m)=\left\lceil\frac{21m}{8}\right\rceil.
$$

When $m=8q$, the minimizing form is unique up to a nonzero scalar. It is the $q$-th power of a product of seven cubics.

The underlying construction and the asymptotic constant are classical. Compare Cooper and Harbourne, [*Regina Lectures on Fat Points*, Remark 3.3 and Proposition 3.4](https://arxiv.org/pdf/1310.3552#page=5) and [Solution 7.9](https://arxiv.org/pdf/1310.3552#page=29). Their asymptotic invariant is the limit of $\alpha(m)/m$. We give the argument for each integer here so the rounding and equality case can be checked directly.

## 1. Find a cubic with one chosen double point

Fix $i$. A cubic has ten coefficients. Requiring a double point at $P_i$ uses three equations, and passing through the other six uses six more. Choose a nonzero solution $C_i$. We use the same letter for its equation and its curve.

Why is $C_i$ irreducible? At the seven marked points it has total multiplicity at least eight. A line contributes at most two. An irreducible conic is smooth and contributes at most five. A reducible conic contributes at most four, since orders add under multiplication even for a doubled line. A reducible cubic is a line times a conic, so it could contribute at most seven.

The order at $P_i$ is exactly two. A cubic of order three there would be a binary cubic in coordinates centered at that point and would split into lines over the complex numbers. No other marked point can be double. The line joining two double points would meet the cubic with total multiplicity at least four and would have to be a component.

Two distinct irreducible cubics with this same pattern would have intersection number at least $4+6=10$, whereas Bézout gives nine. Thus $C_i$ is unique up to scale. Cubics for different choices of $i$ are distinct.

## 2. Read the product by columns

Each row gives the orders of one factor. To read the order of their product at a point, add down its column.

| Factor | $P_1$ | $P_2$ | $P_3$ | $P_4$ | $P_5$ | $P_6$ | $P_7$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| $C_1$ | **2** | 1 | 1 | 1 | 1 | 1 | 1 |
| $C_2$ | 1 | **2** | 1 | 1 | 1 | 1 | 1 |
| $C_3$ | 1 | 1 | **2** | 1 | 1 | 1 | 1 |
| $C_4$ | 1 | 1 | 1 | **2** | 1 | 1 | 1 |
| $C_5$ | 1 | 1 | 1 | 1 | **2** | 1 | 1 |
| $C_6$ | 1 | 1 | 1 | 1 | 1 | **2** | 1 |
| $C_7$ | 1 | 1 | 1 | 1 | 1 | 1 | **2** |
| Product | 8 | 8 | 8 | 8 | 8 | 8 | 8 |

Write $F=C_1\cdots C_7$. Its degree is 21. So $F^q$ realizes the predicted degree at $m=8q$. We next use the same columns to get a lower bound.

## 3. Test an arbitrary irreducible curve

Let $B$ be irreducible of degree $e$. Write $b_j$ for its multiplicity at $P_j$ and $S=\sum_j b_j$. We claim

$$
3S\leq 8e,
$$

with equality exactly for our seven cubics.

**If $B=C_i$**, its degree is three and $S=8$. This gives equality by inspection. Applying Bézout to $C_i$ and itself would be invalid.

**Otherwise**, $B$ has no common component with any $C_i$. For each $i$, the local intersection multiplicity is at least the product of the two multiplicities. Thus

$$
3e = B\cdot C_i \geq S+b_i.
$$

Sum the seven inequalities. The additional $b_i$ terms contribute one more copy of $S$, giving

$$
21e\geq 8S.
$$

This is slightly stronger than we need. Indeed $S\leq 21e/8$ and $21/8$ is strictly smaller than $8/3$. Since $e$ is positive, the claimed inequality is strict in this case.

For the two intersection facts, see [Fulton's *Algebraic Curves*, Section 3.3, property (5), and the consequence of Bézout on p. 58](https://users.math.msu.edu/users/magyarp/Math419H/Fulton-Alg-Curves.pdf#page=66).

## 4. Sum over all components

Let $D$ be any curve of degree $d$ with the required orders. Both degree and the sum of the marked multiplicities add when we multiply forms. Apply the preceding bound to each component as many times as it occurs. Then

$$
21m \leq 3\sum_{j=1}^7 \operatorname{mult}_{P_j}D \leq 8d.
$$

This proves the rounded lower bound. It also identifies the equality case. If $m=8q$ and $d=21q$, both inequalities are equalities. Every marked order is exactly $m$, and every component is one of the $C_i$.

Let $a_i$ be its exponent and put $A=\sum_i a_i$. At $P_j$ every factor contributes once and $C_j$ contributes once more. Hence

$$
m=A+a_j\qquad (j=1,\ldots,7).
$$

All exponents are equal. They must be $q$, which proves uniqueness. In particular the degree-42 solution at order 16 is $F^2$ up to scale.

## 5. Fill the seven remainders

Write $m=8q+t$ with $0\leq t\leq 7$. When $t=0$ we are done. Otherwise multiply $F^q$ by a form of degree $d_t=\lceil21t/8\rceil$ with order at least $t$ at all seven points. The last row shows why one always exists.

| Remainder $t$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Degree $d_t$ | 3 | 6 | 8 | 11 | 14 | 16 | 19 |
| Coefficients minus conditions | 3 | 7 | 3 | 8 | 15 | 6 | 14 |

Each entry in the last row is $\binom{d_t+2}{2}-7\binom{t+1}{2}$. Positivity alone gives a nonzero solution. The product has degree $21q+d_t$, as required.

## What should a system remember?

Keep the two uses of the cubics separate. The upper bound used only a dimension count. The lower bound needed irreducibility and exact orders, which used the position of the points. If all seven points move onto a smooth conic, its $m$-th power already has degree $2m$. The upper construction survives, while the sharp lower bound fails. An agent can locate the broken step by looking at the bound on a conic's contribution in Step 1.

[Back to the design](/posts/2026/12/Agent-System/) · [Build and test the search](/posts/2026/12/Agent-System/build/)
