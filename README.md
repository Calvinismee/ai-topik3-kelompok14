## Setup
1. Setup all dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirement.txt
```

## Inference Engine

Bagian **Inference Engine (Forward & Backward Chaining)** di `main.ipynb` mendefinisikan parser, forward chaining, deteksi konflik, backward chaining, dan penjelasan hasil. Sel demo memakai `KNOWLEDGE_BASE_RULES` hasil ekstraksi pohon keputusan. Sel self-check menjalankan 14 kasus dengan `assert`.

Jalankan notebook dari awal untuk memuat dataset UCI, mengekstrak aturan, dan menjalankan demo serta self-check.

```bash
jupyter nbconvert --to notebook --execute --inplace main.ipynb
```

Contoh pemanggilan dari sel notebook setelah definisi fungsi dijalankan.

```python
kb = [
    "R1: IF health(not_recom) THEN recommendation(not_recom)",
    "R3: IF health(recommended) AND has_nurs(critical) THEN recommendation(priority)",
]
facts = {"health": "recommended", "has_nurs": "critical"}

trace = forward_chain(facts, kb)
print(trace["status"], trace["conclusions"])   # keputusan_tunggal [('recommendation', 'priority')]
print("\n".join(explain(trace)))

proof = backward_chain("recommendation(priority)", facts, kb)
print(proof["terbukti"])                        # True
```

- `forward_chain(facts, kb, max_iterations=10)`: agenda loop, satu aturan menyala sekali, status `keputusan_tunggal`, `konflik`, atau `tidak_ada_keputusan`.
- `backward_chain(goal, facts, kb)`: bukti dari tujuan ke fakta, plus daftar aturan yang dicoba.
- `explain(trace)`: jejak per iterasi dalam teks Indonesia untuk laporan dan demo.

## System Architecture

```mermaid
flowchart LR
    A["Data Preprocess & EDA"] --> B["Training & Evaluation ID3"]
    B --> C["Knowledge Base (IF-THEN)"]
    C --> D["Inference Engine"]
    F["Query"] --> D
    D --> E["Recommendation Output"]
```

### Data Preprocess & EDA
- Fetch the UCI Nursery dataset (`id=76`, 12,960 rows) via `ucimlrepo`.
- Validate data integrity (shape, dtypes, missing values, duplicates, unique values, and `CLASS_MAP` coverage) and clean the dataset.
- Map the 5 original classes (`not_recom`, `priority`, `spec_prior`, `recommend`, `very_recom`) into 3 target categories (`not_recom`, `priority`, `recommended`).
- Analyze target class distribution (class imbalance), feature cardinality (`nunique`), feature–target crosstabs, and initial Information Gain with `matplotlib` plots.
- Perform an 80:20 stratified train–test split to preserve minority-class (`recommended`) proportions.

### Training & Evaluation ID3
- Build a multi-way ID3 Decision Tree recursively using Entropy and Information Gain, then simplify redundant subtrees.
- Compare `max_depth` values (1 to 8) across train/test accuracy, Macro F1, minority-class (`recommended`) F1, and leaf count.
- Evaluate `max_depth=5` on the test set using accuracy, per-class precision/recall/F1-score, and a confusion matrix heatmap.
- Retrain the final simplified ID3 tree (`max_depth=5`) on 100% of the cleaned dataset for rule extraction.

### Knowledge Base (IF-THEN)
- Traverse all Root-to-Leaf paths of the simplified final tree to extract clean `IF-THEN` rules (`all_kb`).
- Select 15 representative rules (`1 not_recom`, `8 priority`, `6 recommended`) ranked by sample coverage (`selected_kb`).
- Export the tree structure and extracted rules to `decision_tree_output.txt` and `rules_output.txt`.

### Inference Engine & Query
- Receive user input facts (`Query`) representing family and child attributes.
- Match input facts against the `IF-THEN` Knowledge Base using rule-based reasoning (Forward / Backward Chaining).

### Recommendation Output
- Return the final nursery admission decision (`not_recom`, `priority`, or `recommended`) derived from the inference process.

## Dataset

[UCI Nursery Dataset](https://archive.ics.uci.edu/dataset/76/nursery) (`id=76`, 12,960 instances, no missing values) — derived from a hierarchical decision model used to rank applications for nursery schools.

### Variables Table

| Variable Name | Role | Type | Description | Units | Missing Values |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `parents` | Feature | Categorical | Parents' occupation (`usual`, `pretentious`, `great_pret`) | - | no |
| `has_nurs` | Feature | Categorical | Child's nursery status (`proper`, `less_proper`, `improper`, `critical`, `very_crit`) | - | no |
| `form` | Feature | Categorical | Form of the family (`complete`, `completed`, `incomplete`, `foster`) | - | no |
| `children` | Feature | Categorical | Number of children (`1`, `2`, `3`, `more`) | - | no |
| `housing` | Feature | Categorical | Housing conditions (`convenient`, `less_conv`, `critical`) | - | no |
| `finance` | Feature | Categorical | Financial standing of the family (`convenient`, `inconv`) | - | no |
| `social` | Feature | Categorical | Social conditions (`nonprob`, `slightly_prob`, `problematic`) | - | no |
| `health` | Feature | Categorical | Health conditions (`recommended`, `priority`, `not_recom`) | - | no |
| `class` | Target | Categorical | Nursery school application evaluation (`not_recom`, `recommend`, `very_recom`, `priority`, `spec_prior`) | - | no |

### Target Classes (`class`)

- `not_recom`: Not recommended for admission
- `recommend`: Recommended for admission
- `very_recom`: Very recommended for admission
- `priority`: Priority admission
- `spec_prior`: Special priority admission