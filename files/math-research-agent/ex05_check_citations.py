"""Exercise 5 - never trust a citation you have not looked up.

Takes references (either a JSON list, or free text from which the model extracts
them) and checks each one against arXiv, Crossref and zbMATH Open.  A reference
is VERIFIED only if a database record matches the title closely AND the first
author's surname AND the year (+-1, for preprint/journal drift).

    python ex05_check_citations.py refs.json
    python ex05_check_citations.py --from-text draft.md      # uses the LLM to extract

refs.json format:
    [{"title": "...", "authors": ["Hacon", "McKernan"], "year": 2010,
      "arxiv": "optional id", "doi": "optional"}]

The script only checks that a paper with these metadata exists.  Whether the
paper proves what your draft says it proves is a separate check (see post 5).
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from llm import complete, extract_tag

USER_AGENT = "math-research-agent-tutorial/1.0 (mailto:you@example.org)"  # put your email here


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s.lower()).split())


def similar(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def surname(name: str) -> str:
    name = name.strip()
    part = name.split(",")[0] if "," in name else name.split()[-1]
    return norm(part)


# ------------------------------------------------------------------ databases


def arxiv_lookup(ref: dict) -> list[dict]:
    ns = {"a": "http://www.w3.org/2005/Atom"}
    if ref.get("arxiv"):
        q = "id_list=" + urllib.parse.quote(ref["arxiv"])
    else:
        words = re.findall(r"[A-Za-z0-9]+", ref["title"])[:12]
        q = "search_query=" + urllib.parse.quote("ti:" + " AND ti:".join(words)) + "&max_results=5"
    root = ET.fromstring(_get("http://export.arxiv.org/api/query?" + q))
    out = []
    for e in root.findall("a:entry", ns):
        title = e.findtext("a:title", "", ns)
        if not title or title == "Error":
            continue
        out.append({
            "source": "arXiv",
            "title": " ".join(title.split()),
            "authors": [a.findtext("a:name", "", ns) for a in e.findall("a:author", ns)],
            "year": int(e.findtext("a:published", "0000", ns)[:4]),
            "url": e.findtext("a:id", "", ns),
        })
    return out


def crossref_lookup(ref: dict) -> list[dict]:
    if ref.get("doi"):
        items = [json.loads(_get("https://api.crossref.org/works/" + urllib.parse.quote(ref["doi"])))["message"]]
    else:
        q = urllib.parse.quote(f"{ref['title']} {' '.join(ref.get('authors', []))}")
        url = f"https://api.crossref.org/works?query.bibliographic={q}&rows=5&select=title,author,issued,DOI"
        items = json.loads(_get(url))["message"]["items"]
    out = []
    for it in items:
        if not it.get("title"):
            continue
        out.append({
            "source": "Crossref",
            "title": it["title"][0],
            "authors": [a.get("family", "") for a in it.get("author", [])],
            "year": (it.get("issued", {}).get("date-parts") or [[0]])[0][0] or 0,
            "url": "https://doi.org/" + it.get("DOI", ""),
        })
    return out


def zbmath_lookup(ref: dict) -> list[dict]:
    q = urllib.parse.quote("ti:" + ref["title"])
    url = f"https://api.zbmath.org/v1/document/_search?search_string={q}&page=0&results_per_page=5"
    try:
        data = json.loads(_get(url))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:  # zbMATH answers 404 when nothing matches
            return []
        raise
    out = []
    for it in data.get("result", []):
        contrib = it.get("contributors", {})
        names = [a["name"] for a in contrib.get("author_references", []) or contrib.get("authors", [])]
        out.append({
            "source": "zbMATH",
            "title": (it.get("title") or {}).get("title") or "",
            "authors": names,
            "year": int(it.get("year") or 0),
            "url": it.get("zbmath_url", ""),
        })
    return out


# ------------------------------------------------------------------ matching


def judge(ref: dict, cand: dict) -> tuple[float, list[str]]:
    problems = []
    score = similar(ref["title"], cand["title"])
    if score < 0.9:
        problems.append(f"title differs ({score:.2f})")
    if ref.get("authors"):
        want = surname(ref["authors"][0])
        if want not in {surname(a) for a in cand["authors"] if a}:
            problems.append(f"first author {ref['authors'][0]!r} not among authors")
    if ref.get("year") and cand["year"] and abs(int(ref["year"]) - cand["year"]) > 1:
        problems.append(f"year {ref['year']} vs {cand['year']}")
    return score, problems


def check(ref: dict) -> dict:
    best = None
    for lookup in (arxiv_lookup, crossref_lookup, zbmath_lookup):
        try:
            candidates = lookup(ref)
        except Exception as exc:  # network errors, rate limits
            print(f"   ({lookup.__name__} failed: {exc})", file=sys.stderr)
            continue
        time.sleep(3)  # arXiv asks for at most one request every 3 seconds
        for cand in candidates:
            score, problems = judge(ref, cand)
            if best is None or (len(problems), -score) < (len(best["problems"]), -best["score"]):
                best = {"match": cand, "score": score, "problems": problems}
            if not problems:
                return {"status": "VERIFIED", **best}
    if best is None:
        return {"status": "NOT FOUND"}
    return {"status": "MISMATCH" if best["score"] >= 0.6 else "NOT FOUND", **best}


EXTRACT = """Extract every bibliographic reference cited in the text below as a JSON list
of objects with keys "title", "authors" (list of surnames), "year" (int or null),
"arxiv" (id or null), "doi" (or null). Copy metadata exactly as written in the
text; do not correct or complete it. Put the JSON inside <json></json> tags.

TEXT:
{text}"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("refs", nargs="?", help="JSON file with references")
    ap.add_argument("--from-text", help="extract references from this file with the LLM")
    args = ap.parse_args()
    if args.from_text:
        text = open(args.from_text, encoding="utf-8-sig").read()
        refs = json.loads(extract_tag(complete(EXTRACT.format(text=text)), "json") or "[]")
    elif args.refs:
        refs = json.load(open(args.refs, encoding="utf-8-sig"))
    else:
        sys.exit("give a JSON file or --from-text")

    for ref in refs:
        r = check(ref)
        print(f"[{r['status']:>9}] {ref['title']}")
        if "match" in r:
            m = r["match"]
            print(f"             best: {m['source']}: {m['title']} ({m['year']}) {m['url']}")
            for p in r["problems"]:
                print(f"             - {p}")


if __name__ == "__main__":
    main()
