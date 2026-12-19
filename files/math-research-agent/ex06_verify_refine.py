"""Exercise 6b - a generate / verify / correct loop for natural-language proofs.

This follows the structure of the pipeline in
  Y. Huang and L. F. Yang, "Winning Gold at IMO 2025 with a Model-Agnostic
  Verification-and-Refinement Pipeline", arXiv:2507.15855:

  1. generate a rigorous solution
  2. let the model review and improve it once
  3. verify: an independent call (optionally on a different provider/model)
     writes a bug report, classifying each issue as CRITICAL ERROR or GAP
  4. correct the proof using the bug report, then go back to 3
  5. accept after `passes_needed` consecutive clean verifications;
     reject after `max_rounds` rounds

The prompts are condensed paraphrases, not the paper's prompts; the authors
publish theirs in the paper's appendix.

    python ex06_verify_refine.py problem.txt --out run.md
    python ex06_verify_refine.py problem.txt --referee-provider anthropic --referee-model claude-opus-5-5
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field

from llm import complete

SOLVER = """You are an expert research mathematician writing a complete, rigorous proof.
Rules:
- Every step must be justified. If you use a known theorem, state it precisely
  and check its hypotheses.
- If you cannot prove the full statement, say so explicitly and prove the
  strongest partial result you can. Never present a guess as a proof.
- Structure: 1. Summary (verdict + method), 2. Detailed proof."""

IMPROVE = """Here is your previous attempt. Re-read it as a hostile referee would,
then output a corrected and improved full proof in the same format.

PROBLEM:
{problem}

PREVIOUS ATTEMPT:
{proof}"""

VERIFIER = """You are a meticulous referee. You do NOT fix proofs; you find problems.
Check the proof line by line. Report each issue as
  [CRITICAL] <location> - <why the argument breaks>        (a false step or a logical error)
  [GAP] <location> - <what is asserted without adequate justification>
For a GAP, assume the claimed step is true and keep checking the rest.
Do not report style issues. Finish with exactly one line:
VERDICT: PASS   (no CRITICAL and no GAP)
VERDICT: FAIL   (otherwise)"""

VERIFY_PROMPT = """PROBLEM:
{problem}

PROOF TO REFEREE:
{proof}"""

CORRECT = """A referee wrote the bug report below about your proof.
For each item, either fix the proof or, if the referee is wrong, explain briefly why
in a short 'Response to referee' section. Then output the full corrected proof.

PROBLEM:
{problem}

PROOF:
{proof}

BUG REPORT:
{report}"""


def verdict(report: str) -> bool:
    found = re.findall(r"VERDICT:\s*(PASS|FAIL)", report, flags=re.IGNORECASE)
    return bool(found) and found[-1].upper() == "PASS"


@dataclass
class Run:
    problem: str
    history: list[tuple[str, str]] = field(default_factory=list)  # (label, text)
    accepted: bool = False
    proof: str = ""
    calls: int = 0

    def log(self, label: str, text: str) -> None:
        self.history.append((label, text))
        print(f"--- {label} ({len(text)} chars)")

    def markdown(self) -> str:
        parts = [f"# Problem\n\n{self.problem}\n", f"**Accepted:** {self.accepted} ({self.calls} calls)\n"]
        parts += [f"## {label}\n\n{text}\n" for label, text in self.history]
        return "\n".join(parts)


def solve(
    problem: str,
    passes_needed: int = 3,
    max_rounds: int = 8,
    *,
    referee_provider: str | None = None,
    referee_model: str | None = None,
) -> Run:
    run = Run(problem)
    proof = complete(problem, SOLVER)
    run.calls += 1
    run.log("initial attempt", proof)
    proof = complete(IMPROVE.format(problem=problem, proof=proof), SOLVER)
    run.calls += 1
    run.log("self-improved", proof)

    streak = 0
    for rnd in range(1, max_rounds + 1):
        report = complete(
            VERIFY_PROMPT.format(problem=problem, proof=proof),
            VERIFIER,
            provider=referee_provider,
            model=referee_model,
        )
        run.calls += 1
        run.log(f"round {rnd} referee report", report)
        if verdict(report):
            streak += 1
            print(f"    clean verification {streak}/{passes_needed}")
            if streak >= passes_needed:
                run.accepted, run.proof = True, proof
                return run
            continue
        streak = 0
        proof = complete(CORRECT.format(problem=problem, proof=proof, report=report), SOLVER)
        run.calls += 1
        run.log(f"round {rnd} correction", proof)
    run.proof = proof
    return run


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("problem_file")
    ap.add_argument("--passes", type=int, default=3, help="consecutive clean reports needed")
    ap.add_argument("--rounds", type=int, default=8)
    ap.add_argument("--referee-provider", help="optional different provider for cross-family review")
    ap.add_argument("--referee-model", help="optional different model for cross-family review")
    ap.add_argument("--out", default="verify_refine_run.md")
    args = ap.parse_args()

    problem = open(args.problem_file, encoding="utf-8-sig").read()
    run = solve(
        problem,
        args.passes,
        args.rounds,
        referee_provider=args.referee_provider,
        referee_model=args.referee_model,
    )
    open(args.out, "w", encoding="utf-8").write(run.markdown())
    print(f"\nAccepted: {run.accepted} ({run.calls} calls).  Full transcript written to {args.out}")
    print("Acceptance means the verifier found nothing. It is NOT a proof check.")


if __name__ == "__main__":
    main()
