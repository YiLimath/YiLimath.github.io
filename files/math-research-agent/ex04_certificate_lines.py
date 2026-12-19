"""Exercise 4c - ask for a certificate, verify it exactly.

Claim: the Fermat cubic surface  x0^3 + x1^3 + x2^3 + x3^3 = 0  in P^3 contains 27 lines.
Instead of asking the model whether this is true, ask it for the 27 lines, each given
by two points, with coordinates in Q(w), w = primitive cube root of unity.  SymPy then
checks, exactly, that each line lies on the surface and that the 27 lines are distinct.

    python ex04_certificate_lines.py

Adapt the pattern: any claim with a witness (a factorization, an explicit curve, a
section, a sum-of-squares decomposition, a Groebner-basis membership certificate) can
be verified this way, whatever the model's reasoning looked like.
"""

from __future__ import annotations

import json
import sys

import sympy as sp

from llm import complete, extract_tag

W = sp.Rational(-1, 2) + sp.sqrt(3) * sp.I / 2  # primitive cube root of unity
X = sp.symbols("x0:4")
FERMAT = sum(v**3 for v in X)

PROMPT = """List all lines on the Fermat cubic surface x0^3 + x1^3 + x2^3 + x3^3 = 0 in P^3
over C. Give each line by two distinct points on it. Write coordinates as strings that
SymPy can parse, using the symbol w for a primitive cube root of unity (w^2 + w + 1 = 0).
Output JSON inside <json></json>: a list of [[p0,p1,p2,p3],[q0,q1,q2,q3]] pairs."""


def parse(entry: str) -> sp.Expr:
    return sp.sympify(entry, locals={"w": W})


def lies_on_surface(P, Q) -> bool:
    s, t = sp.symbols("s t")
    restricted = FERMAT.subs({x: s * p + t * q for x, p, q in zip(X, P, Q)}, simultaneous=True)
    return sp.simplify(sp.expand(restricted)) == 0


def line_key(P, Q):
    """Canonical form of the line spanned by P and Q (row-reduced 2x4 matrix)."""
    rref, pivots = sp.Matrix([P, Q]).rref(simplify=True)
    if len(pivots) < 2:
        return None  # P and Q do not span a line
    return tuple(sp.nsimplify(sp.simplify(v)) for v in rref)


def verify(lines) -> dict:
    keys, bad = set(), []
    for n, (P, Q) in enumerate(lines):
        P, Q = [parse(str(v)) for v in P], [parse(str(v)) for v in Q]
        key = line_key(P, Q)
        if key is None or not lies_on_surface(P, Q):
            bad.append(n)
        else:
            keys.add(key)
    return {"given": len(lines), "invalid": bad, "distinct_valid": len(keys)}


def main() -> None:
    raw = extract_tag(complete(PROMPT), "json")
    if not raw:
        sys.exit("No JSON returned.")
    result = verify(json.loads(raw))
    print(result)
    ok = result["distinct_valid"] == 27 and not result["invalid"]
    print("Certificate VALID: 27 distinct lines on the surface." if ok else "Certificate REJECTED.")


if __name__ == "__main__":
    main()
