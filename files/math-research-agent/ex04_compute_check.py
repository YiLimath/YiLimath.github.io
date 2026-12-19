"""Exercise 4 - let the model write a checker, then let the computer decide.

The model translates a conjecture into a Python predicate `check(n) -> bool`.
We run it (in a separate process, with a timeout) over a range of n and report
the first counterexample.  The model never sees the numbers it is asked to
judge, so it cannot "agree" its way to a wrong answer.

    # Erdos-Straus (open): 4/n = 1/x + 1/y + 1/z has a solution in positive integers
    python ex04_compute_check.py "4/n = 1/x + 1/y + 1/z has a solution in positive integers x, y, z" --from 2 --upto 5000
    # false, smallest counterexample 341
    python ex04_compute_check.py "if 2^n = 2 (mod n) then n is prime" --from 2 --upto 2000

WARNING: this executes model-written code on your machine.  The subprocess and
timeout prevent hangs, not malice.  Read the code it prints, or run inside a
container / VM.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import textwrap

from llm import complete, extract_code

PROMPT = """Translate the following mathematical statement about a natural number n
into a Python 3 function

    def check(n: int) -> bool

that returns True exactly when the statement holds for that n (return True for n
outside the statement's range). Use only the standard library and, if needed, sympy.
It must be correct first and reasonably fast second. Return one ```python code block
and nothing else.

STATEMENT: {statement}"""

RUNNER = textwrap.dedent(
    """
    import json, sys
    {code}
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    bad = [n for n in range(lo, hi + 1) if not check(n)]
    print(json.dumps({{"counterexamples": bad[:20], "count": len(bad)}}))
    """
)


def run_checker(code: str, lo: int, hi: int, timeout: float = 60.0) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "checker.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(RUNNER.format(code=code))
        try:
            out = subprocess.run(
                [sys.executable, path, str(lo), str(hi)],
                capture_output=True, text=True, timeout=timeout, cwd=tmp,
            )
        except subprocess.TimeoutExpired:
            return {"error": f"timeout after {timeout}s"}
    if out.returncode != 0:
        return {"error": out.stderr.strip()[-2000:]}
    return json.loads(out.stdout.strip().splitlines()[-1])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("statement")
    ap.add_argument("--from", dest="lo", type=int, default=0)
    ap.add_argument("--upto", type=int, default=1000)
    args = ap.parse_args()

    code = extract_code(complete(PROMPT.format(statement=args.statement)))
    if not code:
        sys.exit("The model did not return a code block.")
    print("Model-written checker:\n" + textwrap.indent(code, "    "))
    result = run_checker(code, args.lo, args.upto)
    if "error" in result:
        print("Checker failed:", result["error"])
    elif result["count"] == 0:
        print(f"No counterexample in [{args.lo}, {args.upto}]. That is evidence, not proof.")
    else:
        print(f"{result['count']} counterexamples; first few: {result['counterexamples']}")
        print("Before believing them, test the checker on cases you can do by hand.")


if __name__ == "__main__":
    main()
