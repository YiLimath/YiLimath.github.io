---
title: "7. Searching for Constructions: FunSearch and AlphaEvolve"
permalink: /posts/2026/12/agent-system/evolutionary-search/
redirect_from:
  - /posts/2026/08/agent-system/exploration-and-discovery/
  - /posts/2026/08/agent-system/parallelization/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

When a problem asks for a *construction*, such as a large cap set, a dense packing, a good bound, or a matrix-multiplication scheme, you don't need the model to be right. You need it to be **creative and cheap**, plus an evaluator that measures every attempt exactly. This is the most reliable setup in the series, because the verifier is a program that cannot be argued with.

## 1. The idea: evolve programs, not answers

FunSearch (Romera-Paredes et al., [*Nature* 625 (2023)](https://doi.org/10.1038/s41586-023-06924-6); [code](https://github.com/google-deepmind/funsearch)) has three parts:

1. **A skeleton.** A fixed algorithm with one missing function, for example "greedily add vectors to a cap set in order of `priority(v)`".
2. **An evaluator.** It runs the skeleton with a candidate `priority` and returns a score, such as the size of the cap set. Programs that crash or time out are discarded.
3. **An evolutionary loop.** It keeps a database of scored programs and prompts the LLM with the best few ("best-shot prompting": the public implementation's default puts 2 programs in each prompt) to write an improved version. Diversity comes from several *islands* that evolve separately (10 by default), with the weakest islands reset periodically.

Searching over *programs* rather than objects has two advantages. A short program can describe a huge object (a cap set in dimension 8 has hundreds of points), and the programs FunSearch found were **interpretable**: mathematicians could read the structure off the code and generalise it. FunSearch found a cap set of size 512 in dimension 8 (the previous best was 496), improved the lower bound on the cap-set capacity, and found online bin-packing heuristics better than first-fit and best-fit.

## 2. Scaling up: AlphaEvolve and what mathematicians did with it

AlphaEvolve (Novikov et al., [arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) evolves whole codebases, uses diff-based edits, and combines fast and strong models. Mathematical highlights:

* multiplication of 4×4 complex matrices with **48** scalar multiplications, the first improvement over Strassen's algorithm in this setting in 56 years;
* a new lower bound of **593** for the kissing number in dimension 11;
* on more than 50 open problems, it matched the state of the art in about 75% of cases and improved on it in about 20%.

Georgiev, Gómez-Serrano, Tao and Wagner, ["Mathematical exploration and discovery at scale"](https://arxiv.org/abs/2511.02864) (2025), then ran AlphaEvolve on 67 problems in analysis, combinatorics, geometry and number theory. It rediscovered the best known constructions in most cases and improved several. In some cases it turned constructions for specific n into formulas valid for all n, which humans then proved, partly with Deep Think and AlphaProof. This is the template for research use: **search finds the example, humans and provers turn it into a theorem.**

**Open implementations.** [OpenEvolve](https://github.com/algorithmicsuperintelligence/openevolve) (`pip install openevolve`) is an open AlphaEvolve-style framework that works with any OpenAI-compatible model API. [ShinkaEvolve](https://arxiv.org/abs/2509.19349) (Sakana AI) focuses on sample efficiency; it reports a state-of-the-art circle packing with about 150 samples.

## 3. When does this apply to your problem?

You need three things:

1. **A score that is cheap and exact.** It should take seconds, not hours, and be a number, not an opinion.
2. **A score that reflects the mathematics.** The search will exploit *any* gap between what you measure and what you mean. That includes floating-point tolerance in a packing check, a constraint the evaluator forgot to test, or a timeout that rewards crashing fast. Write the evaluator as carefully as a proof, and verify the final object independently.
3. **A search space where structure helps.** If random search does as well, the LLM adds nothing. Compare against a random-mutation baseline.

Examples near algebraic geometry where an evaluator is easy to write:

| Construction | Score | Exact check |
|---|---|---|
| plane curves of degree d with many nodes or cusps | number of singular points of the prescribed type | Jacobian ideal / Gröbner basis over ℚ or 𝔽_p |
| surfaces in ℙ³ of degree d with many nodes | number of nodes | singular locus computation |
| line or conic arrangements with prescribed incidences | incidences or a combinatorial invariant | exact linear algebra |
| lattice polytopes, for toric constructions | volume, number of lattice points, reflexivity | integer arithmetic |
| configurations of exceptional classes in Pic(Blᵣℙ²) | size of an orthogonal or disjoint family | intersection form (post 4) |

Working over 𝔽_p first and lifting afterwards is a classical trick that also makes evaluation fast.

## Exercise 7a: a tiny FunSearch for cap sets

[`ex07_mini_evolve.py`](/files/math-research-agent/ex07_mini_evolve.py) keeps FunSearch's core: the skeleton, best-shot prompting with the top two programs, and evaluation in a subprocess with a timeout. It drops islands and distributed sampling. The skeleton is a greedy cap-set builder in 𝔽₃ⁿ:

```python
def greedy_cap(n):
    vecs = sorted(itertools.product(range(3), repeat=n),
                  key=lambda v: priority(v, n), reverse=True)
    cap, forbidden = [], set()
    for v in vecs:
        if v in forbidden:          # v would complete a line a + b + v = 0 with a, b in cap
            continue
        for a in cap:
            forbidden.add(tuple((-a[i] - v[i]) % 3 for i in range(n)))
        cap.append(v)
    return cap
```

The evaluator also re-checks that the output really is a cap set, so the score cannot be faked. Baselines measured with the script: a constant priority gives caps of size **8, 16, 32, 64** for n = 3, 4, 5, 6, which is just {0,1}ⁿ. The true maxima are **9, 20, 45, 112**.

```bash
python ex07_mini_evolve.py --n 5 --iterations 30
```

Watch the score over iterations. Questions to answer:

* How quickly does it get past 32 for n = 5? Does it reach 45?
* Read the best program. Does it encode recognisable structure, such as symmetry, weight classes, or a product construction from smaller caps? FunSearch's best programs were readable in this way.
* Run 30 iterations with the prompt *without* the previous programs (pure resampling). Is evolution actually helping?

## Exercise 7b: evolve in a chat window (any model with a code tool)

```text
We will run an evolutionary search together. Use your Python tool for every evaluation.

Skeleton: greedy cap set in F_3^5. Sort all vectors by priority(v) (highest first);
add v unless it completes a line a + b + v = 0 (mod 3) with two chosen vectors.
Score = size of the resulting cap (verify it is a cap set).

Round 1: write 4 different priority functions, evaluate each, report scores.
Each later round: take the 2 best programs so far, write 4 variations that change
one idea at a time, evaluate, and keep a table of (version, idea, score).
Do 5 rounds. Never report a score you did not compute.
```

This takes a few minutes and shows the dynamics: early gains, plateaus, and occasional jumps when a structural idea appears.

## Exercise 7c: write an evaluator for your own problem

Pick a construction problem from your area and write `evaluate(program) -> score` first, before involving any LLM. Then:

1. Test the evaluator on hand-made good and bad candidates, including ones that should be *rejected*.
2. Try to cheat it: write a program that gets a high score without solving the problem. If you can, the search will too.
3. Only then plug it into `ex07_mini_evolve.py`, by replacing `EVALUATOR`, `SEED` and `PROMPT`, or into OpenEvolve for longer runs.

---

[← 6. Formal verification with Lean](/posts/2026/12/agent-system/lean/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [8. Putting it together →](/posts/2026/12/agent-system/research-agent/)
