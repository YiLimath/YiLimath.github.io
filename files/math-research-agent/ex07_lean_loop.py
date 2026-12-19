"""Exercise 7c - an LLM proposes Lean proofs; the Lean kernel decides.

Input: a .lean file containing ONE theorem whose proof is `sorry`, e.g.

    import Mathlib
    -- a (-1)-class aH - b1 E1 - b2 E2 - b3 E3 on Bl_3 P^2 has degree a <= 1
    theorem exc_bound (a b₁ b₂ b₃ : ℤ)
        (hsq : a ^ 2 - b₁ ^ 2 - b₂ ^ 2 - b₃ ^ 2 = -1)
        (hK : -3 * a + b₁ + b₂ + b₃ = -1) : a ≤ 1 := by
      sorry

Loop: ask the model for a proof -> run `lake env lean` -> on failure, feed the
compiler messages back -> repeat.  A candidate is accepted only if
  1. the theorem statement is byte-for-byte unchanged (models love to "fix" it),
  2. there is no `sorry`/`admit` and no new `axiom` declaration,
  3. Lean reports no errors, and
  4. `#print axioms` lists only propext, Classical.choice, Quot.sound.

Setup (once):  install elan, then
    lake +leanprover-community/mathlib4:lean-toolchain new myproj math
    cd myproj && lake exe cache get
Run:
    python ex07_lean_loop.py statement.lean --project path/to/myproj --rounds 6
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass

from llm import complete, extract_code

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

SYSTEM = """You are an expert Lean 4 + Mathlib user. You will be given a Lean file with one
theorem whose proof is `sorry`. Return the COMPLETE Lean file with a proof, in a single
```lean code block. Never change the imports or the theorem statement. Never use
sorry, admit, or new axioms. You may add helper lemmas above the theorem."""

FIRST = "Prove the theorem in this file:\n\n```lean\n{source}\n```"

RETRY = """Your previous file did not check. Lean (or the harness) reported:

{feedback}

Previous file:
```lean
{candidate}
```

Return a corrected complete file."""


def theorem_header(source: str) -> tuple[str, str]:
    """Return (name, header) where header runs from `theorem` up to the `:=`."""
    m = re.search(r"(theorem|lemma)\s+([^\s(:{\[]+)(.*?):=", source, flags=re.DOTALL)
    if not m:
        raise ValueError("no `theorem NAME ... :=` found")
    return m.group(2), " ".join(m.group(0).split())


@dataclass
class Verdict:
    ok: bool
    feedback: str


def static_checks(candidate: str, header: str) -> list[str]:
    issues = []
    if header not in " ".join(candidate.split()):
        issues.append("The theorem statement was changed. Restore it exactly:\n" + header)
    if re.search(r"\b(sorry|admit)\b", candidate):
        issues.append("The file contains `sorry` or `admit`.")
    if re.search(r"^\s*axiom\s", candidate, flags=re.MULTILINE):
        issues.append("The file declares a new axiom.")
    return issues


def lean_check(candidate: str, name: str, project: str, timeout: int = 600) -> Verdict:
    path = os.path.join(project, "AgentCandidate.lean")
    with open(path, "w", encoding="utf-8") as f:
        f.write(candidate + f"\n\n#print axioms {name}\n")
    try:
        out = subprocess.run(
            ["lake", "env", "lean", "AgentCandidate.lean"],
            cwd=project, capture_output=True, text=True, encoding="utf-8", timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return Verdict(False, f"Lean timed out after {timeout}s.")
    log = (out.stdout + out.stderr).strip()

    if re.search(r":\d+:\d+: error", log) or out.returncode != 0:
        return Verdict(False, log[-6000:])
    if re.search(r"declaration uses .sorry.", log):  # Lean quotes it as 'sorry' or `sorry`
        return Verdict(False, "Lean reports: declaration uses 'sorry'.")
    m = re.search(r"depends on axioms: \[(.*?)\]", log, flags=re.DOTALL)
    used = {a.strip() for a in m.group(1).split(",")} if m else set()
    extra = used - STANDARD_AXIOMS
    if extra:
        return Verdict(False, f"Proof depends on non-standard axioms: {sorted(extra)}")
    return Verdict(True, log)


def prove(source: str, project: str, rounds: int) -> str | None:
    name, header = theorem_header(source)
    prompt = FIRST.format(source=source)
    for rnd in range(1, rounds + 1):
        candidate = extract_code(complete(prompt, SYSTEM), "lean") or ""
        issues = static_checks(candidate, header)
        verdict = Verdict(False, "\n".join(issues)) if issues else lean_check(candidate, name, project)
        print(f"round {rnd}: {'ACCEPTED' if verdict.ok else 'rejected'}")
        if verdict.ok:
            return candidate
        print("   " + verdict.feedback.splitlines()[0][:150] if verdict.feedback else "")
        prompt = RETRY.format(feedback=verdict.feedback, candidate=candidate)
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("statement_file")
    ap.add_argument("--project", required=True, help="Lake project directory with Mathlib")
    ap.add_argument("--rounds", type=int, default=6)
    args = ap.parse_args()
    source = open(args.statement_file, encoding="utf-8-sig").read()
    proof = prove(source, args.project, args.rounds)
    if proof is None:
        sys.exit("No checked proof found.")
    out = os.path.splitext(args.statement_file)[0] + "_proved.lean"
    open(out, "w", encoding="utf-8").write(proof)
    print(f"Checked proof written to {out}")


if __name__ == "__main__":
    main()
