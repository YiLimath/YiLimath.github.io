"""Exercise 3b - repeated sampling, pass@k, and confidence-based model routing.

Samples N independent solutions to a problem with a checkable final answer,
then reports
  * the answer distribution (self-consistency, Wang et al. 2022),
  * the majority answer and agreement fraction,
  * the unbiased pass@k estimate (Chen et al. 2021) for several k.

Also includes a minimal confidence-based router (`route_and_solve`, inspired by
RouteLLM, Ong et al. 2024): sample on a cheaper/default provider first, and
escalate to a stronger provider only when majority agreement falls below a
threshold.

The default problem (counting (-1)-curves on a del Pezzo surface of degree 1)
has a ground truth computed exactly below (126), so the script also shows the
difference between "the model agrees with itself" and "the model is right".

    python ex03_sample_and_route.py --n 16
    python ex03_sample_and_route.py --n 8 --route --strong-provider anthropic --strong-model claude-opus-5-5
    python ex03_sample_and_route.py --n 16 --problem my_problem.txt --truth 42
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import comb

from llm import complete, extract_tag

DEFAULT_PROBLEM = (
    "Let X be the blowup of P^2 at 8 points in general position, with exceptional "
    "curves E_1, ..., E_8. How many (-1)-curves C on X satisfy C . E_1 = 1?"
)


def exceptional_classes(r: int) -> list[tuple[int, ...]]:
    """All classes C = aH - sum b_i E_i on Bl_r P^2 with C^2 = -1 and K.C = -1.

    For r <= 8 points in general position these are exactly the (-1)-curves.
    Cauchy-Schwarz, (sum b_i)^2 <= r * sum b_i^2, i.e. (3a-1)^2 <= r(a^2+1),
    bounds a, so the enumeration is finite and exact.
    """
    out = []
    a = 0
    while (3 * a - 1) ** 2 <= r * (a * a + 1):
        target_sum, target_sq = 3 * a - 1, a * a + 1

        def rec(i, s, q, cur):
            if i == r:
                if s == target_sum and q == target_sq:
                    out.append((a, *cur))
                return
            # an irreducible C != E_i meets E_i non-negatively; a = 0 forces C = E_i
            for b in range(-1 if a == 0 else 0, a + 1):
                if q + b * b <= target_sq:
                    rec(i + 1, s + b, q + b * b, cur + [b])

        rec(0, 0, 0, [])
        a += 1
    return out


def brute_force_truth() -> int:
    # C . E_1 = b_1 for C = aH - sum b_i E_i
    return sum(c[1] == 1 for c in exceptional_classes(8))


SYSTEM = (
    "You are a careful mathematician. Reason step by step. "
    "End with the final answer alone inside <answer></answer> tags."
)


def normalise(ans: str | None) -> str | None:
    if ans is None:
        return None
    return ans.replace(",", "").replace("$", "").strip().rstrip(".")


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased estimator of P(at least one of k samples correct), given c of n correct."""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def sample(
    problem: str,
    n: int,
    workers: int = 4,
    *,
    provider: str | None = None,
    model: str | None = None,
) -> list[str | None]:
    def one(_):
        reply = complete(problem, SYSTEM, provider=provider, model=model)
        return normalise(extract_tag(reply, "answer"))

    with ThreadPoolExecutor(workers) as pool:
        return list(pool.map(one, range(n)))


def route_and_solve(
    problem: str,
    *,
    n_cheap: int = 8,
    n_strong: int = 8,
    threshold: float = 0.75,
    cheap_provider: str | None = None,
    cheap_model: str | None = None,
    strong_provider: str | None = None,
    strong_model: str | None = None,
    workers: int = 4,
) -> dict:
    """Sample on a cheap model first; escalate only when agreement < threshold."""
    cheap_answers = sample(problem, n_cheap, workers=workers, provider=cheap_provider, model=cheap_model)
    counts = Counter(cheap_answers)
    majority, votes = counts.most_common(1)[0]
    agreement = votes / len(cheap_answers)
    if agreement >= threshold and majority is not None:
        return {"escalated": False, "answers": cheap_answers, "majority": majority, "agreement": agreement}

    strong_answers = sample(problem, n_strong, workers=workers, provider=strong_provider, model=strong_model)
    strong_counts = Counter(strong_answers)
    s_maj, s_votes = strong_counts.most_common(1)[0]
    return {
        "escalated": True,
        "cheap_answers": cheap_answers,
        "cheap_agreement": agreement,
        "answers": strong_answers,
        "majority": s_maj,
        "agreement": s_votes / len(strong_answers),
    }


def report(answers: list[str | None], truth: str | None) -> dict:
    counts = Counter(answers)
    majority, votes = counts.most_common(1)[0]
    result = {"counts": counts, "majority": majority, "agreement": votes / len(answers)}
    print("\nAnswer distribution:")
    for ans, c in counts.most_common():
        print(f"  {str(ans):>12}  {'#' * c}  ({c})")
    print(f"\nMajority answer: {majority}   agreement: {result['agreement']:.0%}")
    if truth is not None:
        c = sum(a == truth for a in answers)
        result["correct"] = c
        print(f"Ground truth: {truth}   correct samples: {c}/{len(answers)}")
        print(f"Majority vote is {'RIGHT' if majority == truth else 'WRONG'}")
        for k in (1, 4, 8, 16):
            if k <= len(answers):
                print(f"  pass@{k:<2} = {pass_at_k(len(answers), c, k):.3f}")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=16, help="number of samples (or cheap samples when routing)")
    ap.add_argument("--problem", help="text file with the problem statement")
    ap.add_argument("--truth", help="known answer, if any")
    ap.add_argument("--route", action="store_true", help="escalate to strong model if agreement < threshold")
    ap.add_argument("--threshold", type=float, default=0.75)
    ap.add_argument("--cheap-provider")
    ap.add_argument("--cheap-model")
    ap.add_argument("--strong-provider")
    ap.add_argument("--strong-model")
    args = ap.parse_args()

    if args.problem:
        problem, truth = open(args.problem, encoding="utf-8-sig").read(), args.truth
    else:
        problem, truth = DEFAULT_PROBLEM, str(brute_force_truth())

    if args.route:
        res = route_and_solve(
            problem,
            n_cheap=args.n,
            n_strong=args.n,
            threshold=args.threshold,
            cheap_provider=args.cheap_provider,
            cheap_model=args.cheap_model,
            strong_provider=args.strong_provider,
            strong_model=args.strong_model,
        )
        print(f"Escalated to strong model: {res['escalated']}")
        report(res["answers"], truth)
    else:
        report(sample(problem, args.n, provider=args.cheap_provider, model=args.cheap_model), truth)


if __name__ == "__main__":
    main()
