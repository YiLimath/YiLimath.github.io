"""Exercise 10b - evaluate your own system on your own problems.

problems.jsonl, one JSON object per line:
    {"id": "p1", "statement": "...", "answer": "126"}                   # auto-graded
    {"id": "p2", "statement": "...", "rubric": "Full marks iff ..."}    # LLM-graded

For every (system, problem) pair we draw k samples and record correctness,
output length, and API call count.  Two systems are built in:
    direct   one call to the model
    refine   the generate/verify/correct loop of exercise 6b

Outputs a CSV of raw results, per-system pass@1 / 95% bootstrap CI / pass@k,
average calls and chars per sample, and a paired bootstrap CI when comparing
two systems on the same problems.

    python ex10_eval_harness.py example_problems.jsonl --systems direct refine --k 4
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from statistics import mean

from ex03_sample_and_route import normalise, pass_at_k
from llm import complete, extract_tag

ANSWER_SYSTEM = (
    "Solve the problem. Show your reasoning. If it has a final answer, put it "
    "alone in <answer></answer> tags."
)

GRADER = """Grade the solution against the rubric. You did not write the solution and
you must not reward confident tone. Reply with <grade>1</grade> if it fully meets
the rubric and <grade>0</grade> otherwise, after a short justification.

PROBLEM:
{statement}

RUBRIC:
{rubric}

SOLUTION:
{solution}"""


def system_direct(statement: str) -> tuple[str, int]:
    return complete(statement, ANSWER_SYSTEM), 1


def system_refine(statement: str) -> tuple[str, int]:
    from ex06_verify_refine import solve
    run = solve(statement, passes_needed=2, max_rounds=4)
    return run.proof, run.calls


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


def paired_bootstrap_ci(
    sys_a: list[float], sys_b: list[float], reps: int = 2000, seed: int = 0
) -> tuple[float, float, float]:
    """Return (mean_diff, lo, hi) for (sys_b - sys_a) paired by problem."""
    if len(sys_a) != len(sys_b) or not sys_a:
        raise ValueError("Paired lists must have equal non-zero length.")
    diffs = [b - a for a, b in zip(sys_a, sys_b)]
    lo, hi = bootstrap_ci(diffs, reps=reps, seed=seed)
    return mean(diffs), lo, hi


def summarise(rows: list[dict], k: int) -> None:
    names = sorted({r["system"] for r in rows})
    per_sys_p1: dict[str, dict[str, float]] = {}
    print(f"\n{'system':<10} {'pass@1':>8} {'95% CI':>15} {'pass@'+str(k):>8} {'calls/s':>9} {'chars/s':>9}")
    for name in names:
        by_problem: dict[str, list[int]] = {}
        sub = [r for r in rows if r["system"] == name]
        for r in sub:
            by_problem.setdefault(r["problem"], []).append(int(r["correct"]))
        p1_map = {pid: pass_at_k(len(v), sum(v), 1) for pid, v in by_problem.items()}
        per_sys_p1[name] = p1_map
        p1 = list(p1_map.values())
        pk = [pass_at_k(len(v), sum(v), min(k, len(v))) for v in by_problem.values()]
        lo, hi = bootstrap_ci(p1)
        avg_calls = mean(float(r.get("calls", 1)) for r in sub)
        avg_chars = mean(float(r["chars"]) for r in sub)
        print(f"{name:<10} {mean(p1):>8.3f} {f'[{lo:.2f}, {hi:.2f}]':>15} {mean(pk):>8.3f} "
              f"{avg_calls:>9.1f} {avg_chars:>9.0f}")
    if len(names) == 2:
        a_name, b_name = names
        shared = sorted(set(per_sys_p1[a_name]) & set(per_sys_p1[b_name]))
        if shared:
            diff, lo, hi = paired_bootstrap_ci(
                [per_sys_p1[a_name][pid] for pid in shared],
                [per_sys_p1[b_name][pid] for pid in shared],
            )
            print(f"\nPaired difference ({b_name} - {a_name}) on {len(shared)} problems: "
                  f"{diff:+.3f}  95% CI [{lo:+.2f}, {hi:+.2f}]")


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
                solution, calls = SYSTEMS[name](p["statement"])
                ok = grade(p, solution)
                rows.append({"system": name, "problem": p["id"], "sample": s, "correct": ok,
                             "calls": calls, "chars": len(solution)})
                print(f"{name:<8} {p['id']:<12} sample {s}: {'OK' if ok else '--'} ({calls} calls)")
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summarise(rows, args.k)
    print(f"\nraw results: {args.out}")


if __name__ == "__main__":
    main()
