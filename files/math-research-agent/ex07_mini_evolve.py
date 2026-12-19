"""Exercise 7 - a tiny FunSearch: evolve a heuristic, keep only what the evaluator likes.

Problem (as in Romera-Paredes et al., Nature 2023): find large cap sets in F_3^n,
i.e. sets with no three distinct points on a line (a + b + c = 0 mod 3).
We do not ask the model for a cap set.  We ask it for a *priority function*
`priority(v, n) -> float`; a fixed greedy procedure adds vectors in priority
order whenever that keeps the set a cap.  The evaluator - not the model - scores
each program by the size of the cap it produces.

Known maxima: n=4 -> 20, n=5 -> 45, n=6 -> 112.  Greedy with a constant
priority gets noticeably less.  Watch whether evolution closes the gap.

This keeps FunSearch's core ideas (program database, best-shot prompting with
the top programs, sandboxed evaluation) and drops the rest (islands,
clustering, distributed samplers).  For a full open implementation see OpenEvolve.

    python ex07_mini_evolve.py --n 5 --iterations 30
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
import tempfile
import textwrap

from llm import complete, extract_code

SEED = '''def priority(v, n):
    """v is a tuple of n entries in {0, 1, 2}. Higher priority = added earlier."""
    return 0.0'''

EVALUATOR = textwrap.dedent(
    '''
    import itertools, json, sys
    {program}

    def greedy_cap(n):
        vecs = list(itertools.product(range(3), repeat=n))
        vecs.sort(key=lambda v: priority(v, n), reverse=True)
        cap, forbidden = [], set()
        for v in vecs:
            # v is forbidden iff v = -(a + b) mod 3 for two distinct members a, b
            if v in forbidden:
                continue
            for a in cap:
                forbidden.add(tuple((-a[i] - v[i]) % 3 for i in range(n)))
            cap.append(v)
        return cap

    def is_cap(cap, n):
        s = set(cap)
        for a, b in itertools.combinations(cap, 2):
            c = tuple((-a[i] - b[i]) % 3 for i in range(n))
            if c in s and c != a and c != b:
                return False
        return True

    n = int(sys.argv[1])
    cap = greedy_cap(n)
    assert is_cap(cap, n)
    print(json.dumps({{"score": len(cap)}}))
    '''
)

PROMPT = """We are searching for large cap sets in F_3^n (n = {n}) with a greedy algorithm:
all vectors are sorted by `priority(v, n)` (highest first) and each is added if it does
not complete a line with two vectors already chosen. Your job is to write a better
priority function.

Here are the best versions found so far with their cap sizes (higher is better):

{examples}

Write `priority_v{k}`, an improved version, as a function named `priority` with the
same signature. Pure Python, standard library only, deterministic, fast.
Return one ```python code block."""


def evaluate(program: str, n: int, timeout: float = 120.0) -> int | None:
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "eval.py")
        open(path, "w", encoding="utf-8").write(EVALUATOR.format(program=program))
        try:
            out = subprocess.run([sys.executable, path, str(n)], capture_output=True,
                                 text=True, timeout=timeout, cwd=tmp)
        except subprocess.TimeoutExpired:
            return None
    if out.returncode != 0:
        return None
    return json.loads(out.stdout.strip().splitlines()[-1])["score"]


def evolve(n: int, iterations: int, shots: int = 2) -> list[tuple[int, str]]:
    database: list[tuple[int, str]] = [(evaluate(SEED, n), SEED)]
    print(f"seed score: {database[0][0]}")
    for k in range(1, iterations + 1):
        best = sorted(database, key=lambda t: -t[0])[:shots][::-1]  # ascending: best last
        examples = "\n\n".join(f"# cap size {s}\n{p}" for s, p in best)
        program = extract_code(complete(PROMPT.format(n=n, examples=examples, k=k)))
        score = evaluate(program, n) if program else None
        if score is None:
            print(f"iter {k:3d}: invalid program")
            continue
        database.append((score, program))
        top = max(s for s, _ in database)
        print(f"iter {k:3d}: score {score:4d}   best so far {top}")
    return sorted(database, key=lambda t: -t[0])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--iterations", type=int, default=30)
    ap.add_argument("--out", default="best_priority.py")
    args = ap.parse_args()
    db = evolve(args.n, args.iterations)
    score, program = db[0]
    open(args.out, "w", encoding="utf-8").write(f"# cap size {score} for n={args.n}\n{program}\n")
    print(f"\nbest cap size {score}; program saved to {args.out}")


if __name__ == "__main__":
    main()
