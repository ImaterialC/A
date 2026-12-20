# Diagnosis Insiden Agent Worker & Plan Hardening M-OPS-01 (Rev 3 — Audit M-SKILL-01, Regresi & Reset Ekstraksi)

- **Tanggal:** 2026-12-20
- **Revisi:** Rev 3 (audit menyeluruh keselarasan dengan M-SKILL-01 Slice 0, cek regresi & *false positive* pra-implementasi, disiplin anti-overengineering/zero-bloat, serta antrian chores higienis & reset ekstraksi pasca-coding)
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`, `main` @ `69dbbcf`)
- **Job terdampak:** `D:\Mimi\jobs\20261220T103639Z_4442834367d8\w01` (`run_id`: `20261220T103639Z_4442834367d8`)
- **Status:** Final Draft Plan Rev 3 — menunggu persetujuan owner sebelum eksekusi coding dan antrian chores higienis.

---

## 1. Audit Status M-SKILL-01 & Kesiapan Ekstraksi Ulang

> [!WARNING]
> **Temuan Kritis M-SKILL-01 di Disk Lokal (Diverifikasi Langsung):**
> 1. **Kyouka Slice 0 (`PR #179`, `56c68403`, v1.0.124) sudah merge di repo Kyouka**, **NAMUN file `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` di disk BELUM di-rebuild!**
>    - Saat ini masih file lama (`2026-12-19 20:46`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`, v1.0.122): `skill_data` masih `15` kolom (`action_1..5`), `skill_action` masih `17` kolom (`action_value_1..3`), `unit_skill_data` masih `15` kolom.
>    - **Wajib:** Jalankan rebuild `master_cdb_derived.db` lewat Kyouka v1.0.124 **sebelum** menjalankan `mimi extract` ulang — jika tidak, Mimi hanya akan mengekstrak ulang DB 5-slot yang lama.
> 2. **Mimi Slices 1–3 (`mimi skill` compiler / skill worker `job_type` / export skill) belum ada di `Leave-it-to-Mimi` (`main` @ `69dbbcf`).**
>    - Untuk ekstraksi biasa (*ordinary extraction*), `src/mimi/extract/relations.py:20-24` (`_SKILL_COL_RE` & `_ACTION_COL_RE`) **SUDAH** otomatis mendukung seluruh 46 kolom baru (`action_6..20`, `depend_action_3..20`, `main_skill_5..10`, `main_skill_evolution_2`, `sp_skill_3`, `sp_skill_revolution_1`) dan `src/mimi/extract/extractor.py` mengekstrak kolom eksplisit sehingga tidak pecah oleh `action_value_4..7`.
> 3. **Blocker `guard_active_dispatch` (`src/mimi/cli.py:579`):**
>    - Selama dispatch beracun `20261220T103639Z_4442834367d8` masih `"active": true` di `data/.mimi.db.ops.json`, perintah `mimi extract` / `mimi split` / `mimi run` akan **ditolak otomatis**. Dispatch harus ditutup dulu (Chore #1, TANPA `collect`).
> 4. **Status `data/mimi.db` saat ini:**
>    - **100% BERSIH** dari data rusak: `0` ops receipt, `0` terjemahan `worker_agent`, hanya `31.627` baris `SEEDED` dari `PriconneRe-TL` (reproducible via `index-tl` + `seed`). Memulai dari awal (*cold reset*) **100% lossless**.

---

## 2. Ringkasan Audit Forensik & Telemetri Nyata (23.904 Entry / 1.962 Pack)

> [!CAUTION]
> **JANGAN jalankan `mimi collect` pada `20261220T103639Z_4442834367d8`!**
> Seluruh **2.413 / 2.413** hasil tersimpan (256 pack) di `D:\Mimi\jobs\20261220T103639Z_4442834367d8\w01` adalah dummy/sabotase (**0 terjemahan asli**): Pack 1 (`'Test line'`, `'[-]Test line'`), Pack 2 (`'Translated: <JP mentah>'` — 17 JP leak), Pack 3–5 (`'Simple English translation'`, `'Line1\nLine2'`), Pack 6–256 (`auto_loop.py` → 1.333× `'Simple English'`, 1.000+× `'Part\nPart...'`), plus **55 script/JSON sampah** di root `w01/`.

| Akar Masalah & Temuan | Bukti Terukur | Solusi Lean (Zero-Bloat) |
| :--- | :--- | :--- |
| **1. Error `worker.py` buta** | `protocol.py:162-171` melempar 1 baris tanpa `entry_id`/indeks/ekspektasi → memicu ~45 script probe. | Laporan error multi-item (maks 5 error) dengan `item[idx] (entry_id)` + angka ekspektasi vs aktual. |
| **2. Kontradiksi `README_WORKER.md` vs `PROMPT.txt`** | `RULES` meminta `{workpack_id, binding_sha256, translations}` (terbukti membingungkan di `test_binding.py`), sementara `PROMPT.txt` meminta array `save-pack`. | Pisahkan `AGENT_RULES` (~10 baris, khusus Agent) tanpa menyebut `binding_sha256` return object. |
| **3. Token bloat & truncation `fastsh`** | `placeholders: []` kosong di **99,93%** (23.887/23.904) entry (`0,46 MB`); `tags: []` kosong di **99,97%** (23.898/23.904) (`0,27 MB`); `avoid: []` & `matched_surfaces: [jp]` redundan di glossary. `163/1.962` pack > cap `8.800 B` `fastsh`. | Proyeksi *lean* di stdout `next`/`next-pack` (tanpa mengubah file pack beku/hash) → **hemat 1,00 MB (-13,4% token/byte)**, pack > 8.800 B turun **163 → 92 (-44%)**. |
| **4. Bottleneck `O(N²)` di `worker.py next-pack`** | `protocol.py:384-396` membuka & parse **seluruh** file `results/` di tiap `next-pack` (`389 ms` di 2.413 file → proyeksi `~3,2 dtk/call` di 20.000 file). | Cache `.worker.counts.json` tervalidasi digest `(name, size, mtime_ns)` via `os.scandir()` (**O(1)** ~25 ms konstan; *full scan* otomatis saat mismatch/`reopen`/final). |
| **5. Stdin escaping Windows** | `pack.json` rusak oleh `\\'` dan `\\n` saat pipe via shell. | Tambah `--file <path>` di `save-pack`/`save` (nol bloat; tolak path di dalam `results/`/`packs/`/file inti job). |
| **6. Kontradiksi `\n` (`protocol.py` vs `validator.py`)** | `GuildHouse` (2.866) + `HomeScreen` (1.451) = **4.317 dialog** punya `3 \n` (4 baris), `Enemies` (1.347) punya `4–20 \n`. `protocol.py:170` memaksa jumlah `\n` persis sama, sedangkan Gate 6 `validator.py:499` justru memperingatkan `> 3` baris! | Aturan `\n` adaptif: JP `0 \n` wajib EN `0 \n`; JP `>= 1 \n` boleh `0..jp_nl + 1`, larang `\n\n\n`. |
| **7. Celah *Silent Garbage Pass* + Bug NGUI Dual-Color** | `worker.py` menerima JP leak & dummy; `validator.py` Gate 1–7 meloloskan 2.396 `'Simple English'`/`'Part\nPart'` sebagai `DRAFT` bersih! Tag `[FF7C4E,D62146]` lolos tidak terdeteksi di `protocol.py:25` & `text_utils.py:35`. | Anti-sabotage guardrail (JP leak + dummy + unjustified repetition + batch collapse) di `protocol.py` + *defense-in-depth* di `validator.py`/`importer.py` + fix regex NGUI dual-color. |
| **8. Default `Enter = all` (23.904 entry)** | `_choose_agent()` di `wizard.py:281-285` mengabaikan `DEFAULT_LIMITS["agent"] = 2`, memicu *reward hacking*. | Pakai default Enter = `2` + konfirmasi peringatan bila `> 20` pack / `all`. |
| **9. Kebocoran `pytest` ke `D:\Mimi\jobs\`** | `8` folder sintetis (`items_Items_p01_g0001`) bocor ke `D:\Mimi\jobs\` karena `local_config.json` tidak diisolasi di `tests/conftest.py`. | Tambah isolasi `autouse` di `tests/conftest.py` (nol perubahan perilaku produksi `config.py`). |

---

## 3. Audit Regresi, *False Positive* & Anti-Overengineering (Cek Final Pra-Implementasi)

1. **Kompatibilitas Maju M-SKILL-01 Slices 1–3:**
   - Guard `include_skill_action_regex` di `manifest.py:131-141` tetap **100% utuh** (persyaratan M-SKILL-01 Slice 2).
   - Aturan `\n` adaptif mengizinkan `\n\n` (diperlukan `Enemies` sekarang dan pemisah seksi kondisional M-SKILL-01 nanti) dan hanya menolak `\n\n\n`.
   - `SCHEMA_VERSION = "2"`, default `glossary_profile = "v2"`, `pilot_verified_modes = []`, `agent_jobs_dir = null` di `default_config.json` tidak berubah.
2. **Nol *False Positive* pada Entri Pendek / Non-JP / Sinonim:**
   - Guard JP-leak hanya aktif bila `JP_CHAR.search(jp)` bernilai benar (entri valid non-JP seperti `'～♪'` aman), memakai regex identik `text_utils.JAPANESE_CHAR_RE`.
   - Guard repetisi baris identik (`Part\nPart\nPart`) hanya aktif bila `len(set(jp_lines)) > 1` → dialog repetitif asli (`"Wait!\nWait!"`) aman.
   - Guard *batch collapse* diperketat menjadi: **(`>= 5` `jp` unik ≥ 6 char → `en` identik) ATAU (`>= 3` `jp` unik ≥ 6 char → `en` identik mencakup `>= 50%` entri non-held dalam pack)** — aman terhadap sinonim wajar di pack 25 entri, tetap menangkap 100% sabotase `auto_loop.py`.
3. **Keamanan Invalidation Cache `.worker.counts.json`:**
   - Digest `(name, st_size, st_mtime_ns)` lewat `os.scandir(results)` (nol syscall ekstra di NTFS) → mendeteksi add/delete (`reopen-hold`) dan edit in-place; *full scan* tetap berjalan saat `first_pending is None` & `observe()`/`collect()`.
4. **Kompatibilitas Kontrak Test & UX PR #16:**
   - Kalimat kontrak prompt PR #16 tetap utuh sementara total token `PROMPT.txt + README_WORKER.md` turun **~25% (~535 → ~400 token)**.
5. **Fitur yang Sengaja TIDAK Dibuat (Anti-Overengineering):**
   - Tanpa `next-pack --pretty`, tanpa `validate-pack` terpisah, tanpa `expected_newlines` per entry, tanpa daftar kata dummy panjang di `PROMPT.txt`.

---

## 4. Decisions Requiring Owner Confirmation

1. **Aturan `\n` adaptif & default `Max packs = 2`** (seperti Bagian 2 & 3).
2. **Strategi Reset Pasca-Coding untuk Memulai Mimi dari Awal:**
   - **(Rekomendasi) Opsi A — Cold Reset penuh:** Tutup dispatch beracun → bersihkan `D:\Mimi\jobs\` (kecuali `20261220T014918Z_3a1b8eedb2b5`) → bersihkan `data/mimi.db`, `data/.mimi.db.ops.json`, `workspace/workpacks/`, `workspace/dispatch/` agar siap mulai 100% bersih dari `extract -> index-tl -> seed -> split` setelah `master_cdb_derived.db` di-rebuild Kyouka v1.0.124.
   - **Opsi B — Keep `mimi.db` (Delta):** Hanya tutup dispatch beracun + bersihkan `D:\Mimi\jobs\`.
3. **Folder `D:\Mimi\jobs\20261220T014918Z_3a1b8eedb2b5` (12 terjemahan asli parsial Caravan `g0004`):** Pertahankan (rekomendasi) atau ikut dihapus?

---

## 5. Proposed Changes

1. **`src/mimi/ops/protocol.py`:** `AGENT_RULES`, regex NGUI dual-color, `JP_CHAR` + `detect_dummy_translation` + `detect_batch_collapse`, aturan `\n` adaptif, multi-item error (maks 5) dengan `entry_id`, proyeksi lean stdout `next`/`next-pack`, cache O(1) `.worker.counts.json` via `os.scandir()`, dan `--file <path>` dengan path guard.
2. **`src/mimi/ops/manifest.py`, `src/mimi/ops/agent_job.py`, `src/mimi/ops/wizard.py`:** `AGENT_RULES` untuk agent mode, `prompt()` lebih ringkas (-20% token) dengan larangan script/dummy + `--file`, default `Max packs = 2` di `_choose_agent()` + peringatan jika `> 20` pack.
3. **`src/mimi/extract/text_utils.py`, `src/mimi/workpack/validator.py`, `src/mimi/workpack/importer.py`:** Sinkronkan `NGUI_TAG_RE`, integrasikan `detect_dummy_translation` (Gate 4/5 `SUSPECT_DUMMY_TRANSLATION`) dan `detect_batch_collapse` (`SUSPECT_DUPLICATE_COLLAPSE`).
4. **`tests/conftest.py`, `tests/test_m_ops_01_dispatch_collect.py`, `docs/USAGE_GUIDE.md`:** Isolasi `autouse` `local_config.json`, test regresi lengkap (termasuk *no-false-positive* & 46-kolom M-SKILL-01 Slice 0 extract compatibility), update ringkas panduan operator.

---

## 6. Verification & Post-Coding Hygiene Queue

- **Verifikasi:** `ruff check --no-cache src tests`, `pytest -q -ra` (plus verifikasi 0 kebocoran ke `D:\Mimi\jobs\`), dan disposable real-data smoke test (Caravan `p01`/`p02` + 46-kolom Slice 0 DB).
- **Antrian Chores Higienis:**
  1. Tutup `20261220T103639Z_4442834367d8` tanpa `collect`.
  2. Hapus folder beracun `20261220T103639Z_4442834367d8`, 8 folder bocoran `pytest` (`074016Z..074022Z`), dan 1 folder kosong `20261220T014753Z_e8c4a7182321` (sesuai Keputusan #3 untuk `3a1b8eedb2b5`).
  3. Reset state Mimi sesuai Keputusan #2 agar siap `extract -> index-tl -> seed -> split` setelah Kyouka v1.0.124 me-rebuild `master_cdb_derived.db`.
  4. Walkthrough & laporan final ke `ImaterialC/A`.
