## Setup
1. Setup all dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirement.txt
```

## System Architecture

```mermaid
flowchart LR
    A["Data Preprocess & EDA"] --> B["Training & Evaluation ID3"]
    B --> C["Knowledge Base (IF-THEN)"]
    C --> D["Inference Engine"]
    F["Query"] --> D
    D --> E["Recommendation Output"]
```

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