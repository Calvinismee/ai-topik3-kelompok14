"""
Langkah 1: Muat Dataset UCI Nursery & Petakan 5 Kelas Asli -> 3 Kategori.
"""

import os
import zipfile
import pandas as pd

FEATURES = ["parents", "has_nurs", "form", "children", "housing", "finance", "social", "health"]
COLS = FEATURES + ["class"]

CLASS_MAP = {
    "not_recom": "not_recom",
    "priority": "priority",
    "spec_prior": "priority",
    "recommend": "recommended",
    "very_recom": "recommended",
}


def load_nursery_dataset():
    """Memuat 12.960 data UCI Nursery dari nursery.zip / nursery.data / ucimlrepo."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    zip_path = os.path.join(base_dir, "nursery.zip")
    data_file = os.path.join(base_dir, "nursery.data")

    df = None
    if os.path.exists(zip_path):
        with zipfile.ZipFile(zip_path, "r") as z:
            with z.open("nursery.data") as f:
                df = pd.read_csv(f, names=COLS)
    elif os.path.exists(data_file):
        df = pd.read_csv(data_file, names=COLS)
    else:
        from ucimlrepo import fetch_ucirepo

        nursery = fetch_ucirepo(id=76)
        df = pd.concat([nursery.data.features, nursery.data.targets], axis=1)
        df.columns = COLS

    df = df.dropna().reset_index(drop=True)
    df["target"] = df["class"].map(CLASS_MAP)
    return df
