"""
File Utama Tugas Decision Tree (ID3) -> Ekstraksi Aturan Knowledge Base (Topik 3).
Memanggil 3 modul terpisah agar alur kode bersih dan mudah diperiksa:
1. dt_dataset.py : Muat & petakan UCI Nursery (5 kelas -> 3 kategori)
2. dt_id3.py     : Latih model Decision Tree ID3 & sederhanakan cabang redundan
3. dt_rules.py   : Ekstrak jalur Root->Leaf & rapikan menjadi 12 aturan R1..R12
"""

from dt_dataset import FEATURES, load_nursery_dataset
from dt_id3 import build_id3_tree, predict_one, print_tree, save_tree_to_txt, simplify_tree
from dt_rules import (
    format_knowledge_base,
    save_rules_to_txt,
    select_representative_rules,
    tree_to_rules,
)


if __name__ == "__main__":
    import os

    # 1. Muat & petakan dataset
    df = load_nursery_dataset()
    print(f"Total data dimuat : {len(df)} baris")
    print("Distribusi 3 kelas target:")
    print(df["target"].value_counts().to_string())

    # 2. Latih model Decision Tree ID3 (max_depth=5) & sederhanakan cabang redundan
    raw_tree = build_id3_tree(df, FEATURES, max_depth=5)
    clean_tree = simplify_tree(raw_tree)

    print("\n=== STRUKTUR DECISION TREE ID3 (SETELAH PENYEDERHANAAN) ===")
    print_tree(clean_tree)

    preds = df.apply(lambda r: predict_one(clean_tree, r), axis=1)
    acc = (preds == df["target"]).mean() * 100
    print(f"\nAkurasi Decision Tree (max_depth=5) pada dataset: {acc:.2f}%")

    # 3 & 4. Ekstrak jalur pohon & rapikan menjadi 12 aturan Knowledge Base
    extracted = tree_to_rules(clean_tree)
    print(f"\nTotal aturan bersih hasil ekstraksi pohon: {len(extracted)} aturan")

    all_kb = format_knowledge_base(extracted)
    selected = select_representative_rules(extracted)
    KNOWLEDGE_BASE_RULES = format_knowledge_base(selected)

    print(f"\n=== TABEL ATURAN KNOWLEDGE BASE TERPILIH ({len(KNOWLEDGE_BASE_RULES)} ATURAN) ===")
    for r in KNOWLEDGE_BASE_RULES:
        print(f"{r['id']:<4} | {r['rule_text']}  (cakupan={r['samples']} data)")

    # 5. Simpan output pohon dan aturan ke file .txt
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_tree_txt = os.path.join(base_dir, "decision_tree_output.txt")
    out_rules_txt = os.path.join(base_dir, "rules_output.txt")

    save_tree_to_txt(df, clean_tree, acc, out_tree_txt)
    save_rules_to_txt(all_kb, KNOWLEDGE_BASE_RULES, acc, out_rules_txt)
    print(f"\nOutput pohon disimpan ke : {out_tree_txt}")
    print(f"Output aturan disimpan ke: {out_rules_txt}")
