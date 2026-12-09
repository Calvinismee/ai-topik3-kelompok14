"""
Langkah 2: Algoritma Decision Tree ID3 (Entropy, Information Gain, & Penyederhanaan).
"""

from collections import Counter
import numpy as np


def entropy(y):
    """Menghitung Entropy(S) = -sum(p * log2(p))."""
    total = len(y)
    if total == 0:
        return 0.0
    counts = Counter(y)
    return -sum((c / total) * np.log2(c / total) for c in counts.values() if c > 0)


def information_gain(data, attr, target_col="target"):
    """Menghitung Information Gain = Entropy(parent) - weighted_avg(Entropy(children))."""
    parent_entropy = entropy(data[target_col])
    total = len(data)
    weighted_child_entropy = sum(
        (len(subset) / total) * entropy(subset[target_col])
        for _, subset in data.groupby(attr, observed=True)
    )
    return parent_entropy - weighted_child_entropy


def build_id3_tree(data, available_attrs, max_depth=5, depth=0):
    """Membangun Decision Tree ID3 multi-arah secara rekursif."""
    counts = Counter(data["target"])
    majority_class = counts.most_common(1)[0][0]

    if len(counts) == 1 or not available_attrs or depth == max_depth:
        return {"leaf": majority_class, "samples": len(data)}

    gains = {attr: information_gain(data, attr) for attr in available_attrs}
    best_attr = max(gains, key=gains.get)

    tree = {
        "attribute": best_attr,
        "gain": round(float(gains[best_attr]), 4),
        "branches": {},
    }
    remaining_attrs = [a for a in available_attrs if a != best_attr]

    for val, subset in data.groupby(best_attr, observed=True):
        tree["branches"][val] = build_id3_tree(subset, remaining_attrs, max_depth, depth + 1)

    return tree


def simplify_tree(node):
    """Menggabungkan cabang daun yang kelasnya sama agar aturan tidak redundan."""
    if "leaf" in node:
        return node

    simplified_branches = {val: simplify_tree(child) for val, child in node["branches"].items()}
    all_leaves = all("leaf" in child for child in simplified_branches.values())

    if all_leaves and len({child["leaf"] for child in simplified_branches.values()}) == 1:
        total_samples = sum(child["samples"] for child in simplified_branches.values())
        only_class = next(iter(simplified_branches.values()))["leaf"]
        return {"leaf": only_class, "samples": total_samples}

    return {
        "attribute": node["attribute"],
        "gain": node["gain"],
        "branches": simplified_branches,
    }


def predict_one(tree, row):
    """Memprediksi 1 baris data menggunakan Decision Tree."""
    node = tree
    while "leaf" not in node:
        attr = node["attribute"]
        val = row[attr]
        if val not in node["branches"]:
            return None
        node = node["branches"][val]
    return node["leaf"]


def format_tree_lines(node, indent="", lines=None):
    """Menyusun struktur Decision Tree menjadi daftar baris teks."""
    if lines is None:
        lines = []
    if "leaf" in node:
        lines.append(f"{indent}-> recommendation({node['leaf']}) [n={node['samples']}]")
        return lines
    lines.append(f"{indent}[Split: {node['attribute']} | IG={node['gain']}]")
    for val, child in node["branches"].items():
        lines.append(f"{indent}  |-- {node['attribute']} == {val}:")
        format_tree_lines(child, indent + "  |   ", lines)
    return lines


def print_tree(node):
    """Menampilkan struktur Decision Tree secara ringkas di terminal."""
    print("\n".join(format_tree_lines(node)))


def save_tree_to_txt(df, clean_tree, acc, output_path="decision_tree_output.txt"):
    """Menyimpan ringkasan dataset, struktur Decision Tree ID3, dan akurasi ke file .txt."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"Total data dimuat : {len(df)} baris\n")
        f.write("Distribusi 3 kelas target:\n")
        f.write(df["target"].value_counts().to_string() + "\n\n")
        f.write("=== STRUKTUR DECISION TREE ID3 (SETELAH PENYEDERHANAAN) ===\n")
        f.write("\n".join(format_tree_lines(clean_tree)) + "\n\n")
        f.write(f"Akurasi Decision Tree (max_depth=5) pada dataset: {acc:.2f}%\n")
