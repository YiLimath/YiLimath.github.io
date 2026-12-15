"""Replay a record or the entire comparison. Python 3.9+ with NumPy.
The mathematical argument for interpreting a full-rank witness is in the article.
This independently checks the evidence, not optimality of the search heuristic.
"""
import json
import sys
from functools import lru_cache
from math import comb
from pathlib import Path

import numpy as np

P = 1009


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(n, lo, hi):
    return type(n) is int and lo <= n <= hi


@lru_cache(maxsize=256)
def modular_rank(points, d, m):
    # Transpose of the table in search.js, in total degree order.
    # Use direct binomial expansion instead of the shift recurrence.
    mon = [(k-i, i) for k in range(d+1) for i in range(k+1)]
    conditions = [(u, k-u) for k in range(m) for u in range(k+1)]
    def expand(x):
        return [[(comb(i,u) * pow(x, i-u, P)) % P if u <= i else 0
                 for u in range(m)] for i in range(d+1)]
    pieces = []
    for x, y in points:
        X, Y = expand(x), expand(y)
        pieces.append(np.array([[(X[i][u]*Y[j][v]) % P for u,v in conditions]
                                for i,j in mon], dtype=np.int32))
    A = np.hstack(pieces)
    h, w = A.shape
    # Delay modular reduction. A trailing entry starts below P and receives
    # at most min(h,w) subtractions, each at most (P-1)^2.
    require(P + min(h,w)*(P-1)**2 < 2**31, "int32 overflow risk")
    i = 0
    for j in range(w):
        if i == h:
            break
        pivots = np.flatnonzero(A[i:, j] % P)
        if not len(pivots):
            continue
        k = i + int(pivots[-1])
        A[[i,k]] = A[[k,i]]
        pivot = ((A[i, j+1:] % P) * pow(int(A[i,j]) % P, -1, P)) % P
        A[i+1:, j+1:] -= np.outer(A[i+1:, j] % P, pivot)
        i += 1
    return i


def verify(rec):
    r, m = rec["r"], rec["m"]
    require(integer(r, 5, 10) and integer(m, 1, 16), "bad target")
    require(rec["prime"] == P, "unexpected prime")
    points = rec["points"]
    require(len(points) == r and all(len(pt) == 2 and
            all(integer(t,0,P-1) for t in pt) for pt in points), "bad points")
    pts = tuple(map(tuple, points))
    require(len(set(pts)) == r, "repeated points")
    totals, U = [0]*r, 0
    for f in rec["factors"]:
        e, a = f["degree"], f["orders"]
        require(integer(e,1,100) and len(a) == r and
                all(integer(x,0,e) for x in a), "bad factor")
        require(sum(comb(x+1,2) for x in a) < comb(e+2,2), "factor unjustified")
        totals = [x+y for x,y in zip(totals,a)]
        U += e
    rows = r*comb(m+1,2)
    B = next(b for b in range(101) if comb(b+2,2)>rows)
    require(B == rec["count"] and U == rec["upper"] <= B and min(totals)>=m,
            "bad upper bound")
    d, cols = U-1, comb(U+1,2)
    rank = modular_rank(pts,d,m)
    require(rec["test"] == dict(degree=d,rows=rows,columns=cols,rank=rank), "bad rank record")
    require(rec["status"] == ("exact" if rank == cols else "upper bound only"), "bad verdict")
    return rank == cols


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "grid.json").read_text(encoding="utf-8-sig"))
    if isinstance(data,list):
        expected = {(r,m,mode) for r in range(5,11) for m in range(1,17)
                    for mode in ("direct","split","rotate")}
        results, inputs = {}, {}
        for row in data:
            key = row["r"],row["m"],row["mode"]
            require(key in expected and key not in results, "unexpected or duplicate run")
            require(row["seed"] == 17 and inputs.setdefault(key[:2], row["points"]) == row["points"],
                    "unmatched inputs")
            results[key] = verify(row)
        require(set(results) == expected, "incomplete grid")
        for mode in ("direct","split","rotate"):
            print(mode, sum(v for k,v in results.items() if k[-1] == mode), "exact out of 96")
        print("Checked",len(results),"records and",modular_rank.cache_info().misses,"distinct matrices.")
    else:
        print("Checked.", "Exact minimum." if verify(data) else "Upper bound only.")
