"""Offline tests: every exercise's plumbing, with a fake model.  Run:  pytest -q"""

import shutil

import pytest

from llm import extract_code, extract_tag, set_mock


@pytest.fixture(autouse=True)
def no_mock_leak():
    yield
    set_mock(None)


def test_helpers():
    assert extract_tag("a <answer>1</answer> b <answer> 42 </answer>", "answer") == "42"
    assert extract_code("x\n```python\nprint(1)\n```\n") == "print(1)"
    assert extract_code("```lean\ntheorem t : True := trivial\n```", "lean").startswith("theorem")


def test_ex02_state_card_lock_and_validation():
    from ex02_state_card import make_state, validate_state

    st = make_state("Every birational map between minimal surfaces is an isomorphism.",
                    assumptions=["smooth projective", "alg closed"], quantifiers="forall X, Y, phi")
    assert validate_state(st) == []

    tampered = dict(st, target="Every birational map is a rational map.")
    assert any("fingerprint" in e.lower() for e in validate_state(tampered))

    bad_fact = dict(st, facts=[{"id": "F1", "statement": "E_p = E_q", "status": "maybe"}])
    assert any("status" in e.lower() for e in validate_state(bad_fact))

    claimed_fact = dict(st, facts=[{"id": "F1", "statement": "E_p = E_q", "status": "claimed"}])
    assert validate_state(claimed_fact, allow_claimed_only_for_draft=True) == []
    assert validate_state(claimed_fact, allow_claimed_only_for_draft=False)


def test_ex03_sample_and_route():
    from ex03_sample_and_route import (
        brute_force_truth,
        exceptional_classes,
        pass_at_k,
        report,
        route_and_solve,
        sample,
    )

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

    # High agreement stays on cheap model; low agreement escalates
    set_mock(lambda p, s: "<answer>126</answer>")
    assert route_and_solve("q", n_cheap=4, n_strong=4, threshold=0.75, workers=1)["escalated"] is False

    split = iter(["<answer>1</answer>", "<answer>2</answer>", "<answer>3</answer>", "<answer>4</answer>",
                  "<answer>126</answer>", "<answer>126</answer>"])
    set_mock(lambda p, s: next(split))
    routed = route_and_solve("q", n_cheap=4, n_strong=2, threshold=0.75, workers=1)
    assert routed["escalated"] is True and routed["majority"] == "126"


def test_ex03_mini_evolve_evaluator():
    from ex03_mini_evolve import SEED, evaluate

    assert evaluate(SEED, 3) is not None and 6 <= evaluate(SEED, 3) <= 9
    assert evaluate("def priority(v, n):\n    raise ValueError", 3) is None
    better = "def priority(v, n):\n    return -sum(1 for x in v if x == 0)"
    assert evaluate(better, 4) <= 20


def test_ex04_compute_check():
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


def test_ex06_verify_refine_accepts_after_consecutive_passes():
    from ex06_verify_refine import solve, verdict

    assert verdict("blah\nVERDICT: PASS") and not verdict("VERDICT: FAIL")
    script = iter(["proof v0", "proof v1", "[GAP] x\nVERDICT: FAIL", "proof v2",
                   "VERDICT: PASS", "VERDICT: PASS"])
    set_mock(lambda p, s: next(script))
    run = solve("problem", passes_needed=2, max_rounds=5)
    assert run.accepted and run.proof == "proof v2" and run.calls == 6


def test_ex07_static_checks():
    from ex07_lean_loop import static_checks, theorem_header

    src = "import Mathlib\ntheorem foo (n : ℕ) : n + 0 = n := by\n  sorry\n"
    name, header = theorem_header(src)
    assert name == "foo" and header == "theorem foo (n : ℕ) : n + 0 = n :="
    assert static_checks("import Mathlib\ntheorem foo (n : ℕ) :\n    n + 0 = n := by simp", header) == []
    assert static_checks("theorem foo (n : ℕ) : 0 + n = n := by simp", header)  # statement changed
    assert static_checks(src, header)  # sorry
    assert static_checks("axiom cheat : False\n" + src.replace("sorry", "simp"), header)


@pytest.mark.skipif(shutil.which("lean") is None, reason="Lean not installed")
def test_ex07_lean_kernel(tmp_path):
    from ex07_lean_loop import lean_check

    (tmp_path / "lakefile.toml").write_text('name = "t"\n')
    ok = lean_check("theorem foo (a b : Nat) : a + b = b + a := Nat.add_comm a b", "foo", str(tmp_path))
    bad = lean_check("theorem foo (a b : Nat) : a + b = b + a := by sorry", "foo", str(tmp_path))
    cheat = lean_check("axiom c : ∀ a b : Nat, a + b = b + a\n"
                       "theorem foo (a b : Nat) : a + b = b + a := c a b", "foo", str(tmp_path))
    assert ok.ok, ok.feedback
    assert not bad.ok and not cheat.ok


def test_ex08_memory_ledger_cascading_withdrawal():
    from ex08_memory_ledger import (
        add_fact,
        init_ledger,
        is_duplicate_approach,
        record_dead_end,
        withdraw_fact,
    )

    ledger = init_ledger("Target T", context="surfaces")
    f1 = add_fact(ledger, "Common resolution W exists", status="human", source="0C5H")
    f2 = add_fact(ledger, "E_p = E_q", status="verified", depends_on=[f1])
    f3 = add_fact(ledger, "X iso Y", status="verified", depends_on=[f2])
    f4 = add_fact(ledger, "Unrelated lemma", status="verified")

    affected = withdraw_fact(ledger, f1, "bad assumption")
    assert affected == [f1, f2, f3]
    statuses = {f["id"]: f["status"] for f in ledger["facts"]}
    assert statuses == {f1: "invalidated", f2: "needs_recheck", f3: "needs_recheck", f4: "verified"}
    assert "E_p = E_q" in ledger["open"] and "X iso Y" in ledger["open"]

    record_dead_end(ledger, "Show X iso Y", "negativity without descent", "missing 0C5J")
    assert is_duplicate_approach(ledger, "Show X iso Y", "negativity without descent") is not None


def test_ex09_research_loop_typed_worker(tmp_path):
    from ex08_memory_ledger import init_ledger, load, save
    from ex09_research_loop import one_round

    path = tmp_path / "ledger.json"
    save(path, init_ledger("T"))
    # Round 1: prove worker succeeds
    script = iter([
        '<json>{"obligation": "T", "type": "prove", "approach": "assemble", "depends_on": []}</json>',
        "argument <status>PROVED</status>",
        "fine\nVERDICT: PASS",
    ])
    set_mock(lambda p, s: next(script))
    ledger = load(path)
    assert one_round(ledger, interactive=False) is True
    assert ledger["facts"][0]["status"] == "verified" and ledger["open"] == []

    # Round 2: compute worker records a counterexample
    ledger2 = init_ledger("If 2^n = 2 mod n then n is prime")
    script2 = iter([
        '<json>{"obligation": "2^n = 2 mod n implies n prime", "type": "compute", "approach": "check small n"}</json>',
        "```python\ndef check(n):\n    if n < 2 or pow(2, n, n) != 2 % n: return True\n    return all(n % d for d in range(2, int(n**0.5) + 1))\n```",
    ])
    set_mock(lambda p, s: next(script2))
    assert one_round(ledger2, interactive=False, compute_lo=2, compute_hi=400) is False
    assert ledger2["facts"][0]["status"] == "computed"
    assert "341" in ledger2["facts"][0]["statement"]


def test_ex10_eval_harness_grading_and_paired_ci():
    from ex10_eval_harness import bootstrap_ci, grade, paired_bootstrap_ci

    assert grade({"answer": "1,597"}, "so <answer>1597</answer>") == 1
    set_mock(lambda p, s: "nope <grade>0</grade>")
    assert grade({"statement": "s", "rubric": "r"}, "x") == 0
    lo, hi = bootstrap_ci([0, 1] * 20)
    assert lo < 0.5 < hi
    diff, dlo, dhi = paired_bootstrap_ci([0, 0, 0, 1] * 5, [1, 1, 0, 1] * 5)
    assert diff == pytest.approx(0.5) and dlo > 0 and dhi <= 1.0
