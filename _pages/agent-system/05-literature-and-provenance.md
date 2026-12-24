---
title: "Part 5: Literature Retrieval and Provenance"
last_updated: 2026-12-24
permalink: /posts/2026/12/agent-system/literature/
redirect_from:
  - /posts/2026/08/agent-system/knowledge-retrieval/
  - /posts/2026/08/agent-system/deep-search/
tags:
  - Agent System
classes: agent-system-page
full_page_reading: true
---

Research depends on knowing what is already proved. LLMs have read an enormous fraction of mathematics and recall it unreliably. This post separates the distinct failure modes lumped together as "hallucination" and builds a four-stage provenance pipeline that checks every cited result before it enters your proof ledger.

![Four-stage literature retrieval and provenance pipeline](/images/agent-system/05-literature-provenance-pipeline.svg)

*Figure 5: Provenance pipeline. Every cited theorem clears four gates—multi-database retrieval, mechanical existence verification, verbatim quote with hypothesis table, and novelty audit—before entering the proof ledger.*

## 1. Five sub-types of citation failure (and the evidence)

| Failure mode | What it looks like | Gate that catches it |
|---|---|---|
| **Phantom reference** | plausible title, real-sounding authors, paper does not exist | Gate 2: API lookup |
| **Chimerical metadata** | real title paired with wrong authors, journal, or year | Gate 2: strict field match |
| **Wrong content / locator** | real paper, wrong theorem number, or does not prove the cited claim | Gate 3: open & quote verbatim |
| **Misapplied theorem** | real theorem invoked where a hypothesis fails (char $p$, singular, non-proper) | Gate 3: hypothesis table |
| **False novelty** | "new" result already published under older or different terminology | Gate 4: novelty audit |

The empirical evidence makes these risks impossible to ignore:

* **Fabrication rates.** Walters & Wilder, [*Scientific Reports* 13 (2023)](https://doi.org/10.1038/s41598-023-41032-5), audited citations in ChatGPT-generated literature reviews: **55%** of GPT-3.5's and **18%** of GPT-4's citations were completely fabricated. Even among *real* citations, **43%** (GPT-3.5) and **24%** (GPT-4) contained substantive errors. Newer models with web search improve sharply, but "better" is not zero—one invented lemma breaks an entire paper.
* **False novelty.** In the Erdős case study accompanying DeepMind's Aletheia ([arXiv:2601.22401](https://arxiv.org/abs/2601.22401)), **8 of the 13** "open" problems resolved were solved *by finding existing proofs in the literature*. The October 2025 GPT-5 episode ([post 1](/posts/2026/12/agent-system/foundations/)) was the same phenomenon announced publicly. The authors' phrase *"subconscious plagiarism"* (training-data memorization / unattributed literature rediscovery) captures the danger: a model can reproduce an argument absorbed during training without remembering where it came from.

## 2. Retrieval API cookbook for mathematics

Retrieval-augmented generation (Lewis et al., [*NeurIPS* 2020](https://arxiv.org/abs/2005.11401)) puts fetched primary text directly in context so the model *reads* rather than *recalls*. The table below lists practical endpoints checked live:

| Source | Best for | Endpoint / query tip |
|---|---|---|
| [arXiv](https://arxiv.org/) | preprints, TeX/HTML/PDF full text | [API](https://info.arxiv.org/help/api/index.html): `export.arxiv.org/api/query?search_query=cat:math.AG+AND+ti:minimal+models` (**≤ 1 req / 3 s**) |
| [zbMATH Open](https://zbmath.org/) | reviewed math since 1868, MSC classes | `api.zbmath.org/v1/document/_search?search_string=ti:Flips%20for%203-folds` (HTTP 404 = zero hits) |
| [Crossref](https://www.crossref.org/) | canonical journal DOIs & years | `api.crossref.org/works?query.bibliographic=...` (include email in `User-Agent`) |
| [Stacks Project](https://stacks.math.columbia.edu/) | algebraic geometry with **permanent tags** | `stacks.math.columbia.edu/tag/0C5R` (direct stable HTML) |
| [LeanSearch](https://leansearch.net/), [Loogle](https://loogle.lean-lang.org/) | finding Mathlib4 lemmas | NL search (`leansearch.net`, [paper](https://arxiv.org/abs/2403.13310)) or type pattern (`loogle.lean-lang.org`) |
| [OEIS](https://oeis.org/) | integer sequences & recurrences | `oeis.org/search?q=1,3,6,10,16,27,56,240&fmt=json` |
| MathOverflow, wikis | folklore, corrections, status | web search + [erdosproblems.com](https://www.erdosproblems.com/) |

**Stable identifiers beat titles.** Titles get paraphrased across drafts, preprints get renamed upon journal publication, and page numbers shift between arXiv versions. In algebraic geometry, Stacks Project tags (`0C5H`, `0C5R`, `0C5J`) are gold because they never move. Always record `arXiv:id+vN`, DOI, or Stacks tag—and pin the arXiv version number when quoting a theorem number or benchmark score.

"Deep research" modes in ChatGPT, Claude, and Gemini automate multi-step browsing. Treat them as a fast **research assistant returning candidate URLs**, never as a verified source until you or a script open the primary page.

## 3. Verify every reference mechanically

[`ex05_check_citations.py`](/files/math-research-agent/ex05_check_citations.py) checks references against arXiv, Crossref, and zbMATH Open. A reference passes as `VERIFIED` only when a single record matches:
* normalized title similarity $\ge 0.90$ (via `difflib.SequenceMatcher`),
* exact normalized first-author surname, and
* publication year within $\pm 1$ (handles preprint/online-first vs. print-volume drift).

Real live output from testing [`example_refs.json`](/files/math-research-agent/example_refs.json):

```text
[ VERIFIED] Existence of minimal models for varieties of log general type
             best: Crossref: Existence of minimal models for varieties of log general type (2009) https://doi.org/10.1090/s0894-0347-09-00649-3
[ VERIFIED] Winning Gold at IMO 2025 with a Model-Agnostic Verification-and-Refinement Pipeline
             best: arXiv: Winning Gold at IMO 2025 with a Model-Agnostic ... (2025) https://arxiv.org/abs/2507.15855v4
[NOT FOUND] Minimal models of surfaces via neural flips
             best: Crossref: Flips, flops, minimal models, etc. (1990) https://doi.org/10.4310/sdg.1990.v1.n1.a3
             - title differs (0.44)
             - year 2021 vs 1990
```

Notice Birkar–Cascini–Hacon–McKernan: usually cited as *J. Amer. Math. Soc.* 2010, recorded by Crossref as online-first 2009—why the $\pm 1$ tolerance matters. Also note one API quirk discovered during testing: **zbMATH returns HTTP 404 for empty search results**, so `ex05_check_citations.py` handles 404 explicitly as `[]` rather than crashing.

## 4. Quote verbatim, then run a hypothesis checklist

Mechanical lookup only proves the paper *exists*. The subtler failure is citing a real theorem where one quiet hypothesis fails. **Require every admitted citation to carry a verbatim statement and a checked hypothesis row.**

### Worked hypothesis table (minimal-surface uniqueness)

| Used for | Source (exact) | Hypotheses | Hold here? |
|---|---|---|---|
| common resolution $W$ | Stacks [Tag 0C5H](https://stacks.math.columbia.edu/tag/0C5H): rational map from regular 2-dim Noetherian $X$ to proper $Y$ is resolved by a sequence of closed-point blowups | $X$ Noetherian, regular, dim 2; $Y$ proper over $S$ | ✓ (smooth projective surfaces) |
| $p$ factors into point blowups | Stacks [Tag 0C5R](https://stacks.math.columbia.edu/tag/0C5R): proper birational morphism between integral Noetherian schemes regular of dimension 2 is a sequence of blowups in closed points | both integral, Noetherian, regular, dim 2; proper birational | ✓ |
| $q$ descends past $(-1)$-curve | Stacks [Tag 0C5J](https://stacks.math.columbia.edu/tag/0C5J): if contraction $X \to X'$ of an exceptional curve $E$ of the first kind exists, every morphism mapping $E$ to a point factors uniquely through $X'$ | $E$ exceptional of the first kind; contraction exists | ✓ (contraction $\pi_m$ already exists from `0C5R`; in general, Castelnuovo) |

### Algebraic geometry hypothesis checklist

Whenever an LLM cites a theorem in algebraic or birational geometry, check these six recurring trapdoors:

1. **Base field & characteristic:** algebraically closed vs. arbitrary? char $0$ vs. char $p > 0$? (Kodaira vanishing, Bertini, and generic smoothness can fail in char $p$, whereas surface minimal-model uniqueness via `0C5H`/`0C5R`/`0C5J` holds in arbitrary characteristic.)
2. **Dimension:** surfaces (dim 2) vs. 3-folds vs. arbitrary $n$? (Factorization `0C5R` and uniqueness of minimal models hold for surfaces and fail for 3-folds.)
3. **Singularities:** smooth/regular vs. normal, terminal, canonical, klt, lc, or $\mathbb{Q}$-factorial?
4. **Compactness & positivity:** proper vs. projective vs. quasi-projective? ample vs. nef vs. big vs. semiample vs. pseudo-effective?
5. **Divisor class type:** Cartier vs. $\mathbb{Q}$-Cartier vs. Weil? $\mathbb{Q}$-linear vs. numerical equivalence?
6. **Pairs & boundaries:** is the boundary $\Delta$ assumed effective, simple normal crossings, or with coefficients in $[0, 1]$?

## 5. Structured novelty audit protocol

Before calling *any* proof or lemma "new"—especially one produced rapidly by an LLM—run a four-step novelty audit:

1. **Synonym & historical expansion:** search arXiv and zbMATH not only for your current phrase, but also for older terminology (e.g., *exceptional curve of the first kind* vs. *$(-1)$-curve*; *irregularity* vs. $h^{0,1}$; *linearly equivalent* vs. *Picard*).
2. **Decompose the claim:** often the theorem is stated as a lemma inside a paper with a completely different title. Search for the *core inequality or reduction step* as well as the headline theorem.
3. **Check problem trackers & surveys:** standard monographs, MathOverflow, [erdosproblems.com](https://www.erdosproblems.com/), and [Tao's AI-contributions wiki](https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems).
4. **Adversarial search prompt:** instruct the model explicitly that *"Already known, with citation"* is a winning outcome (Exercise 5c)—otherwise sycophancy pushes it to affirm novelty.

## Exercise 5a: citation-safe literature prompt (chat with web search)

```text
I need the precise statement of a result, not a summary.
Topic: <e.g. factorization of proper birational morphisms of regular surfaces>.

Rules:
- Only cite sources you actually opened in this session. For each give: authors,
  title, year, and a stable locator (arXiv id + version, DOI, Stacks tag, or
  theorem number + page).
- Quote the statement verbatim, then list every hypothesis as a bullet list.
- Mark anything from memory as [UNVERIFIED].
- "I could not find a source" is an acceptable answer.
```

Compare answers with web search OFF vs. ON, count `[UNVERIFIED]` tags, and open at least one locator directly to confirm the quote matches word for word.

## Exercise 5b: audit a draft bibliography

Take a draft—yours or one written by an LLM—and run:

```bash
python ex05_check_citations.py example_refs.json
python ex05_check_citations.py --from-text draft.md
```

The extractor copies references *verbatim* without silently fixing them, so invented authors or wrong titles remain visible for the database lookup to flag. Inspect every `[NOT FOUND]` or `MISMATCH` carefully: year drift of $\pm 1$ is usually benign; mismatched first author or low title similarity usually means a fabricated or conflated reference.

## Exercise 5c: novelty check against a known non-famous lemma

Pick a lesser-known lemma from your own paper (or a recent preprint) and ask a model to prove it. Then open a *fresh* chat with web search enabled:

```text
Here is a statement and a proof. Do NOT evaluate the proof. Your only task: determine
whether this statement, or something implying it, already appears in the literature.
Search arXiv, zbMATH, and the web using alternative terminology as well. Report each
candidate prior source with a stable locator and the exact matching statement.
"Known" with a source, "probably new" with the searches you ran, or "unclear" are
all acceptable answers.
```

Did it find the original paper? If not, inspect which queries it ran and compare them to the keywords a specialist would actually search.

---

[← 4. Computation and representation change](/posts/2026/12/agent-system/computation-and-reductions/) · [Series contents](/posts/2026/12/Agent-System/) · Next: [6. Informal verification and critique →](/posts/2026/12/agent-system/checking-informal-proofs/)
