# Bagian Anggota A — Daftar 12 Aturan & 6 Kasus Uji (Versi 3 Kategori)
**Diselaraskan dengan `Laporan.pdf` Kelompok 14 (Kategori Output: `priority`, `recommended`, `not_recom`)**

---

## 1. Kesepakatan Notasi & Kategori Output
Mengacu pada `Laporan.pdf` Bagian 1.1 dan Bagian 2:
* **Format Fakta Input:** `atribut(nilai)` — contoh: `health(recommended)`, `has_nurs(critical)`, `parents(usual)`.
* **Format Aturan:** `IF <premis_1> AND <premis_2> ... THEN <konklusi>` (Horn Clause / Definite Clause).
* **3 Kategori Keputusan Akhir:**
  1. `rekomendasi(priority)` — Anak didahulukan karena urgensi pengasuhan, kondisi sosial, atau kerentanan keluarga.
  2. `rekomendasi(recommended)` — Anak memenuhi syarat kelayakan dasar untuk jalur reguler.
  3. `rekomendasi(not_recom)` — Anak tidak memenuhi syarat kesehatan dasar.

---

## 2. Daftar 12 Aturan `IF–THEN` (Multi-Step Chaining)

### Level 1: Aturan Fakta Input $\rightarrow$ Fakta Antara (*Intermediate Facts*)
| ID | Aturan (`IF ... THEN ...`) | Penjelasan Singkat |
| :-: | :--- | :--- |
| **R1** | `IF has_nurs(very_crit) THEN pengasuhan_darurat` | Pengasuhan sangat kritis $\rightarrow$ status pengasuhan darurat. |
| **R2** | `IF has_nurs(critical) THEN pengasuhan_darurat` | Pengasuhan kritis $\rightarrow$ status pengasuhan darurat. |
| **R3** | `IF has_nurs(improper) THEN pengasuhan_kurang` | Pengasuhan tidak tepat $\rightarrow$ status pengasuhan kurang. |
| **R4** | `IF has_nurs(proper) AND parents(usual) THEN pengasuhan_memadai` | Pengasuhan layak & orang tua normal $\rightarrow$ pengasuhan memadai. |
| **R5** | `IF finance(inconv) AND housing(critical) THEN keluarga_rentan` | Finansial sulit & hunian kritis $\rightarrow$ keluarga rentan. |
| **R6** | `IF form(incomplete) AND children(more) THEN keluarga_rentan` | Keluarga tidak lengkap & anak banyak $\rightarrow$ keluarga rentan. |
| **R7** | `IF form(complete) AND finance(convenient) AND housing(convenient) THEN keluarga_stabil` | Keluarga lengkap, finansial & hunian baik $\rightarrow$ keluarga stabil. |

### Level 2: Aturan Fakta Antara + Input $\rightarrow$ Keputusan Akhir
| ID | Aturan (`IF ... THEN ...`) | Penjelasan Singkat |
| :-: | :--- | :--- |
| **R8** | `IF health(not_recom) THEN rekomendasi(not_recom)` | Kesehatan tidak memenuhi syarat $\rightarrow$ `not_recom`. |
| **R9** | `IF pengasuhan_darurat AND keluarga_rentan AND health(priority) THEN rekomendasi(priority)` | Pengasuhan darurat, keluarga rentan, kesehatan prioritas $\rightarrow$ `priority`. |
| **R10** | `IF pengasuhan_darurat AND social(problematic) THEN rekomendasi(priority)` | Pengasuhan darurat & kondisi sosial bermasalah $\rightarrow$ `priority`. |
| **R11** | `IF pengasuhan_kurang AND keluarga_rentan AND health(priority) THEN rekomendasi(priority)` | Pengasuhan kurang, keluarga rentan, kesehatan prioritas $\rightarrow$ `priority`. |
| **R12** | `IF pengasuhan_memadai AND keluarga_stabil AND health(recommended) THEN rekomendasi(recommended)` | Pengasuhan memadai, keluarga stabil, kesehatan baik $\rightarrow$ `recommended`. |

> **Catatan Desain Konflik:** Aturan **R10** sengaja tidak memeriksa atribut `health`, sedangkan **R8** langsung memutuskan `not_recom` jika `health(not_recom)`. Hal ini disiapkan untuk menguji kemampuan sistem mendeteksi **konflik aturan** pada Kasus Uji 4.

---

## 3. Rancangan 6 Kasus Uji (*Test Cases*)

| Kasus | Jenis Pengujian | Fakta Input (8 Atribut UCI Nursery) | Jejak Aturan yang Menyala (*Expected Trace*) | Hasil Akhir yang Diharapkan |
| :-: | :--- | :--- | :--- | :--- |
| **Kasus 1** | Normal (`not_recom`) | `parents(usual)`, `has_nurs(proper)`, `form(complete)`, `children(1)`, `housing(convenient)`, `finance(convenient)`, `social(nonprob)`, **`health(not_recom)`** | **Iterasi 1:** `R4`, `R7`, `R8` | **`rekomendasi(not_recom)`** *(Keputusan Tunggal)* |
| **Kasus 2** | Normal Bertingkat (`priority`) | `parents(great_pret)`, **`has_nurs(very_crit)`**, `form(incomplete)`, `children(2)`, **`housing(critical)`**, **`finance(inconv)`**, `social(slightly_prob)`, **`health(priority)`** | **Iterasi 1:** `R1` (`pengasuhan_darurat`), `R5` (`keluarga_rentan`)<br>**Iterasi 2:** `R9` (`rekomendasi(priority)`) | **`rekomendasi(priority)`** *(Keputusan Tunggal)* |
| **Kasus 3** | Normal Bertingkat (`recommended`) | **`parents(usual)`**, **`has_nurs(proper)`**, **`form(complete)`**, `children(1)`, **`housing(convenient)`**, **`finance(convenient)`**, `social(nonprob)`, **`health(recommended)`** | **Iterasi 1:** `R4` (`pengasuhan_memadai`), `R7` (`keluarga_stabil`)<br>**Iterasi 2:** `R12` (`rekomendasi(recommended)`) | **`rekomendasi(recommended)`** *(Keputusan Tunggal)* |
| **Kasus 4** | **Uji Konflik Aturan** | `parents(great_pret)`, **`has_nurs(critical)`**, `form(foster)`, `children(3)`, `housing(critical)`, `finance(inconv)`, **`social(problematic)`**, **`health(not_recom)`** | **Iterasi 1:** `R2` (`pengasuhan_darurat`), `R5` (`keluarga_rentan`), **`R8` (`not_recom`)**<br>**Iterasi 2:** **`R10` (`priority`)** | **`KONFLIK ATURAN`** (`not_recom` vs `priority`) |
| **Kasus 5** | **Uji Tidak Terpenuhi Sebagian** | `parents(usual)`, **`has_nurs(proper)`**, `form(incomplete)`, `children(1)`, `housing(less_conv)`, `finance(inconv)`, `social(nonprob)`, `health(recommended)` | **Iterasi 1:** `R4` (`pengasuhan_memadai`)<br>**Iterasi 2:** Berhenti (`keluarga_stabil` tidak terpenuhi untuk `R12`) | **`TIDAK ADA KEPUTUSAN`** *(Berhenti di Fakta Antara)* |
| **Kasus 6** | **Uji Tanpa Keputusan Sama Sekali** | `parents(pretentious)`, `has_nurs(less_proper)`, `form(completed)`, `children(2)`, `housing(less_conv)`, `finance(inconv)`, `social(slightly_prob)`, `health(recommended)` | **Iterasi 1:** Tidak ada aturan yang premisnya terpenuhi (`0` aturan aktif) | **`TIDAK ADA KEPUTUSAN`** *(Zero Rules Fired)* |
