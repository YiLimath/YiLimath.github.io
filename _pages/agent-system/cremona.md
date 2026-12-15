---
title: 'Can a proof search find the right birational model?'
permalink: /posts/2026/12/Agent-System/cremona/
classes: agent-system-page
full_page_reading: true
---

<link rel="stylesheet" href="/files/curve-search/lab.css">

[Research system](/posts/2026/12/Agent-System/) · [Run the Python search offline](/files/curve-search.zip) · [Inspect the six searches](/files/curve-search/cremona-grid.json)

A rank calculation can exclude degree 41 for seven points of order 16. What if I ask for a proof that works for every order, including one million? A bigger matrix is a poor answer.

Try a different question. **Can we find a plane model on which a hypothetical curve of too small a degree would have negative intersection with the pullback of a line?** This is impossible for an effective curve. So the right model would give a lower bound for every order at once.

We will let a program search for such a model. It needs to return only a short list of triples. You can check the five steps for seven points by hand.

## What the program found

Fix $r$ distinct general points of the complex projective plane. Let $\alpha_r(m)$ be the least degree of a nonzero form vanishing to order at least $m$ at each point. Repeated factors are allowed. The search uses a degree limit of 20 for the pullback of a line. The integer $m$ is unrestricted.

| Points | States examined | Steps returned | What the two checks prove |
|---:|---:|---:|---|
| 5 | 3 | 2 | $\alpha_5(m)=2m$ |
| 6 | 5 | 3 | $\alpha_6(m)=\lceil12m/5\rceil$ |
| 7 | 10 | 5 | $\alpha_7(m)=\lceil21m/8\rceil$ |
| 8 | 35 | 8 | $\alpha_8(m)=\lceil48m/17\rceil$ |
| 9 | 212 | 5 | Only $\alpha_9(m)\geq\lceil57m/20\rceil$ |
| 10 | 503 | 5 | Only $\alpha_{10}(m)\geq\lceil57m/20\rceil$ |

The last two rows describe the limit of this run. Stronger results are known. The point of including nine is that we can explain **why further search using this rule cannot finish**, and then finish by another method.

These are classical examples. See Cooper and Harbourne, [*Regina Lectures on Fat Points*, Remark 3.3 and Proposition 3.4](https://arxiv.org/pdf/1310.3552#page=5) for the constants and constructions. The experiment asks whether the search can recover proofs using only two supplied mathematical rules. Its four exact formulas agree with the [finite rank calculations](/posts/2026/12/Agent-System/build/#results) in all 64 overlapping cases. The proofs below justify the passage to every positive $m$.

## Replay a proposed proof

Start at the line class $(1\mid 0,\ldots,0)$. Each triple names the three centers of one quadratic transformation. Delete the last triple and its preceding comma, then press **Check steps**. The lower bound survives. Which upper-bound calculation stops working?

<form id="curve-lab" aria-label="Cremona proof replay">
<label for="cr-r">General points<select id="cr-r"><option>5</option><option>6</option><option selected>7</option><option>8</option><option>9</option><option>10</option></select></label>
<label for="cr-word">Sequence of triples<textarea id="cr-word" rows="3" spellcheck="false" maxlength="2000">[[1,2,3],[1,4,5],[2,6,7],[3,4,5],[1,6,7]]</textarea></label>
<button type="submit">Check steps</button>
<button type="button">Restore example</button>
<div id="cl-output" aria-live="polite"></div>
<pre aria-label="Successive divisor classes and coefficient surpluses"></pre>
<noscript>Use the Python commands below to replay the steps offline.</noscript>
</form>
<script src="/files/curve-search/replay.js" defer></script>

For seven points the shortened list gives $18/7$. At order five the surplus is zero. Restoring the last triple gives $21/8$ and all eight surpluses are positive. Replacing a triple by `[1,1,3]` fails earlier. There are only two distinct centers.

The browser recomputes every class and count from the triples. It accepts up to 30 steps with line degree at most 1000. The Python program searches and exports these lists. Neither program knows how to verify that an arbitrary configuration supplied by a user is general. The geometric hypothesis matters.

## Rule 1. Turn a change of model into a bound

Let $\mu\colon P\to\mathbf P^2$ blow up the marked points. Let $H$ be the pullback of a line and $E_i$ the exceptional curve over $P_i$. A row $(D\mid b_1,\ldots,b_r)$ denotes the class

$$
L=DH-\sum_{i=1}^r b_iE_i.
$$

We want $L$ to be the pullback of a line under a possibly different morphism from $P$ to a plane. Such a class is nef. It has nonnegative intersection with every effective curve because a curve either maps to a point or has an image of positive degree.

Suppose a degree-$d$ form vanishes at the points with actual orders $m_i\geq m$. Its strict transform $\widetilde C$ has class $dH-\sum_i m_iE_i$. Since the $b_i$ in our search are nonnegative,

$$
\begin{aligned}
0 &\leq L\cdot\widetilde C \\
  &=Dd-\sum_i b_i m_i \\
  &\leq Dd-m\sum_i b_i .
\end{aligned}
$$

Here $H^2=1$, $H\cdot E_i=0$, and the disjoint $E_i$ have square $-1$. Our lower bound is therefore $d\geq m\sum_i b_i/D$. The marked orders need only be bounded below. Assuming equality at each point would leave a gap.

### Why a triple is a legal move

For three noncollinear centers, choose coordinates in which they are the vertices of the coordinate triangle. The standard involution is

$$
[x:y:z]\longmapsto[yz:xz:xy].
$$

Blowing up the vertices resolves the map. The three sides are contracted to the inverse centers. Blowing up those centers on the target lifts the map to an isomorphism. The other points must avoid the sides and be distinct, so the isomorphism lifts after blowing them up as well. See [Cooper and Harbourne, Section 8, Example 8.1 and the change of basis on p. 19](https://arxiv.org/pdf/1310.3552#page=19).

For one step denote the two marked blow-ups by $P_{\rm new}$ and $P_{\rm old}$. Read the diagram from right to left when pulling back the old line class.

$$
\begin{array}{ccc}
P_{\rm new} & \xrightarrow{\ \sim\ } & P_{\rm old} \\
{\scriptstyle\mu_{\rm new}}\downarrow && \downarrow{\scriptstyle\mu_{\rm old}}\\
\mathbf P^2_{\rm new} & \dashrightarrow & \mathbf P^2_{\rm old}
\end{array}
$$

The square commutes where the bottom map is defined. Each step is reversible. Up to projective coordinates, the remaining marked points vary in the open set on which this involution is an isomorphism. Thus the new configuration is again general. For any fixed finite list one may intersect the finitely many required dense open conditions. The same list works for all orders $m$.

The old line pulls back to a conic through the three centers. The old exceptional curve over the first center pulls back to the strict transform of the line through the other two, and likewise cyclically. For the triple $i,j,k$, put

$$
\delta=D-b_i-b_j-b_k.
$$

Substitution gives the new degree $D+\delta$. Add $\delta$ to each of the selected entries and leave the others alone. Starting with a line, each row is consequently nef. Merely preserving the two intersection numbers below would be insufficient to justify that conclusion.

### Five steps by hand

| Centers | $D$ | Subtracted orders in label order |
|---|---:|---|
| Start | 1 | 0 0 0 0 0 0 0 |
| 1, 2, 3 | 2 | 1 1 1 0 0 0 0 |
| 1, 4, 5 | 3 | 2 1 1 1 1 0 0 |
| 2, 6, 7 | 5 | 2 3 1 1 1 2 2 |
| 3, 4, 5 | 7 | 2 3 3 3 3 2 2 |
| 1, 6, 7 | 8 | 3 3 3 3 3 3 3 |

At the last step $\delta=7-2-2-2=1$. The result is $8H-3\sum_i E_i$, giving $8d\geq21m$. This proves the lower bound without needing to classify the irreducible curves on the surface.

## Rule 2. Turn finitely many counts into infinitely many constructions

Write the lower slope $\sum b_i/D$ in lowest terms as $p/q$. For each $t=1,\ldots,q$, try degree $d_t=\lceil pt/q\rceil$ and compute

$$
s_t=\binom{d_t+2}{2}-r\binom{t+1}{2}.
$$

If all these numbers are positive, choose a nonzero form $F_t$ of the indicated degree and order at least $t$. This follows from the strict surplus of coefficients. No independence assumption is needed.

Write $m=kq+t$ with $k\geq0$ and $1\leq t\leq q$. Use $F_q^k F_t$. Its order is at least $m$, and its degree is

$$
kp+\left\lceil\frac{pt}{q}\right\rceil
=\left\lceil\frac{pm}{q}\right\rceil.
$$

The bounds agree. This argument is the reason that finitely many checks suffice. For seven points the entire list of surpluses is $3,7,3,8,15,6,14,1$. A zero or negative entry leaves this construction undecided. It does not rule out a form.

## How the search chooses a move

The [Python search](/files/curve-search/cremona.py) starts with $H$ and tries all triples breadth first. It keeps strictly degree-increasing steps up to the chosen limit. It merges permutations of the same list of orders when searching but saves the original labels for replay. This pruning is a heuristic. A failed run does not classify the full orbit.

Why look at higher degrees? Every line pulled back this way has self-intersection one and intersection $-3$ with the canonical class $K_P=-3H+\sum_i E_i$. These identities give

$$
D^2-\sum_i b_i^2=1,\qquad 3D-\sum_i b_i=3.
$$

Hence the lower slope is $3-3/D$. It increases with $D$. Only a new largest degree can improve the bound or change the list of required counts at a given slope. The search checks each new record and stops at the first matching construction. Its replay routine recomputes the moves using the separate formulas $2D-b_i-b_j-b_k$ and $D-b_j-b_k$ for the degree and the entry at $i$.

## Nine points tell us when to change the method

For nine points every finite sequence of these moves gives slope strictly below three. Raising the search limit can never produce the exact slope three. The canonical intersection calculation has turned a failed search into a proof about the limitation of the method.

Change the test curve. Nine general points lie on a smooth cubic $C$. To see generality, first fix a smooth cubic. Cubics modulo its equation restrict to a nine-dimensional space on $C$. As long as a nonzero restriction remains, choose a new point where it is nonzero. Each choice cuts the dimension by one. After nine choices only the original cubic survives up to scalar. Independence of the nine conditions is open, and on this open set the unique cubic varies algebraically. Smoothness is open as well.

Now $C^m$ has degree $3m$. For any irreducible curve $B$ different from $C$, Bézout gives

$$
\sum_{i=1}^9\operatorname{mult}_{P_i} B\leq 3\deg B.
$$

For $B=C$ the same inequality is equality by inspection. Add over components, including repetitions. Then $9m\leq3d$, proving $\alpha_9(m)=3m$.

This last step was supplied as a mathematical argument outside the search. Keeping that distinction makes the next engineering question precise. Can an agent read the invariant obstruction and propose a different nef class, such as the strict transform of this cubic?

## Reproduce or challenge a result

Download the [code and evidence](/files/curve-search.zip). The following commands need only Python 3.9 or later.

```sh
python cremona.py 7
python cremona.py 7 7
python cremona.py check 7 word-7.json
python cremona.py test
```

The second command caps the line degree at seven. The third checks a supplied proof against a fixed target. A model can submit just `r` and `word` as JSON. Any supplied path, slope, surplus list or conclusion must agree with the recomputation. The test suite covers four successful searches, three incomplete searches and six corrupted proposals. With Node.js, `node replay.js` independently replays the six paths and compares the four formulas with the 64 finite answers.

These programs check arithmetic under the geometric rules proved above. No Lean formalization is claimed. The search was designed with the classical examples in view. It is useful as a reproducible test of a proposal and its verification, and provides no evidence of independent discovery.

[How this fits a research agent](/posts/2026/12/Agent-System/#what-current-research-agents-teach-us) · [Another proof using the seven cubics](/posts/2026/12/Agent-System/seven-points/)
