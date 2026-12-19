"""Offline tests: every exercise's plumbing, with a fake model.  Run:  pytest -q"""

import json
import shutil

import pytest

import llm
from llm import extract_code, extract_tag, set_mock


@pytest.fixture(autouse=True)
def no_mock_leak():
    yield
    set_mock(None)


def test_helpers():
    assert extract_tag("a <answer>1</answer> b <answer> 42 </answer>", "answer") == "42"
    assert extract_code("x\n```python\nprint(1)\n```\n") == "print(1)"
    assert extract_code("```lean\ntheorem t : True := trivial\n```", "lean").startswith("theorem")


def test_ex02_truth_and_pass_at_k():
    from ex02_sample_and_vote import brute_force_truth, exceptional_classes, pass_at_k, report, sample

    # numbers of lines on del Pezzo surfaces of degree 9 - r
    assert [len(exceptional_classes(r)) for r in range(1, 9)] == [1, 3, 6, 10, 16, 27, 56, 240]
    truth = brute_force_truth()
    assert truth == 126
    assert pass_at_k(10, 0, 3) == 0.0 and pass_at_k(10, 10, 1) == 1.0
    assert abs(pass_at_k(4, 1, 1) - 0.25) < 1e-12
    replies = iter([f"<answer>{truth}</answer>"] * 3 + ["<answer>1,000</answer>"])
    set_mock(lambda p, s: next(replies))
    res = report(sample("q", 4, workers=1), str(truth))
    assert res["majority"] == str(truth) and res["correct"] == 3


def test_ex03_accepts_after_consecutive_passes():
    from ex03_verify_refine import solve, verdict

    assert verdict("blah\nVERDICT: PASS") and not verdict("VERDICT: FAIL")
    script = iter(["proof v0", "proof v1", "[GAP] x\nVERDICT: FAIL", "proof v2",
                   "VERDICT: PASS", "VERDICT: PASS"])
    set_mock(lambda p, s: next(script))
    run = solve("problem", passes_needed=2, max_rounds=5)
    assert run.accepted and run.proof == "proof v2"


def test_ex04_finds_euler_counterexample():
    from ex04_compute_check import run_checker

    code = ("def check(n):\n    # Fermat test to base 2 implies primality (false: 341)\n"
            "    if n < 2 or pow(2, n, n) != 2 % n: return True\n"
            "    return all(n % d for d in range(2, int(n**0.5) + 1))")
    res = run_checker(code, 1, 1000)
    assert res["counterexamples"][0] == 341
    assert "error" in run_checker("def check(n):\n    return 1/0", 0, 3)


def test_ex04c_fermat_certificate():
    from ex04_certificate_lines import verify

    lines = []
    for (i, j), (k, l) in [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]:
        for a in ("1", "w", "w**2"):
            for b in ("1", "w", "w**2"):
                P, Q = ["0"] * 4, ["0"] * 4
                P[i], P[j], Q[k], Q[l] = f"-({a})", "1", f"-({b})", "1"
                lines.append([P, Q])
    assert verify(lines) == {"given": 27, "invalid": [], "distinct_valid": 27}
    wrong = [[["1", "1", "0", "0"], ["0", "0", "1", "-1"]]]  # 1 + 1 != 0: not on the surface
    assert verify(wrong)["invalid"] == [0]
    assert verify(lines + lines[:1])["distinct_valid"] == 27  # duplicates are not counted twice


def test_ex05_matching_logic():
    from ex05_check_citations import judge, surname

    assert surname("Kollár, János") == surname("Janos Kollar") == "kollar"
    ref = {"title": "Mathematical discoveries from program search with large language models",
           "authors": ["Romera-Paredes"], "year": 2023}
    good = {"title": ref["title"], "authors": ["Bernardino Romera-Paredes"], "year": 2024}
    assert judge(ref, good)[1] == []
    fake = {"title": "Mathematical discoveries via program search", "authors": ["Smith"], "year": 2019}
    assert len(judge(ref, fake)[1]) == 3


def test_ex06_static_checks():
    from ex06_lean_loop import static_checks, theorem_header

    src = "import Mathlib\ntheorem foo (n : ℕ) : n + 0 = n := by\n  sorry\n"
    name, header = theorem_header(src)
    assert name == "foo" and header == "theorem foo (n : ℕ) : n + 0 = n :="
    assert static_checks("import Mathlib\ntheorem foo (n : ℕ) :\n    n + 0 = n := by simp", header) == []
    assert static_checks("theorem foo (n : ℕ) : 0 + n = n := by simp", header)  # statement changed
    assert static_checks(src, header)  # sorry
    assert static_checks("axiom cheat : False\n" + src.replace("sorry", "simp"), header)


@pytest.mark.skipif(shutil.which("lean") is None, reason="Lean not installed")
def test_ex06_lean_kernel(tmp_path):
    from ex06_lean_loop import lean_check

    (tmp_path / "lakefile.toml").write_text('name = "t"\n')
    ok = lean_check("theorem foo (a b : Nat) : a + b = b + a := Nat.add_comm a b", "foo", str(tmp_path))
    bad = lean_check("theorem foo (a b : Nat) : a + b = b + a := by sorry", "foo", str(tmp_path))
    cheat = lean_check("axiom c : ∀ a b : Nat, a + b = b + a\n"
                       "theorem foo (a b : Nat) : a + b = b + a := c a b", "foo", str(tmp_path))
    assert ok.ok, ok.feedback
    assert not bad.ok and not cheat.ok


def test_ex07_evaluator():
    from ex07_mini_evolve import SEED, evaluate

    assert evaluate(SEED, 3) is not None and 6 <= evaluate(SEED, 3) <= 9
    assert evaluate("def priority(v, n):\n    raise ValueError", 3) is None
    better = "def priority(v, n):\n    return -sum(1 for x in v if x == 0)"
    assert evaluate(better, 4) <= 20


def test_ex08_round_records_verified_fact(tmp_path):
    from ex08_research_loop import load, one_round, save

    path = tmp_path / "ledger.json"
    save(path, {"target": "T", "context": "", "facts": [], "open": ["T"], "dead_ends": []})
    script = iter(['<json>{"obligation": "T", "approach": "assemble"}</json>',
                   "argument <status>PROVED</status>", "fine\nVERDICT: PASS"])
    set_mock(lambda p, s: next(script))
    ledger = load(path)
    assert one_round(ledger, interactive=False) is True
    assert ledger["facts"][0]["status"] == "verified" and ledger["open"] == []


def test_ex09_grading_and_ci():
    from ex09_eval_harness import bootstrap_ci, grade

    assert grade({"answer": "1,597"}, "so <answer>1597</answer>") == 1
    set_mock(lambda p, s: "nope <grade>0</grade>")
    assert grade({"statement": "s", "rubric": "r"}, "x") == 0
    lo, hi = bootstrap_ci([0, 1] * 20)
    assert lo < 0.5 < hi
