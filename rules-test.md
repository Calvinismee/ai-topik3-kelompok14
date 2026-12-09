# Rancangan 6 Kasus Uji (Test Cases) Inference Engine

Jejak di bawah adalah **output asli** dari `inference_engine.py` pada 15 aturan KB terpilih (`R1`-`R15`, sama dengan blok "15 ATURAN KNOWLEDGE BASE TERPILIH" di `rules_output.txt`). Output disalin langsung dari sel demo notebook `main.ipynb` (blok lengkap ada di bagian akhir file ini).

| Kasus | Jenis | Fakta | Jejak Aturan per iterasi | Hasil |
| :-: | :--- | :--- | :--- | :--- |
| **K1** | Normal (`not_recom`) | `parents(usual)`, `has_nurs(proper)`, `form(complete)`, `children(1)`, `housing(convenient)`, `finance(convenient)`, `social(nonprob)`, **`health(not_recom)`** | **Iterasi 1:** `R1` (`IF health(not_recom) THEN recommendation(not_recom)`), fakta baru `recommendation(not_recom)` | **`recommendation(not_recom)`** *(keputusan_tunggal)* |
| **K2** | Normal bertingkat (`priority`) | `parents(great_pret)`, **`has_nurs(very_crit)`**, `form(incomplete)`, `children(2)`, **`housing(critical)`**, **`finance(inconv)`**, `social(slightly_prob)`, **`health(recommended)`** | **Iterasi 1:** `R4` (`health(recommended) AND has_nurs(very_crit)`), fakta baru `recommendation(priority)` | **`recommendation(priority)`** *(keputusan_tunggal)* |
| **K3** | Normal bertingkat (`recommended`) | `parents(usual)`, **`has_nurs(less_proper)`**, `form(complete)`, `children(1)`, `housing(convenient)`, `finance(convenient)`, `social(nonprob)`, **`health(recommended)`** | **Iterasi 1:** `R14` (`health(recommended) AND has_nurs(less_proper) AND parents(usual) AND social(nonprob) AND housing(convenient)`), fakta baru `recommendation(recommended)` | **`recommendation(recommended)`** *(keputusan_tunggal)* |
| **K4** | Uji konflik (konflik tidak terjadi) | `parents(great_pret)`, **`has_nurs(critical)`**, `form(foster)`, `children(3)`, `housing(critical)`, `finance(inconv)`, `social(problematic)`, **`health(not_recom)`** | **Iterasi 1:** hanya `R1`. `R3` dan `R4` tidak menyala karena `health` bukan `recommended` | **`recommendation(not_recom)`** *(keputusan_tunggal, tanpa konflik)* |
| **K5** | Tidak terpenuhi sebagian (`housing` tidak ada di fakta) | `parents(usual)`, `has_nurs(less_proper)`, `social(nonprob)`, **`health(recommended)`** | **Forward:** tidak ada aturan menyala.<br>**Backward** tujuan `recommendation(recommended)`: dicoba `R10`-`R15`. `R14` gagal pada `housing(convenient)` karena atribut `housing` tidak ada di fakta | **`tidak_ada_keputusan`**; backward **TIDAK TERBUKTI** |
| **K6** | Tanpa keputusan (celah nyata di 15 aturan) | **`health(recommended)`**, `has_nurs(less_proper)`, `parents(pretentious)`, `social(nonprob)`, `housing(critical)` | **Forward:** tidak ada aturan menyala.<br>**Backward** tujuan `recommendation(recommended)`: dicoba `R10`-`R15`, semuanya gagal (`R10` dan `R11` pada `has_nurs`, `R12` pada `housing`, `R13` pada `social`, `R14` dan `R15` pada `parents`) | **`tidak_ada_keputusan`**; backward **TIDAK TERBUKTI** |

## Catatan

1. **Nomor aturan versi lama tidak cocok dengan `rules_output.txt`.** Versi sebelumnya menulis nomor seperti `R4`, `R7`, `R8`, `R9`, `R12` untuk kasus yang berbeda. Nomor yang benar adalah yang tercetak engine dari daftar `R1`-`R15` di `rules_output.txt`.
2. **Fakta antara lama tidak ada di KB.** Fakta `pengasuhan_darurat`, `keluarga_rentan`, `keluarga_stabil`, dan `pengasuhan_memadai` tidak pernah muncul sebagai atribut atau konklusi di KB. Jejak di atas hanya memakai id aturan dan atribut nyata dari 8 fitur UCI Nursery.
3. **Iterasi kedua tidak pernah terjadi pada KB ini.** Atribut konklusi `recommendation` tidak dipakai sebagai premis di aturan mana pun, sehingga tidak ada aturan baru yang bisa menyala setelah iterasi pertama.
4. **Konflik tidak mungkin muncul pada KB ini.** Setiap aturan adalah satu jalur akar-ke-daun dari pohon ID3. Dua jalur berbeda berpisah pada node split dengan nilai atribut yang berbeda, sehingga keduanya tidak bisa terpenuhi bersamaan untuk satu baris data. Engine tetap mendeteksi konflik bila KB diubah. Tesnya (`tests/test_inference_engine.py`, fungsi `test_conflict_detection_on_synthetic_kb`) memakai KB sintetis dengan dua aturan yang berlawanan.
5. **Kasus `recommended` dengan `R36` tidak diuji di sini.** Fakta `health(recommended)`, `has_nurs(proper)`, `parents(usual)`, `social(nonprob)`, `housing(convenient)` menyalakan `R36` pada 43 aturan penuh, tetapi `R36` bukan bagian dari 15 aturan terpilih. Kasus ini diuji di `tests/test_inference_engine.py` terhadap 43 aturan dari `rules_output.txt`.

## Output asli (salin dari sel demo notebook)

```text
Aturan KB ter-parse: 15 aturan
  R1: premis=[('health', 'not_recom')] -> konklusi=('recommendation', 'not_recom')
  R2: premis=[('health', 'priority')] -> konklusi=('recommendation', 'priority')
=== K1 | Normal (not_recom) ===
Fakta: {'parents': 'usual', 'has_nurs': 'proper', 'form': 'complete', 'children': '1', 'housing': 'convenient', 'finance': 'convenient', 'social': 'nonprob', 'health': 'not_recom'}
  Iterasi 1: aturan menyala R1
      R1: IF health(not_recom) THEN recommendation(not_recom)
      fakta baru: recommendation(not_recom)
  Status: keputusan_tunggal -> recommendation(not_recom)

=== K2 | Normal bertingkat (priority) ===
Fakta: {'parents': 'great_pret', 'has_nurs': 'very_crit', 'form': 'incomplete', 'children': '2', 'housing': 'critical', 'finance': 'inconv', 'social': 'slightly_prob', 'health': 'recommended'}
  Iterasi 1: aturan menyala R4
      R4: IF health(recommended) AND has_nurs(very_crit) THEN recommendation(priority)
      fakta baru: recommendation(priority)
  Status: keputusan_tunggal -> recommendation(priority)

=== K3 | Normal bertingkat (recommended) ===
Fakta: {'parents': 'usual', 'has_nurs': 'less_proper', 'form': 'complete', 'children': '1', 'housing': 'convenient', 'finance': 'convenient', 'social': 'nonprob', 'health': 'recommended'}
  Iterasi 1: aturan menyala R14
      R14: IF health(recommended) AND has_nurs(less_proper) AND parents(usual) AND social(nonprob) AND housing(convenient) THEN recommendation(recommended)
      fakta baru: recommendation(recommended)
  Status: keputusan_tunggal -> recommendation(recommended)

=== K4 | Uji konflik (health not_recom + has_nurs critical; konflik tidak terjadi) ===
Fakta: {'parents': 'great_pret', 'has_nurs': 'critical', 'form': 'foster', 'children': '3', 'housing': 'critical', 'finance': 'inconv', 'social': 'problematic', 'health': 'not_recom'}
  Iterasi 1: aturan menyala R1
      R1: IF health(not_recom) THEN recommendation(not_recom)
      fakta baru: recommendation(not_recom)
  Status: keputusan_tunggal -> recommendation(not_recom)

=== K5 | Tidak terpenuhi sebagian (atribut housing tidak ada di fakta) ===
Fakta: {'parents': 'usual', 'has_nurs': 'less_proper', 'social': 'nonprob', 'health': 'recommended'}
  Tidak ada aturan yang menyala pada iterasi manapun.
  Status: tidak_ada_keputusan (tidak ada konklusi yang menyala)

=== K6 | Tanpa keputusan (celah nyata di 15 aturan) ===
Fakta: {'health': 'recommended', 'has_nurs': 'less_proper', 'parents': 'pretentious', 'social': 'nonprob', 'housing': 'critical'}
  Tidak ada aturan yang menyala pada iterasi manapun.
  Status: tidak_ada_keputusan (tidak ada konklusi yang menyala)

=== Backward K5 | tujuan recommendation(recommended) ===
  Tujuan recommendation(recommended): TIDAK TERBUKTI
      Coba R10 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(improper) gagal: fakta has_nurs=less_proper, bukan improper
      R10 gagal pada premis has_nurs(improper)
      Coba R11 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(improper) gagal: fakta has_nurs=less_proper, bukan improper
      R11 gagal pada premis has_nurs(improper)
      Coba R12 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(pretentious) gagal: fakta parents=usual, bukan pretentious
      R12 gagal pada premis parents(pretentious)
      Coba R13 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(pretentious) gagal: fakta parents=usual, bukan pretentious
      R13 gagal pada premis parents(pretentious)
      Coba R14 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(usual) cocok dengan fakta
      social(nonprob) cocok dengan fakta
      housing(convenient) gagal: atribut housing tidak ada di fakta
      R14 gagal pada premis housing(convenient)
      Coba R15 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(usual) cocok dengan fakta
      social(slightly_prob) gagal: fakta social=nonprob, bukan slightly_prob
      R15 gagal pada premis social(slightly_prob)
  Aturan yang dicoba: R10, R11, R12, R13, R14, R15

=== Backward K6 | tujuan recommendation(recommended) ===
  Tujuan recommendation(recommended): TIDAK TERBUKTI
      Coba R10 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(improper) gagal: fakta has_nurs=less_proper, bukan improper
      R10 gagal pada premis has_nurs(improper)
      Coba R11 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(improper) gagal: fakta has_nurs=less_proper, bukan improper
      R11 gagal pada premis has_nurs(improper)
      Coba R12 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(pretentious) cocok dengan fakta
      social(nonprob) cocok dengan fakta
      housing(convenient) gagal: fakta housing=critical, bukan convenient
      R12 gagal pada premis housing(convenient)
      Coba R13 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(pretentious) cocok dengan fakta
      social(slightly_prob) gagal: fakta social=nonprob, bukan slightly_prob
      R13 gagal pada premis social(slightly_prob)
      Coba R14 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(usual) gagal: fakta parents=pretentious, bukan usual
      R14 gagal pada premis parents(usual)
      Coba R15 untuk recommendation(recommended)
      health(recommended) cocok dengan fakta
      has_nurs(less_proper) cocok dengan fakta
      parents(usual) gagal: fakta parents=pretentious, bukan usual
      R15 gagal pada premis parents(usual)
  Aturan yang dicoba: R10, R11, R12, R13, R14, R15
```
