"""
Bagian Anggota A — Knowledge Base (12 Aturan) & 6 Kasus Uji (Versi 3 Kategori)
Diselaraskan dengan Laporan.pdf Kelompok 14:
- Kategori output: priority, recommended, not_recom
- Format fakta: atribut(nilai), contoh: health(recommended), has_nurs(critical)
"""

RECOMMENDATION_CLASSES = {
    "rekomendasi(priority)": "Prioritas penerimaan karena urgensi pengasuhan, kondisi sosial, atau kerentanan keluarga.",
    "rekomendasi(recommended)": "Direkomendasikan pada jalur reguler karena memenuhi syarat kelayakan dasar.",
    "rekomendasi(not_recom)": "Tidak direkomendasikan karena tidak memenuhi syarat kesehatan dasar.",
}

KNOWLEDGE_BASE_RULES = [
    # Level 1: Fakta Input -> Fakta Antara
    {
        "id": "R1",
        "level": 1,
        "premises": ["has_nurs(very_crit)"],
        "conclusion": "pengasuhan_darurat",
        "rule_text": "IF has_nurs(very_crit) THEN pengasuhan_darurat",
    },
    {
        "id": "R2",
        "level": 1,
        "premises": ["has_nurs(critical)"],
        "conclusion": "pengasuhan_darurat",
        "rule_text": "IF has_nurs(critical) THEN pengasuhan_darurat",
    },
    {
        "id": "R3",
        "level": 1,
        "premises": ["has_nurs(improper)"],
        "conclusion": "pengasuhan_kurang",
        "rule_text": "IF has_nurs(improper) THEN pengasuhan_kurang",
    },
    {
        "id": "R4",
        "level": 1,
        "premises": ["has_nurs(proper)", "parents(usual)"],
        "conclusion": "pengasuhan_memadai",
        "rule_text": "IF has_nurs(proper) AND parents(usual) THEN pengasuhan_memadai",
    },
    {
        "id": "R5",
        "level": 1,
        "premises": ["finance(inconv)", "housing(critical)"],
        "conclusion": "keluarga_rentan",
        "rule_text": "IF finance(inconv) AND housing(critical) THEN keluarga_rentan",
    },
    {
        "id": "R6",
        "level": 1,
        "premises": ["form(incomplete)", "children(more)"],
        "conclusion": "keluarga_rentan",
        "rule_text": "IF form(incomplete) AND children(more) THEN keluarga_rentan",
    },
    {
        "id": "R7",
        "level": 1,
        "premises": ["form(complete)", "finance(convenient)", "housing(convenient)"],
        "conclusion": "keluarga_stabil",
        "rule_text": "IF form(complete) AND finance(convenient) AND housing(convenient) THEN keluarga_stabil",
    },
    # Level 2: Fakta Antara + Input -> Keputusan Akhir (3 Kategori)
    {
        "id": "R8",
        "level": 2,
        "premises": ["health(not_recom)"],
        "conclusion": "rekomendasi(not_recom)",
        "rule_text": "IF health(not_recom) THEN rekomendasi(not_recom)",
    },
    {
        "id": "R9",
        "level": 2,
        "premises": ["pengasuhan_darurat", "keluarga_rentan", "health(priority)"],
        "conclusion": "rekomendasi(priority)",
        "rule_text": "IF pengasuhan_darurat AND keluarga_rentan AND health(priority) THEN rekomendasi(priority)",
    },
    {
        "id": "R10",
        "level": 2,
        "premises": ["pengasuhan_darurat", "social(problematic)"],
        "conclusion": "rekomendasi(priority)",
        "rule_text": "IF pengasuhan_darurat AND social(problematic) THEN rekomendasi(priority)",
    },
    {
        "id": "R11",
        "level": 2,
        "premises": ["pengasuhan_kurang", "keluarga_rentan", "health(priority)"],
        "conclusion": "rekomendasi(priority)",
        "rule_text": "IF pengasuhan_kurang AND keluarga_rentan AND health(priority) THEN rekomendasi(priority)",
    },
    {
        "id": "R12",
        "level": 2,
        "premises": ["pengasuhan_memadai", "keluarga_stabil", "health(recommended)"],
        "conclusion": "rekomendasi(recommended)",
        "rule_text": "IF pengasuhan_memadai AND keluarga_stabil AND health(recommended) THEN rekomendasi(recommended)",
    },
]


def attributes_to_facts(attr_dict):
    """Mengubah dictionary atribut UCI Nursery menjadi list fakta format atribut(nilai)."""
    return [f"{k}({v})" for k, v in attr_dict.items()]


EXPERIMENT_TEST_CASES = [
    {
        "case_id": "Kasus_1",
        "category": "Normal (not_recom)",
        "attributes": {
            "parents": "usual",
            "has_nurs": "proper",
            "form": "complete",
            "children": "1",
            "housing": "convenient",
            "finance": "convenient",
            "social": "nonprob",
            "health": "not_recom",
        },
        "expected_fired_rules": ["R4", "R7", "R8"],
        "expected_decisions": ["rekomendasi(not_recom)"],
        "expected_status": "KEPUTUSAN_TUNGGAL",
    },
    {
        "case_id": "Kasus_2",
        "category": "Normal Bertingkat (priority)",
        "attributes": {
            "parents": "great_pret",
            "has_nurs": "very_crit",
            "form": "incomplete",
            "children": "2",
            "housing": "critical",
            "finance": "inconv",
            "social": "slightly_prob",
            "health": "priority",
        },
        "expected_fired_rules": ["R1", "R5", "R9"],
        "expected_decisions": ["rekomendasi(priority)"],
        "expected_status": "KEPUTUSAN_TUNGGAL",
    },
    {
        "case_id": "Kasus_3",
        "category": "Normal Bertingkat (recommended)",
        "attributes": {
            "parents": "usual",
            "has_nurs": "proper",
            "form": "complete",
            "children": "1",
            "housing": "convenient",
            "finance": "convenient",
            "social": "nonprob",
            "health": "recommended",
        },
        "expected_fired_rules": ["R4", "R7", "R12"],
        "expected_decisions": ["rekomendasi(recommended)"],
        "expected_status": "KEPUTUSAN_TUNGGAL",
    },
    {
        "case_id": "Kasus_4",
        "category": "Uji Khusus - Konflik Aturan",
        "attributes": {
            "parents": "great_pret",
            "has_nurs": "critical",
            "form": "foster",
            "children": "3",
            "housing": "critical",
            "finance": "inconv",
            "social": "problematic",
            "health": "not_recom",
        },
        "expected_fired_rules": ["R2", "R5", "R8", "R10"],
        "expected_decisions": ["rekomendasi(not_recom)", "rekomendasi(priority)"],
        "expected_status": "KONFLIK_ATURAN",
    },
    {
        "case_id": "Kasus_5",
        "category": "Uji Khusus - Tidak Terpenuhi Sebagian",
        "attributes": {
            "parents": "usual",
            "has_nurs": "proper",
            "form": "incomplete",
            "children": "1",
            "housing": "less_conv",
            "finance": "inconv",
            "social": "nonprob",
            "health": "recommended",
        },
        "expected_fired_rules": ["R4"],
        "expected_decisions": [],
        "expected_status": "TIDAK_ADA_KEPUTUSAN",
    },
    {
        "case_id": "Kasus_6",
        "category": "Uji Khusus - Tanpa Keputusan (Zero Rules Fired)",
        "attributes": {
            "parents": "pretentious",
            "has_nurs": "less_proper",
            "form": "completed",
            "children": "2",
            "housing": "less_conv",
            "finance": "inconv",
            "social": "slightly_prob",
            "health": "recommended",
        },
        "expected_fired_rules": [],
        "expected_decisions": [],
        "expected_status": "TIDAK_ADA_KEPUTUSAN",
    },
]
