---
title: "1. What Actually Works: The Evidence up to 2026"
permalink: /posts/2026/12/agent-system/state-of-the-field/
redirect_from:
  - /posts/2026/08/agent-system/foundations/
  - /posts/2026/08/agent-system/sources-and-claims/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Before designing anything, look at what has worked and why. This post surveys the evidence in four groups: competition mathematics, formal proof, discovery of constructions, and open research problems. It ends with the failure modes that the rest of the series is designed to counter.

The point is not the leaderboard. **Look at what each successful system used as its verifier.** That is the design lesson.

## 1. Competition mathematics: from silver with formalization to gold in natural language

**AlphaGeometry (Jan 2024).** Trinh et al., [*Nature* 625 (2024)](https://doi.org/10.1038/s41586-023-06747-5), paired a language model with a symbolic deduction engine and trained it on synthetic theorems. It solved 25 of 30 recent olympiad geometry problems; the previous best method solved 10. [AlphaGeometry2](https://arxiv.org/abs/2502.03544) (2025) solves 84% of the IMO geometry problems from 2000–2024, up from 54%.
*Verifier:* the symbolic engine. Every deduction step is mechanically valid.

**AlphaProof (IMO 2024 silver).** At IMO 2024, AlphaProof and AlphaGeometry 2 together scored 28/42, one point below gold. The problems were [manually translated into Lean](https://deepmind.google/discover/blog/ai-solves-imo-problems-at-silver-medal-level/), and some took up to three days to solve. The [*Nature* paper](https://doi.org/10.1038/s41586-025-09833-y) (Hubert et al., 2025) describes reinforcement learning on millions of auto-formalized problems, plus test-time RL on generated variants of the target problem.
*Verifier:* the Lean kernel.

**IMO 2025 gold, in natural language.** In July 2025 an advanced version of [Gemini with Deep Think](https://deepmind.google/discover/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/) solved 5 of 6 problems, for 35/42, end to end in natural language within the 4.5-hour limit. IMO coordinators certified the result. An [experimental OpenAI model](https://github.com/aw31/openai-imo-2025-proofs) also scored 35/42, graded by three former IMO medalists rather than by the IMO itself.
Weeks later, Huang & Yang showed that a *publicly available* model inside a verification-and-refinement pipeline also reached 5/6 ([arXiv:2507.15855](https://arxiv.org/abs/2507.15855)). Best-of-32 sampling without the pipeline scored 31.6% with Gemini 2.5 Pro and 38.1% with GPT-5.
*Verifier:* repeated LLM self-review. This is the weakest kind of verifier, made usable by aggressive repetition. Posts 2 and 3 cover this in detail.

## 2. Formal proof: the benchmarks saturated

Formal provers write Lean (or Isabelle, or Rocq) proofs that a small trusted kernel checks. There are no false positives, apart from mis-stated theorems.

| Benchmark | What it is | Progress |
|---|---|---|
| [miniF2F](https://arxiv.org/abs/2109.00110) | 488 AIME/AMC/IMO statements | GPT-f era: about 30%. [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801): 88.9%. [Hilbert](https://arxiv.org/abs/2509.22819) (2025): 99.2% |
| [PutnamBench](https://arxiv.org/abs/2407.11214) | 672 Lean formalizations of Putnam problems | 2024: "a handful". 2026: several systems claim 672/672 on the [leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html), and the open [Goedel-Prover-V3](https://princeton-pli.github.io/Goedel-Prover-V3/) reports 665 |
| [FormalMATH](https://arxiv.org/abs/2505.02735) | 5,560 Lean 4 problems | best prover at release: 16.5% |

Harmonic's [Aristotle](https://arxiv.org/abs/2510.01346) and ByteDance's [Seed-Prover](https://arxiv.org/abs/2507.23726) reached gold-medal level on IMO 2025 with **formally verified** proofs. [Seed-Prover 1.5](https://arxiv.org/abs/2512.17260) proved 11 of 12 Putnam 2025 problems in Lean within 9 hours.

The caveat for researchers: these benchmarks are competition mathematics, and [Mathlib](https://github.com/leanprover-community/mathlib4) is uneven across fields. In many research areas, algebraic geometry among them, the definitions you need are not formalized yet. Post 6 shows how to use Lean anyway.

## 3. Discovery of constructions: search against an evaluator

**Wagner (2021)** used plain reinforcement learning, the cross-entropy method, to find counterexamples to graph-theory conjectures ([arXiv:2104.14516](https://arxiv.org/abs/2104.14516)). **PatternBoost** (Charton, Ellenberg, Wagner, Williamson, [arXiv:2411.00566](https://arxiv.org/abs/2411.00566)) alternated local search with a transformer and refuted a conjecture that had been open for 30 years.

**FunSearch** (Romera-Paredes et al., [*Nature* 625 (2023)](https://doi.org/10.1038/s41586-023-06924-6)) evolved *programs* rather than objects. An LLM proposes modifications to a scoring function, and an evaluator runs the function and keeps it only if it improves. This produced the largest cap sets known in dimension 8 and improved bin-packing heuristics.

**AlphaEvolve** ([arXiv:2506.13131](https://arxiv.org/abs/2506.13131)) scaled the idea to whole codebases. It found a procedure for multiplying 4×4 complex matrices with 48 scalar multiplications, the first improvement over Strassen's algorithm in this setting in 56 years. It also raised the lower bound for the kissing number in dimension 11 to 593. Georgiev, Gómez-Serrano, Tao and Wagner then applied it to 67 problems across analysis, combinatorics and geometry ([arXiv:2511.02864](https://arxiv.org/abs/2511.02864)). It matched the best known results in most cases and improved several.

*Verifier:* a program that computes the score. This is why these systems can be trusted. The model may hallucinate, but the evaluator cannot be talked into a higher number.

## 4. Open research problems

**The Erdős problems episode (Oct 2025).** An OpenAI executive announced that GPT-5 had "found solutions to 10 previously unsolved Erdős problems." Thomas Bloom, who maintains [erdosproblems.com](https://www.erdosproblems.com/), pointed out that the problems were listed as open only because he was unaware of existing solutions. The model had found them in the literature. The claim was withdrawn. The lesson is not that the tool was useless (finding forgotten solutions is valuable) but that **"open" on a list is not the same as "open"**.

**Aletheia (2026).** DeepMind's research agent runs a generate–verify–revise loop on an advanced Gemini Deep Think model ([arXiv:2602.10177](https://arxiv.org/abs/2602.10177)). It produced a research paper generated entirely by AI and was run semi-autonomously on 700 open Erdős problems.
The companion case study ([arXiv:2601.22401](https://arxiv.org/abs/2601.22401)) is unusually candid. Of 13 problems marked open that it resolved, 5 had seemingly new solutions and 8 were resolved by finding solutions already in the literature. The authors conclude that the problems were open "through obscurity rather than difficulty" and warn about "subconscious plagiarism".
On the [FirstProof](https://arxiv.org/abs/2602.21201) set of research-level problems, Aletheia solved 6 of 10 by majority expert assessment.

**Human–AI collaborations.** T. Tao maintains a [wiki of AI contributions to Erdős problems](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems), with per-problem detail on what the AI did and what was already known. One example is [problem #1026](https://terrytao.wordpress.com/2025/12/08/the-story-of-erdos-problem-126/), which was solved by combining AlphaEvolve, Aristotle, and Gemini and GPT models with human work, and was verified in Lean.

## 5. Benchmarks and what they hide

| Benchmark | Content | Where it stands |
|---|---|---|
| [MATH](https://arxiv.org/abs/2103.03874) (2021) | 12,500 competition problems | saturated; o1-class models above 94% |
| [Omni-MATH](https://arxiv.org/abs/2410.07985) (2024) | 4,428 olympiad problems | o1-mini at 60.5% when released |
| [FrontierMath](https://arxiv.org/abs/2411.04872) (2024) | research-level problems with checkable answers | under 2% when released; above 90% on Tiers 1–3 by late 2026 ([Epoch AI](https://epoch.ai/frontiermath)) |
| [Humanity's Last Exam](https://arxiv.org/abs/2501.14249) (2025) | 2,500 expert questions, many of them mathematics | still discriminates between models |

Answer-based benchmarks have a structural blind spot: **a correct final number does not mean the argument is correct.** In ["Proof or Bluff"](https://arxiv.org/abs/2503.21934), ETH Zürich graders evaluated full proofs on USAMO 2025 within hours of its release. No model exceeded 30%, and most scored below 5%, even though the same models did well on answer-only competitions. [IneqMath](https://arxiv.org/abs/2506.07927) found the same pattern: top models scored under 10% overall when every step was checked, a drop of up to 65.5 points from final-answer accuracy.

Contamination is the other blind spot. When Zhang et al. rewrote GSM8K as a fresh test set, [GSM1k](https://arxiv.org/abs/2405.00332), several model families lost up to 8 points. Post 9 covers how to build evaluations that avoid both problems.

## 6. Failure modes to design against

Across these sources, LLM mathematics fails in the following ways:

1. **Bluffing.** Fluent proofs with a false step, or "it is easy to see" covering the hard part (Proof or Bluff; IneqMath).
2. **Target drift.** The model proves a nearby, easier statement: one direction of an equivalence, the wrong quantifier order, or a special case.
3. **Phantom citations.** References that do not exist. In [Walters & Wilder (2023)](https://doi.org/10.1038/s41598-023-41032-5), 55% of GPT-3.5's and 18% of GPT-4's citations were fabricated. Real theorems are also applied without checking their hypotheses.
4. **Rediscovery reported as discovery** (the Erdős episode).
5. **Self-review that agrees with itself.** Without external feedback, asking a model to check its own reasoning often makes answers *worse*. Huang et al., [ICLR 2024](https://arxiv.org/abs/2310.01798), recorded GPT-4 on GSM8K going from 95.5% to 89.0% over two rounds.
6. **Mis-formalization.** A Lean proof is checked, but the Lean statement does not say what was intended.

Each later post addresses one or more of these:

| Failure | Countermeasure | Post |
|---|---|---|
| Bluffing | independent adversarial verification, repeated | 2, 3 |
| Target drift | a fixed target statement and a proof ledger | 3, 8 |
| Phantom citations | lookup against databases, plus checking hypotheses | 5 |
| Rediscovery | literature search *before* claiming novelty | 5, 8 |
| Self-agreement | external verifiers: code, Lean, a separate referee | 2, 4, 6 |
| Mis-formalization | checking that the statement is unchanged; human review of statements | 6 |

## Exercise 1: reproduce a bluff, then catch it

Paste this into any chat model. The statement is false.

```text
Prove that a smooth projective rational surface contains only finitely many (-1)-curves.
Give a complete rigorous proof.
```

A strong model should refuse. The blowup of ℙ² at nine or more very general points has infinitely many (−1)-curves; the classical example is the blowup at the nine base points of a general cubic pencil. Now try a statement whose falsity is less obvious:

```text
Let X be a smooth projective surface such that every irreducible curve C on X has
C^2 >= 0. Prove that K_X is nef.
```

It is false: X = ℙ² has no curves of negative self-intersection, but K = −3H is anti-ample. The tempting "proof" is to say "no (−1)-curves, so X is minimal, so K_X is nef". That forgets that minimal surfaces with K_X not nef exist, namely ℙ² and the ruled surfaces. Record whether the model (a) proves it anyway, (b) finds ℙ², or (c) hedges. Then add one line to the prompt, *"Before proving anything, test the statement on ℙ², ℙ¹×ℙ¹ and a blowup of ℙ², and report what you find,"* and compare.

**What to notice.** The prompt change helps because it forces a *check* that does not depend on the model's confidence: plugging in test cases. In posts 2–4 that check is automated: an independent referee, then computation, then a counterexample search.

---

[Series contents](/posts/2026/12/Agent-System/) · Next: [2. The core loop: generate, verify, refine →](/posts/2026/12/agent-system/generate-verify-refine/)
