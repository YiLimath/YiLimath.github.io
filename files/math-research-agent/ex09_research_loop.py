"""Exercise 9a - coordinated research loop around a dependency-aware ledger.

Each round executes a typed handoff across distinct roles:
    planner  -> picks ONE obligation, type ("prove" or "compute"), approach, and depends_on IDs
    worker   -> executes it ("prove" via LLM; "compute" via ex04_compute_check.run_checker)
    referee  -> fresh call (optionally different provider/model) returning PASS/FAIL
    ledger   <- updated via ex08_memory_ledger; with --interactive you approve every write

    python ex09_research_loop.py init ledger.json --target "..." --context "..."
    python ex09_research_loop.py run  ledger.json --rounds 5 --interactive
    python ex09_research_loop.py run  ledger.json --referee-provider anthropic --referee-model claude-opus-5-5
"""

from __future__ import annotations

import argparse
import json
import re

from ex04_compute_check import run_checker
from ex08_memory_ledger import (
    add_fact,
    init_ledger,
    is_duplicate_approach,
    load,
    record_dead_end,
    save,
    trusted_facts,
)
from llm import complete, extract_code, extract_tag

PLANNER = """You are directing a mathematical research project. Below is the project ledger.
Choose the single most useful next obligation. Prefer an item from `open`, or split
an open item into smaller lemmas. Never re-propose anything listed in `dead_ends`
with the same approach. If the trusted facts already imply the target, propose the
target itself with approach "assemble" and list the fact IDs it uses in `depends_on`.

Reply with JSON inside <json></json>:
{{"obligation": "<precise statement>",
  "type": "prove",
  "approach": "<one paragraph>",
  "depends_on": ["F1"],
  "new_open": ["<sub-lemmas to add to open, if you split>"],
  "close_open": ["<open items this replaces>"]}}

Use "type": "compute" only when the obligation is a finite integer check that a
Python function `check(n: int) -> bool` can test over a range.

LEDGER:
{ledger}"""

WORKER = """Prove the obligation below. You may use ONLY: standard results you state
precisely (with a reference), and the trusted facts listed. If you cannot prove it,
say exactly what is missing; if it is false, give a counterexample.

Context: {context}

Trusted facts:
{facts}

Obligation: {obligation}
Suggested approach: {approach}

End with <status>PROVED</status>, <status>DISPROVED</status> or <status>STUCK</status>."""

COMPUTE_PROMPT = """Write a Python 3 function `def check(n: int) -> bool` that tests the
statement below for integer n (True if it holds, False for a counterexample).
Use only standard library or sympy. Return one ```python block and nothing else.

STATEMENT: {obligation}"""

REFEREE = """You are a strict referee. Check whether the argument proves the obligation,
given the listed facts as known. Report every critical error or gap.
Finish with one line: VERDICT: PASS or VERDICT: FAIL.

Context: {context}
Known facts:
{facts}
Obligation: {obligation}

Argument:
{argument}"""


def facts_text(ledger: dict) -> str:
    good = trusted_facts(ledger)
    return "\n".join(f"[{f['id']}] {f['statement']}" for f in good) or "(none yet)"


def ask(question: str, interactive: bool) -> bool:
    return (not interactive) or input(f"{question} [y/N] ").strip().lower() == "y"


def one_round(
    ledger: dict,
    interactive: bool = False,
    *,
    referee_provider: str | None = None,
    referee_model: str | None = None,
    compute_lo: int = 0,
    compute_hi: int = 1000,
) -> bool:
    """Run one round; return True when the target has been verified."""
    raw = complete(PLANNER.format(ledger=json.dumps(ledger, indent=1, ensure_ascii=False)))
    plan = json.loads(extract_tag(raw, "json") or "{}")
    if not plan.get("obligation"):
        print("Planner returned no obligation:\n", raw[-800:])
        return False
    plan.setdefault("approach", "")
    plan.setdefault("type", "prove")
    valid_ids = {f["id"] for f in trusted_facts(ledger)}
    deps = [d for d in plan.get("depends_on", []) if d in valid_ids]

    dup = is_duplicate_approach(ledger, plan["obligation"], plan["approach"])
    if dup is not None:
        print(f"SKIP: approach closely matches dead end {dup['obligation']!r}")
        return False

    print(f"\nPLAN ({plan['type']}): {plan['obligation']}\n      via: {plan['approach']}")
    if plan.get("new_open") and ask(f"Add {len(plan['new_open'])} new open items?", interactive):
        ledger["open"] = [o for o in ledger["open"] if o not in plan.get("close_open", [])]
        ledger["open"] += plan["new_open"]

    if plan["type"] == "compute":
        code = extract_code(complete(COMPUTE_PROMPT.format(obligation=plan["obligation"])))
        if not code:
            record_dead_end(ledger, plan["obligation"], plan["approach"], "compute worker returned no code")
            return False
        res = run_checker(code, compute_lo, compute_hi)
        if "error" in res:
            record_dead_end(ledger, plan["obligation"], plan["approach"], f"checker error: {res['error']}")
            return False
        if res["count"] > 0:
            stmt = f"COUNTEREXAMPLE to {plan['obligation']}: {res['counterexamples'][:5]}"
            print(f"COMPUTE: {stmt}")
            if ask("Record counterexample in ledger?", interactive):
                add_fact(ledger, stmt, status="computed", source=f"range [{compute_lo}, {compute_hi}]",
                         depends_on=deps, argument=code)
            return False
        stmt = f"Verified on [{compute_lo}, {compute_hi}] (evidence, not proof): {plan['obligation']}"
        print(f"COMPUTE: no counterexample in [{compute_lo}, {compute_hi}]")
        if ask("Record finite check in ledger?", interactive):
            add_fact(ledger, stmt, status="computed", source=f"range [{compute_lo}, {compute_hi}]",
                     depends_on=deps, argument=code)
        return False

    ctx, facts = ledger["context"], facts_text(ledger)
    argument = complete(WORKER.format(context=ctx, facts=facts, **plan))
    status = (extract_tag(argument, "status") or "STUCK").upper()
    print(f"WORKER: {status}")

    if status == "STUCK":
        record_dead_end(ledger, plan["obligation"], plan["approach"], argument[-1500:])
        return False

    report = complete(
        REFEREE.format(context=ctx, facts=facts, obligation=plan["obligation"], argument=argument),
        provider=referee_provider,
        model=referee_model,
    )
    passed = re.findall(r"VERDICT:\s*(PASS|FAIL)", report, flags=re.I)
    passed = bool(passed) and passed[-1].upper() == "PASS"
    print(f"REFEREE: {'PASS' if passed else 'FAIL'}")

    if not passed:
        record_dead_end(ledger, plan["obligation"], plan["approach"], "referee: " + report[-1500:])
        return False
    if not ask("Record this result in the ledger?", interactive):
        return False

    statement = plan["obligation"] if status == "PROVED" else "NOT: " + plan["obligation"]
    add_fact(ledger, statement, status="verified", source="referee pass",
             depends_on=deps, argument=argument, referee=report)
    ledger["open"] = [o for o in ledger["open"] if o != plan["obligation"]]
    return status == "PROVED" and plan["obligation"].strip() == ledger["target"].strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("init")
    i.add_argument("ledger")
    i.add_argument("--target", required=True)
    i.add_argument("--context", default="")

    r = sub.add_parser("run")
    r.add_argument("ledger")
    r.add_argument("--rounds", type=int, default=5)
    r.add_argument("--interactive", action="store_true")
    r.add_argument("--referee-provider")
    r.add_argument("--referee-model")

    args = ap.parse_args()
    if args.cmd == "init":
        save(args.ledger, init_ledger(args.target, args.context))
        print(f"created {args.ledger}")
        return
    ledger = load(args.ledger)
    for _ in range(args.rounds):
        done = one_round(
            ledger,
            args.interactive,
            referee_provider=args.referee_provider,
            referee_model=args.referee_model,
        )
        save(args.ledger, ledger)  # save after every round: crashes lose nothing
        if done:
            print("\nTarget verified by the referee. Now check it yourself.")
            break


if __name__ == "__main__":
    main()
