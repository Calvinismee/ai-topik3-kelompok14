"""Inference engine untuk Knowledge Base aturan IF-THEN (UCI Nursery).

Hanya memakai pustaka standar Python. Menyediakan:
- parse_rule(rule)              : ubah aturan (dict atau string) menjadi premis + konklusi
- forward_chain(facts, kb)      : forward chaining dengan agenda loop dan deteksi konflik
- backward_chain(goal, facts, kb): backward chaining (pembuktian tujuan dengan pohon)
- explain(trace)                : ubah hasil forward/backward menjadi baris teks Indonesia

Format atom: (attr, val), ditulis di teks sebagai 'attr(val)'.
"""

import re

_ATOM_RE = re.compile(r"^\s*([A-Za-z_][\w\-]*)\s*\(\s*([^()\s]+)\s*\)\s*$")
_RULE_STR_RE = re.compile(r"^\s*(?:(R\d+)\s*[:.]\s*)?(.*)$")
_AND_RE = re.compile(r"\s+AND\s+", re.IGNORECASE)


def _parse_atom(text):
    """Ubah 'attr(val)' menjadi tuple (attr, val)."""
    if isinstance(text, tuple) and len(text) == 2:
        return (str(text[0]), str(text[1]))
    m = _ATOM_RE.match(str(text))
    if not m:
        raise ValueError(f"Atom tidak valid (harus 'attr(val)'): {text!r}")
    return (m.group(1), m.group(2))


def _split_rule_text(text):
    """Pisahkan 'IF premis THEN konklusi' (abaikan sufiks '(cakupan=N data)')."""
    text = re.sub(r"\s*\(cakupan=\d+ data\)\s*$", "", text.strip())
    m = re.match(r"^IF\s+(.+?)\s+THEN\s+(.+)$", text, flags=re.IGNORECASE)
    if not m:
        raise ValueError(f"Aturan tidak valid (harus 'IF ... THEN ...'): {text!r}")
    premises = [_parse_atom(p) for p in _AND_RE.split(m.group(1).strip())]
    conclusion = _parse_atom(m.group(2).strip())
    return premises, conclusion


def parse_rule(rule):
    """Parse aturan dari dict {'id', 'rule_text'} atau string ('R1: IF ... THEN ...').

    Mengembalikan {'id': str|None, 'premises': [(attr, val), ...], 'conclusion': (attr, val)}.
    """
    if isinstance(rule, dict):
        rule_id = rule.get("id")
        text = rule.get("rule_text", rule.get("text"))
        if text is None:
            raise ValueError(f"Dict aturan harus punya kunci 'rule_text': {rule!r}")
    elif isinstance(rule, str):
        m = _RULE_STR_RE.match(rule)
        rule_id, text = m.group(1), m.group(2)
    else:
        raise TypeError(f"Aturan harus dict atau str, bukan {type(rule).__name__}")
    premises, conclusion = _split_rule_text(text)
    return {"id": rule_id, "premises": premises, "conclusion": conclusion}


def _rule_text(parsed):
    prem = " AND ".join(f"{a}({v})" for a, v in parsed["premises"])
    concl = f"{parsed['conclusion'][0]}({parsed['conclusion'][1]})"
    return f"IF {prem} THEN {concl}"


def _parse_kb(kb):
    """Parse seluruh KB; id yang tidak ada diberi nama 'A<nomor urut>'."""
    rules = []
    for idx, raw in enumerate(kb, start=1):
        parsed = parse_rule(raw)
        if parsed["id"] is None:
            parsed["id"] = f"A{idx}"
        parsed["text"] = _rule_text(parsed)
        rules.append(parsed)
    return rules


def _normalize_facts(facts):
    """Working memory: dict attr -> set(nilai). Terima dict attr->nilai, list 'attr(val)', atau list tuple."""
    wm = {}
    if not facts:
        return wm
    if isinstance(facts, dict):
        pairs = list(facts.items())
    else:
        pairs = [_parse_atom(f) for f in facts]
    for attr, val in pairs:
        wm.setdefault(str(attr), set()).add(str(val))
    return wm


def _matches(wm, atom):
    attr, val = atom
    return val in wm.get(attr, set())


def forward_chain(facts, kb, max_iterations=10):
    """Forward chaining dengan agenda loop.

    Setiap iterasi: semua aturan yang premisnya cocok dengan working memory dan belum pernah
    menyala akan menyala bersamaan; konklusinya ditambahkan ke working memory. Satu aturan
    hanya menyala sekali. Loop berhenti bila tidak ada aturan yang bisa menyala atau bila
    jumlah iterasi mencapai max_iterations.
    """
    rules = _parse_kb(kb)
    wm = _normalize_facts(facts)
    fired_idx = set()
    iterations = []
    conclusions = []
    teks_aturan = {}
    stopped = "selesai"
    it = 0

    while True:
        agenda = [
            i
            for i, r in enumerate(rules)
            if i not in fired_idx and all(_matches(wm, p) for p in r["premises"])
        ]
        if not agenda:
            break
        if it >= max_iterations:
            stopped = "max_iterations"
            break
        it += 1

        snapshot = {a: set(v) for a, v in wm.items()}
        fired_ids = []
        new_facts = []
        for i in agenda:
            r = rules[i]
            fired_idx.add(i)
            fired_ids.append(r["id"])
            teks_aturan[r["id"]] = r["text"]
            concl = r["conclusion"]
            if concl not in conclusions:
                conclusions.append(concl)
            if not _matches(snapshot, concl) and concl not in new_facts:
                new_facts.append(concl)
        for attr, val in new_facts:
            wm.setdefault(attr, set()).add(val)
        iterations.append({"iteration": it, "fired": fired_ids, "new_facts": new_facts})

    conflicts = _detect_conflicts(rules, fired_idx, conclusions)
    if conflicts:
        status = "konflik"
    elif conclusions:
        status = "keputusan_tunggal"
    else:
        status = "tidak_ada_keputusan"

    fired_all = [rid for step in iterations for rid in step["fired"]]
    return {
        "iterations": iterations,
        "conclusions": conclusions,
        "status": status,
        "conflicts": conflicts,
        "fired": fired_all,
        "teks_aturan": teks_aturan,
        "stopped": stopped,
    }


def _detect_conflicts(rules, fired_idx, conclusions):
    """Konflik = aturan yang menyala menyimpulkan nilai berbeda untuk atribut yang sama."""
    by_attr = {}
    for concl in conclusions:
        by_attr.setdefault(concl[0], []).append(concl[1])
    conflicts = []
    for attr, values in by_attr.items():
        if len(set(values)) > 1:
            rule_ids = [rules[i]["id"] for i in sorted(fired_idx) if rules[i]["conclusion"][0] == attr]
            conflicts.append({"attribute": attr, "values": list(dict.fromkeys(values)), "rules": rule_ids})
    return conflicts


def backward_chain(goal, facts, kb):
    """Backward chaining: buktikan goal (mis. 'recommendation(recommended)') dari fakta.

    Mencari aturan yang konklusinya sama dengan goal, lalu merekursi premisnya. Daun dicocokkan
    dengan fakta. Aturan yang dicoba dicatat di 'aturan_dicoba' (urut, tanpa duplikat).
    """
    rules = _parse_kb(kb)
    wm = _normalize_facts(facts)
    goal_atom = _parse_atom(goal)
    dicoba = []
    jejak = []

    def fmt(atom):
        return f"{atom[0]}({atom[1]})"

    def prove(atom, stack):
        if _matches(wm, atom):
            jejak.append(f"{fmt(atom)} cocok dengan fakta")
            return {"goal": fmt(atom), "status": "fakta"}, True
        if atom in stack:
            jejak.append(f"{fmt(atom)} membentuk siklus, dilewati")
            return {"goal": fmt(atom), "status": "siklus"}, False
        candidates = [r for r in rules if r["conclusion"] == atom]
        if not candidates:
            if atom[0] in wm:
                jejak.append(f"{fmt(atom)} gagal: fakta {atom[0]}={sorted(wm[atom[0]])[0]}, bukan {atom[1]}")
            else:
                jejak.append(f"{fmt(atom)} gagal: atribut {atom[0]} tidak ada di fakta")
            return {"goal": fmt(atom), "status": "tidak_terbukti"}, False

        tried = []
        for r in candidates:
            if r["id"] not in dicoba:
                dicoba.append(r["id"])
            tried.append(r["id"])
            jejak.append(f"Coba {r['id']} untuk {fmt(atom)}")
            children = []
            ok = True
            for prem in r["premises"]:
                child, child_ok = prove(prem, stack | {atom})
                children.append(child)
                if not child_ok:
                    ok = False
                    jejak.append(f"{r['id']} gagal pada premis {fmt(prem)}")
                    break
            if ok:
                jejak.append(f"{r['id']} berhasil: {fmt(atom)} terbukti")
                node = {
                    "goal": fmt(atom),
                    "status": "terbukti",
                    "aturan": r["id"],
                    "teks": r["text"],
                    "anak": children,
                }
                return node, True
        node = {"goal": fmt(atom), "status": "tidak_terbukti", "aturan_dicoba": tried}
        return node, False

    pohon, terbukti = prove(goal_atom, frozenset())
    return {
        "goal": fmt(goal_atom),
        "terbukti": terbukti,
        "pohon": pohon,
        "jejak": jejak,
        "aturan_dicoba": dicoba,
    }


def explain(trace):
    """Ubah hasil forward_chain atau backward_chain menjadi daftar baris teks (Bahasa Indonesia)."""
    lines = []
    if "iterations" in trace:
        if not trace["iterations"]:
            lines.append("Tidak ada aturan yang menyala pada iterasi manapun.")
        for step in trace["iterations"]:
            if step["fired"]:
                rules_txt = ", ".join(step["fired"])
                lines.append(f"Iterasi {step['iteration']}: aturan menyala {rules_txt}")
                for rid in step["fired"]:
                    lines.append(f"    {rid}: {trace['teks_aturan'][rid]}")
            if step["new_facts"]:
                facts_txt = ", ".join(f"{a}({v})" for a, v in step["new_facts"])
                lines.append(f"    fakta baru: {facts_txt}")
            else:
                lines.append("    fakta baru: tidak ada")
        if trace.get("stopped") == "max_iterations":
            lines.append("Berhenti: batas max_iterations tercapai, masih ada aturan yang bisa menyala.")
        if trace["status"] == "keputusan_tunggal":
            vals = ", ".join(f"{a}({v})" for a, v in trace["conclusions"])
            lines.append(f"Status: keputusan_tunggal -> {vals}")
        elif trace["status"] == "konflik":
            for c in trace["conflicts"]:
                lines.append(
                    f"Status: konflik pada {c['attribute']}: nilai {', '.join(c['values'])} "
                    f"dari aturan {', '.join(c['rules'])}"
                )
        else:
            lines.append("Status: tidak_ada_keputusan (tidak ada konklusi yang menyala)")
        return lines

    if "pohon" in trace:
        hasil = "TERBUKTI" if trace["terbukti"] else "TIDAK TERBUKTI"
        lines.append(f"Tujuan {trace['goal']}: {hasil}")
        for baris in trace["jejak"]:
            lines.append(f"    {baris}")
        if trace["aturan_dicoba"]:
            lines.append(f"Aturan yang dicoba: {', '.join(trace['aturan_dicoba'])}")
        return lines

    raise ValueError("explain() membutuhkan hasil forward_chain atau backward_chain")
