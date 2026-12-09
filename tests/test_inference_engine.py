"""Tes inference engine. Jalankan: python3 tests/test_inference_engine.py

Hanya memakai pustaka standar dan file lokal (tanpa network).
KB 15 aturan dan 43 aturan dibaca langsung dari rules_output.txt.
"""

import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import inference_engine as ie  # noqa: E402

RULES_FILE = os.path.join(ROOT, "rules_output.txt")
_LINE_RE = re.compile(r"^(R\d+): (IF .+ THEN .+?) \(cakupan=\d+ data\)$")


def _load_rules_section(header_prefix):
    """Ambil baris aturan 'Rn: IF ... THEN ... (cakupan=N data)' di bawah header tertentu."""
    rules = []
    inside = False
    with open(RULES_FILE, encoding="utf-8") as f:
        for raw in f:
            line = raw.rstrip("\n")
            if line.startswith("==="):
                inside = line.startswith(header_prefix)
                continue
            if inside:
                m = _LINE_RE.match(line)
                if m:
                    rules.append({"id": m.group(1), "rule_text": m.group(2)})
    return rules


def load_kb15():
    rules = _load_rules_section("=== 15 ATURAN KNOWLEDGE BASE")
    assert len(rules) == 15, f"KB terpilih harus 15 aturan, terbaca {len(rules)}"
    return rules


def load_kb43():
    rules = _load_rules_section("=== SELURUH 43 ATURAN")
    assert len(rules) == 43, f"seluruh aturan harus 43, terbaca {len(rules)}"
    return rules


def rule_by_id(kb, rid):
    matches = [r for r in kb if r["id"] == rid]
    assert len(matches) == 1, f"{rid} harus tepat satu di KB, ditemukan {len(matches)}"
    return matches[0]


# ---------------------------------------------------------------- parse_rule

def test_parse_rule_dict_and_string():
    parsed = ie.parse_rule({"id": "R3", "rule_text": "IF health(recommended) AND has_nurs(critical) THEN recommendation(priority)"})
    assert parsed["id"] == "R3"
    assert parsed["premises"] == [("health", "recommended"), ("has_nurs", "critical")]
    assert parsed["conclusion"] == ("recommendation", "priority")

    parsed_str = ie.parse_rule("R1: IF health(not_recom) THEN recommendation(not_recom)")
    assert parsed_str == {
        "id": "R1",
        "premises": [("health", "not_recom")],
        "conclusion": ("recommendation", "not_recom"),
    }

    parsed_cov = ie.parse_rule("R2: IF health(priority) THEN recommendation(priority) (cakupan=4320 data)")
    assert parsed_cov["conclusion"] == ("recommendation", "priority")


def test_parse_rule_rejects_bad_input():
    for bad in ["health(not_recom) recommendation(x)", {"id": "X", "rule_text": "tanpa then"}]:
        try:
            ie.parse_rule(bad)
        except ValueError:
            continue
        raise AssertionError(f"seharusnya ValueError untuk {bad!r}")


def test_kb_file_parses():
    kb15 = load_kb15()
    kb43 = load_kb43()
    assert [r["id"] for r in kb15] == [f"R{i}" for i in range(1, 16)]
    assert [r["id"] for r in kb43] == [f"R{i}" for i in range(1, 44)]
    for r in kb15 + kb43:
        ie.parse_rule(r)


# ------------------------------------------------------------ forward chaining

def test_case_not_recom():
    kb = load_kb15()
    facts = {"parents": "usual", "has_nurs": "proper", "form": "complete", "children": "1",
             "housing": "convenient", "finance": "convenient", "social": "nonprob", "health": "not_recom"}
    res = ie.forward_chain(facts, kb)
    assert res["fired"] == ["R1"], res["fired"]
    assert res["status"] == "keputusan_tunggal"
    assert res["conclusions"] == [("recommendation", "not_recom")]
    assert res["conflicts"] == []


def test_case_priority_r3():
    kb = load_kb15()
    res = ie.forward_chain({"health": "recommended", "has_nurs": "critical"}, kb)
    assert "R3" in res["fired"], res["fired"]
    assert res["fired"] == ["R3"], res["fired"]
    assert res["status"] == "keputusan_tunggal"
    assert res["conclusions"] == [("recommendation", "priority")]


def test_case_recommended_r36_on_full_rules():
    # R36 hanya ada di 43 aturan penuh (rules_output.txt), bukan di 15 aturan KB terpilih.
    kb43 = load_kb43()
    assert rule_by_id(kb43, "R36")["rule_text"] == (
        "IF health(recommended) AND has_nurs(proper) AND parents(usual) AND social(nonprob) "
        "AND housing(convenient) THEN recommendation(recommended)"
    )
    facts = {"health": "recommended", "has_nurs": "proper", "parents": "usual",
             "social": "nonprob", "housing": "convenient"}
    res = ie.forward_chain(facts, kb43)
    assert res["fired"] == ["R36"], res["fired"]
    assert res["status"] == "keputusan_tunggal"
    assert res["conclusions"] == [("recommendation", "recommended")]


def test_case_no_decision_gap_in_15_rules():
    kb = load_kb15()
    facts = {"health": "recommended", "has_nurs": "less_proper", "parents": "pretentious",
             "social": "nonprob", "housing": "critical"}
    res = ie.forward_chain(facts, kb)
    assert res["fired"] == [], res["fired"]
    assert res["status"] == "tidak_ada_keputusan"
    assert res["conclusions"] == []
    assert res["conflicts"] == []


def test_facts_as_list_of_atoms():
    kb = load_kb15()
    res = ie.forward_chain(["health(not_recom)", "has_nurs(proper)"], kb)
    assert res["fired"] == ["R1"], res["fired"]


def test_agenda_fires_each_rule_once_and_respects_max_iterations():
    # Rantai sintetis: A1 -> A2 -> A3, A3 kembali ke fakta awal (siklus).
    chain = [
        {"id": "A1", "rule_text": "IF a(x) THEN b(y)"},
        {"id": "A2", "rule_text": "IF b(y) THEN c(z)"},
        {"id": "A3", "rule_text": "IF c(z) THEN a(x)"},
    ]
    res = ie.forward_chain({"a": "x"}, chain, max_iterations=10)
    assert res["fired"] == ["A1", "A2", "A3"], res["fired"]
    assert len(res["fired"]) == len(set(res["fired"])), "aturan menyala lebih dari sekali"
    assert [s["fired"] for s in res["iterations"]] == [["A1"], ["A2"], ["A3"]]
    assert res["iterations"][2]["new_facts"] == [], "A3 tidak boleh menambah fakta baru"
    assert res["stopped"] == "selesai"

    limited = ie.forward_chain({"a": "x"}, chain, max_iterations=1)
    assert limited["fired"] == ["A1"], limited["fired"]
    assert len(limited["iterations"]) <= 1
    assert limited["stopped"] == "max_iterations"

    two = ie.forward_chain({"a": "x"}, chain, max_iterations=2)
    assert two["fired"] == ["A1", "A2"], two["fired"]
    assert len(two["iterations"]) <= 2

    zero = ie.forward_chain({"health": "not_recom"}, load_kb15(), max_iterations=0)
    assert zero["iterations"] == [] and zero["fired"] == []
    assert zero["stopped"] == "max_iterations"


def test_conflict_detection_on_synthetic_kb():
    # KB sintetis dengan dua aturan yang berlawanan; KB asli tidak punya konflik seperti ini.
    conflict_kb = [
        {"id": "C1", "rule_text": "IF health(recommended) THEN recommendation(priority)"},
        {"id": "C2", "rule_text": "IF health(recommended) THEN recommendation(recommended)"},
    ]
    res = ie.forward_chain({"health": "recommended"}, conflict_kb)
    assert res["status"] == "konflik", res["status"]
    assert len(res["conflicts"]) == 1
    assert res["conflicts"][0]["attribute"] == "recommendation"
    assert set(res["conflicts"][0]["values"]) == {"priority", "recommended"}
    assert set(res["conflicts"][0]["rules"]) == {"C1", "C2"}


# ----------------------------------------------------------- backward chaining

def test_backward_proves_recommended_on_full_rules():
    kb43 = load_kb43()
    facts = {"health": "recommended", "has_nurs": "proper", "parents": "usual",
             "social": "nonprob", "housing": "convenient"}
    res = ie.backward_chain("recommendation(recommended)", facts, kb43)
    assert res["terbukti"] is True
    assert res["pohon"]["aturan"] == "R36", res["pohon"]
    assert res["aturan_dicoba"][-1] == "R36"
    assert "R6" in res["aturan_dicoba"], "R6 harus dicoba dan gagal sebelum R36"
    assert any("R36 berhasil" in line for line in res["jejak"])


def test_backward_fails_on_gap_with_tried_rules():
    kb15 = load_kb15()
    facts = {"health": "recommended", "has_nurs": "less_proper", "parents": "pretentious",
             "social": "nonprob", "housing": "critical"}
    res = ie.backward_chain("recommendation(recommended)", facts, kb15)
    assert res["terbukti"] is False
    assert res["aturan_dicoba"] == ["R10", "R11", "R12", "R13", "R14", "R15"], res["aturan_dicoba"]
    assert res["pohon"]["status"] == "tidak_terbukti"
    assert res["pohon"]["aturan_dicoba"] == ["R10", "R11", "R12", "R13", "R14", "R15"]


def test_backward_proves_on_15_rules_too():
    kb15 = load_kb15()
    facts = {"health": "recommended", "has_nurs": "less_proper", "parents": "usual",
             "social": "nonprob", "housing": "convenient"}
    res = ie.backward_chain("recommendation(recommended)", facts, kb15)
    assert res["terbukti"] is True
    assert res["pohon"]["aturan"] == "R14"


# ------------------------------------------------------------------- explain

def test_explain_returns_indonesian_lines():
    kb15 = load_kb15()
    res = ie.forward_chain({"health": "not_recom"}, kb15)
    lines = ie.explain(res)
    assert all(isinstance(x, str) for x in lines)
    assert any("Iterasi 1" in x and "R1" in x for x in lines)
    assert lines[-1].startswith("Status: keputusan_tunggal")

    back = ie.explain(ie.backward_chain("recommendation(not_recom)", {"health": "not_recom"}, kb15))
    assert back[0].startswith("Tujuan recommendation(not_recom): TERBUKTI")


def main():
    tests = [(name, fn) for name, fn in sorted(globals().items()) if name.startswith("test_") and callable(fn)]
    gagal = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS {name}")
        except AssertionError as exc:
            gagal += 1
            print(f"FAIL {name}: {exc}")
    print(f"\n{len(tests) - gagal}/{len(tests)} tes lulus")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
