# math-research-agent: code for the series

Companion code for [*Designing Reasoning Systems for Mathematical Research*](/posts/2026/12/Agent-System/).
Every script is short and standalone, and works with OpenAI, Anthropic or Google models.

| File | Post | What it does |
|---|---|---|
| `llm.py` | all | One `complete(prompt, system)` function for the three providers |
| `ex02_sample_and_vote.py` | 2 | Repeated sampling, majority vote, pass@k ((−1)-curves on a degree-1 del Pezzo) |
| `ex03_verify_refine.py` | 2–3 | Generate → verify → correct loop (after Huang & Yang 2025) |
| `ex04_compute_check.py` | 4 | Model writes a checker; the computer looks for counterexamples |
| `ex04_certificate_lines.py` | 4 | Certificate check: the 27 lines on the Fermat cubic, verified exactly in SymPy |
| `ex05_check_citations.py` | 5 | Checks references against arXiv, Crossref, zbMATH Open |
| `ex06_lean_loop.py` | 6 | Proof attempts checked by the Lean kernel, with error feedback |
| `ex07_mini_evolve.py` | 7 | A tiny FunSearch for cap sets in F_3^n |
| `ex08_research_loop.py` | 8 | Planner / worker / referee around a persistent JSON ledger |
| `ex09_eval_harness.py` | 9 | pass@1, pass@k and bootstrap CIs on your own problem set |
| `example_problems.jsonl`, `example_refs.json` | 5, 9 | Sample inputs |
| `test_offline.py` | – | Tests for all the plumbing, using a fake model (no API key needed) |

## Setup

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install openai anthropic google-genai sympy pytest   # or only the SDK you use

export LLM_PROVIDER=anthropic                          # openai | anthropic | google
export ANTHROPIC_API_KEY=...                           # or OPENAI_API_KEY / GEMINI_API_KEY
export LLM_MODEL=claude-opus-5-5                       # optional; see DEFAULT_MODELS in llm.py

pytest -q                                              # offline tests, no API calls
python ex02_sample_and_vote.py --n 8                   # first real run
```

On Windows PowerShell use `$env:LLM_PROVIDER = "anthropic"` instead of `export`.

## Safety and cost

* `ex04` and `ex07` **run code written by a model**. They use a subprocess with a timeout,
  which stops hangs but is not a security sandbox. Read the code, or run it in a container.
* Loops make many calls. Check the round limits (`--rounds`, `--iterations`, `--n`, `--k`)
  before running them on an expensive model.
* Model ids change often. If a call fails with "model not found", set `LLM_MODEL`.
