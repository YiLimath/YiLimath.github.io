"""Exercise 8b - persistent proof ledger with dependency tracking and withdrawal.

When an admitted lemma later turns out to be wrong, vector search alone cannot
tell you which downstream conclusions just collapsed.  This ledger stores
explicit `depends_on` edges on every fact so you can invalidate a lemma and
transitively demote every dependent fact to `needs_recheck`, returning them to
`open`.

It also tracks `dead_ends` and warns when a newly proposed approach closely
matches a failed one.

    python ex08_memory_ledger.py init ledger.json --target "..." --context "..."
    python ex08_memory_ledger.py add-fact ledger.json --statement "..." --status human --source "Stacks 0C5R"
    python ex08_memory_ledger.py add-fact ledger.json --statement "..." --status verified --depends-on F1
    python ex08_memory_ledger.py withdraw ledger.json F1 --reason "missing regularity assumption"
    python ex08_memory_ledger.py status ledger.json
"""

from __future__ import annotations

import argparse
import difflib
import json
from collections import deque
from datetime import datetime

TRUSTED_STATUSES = {"human", "verified", "computed", "formalized"}
ALL_STATUSES = TRUSTED_STATUSES | {"needs_recheck", "invalidated"}


def init_ledger(target: str, context: str = "") -> dict:
    return {
        "target": target.strip(),
        "context": context.strip(),
        "facts": [],
        "open": [target.strip()],
        "dead_ends": [],
    }


def load(path: str) -> dict:
    return json.load(open(path, encoding="utf-8-sig"))


def save(path: str, ledger: dict) -> None:
    json.dump(ledger, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def add_fact(
    ledger: dict,
    statement: str,
    status: str = "verified",
    source: str = "",
    depends_on: list[str] | tuple[str, ...] = (),
    argument: str = "",
    referee: str = "",
) -> str:
    if status not in ALL_STATUSES:
        raise ValueError(f"Unknown status {status!r}; expected one of {sorted(ALL_STATUSES)}")
    existing_ids = {f["id"] for f in ledger["facts"]}
    for dep in depends_on:
        if dep not in existing_ids:
            raise ValueError(f"Dependency {dep!r} does not exist in ledger.")
    fid = f"F{len(ledger['facts']) + 1}"
    ledger["facts"].append({
        "id": fid,
        "statement": statement.strip(),
        "status": status,
        "source": source,
        "depends_on": list(depends_on),
        "argument": argument,
        "referee": referee,
        "date": datetime.now().isoformat(timespec="seconds"),
    })
    return fid


def is_duplicate_approach(ledger: dict, obligation: str, approach: str, threshold: float = 0.8) -> dict | None:
    """Return a matching dead end if this (obligation, approach) was already tried."""
    cand = f"{obligation} {approach}".lower().strip()
    for de in ledger.get("dead_ends", []):
        prev = f"{de.get('obligation', '')} {de.get('approach', '')}".lower().strip()
        if difflib.SequenceMatcher(None, cand, prev).ratio() >= threshold:
            return de
    return None


def record_dead_end(ledger: dict, obligation: str, approach: str, reason: str) -> None:
    ledger.setdefault("dead_ends", []).append({
        "obligation": obligation.strip(),
        "approach": approach.strip(),
        "reason": reason.strip(),
        "date": datetime.now().isoformat(timespec="seconds"),
    })


def withdraw_fact(ledger: dict, fact_id: str, reason: str) -> list[str]:
    """Invalidate `fact_id` and transitively demote all dependents to `needs_recheck`.

    Returns the list of affected fact IDs (starting with `fact_id`).
    """
    by_id = {f["id"]: f for f in ledger["facts"]}
    if fact_id not in by_id:
        raise KeyError(f"Fact {fact_id!r} not found in ledger.")

    children: dict[str, list[str]] = {}
    for fact in ledger["facts"]:
        for dep in fact.get("depends_on", []):
            children.setdefault(dep, []).append(fact["id"])

    by_id[fact_id]["status"] = "invalidated"
    by_id[fact_id]["withdrawal_reason"] = reason
    affected = [fact_id]

    queue = deque(children.get(fact_id, []))
    seen = {fact_id}
    while queue:
        cid = queue.popleft()
        if cid in seen:
            continue
        seen.add(cid)
        fact = by_id[cid]
        if fact["status"] != "invalidated":
            fact["status"] = "needs_recheck"
            fact["withdrawal_reason"] = f"Upstream dependency {fact_id} invalidated: {reason}"
            if fact["statement"] not in ledger["open"]:
                ledger["open"].append(fact["statement"])
        affected.append(cid)
        for nxt in children.get(cid, []):
            if nxt not in seen:
                queue.append(nxt)
    return affected


def trusted_facts(ledger: dict) -> list[dict]:
    return [f for f in ledger["facts"] if f.get("status") in TRUSTED_STATUSES]


def print_status(ledger: dict) -> None:
    print(f"TARGET: {ledger['target']}")
    print(f"FACTS ({len(ledger['facts'])}):")
    for f in ledger["facts"]:
        deps = f" deps={f['depends_on']}" if f.get("depends_on") else ""
        print(f"  [{f['id']}] ({f['status']}){deps} {f['statement']}")
    print(f"OPEN ({len(ledger['open'])}):")
    for o in ledger["open"]:
        print(f"  - {o}")
    print(f"DEAD ENDS ({len(ledger.get('dead_ends', []))}):")
    for d in ledger.get("dead_ends", []):
        print(f"  - {d['obligation']} (via {d.get('approach', '')[:60]})")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("ledger")
    p_init.add_argument("--target", required=True)
    p_init.add_argument("--context", default="")

    p_add = sub.add_parser("add-fact")
    p_add.add_argument("ledger")
    p_add.add_argument("--statement", required=True)
    p_add.add_argument("--status", default="verified", choices=sorted(ALL_STATUSES))
    p_add.add_argument("--source", default="")
    p_add.add_argument("--depends-on", nargs="*", default=[])

    p_wd = sub.add_parser("withdraw")
    p_wd.add_argument("ledger")
    p_wd.add_argument("fact_id")
    p_wd.add_argument("--reason", required=True)

    p_st = sub.add_parser("status")
    p_st.add_argument("ledger")

    args = ap.parse_args()
    if args.cmd == "init":
        save(args.ledger, init_ledger(args.target, args.context))
        print(f"created {args.ledger}")
    elif args.cmd == "add-fact":
        ledger = load(args.ledger)
        fid = add_fact(ledger, args.statement, args.status, args.source, args.depends_on)
        save(args.ledger, ledger)
        print(f"added {fid}")
    elif args.cmd == "withdraw":
        ledger = load(args.ledger)
        affected = withdraw_fact(ledger, args.fact_id, args.reason)
        save(args.ledger, ledger)
        print(f"invalidated {affected[0]}; demoted to needs_recheck: {affected[1:]}")
    elif args.cmd == "status":
        print_status(load(args.ledger))


if __name__ == "__main__":
    main()
