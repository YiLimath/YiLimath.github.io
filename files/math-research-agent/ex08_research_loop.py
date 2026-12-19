"""Exercise 8 - a research loop around a persistent proof ledger.

The ledger (a JSON file you can read and edit by hand) is the system's memory:

    target      the exact statement we want
    context     conventions, assumptions, notation
    facts       statements with status "verified" (passed the referee) or "human"
                (you vouched for it), each with its argument and dependencies
    open        obligations still to discharge
    dead_ends   approaches that failed, with the reason - so they are not retried

Each round:
    planner  -> picks ONE obligation and an approach (JSON)
    worker   -> attempts it using only facts in the ledger
    referee  -> fresh call, sees the obligation + argument, returns PASS/FAIL
    ledger   <- updated; with --interactive you approve every change

    python ex08_research_loop.py init ledger.json --target "..." --context "..."
    python ex08_research_loop.py run  ledger.json --rounds 5 --interactive
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime

from llm import complete, extract_tag

PLANNER = """You are directing a mathematical research project. Below is the project ledger.
Choose the single most useful next obligation. Prefer an item from `open`, or split
an open item into smaller lemmas. Never re-propose anything listed in `dead_ends`
with the same approach. If the verified facts already imply the target, propose the
target itself with approach "assemble".

Reply with JSON inside <json></json>:
{{"obligation": "<precise statement>", "approach": "<one paragraph>",
  "new_open": ["<sub-lemmas to add to open, if you split>"], "close_open": ["<open items this replaces>"]}}

LEDGER:
{ledger}"""

WORKER = """Prove the obligation below. You may use ONLY: standard results you state
precisely (with a reference), and the verified facts listed. If you cannot prove it,
say exactly what is missing; if it is false, give a counterexample.

Context: {context}

Verified facts:
{facts}

Obligation: {obligation}
Suggested approach: {approach}

End with <status>PROVED</status>, <status>DISPROVED</status> or <status>STUCK</status>."""

REFEREE = """You are a strict referee. Check whether the argument proves the obligation,
given the listed facts as known. Report every critical error or gap.
Finish with one line: VERDICT: PASS or VERDICT: FAIL.

Context: {context}
Known facts:
{facts}
Obligation: {obligation}

Argument:
{argument}"""


def load(path):
    return json.load(open(path, encoding="utf-8-sig"))


def save(path, ledger):
    json.dump(ledger, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def facts_text(ledger) -> str:
    good = [f for f in ledger["facts"] if f["status"] in ("verified", "human")]
    return "\n".join(f"[{f['id']}] {f['statement']}" for f in good) or "(none yet)"


def ask(question: str, interactive: bool) -> bool:
    return (not interactive) or input(f"{question} [y/N] ").strip().lower() == "y"


def one_round(ledger, interactive: bool) -> bool:
    """Run one round; return True when the target has been verified."""
    raw = complete(PLANNER.format(ledger=json.dumps(ledger, indent=1, ensure_ascii=False)))
    plan = json.loads(extract_tag(raw, "json") or "{}")
    if not plan.get("obligation"):
        print("Planner returned no obligation:\n", raw[-800:])
        return False
    plan.setdefault("approach", "")
    print(f"\nPLAN: {plan['obligation']}\n      via: {plan['approach']}")
    if plan.get("new_open") and ask(f"Add {len(plan['new_open'])} new open items?", interactive):
        ledger["open"] = [o for o in ledger["open"] if o not in plan.get("close_open", [])]
        ledger["open"] += plan["new_open"]

    ctx, facts = ledger["context"], facts_text(ledger)
    argument = complete(WORKER.format(context=ctx, facts=facts, **plan))
    status = (extract_tag(argument, "status") or "STUCK").upper()
    print(f"WORKER: {status}")

    if status == "STUCK":
        ledger["dead_ends"].append({"obligation": plan["obligation"], "approach": plan["approach"],
                                    "reason": argument[-1500:]})
        return False

    report = complete(REFEREE.format(context=ctx, facts=facts, obligation=plan["obligation"],
                                     argument=argument))
    passed = re.findall(r"VERDICT:\s*(PASS|FAIL)", report, flags=re.I)
    passed = bool(passed) and passed[-1].upper() == "PASS"
    print(f"REFEREE: {'PASS' if passed else 'FAIL'}")

    if not passed:
        ledger["dead_ends"].append({"obligation": plan["obligation"], "approach": plan["approach"],
                                    "reason": "referee: " + report[-1500:]})
        return False
    if not ask("Record this result in the ledger?", interactive):
        return False

    statement = plan["obligation"] if status == "PROVED" else "NOT: " + plan["obligation"]
    fid = f"F{len(ledger['facts']) + 1}"
    ledger["facts"].append({"id": fid, "statement": statement, "status": "verified",
                            "argument": argument, "referee": report,
                            "date": datetime.now().isoformat(timespec="seconds")})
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
    args = ap.parse_args()

    if args.cmd == "init":
        save(args.ledger, {"target": args.target, "context": args.context, "facts": [],
                           "open": [args.target], "dead_ends": []})
        print(f"created {args.ledger}")
        return
    ledger = load(args.ledger)
    for k in range(args.rounds):
        done = one_round(ledger, args.interactive)
        save(args.ledger, ledger)  # save after every round: crashes lose nothing
        if done:
            print("\nTarget verified by the referee. Now check it yourself.")
            break


if __name__ == "__main__":
    main()
