"""
Langkah 3 & 4: Ekstraksi Jalur Pohon Menjadi Aturan IF-THEN & Perapian Knowledge Base.
"""


def tree_to_rules(node, conditions=None):
    """Menelusuri setiap jalur Root -> Leaf menjadi daftar aturan (premises, conclusion, samples)."""
    if conditions is None:
        conditions = []
    if "leaf" in node:
        return [(conditions, f"recommendation({node['leaf']})", node["samples"])]

    rules = []
    for val, child_node in node["branches"].items():
        rules.extend(tree_to_rules(child_node, conditions + [f"{node['attribute']}({val})"]))
    return rules


def select_representative_rules(extracted_rules):
    """Memilih 12 aturan representatif (1 not_recom, 7 priority, 4 recommended)."""
    by_class = {
        "recommendation(not_recom)": [],
        "recommendation(priority)": [],
        "recommendation(recommended)": [],
    }
    for item in extracted_rules:
        by_class[item[1]].append(item)

    selected = []
    selected.extend(sorted(by_class["recommendation(not_recom)"], key=lambda x: -x[2])[:1])
    selected.extend(sorted(by_class["recommendation(priority)"], key=lambda x: -x[2])[:7])
    selected.extend(sorted(by_class["recommendation(recommended)"], key=lambda x: -x[2])[:4])
    return selected


def format_knowledge_base(selected_rules):
    """Mengubah daftar aturan terpilih menjadi struktur list dictionary (R1, R2, ...)."""
    kb_rules = []
    for idx, (conds, conclusion, samples) in enumerate(selected_rules, 1):
        kb_rules.append(
            {
                "id": f"R{idx}",
                "premises": conds,
                "conclusion": conclusion,
                "samples": samples,
                "rule_text": f"IF {' AND '.join(conds)} THEN {conclusion}",
            }
        )
    return kb_rules


def get_knowledge_base(max_depth=5):
    """
    Fungsi siap panggil untuk Ilham & Calvin:
    Mengembalikan (all_kb, selected_kb) dalam format list dictionary yang seragam.
    """
    from dt_dataset import FEATURES, load_nursery_dataset
    from dt_id3 import build_id3_tree, simplify_tree

    df = load_nursery_dataset()
    clean_tree = simplify_tree(build_id3_tree(df, FEATURES, max_depth=max_depth))
    raw_rules = tree_to_rules(clean_tree)

    all_kb = format_knowledge_base(raw_rules)
    selected_kb = format_knowledge_base(select_representative_rules(raw_rules))
    return all_kb, selected_kb


def save_rules_to_txt(all_kb, selected_kb, acc, output_path="rules_output.txt"):
    """Menyimpan hasil aturan Decision Tree ke file .txt agar mudah dibaca tim."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Akurasi Decision Tree ID3 (max_depth=5): {acc:.2f}%\n")
        f.write(f"Total aturan bersih hasil pohon: {len(all_kb)} aturan\n\n")

        f.write(f"=== 12 ATURAN KNOWLEDGE BASE TERPILIH (R1-R{len(selected_kb)}) ===\n")
        for r in selected_kb:
            f.write(f"{r['id']}: {r['rule_text']} (cakupan={r['samples']} data)\n")

        f.write(f"\n=== SELURUH {len(all_kb)} ATURAN BERSIH HASIL POHON ===\n")
        for r in all_kb:
            f.write(f"{r['id']}: {r['rule_text']} (cakupan={r['samples']} data)\n")
