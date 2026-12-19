"""Exercise 2b - validated mathematical state card and target lock.

Conversation history is not a mathematical state: long contexts mix the
original theorem with discarded attempts, and models silently substitute easier
nearby statements.  This script enforces a minimal structured JSON state:

    target         exact immutable theorem statement
    target_sha256  SHA-256 fingerprint locking `target` against silent edits
    assumptions    list of explicit hypotheses (field, category, positivity...)
    quantifiers    order and domain of quantifiers
    facts          statements with status in {human, verified, computed, formalized, claimed}
    open           typed obligations: {"id", "statement", "type", "return_to"}
                   with type in {prove, compute, retrieve, formalize, descend}
    dead_ends      failed attempts with reasons

    python ex02_state_card.py extract problem.txt --sketch sketch.txt --out state.json
    python ex02_state_card.py validate state.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys

from llm import complete, extract_tag

VALID_STATUSES = {"human", "verified", "computed", "formalized", "claimed"}
VALID_OBLIGATION_TYPES = {"prove", "compute", "retrieve", "formalize", "descend"}
REQUIRED_KEYS = {"target", "target_sha256", "assumptions", "quantifiers", "facts", "open", "dead_ends"}

EXTRACT_PROMPT = """Convert the mathematical problem (and optional proof sketch) into a
strict JSON state card inside <json></json> tags.

Rules:
- Copy the target statement verbatim into "target". Do NOT weaken or simplify it.
- List every hypothesis (field, characteristic, regularity, projectivity, map) in "assumptions".
- Record quantifier order explicitly in "quantifiers".
- Put any unverified claim from the sketch in "facts" with "status": "claimed" (never "verified").
- Break missing steps (including any reduction's return implication) into "open" objects:
  {{"id": "O1", "statement": "...", "type": "prove|compute|retrieve|formalize|descend", "return_to": "target or parent id"}}
- Put failed routes in "dead_ends" (empty list if none).

PROBLEM:
{problem}

SKETCH (optional):
{sketch}"""


def target_hash(target: str) -> str:
    norm = " ".join(target.split())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def make_state(target: str, assumptions: list[str] | None = None, quantifiers: str = "") -> dict:
    return {
        "target": target.strip(),
        "target_sha256": target_hash(target),
        "assumptions": list(assumptions or []),
        "quantifiers": quantifiers,
        "facts": [],
        "open": [{"id": "O1", "statement": target.strip(), "type": "prove", "return_to": "target"}],
        "dead_ends": [],
    }


def validate_state(state: dict, *, allow_claimed_only_for_draft: bool = True) -> list[str]:
    """Return a list of schema/integrity errors (empty list means valid)."""
    issues: list[str] = []
    missing = sorted(REQUIRED_KEYS - set(state.keys()))
    if missing:
        issues.append(f"Missing required keys: {missing}")
        return issues

    if not isinstance(state["target"], str) or not state["target"].strip():
        issues.append("`target` must be a non-empty string.")
    elif state["target_sha256"] != target_hash(state["target"]):
        issues.append("Target fingerprint mismatch: `target` was modified after locking.")

    if not isinstance(state["assumptions"], list) or not all(isinstance(a, str) for a in state["assumptions"]):
        issues.append("`assumptions` must be a list of strings.")

    for idx, fact in enumerate(state["facts"]):
        if not isinstance(fact, dict) or not fact.get("id") or not fact.get("statement"):
            issues.append(f"Fact #{idx} must have non-empty `id` and `statement`.")
            continue
        status = fact.get("status")
        if status not in VALID_STATUSES:
            issues.append(f"Fact {fact['id']} has invalid status {status!r}; expected {sorted(VALID_STATUSES)}.")
        elif status == "claimed" and not allow_claimed_only_for_draft:
            issues.append(f"Fact {fact['id']} is only 'claimed' and cannot be admitted as verified.")

    for idx, ob in enumerate(state["open"]):
        if not isinstance(ob, dict) or not ob.get("id") or not ob.get("statement"):
            issues.append(f"Open obligation #{idx} must have non-empty `id` and `statement`.")
            continue
        ob_type = ob.get("type")
        if ob_type not in VALID_OBLIGATION_TYPES:
            issues.append(
                f"Obligation {ob['id']} has invalid type {ob_type!r}; "
                f"expected {sorted(VALID_OBLIGATION_TYPES)}."
            )
    return issues


def extract_state(problem_text: str, sketch_text: str = "") -> dict:
    raw = extract_tag(
        complete(EXTRACT_PROMPT.format(problem=problem_text, sketch=sketch_text or "(none)")),
        "json",
    )
    if not raw:
        raise ValueError("Model did not return a <json>...</json> state card.")
    state = json.loads(raw)
    # Lock the target to the exact supplied problem statement, never the model's paraphrase.
    state["target"] = problem_text.strip()
    state["target_sha256"] = target_hash(problem_text)
    state.setdefault("dead_ends", [])
    return state


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    ex = sub.add_parser("extract")
    ex.add_argument("problem_file")
    ex.add_argument("--sketch")
    ex.add_argument("--out", default="state.json")

    val = sub.add_parser("validate")
    val.add_argument("state_file")
    val.add_argument("--strict", action="store_true", help="reject facts with status 'claimed'")

    args = ap.parse_args()
    if args.cmd == "extract":
        problem = open(args.problem_file, encoding="utf-8-sig").read()
        sketch = open(args.sketch, encoding="utf-8-sig").read() if args.sketch else ""
        state = extract_state(problem, sketch)
        issues = validate_state(state)
        json.dump(state, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"Wrote {args.out}")
        if issues:
            print("Validation issues:")
            for issue in issues:
                print(" -", issue)
            sys.exit(1)
        print("State card valid.")
        return

    state = json.load(open(args.state_file, encoding="utf-8-sig"))
    issues = validate_state(state, allow_claimed_only_for_draft=not args.strict)
    if issues:
        for issue in issues:
            print(" -", issue)
        sys.exit(1)
    print("State card valid.")


if __name__ == "__main__":
    main()
