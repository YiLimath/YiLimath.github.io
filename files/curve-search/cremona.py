"""Search for a uniform proof of the initial degree of plane fat points.
Python 3.9+, standard library. The geometric hypotheses and proof of the
two rules are at /posts/2026/12/Agent-System/cremona/. One-based labels.
"""
from fractions import Fraction
from itertools import combinations
from collections import deque
from math import comb
import json
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def target(r):
    require(type(r) is int and 5 <= r <= 10, "need 5 through 10 general points")


def certify(r, word):
    """Replay the proposed word, independently of search and its pruning.
    Each replacement is a change of plane marking on the same blown-up surface.
    The first coordinate is the line degree, the rest are subtracted orders.
    """
    target(r)
    require(type(word) is list and len(word) <= 100, "bad word or length")
    D, b = 1, [0]*r
    path = [[D]+b]
    for triple in word:
        require(type(triple) is list and len(triple)==3 and
                all(type(i) is int and 1<=i<=r for i in triple) and
                len(set(triple))==3, "three distinct point labels required")
        i,j,k = (v-1 for v in triple)
        x,y,z = b[i],b[j],b[k]
        b[i],b[j],b[k] = D-y-z, D-x-z, D-x-y
        D = 2*D-x-y-z
        require(D>0 and min(b)>=0, "outside this proof rule")
        require(D*D-sum(x*x for x in b)==1 and 3*D-sum(b)==3, "invariant error")
        path.append([D]+b)
    slope = Fraction(sum(b),D)
    p,q = slope.numerator,slope.denominator
    require(q <= 1000, "period exceeds replay budget")
    margins = []
    for t in range(1,q+1):
        d = (p*t+q-1)//q
        margins.append(comb(d+2,2)-r*comb(t+1,2))
    return dict(r=r,word=word,path=path,slope=[p,q],surpluses=margins,
                status="all orders" if min(margins)>0 else "lower bound only")


def search(r, limit=20):
    """BFS modulo relabeling. Keep the actual labels on the path."""
    target(r)
    require(type(limit) is int and 1<=limit<=50, "degree limit must be 1..50")
    todo = deque([(1,(0,)*r,[])])
    seen = {(1,(0,)*r)}
    examined = 0
    best = None
    while todo:
        degree, orders, word = todo.popleft()
        examined += 1
        if best is None or degree > best["path"][-1][0]:
            best = certify(r,word)
            require(best["path"][-1]==[degree,*orders], "proposal/replay mismatch")
            if best["status"]=="all orders":
                break
        for indices in combinations(range(r),3):
            delta = degree - sum(orders[i] for i in indices)
            if delta<=0 or degree+delta>limit:
                continue
            new = list(orders)
            for i in indices:
                new[i]+=delta
            key = (degree+delta,tuple(sorted(new)))
            if key not in seen:
                seen.add(key)
                todo.append((key[0],tuple(new),word+[[i+1 for i in indices]]))
    return dict(**best,examined=examined,limit=limit)


def replay(r, proposal):
    target(r)
    require(type(proposal) is dict and type(proposal.get("r")) is int
            and proposal["r"]==r, "target changed")
    proof = certify(r,proposal.get("word"))
    for field in proof:
        if field in proposal:
            require(proposal[field]==proof[field], "incorrect "+field)
    return proof


def selftest():
    for r, pq in [(5,[2,1]),(6,[12,5]),(7,[21,8]),(8,[48,17])]:
        rec = search(r)
        checked = replay(r,rec)
        require(checked["slope"]==pq and checked["status"]=="all orders", "miss")
    for r in (9,10):
        require(search(r)["status"]=="lower bound only", "unsupported completion")
    require(search(7,7)["status"]=="lower bound only", "degree budget ignored")
    for bad in [{"r":7,"word":[[1,2,2]]},{"r":7,"word":[[0,1,2]]},
                {"r":6,"word":[]},{"r":7,"word":[],"status":"all orders"},
                {"r":7,"word":[[1,2,3]],"slope":[21,8]},
                {"r":7,"word":[[1,2,3]],"path":[[1,0,0,0,0,0,0,0]]}]:
        try:
            replay(7,bad)
        except ValueError:
            continue
        raise AssertionError("bad proposal admitted")
    print("Passed four positive controls, three stopping cases and six mutations.")


if __name__=="__main__":
    args=sys.argv[1:]
    if args==["test"]:
        selftest()
    elif args==["grid"]:
        print(json.dumps([search(r) for r in range(5,11)],indent=2))
    elif len(args)==3 and args[0]=="check":
        with open(args[2],encoding="utf-8-sig") as f:
            print(json.dumps(replay(int(args[1]),json.load(f)),indent=2))
    elif len(args) in (1,2):
        print(json.dumps(search(*map(int,args)),indent=2))
    else:
        sys.exit("cremona.py R [degree_limit] | check R file.json | grid | test")
