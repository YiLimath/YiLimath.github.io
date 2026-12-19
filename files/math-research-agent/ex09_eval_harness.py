"""Exercise 9 - evaluate your own system on your own problems.

problems.jsonl, one JSON object per line:
    {"id": "p1", "statement": "...", "answer": "126"}                   # auto-graded
    {"id": "p2", "statement": "...", "rubric": "Full marks iff ..."}    # LLM-graded

For every (system, problem) pair we draw k samples and record correctness.
"Systems" are Python functions statement -> text; two are built in:
    direct   one call to the model
    refine   the generate/verify/correct loop of exercise 3

Outputs a CSV of raw results and a table of pass@1 and pass@k with a simple
bootstrap confidence interval, so you can tell a real improvement from noise.

    python ex09_eval_harness.py problems.jsonl --systems direct refine --k 4
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from statistics import mean

from ex02_sample_and_vote import normalise, pass_at_k
from llm import complete, extract_tag

ANSWER_SYSTEM = ("Solve the problem. Show your reasoning. If it has a final answer, put it "
                 "alone in <answer></answer> tags.")

GRADER = """Grade the solution against the rubric. You did not write the solution and
you must not reward confident tone. Reply with <grade>1</grade> if it fully meets
the rubric and <grade>0</grade> otherwise, after a short justification.

PROBLEM:
{statement}

RUBRIC:
{rubric}

SOLUTION:
{solution}"""


def system_direct(statement: str) -> str:
    return complete(statement, ANSWER_SYSTEM)


def system_refine(statement: str) -> str:
    from ex03_verify_refine import solve
    return solve(statement, passes_needed=2, max_rounds=4).proof


SYSTEMS = {"direct": system_direct, "refine": system_refine}


def grade(problem: dict, solution: str) -> int:
    if "answer" in problem:
        got = normalise(extract_tag(solution, "answer"))
        return int(got is not None and got == normalise(str(problem["answer"])))
    reply = complete(GRADER.format(statement=problem["statement"], rubric=problem["rubric"],
                                   solution=solution))
    return int((extract_tag(reply, "grade") or "0").strip() == "1")


def bootstrap_ci(per_problem: list[float], reps: int = 2000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    stats = sorted(mean(rng.choices(per_problem, k=len(per_problem))) for _ in range(reps))
    return stats[int(0.025 * reps)], stats[int(0.975 * reps)]


def summarise(rows: list[dict], k: int) -> None:
    print(f"\n{'system':<10} {'pass@1':>8} {'95% CI':>15} {'pass@'+str(k):>8}")
    for name in sorted({r["system"] for r in rows}):
        by_problem: dict[str, list[int]] = {}
        for r in rows:
            if r["system"] == name:
                by_problem.setdefault(r["problem"], []).append(int(r["correct"]))
        p1 = [pass_at_k(len(v), sum(v), 1) for v in by_problem.values()]
        pk = [pass_at_k(len(v), sum(v), min(k, len(v))) for v in by_problem.values()]
        lo, hi = bootstrap_ci(p1)
        print(f"{name:<10} {mean(p1):>8.3f} {f'[{lo:.2f}, {hi:.2f}]':>15} {mean(pk):>8.3f}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("problems")
    ap.add_argument("--systems", nargs="+", default=["direct"], choices=list(SYSTEMS))
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--out", default="eval_results.csv")
    args = ap.parse_args()

    problems = [json.loads(line) for line in open(args.problems, encoding="utf-8-sig") if line.strip()]
    rows = []
    for name in args.systems:
        for p in problems:
            for s in range(args.k):
                solution = SYSTEMS[name](p["statement"])
                ok = grade(p, solution)
                rows.append({"system": name, "problem": p["id"], "sample": s, "correct": ok,
                             "chars": len(solution)})
                print(f"{name:<8} {p['id']:<12} sample {s}: {'OK' if ok else '--'}")
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summarise(rows, args.k)
    print(f"\nraw results: {args.out}")


if __name__ == "__main__":
    main()
