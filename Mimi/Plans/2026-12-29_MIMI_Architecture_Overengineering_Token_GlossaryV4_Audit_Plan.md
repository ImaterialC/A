# Rencana Audit & Perbaikan Arsitektur Leave-it-to-Mimi (Kontrak, Efisiensi Token, Status Macet & Adaptasi Glossary v4)

> **Tanggal:** 2026-12-29  
> **Target:** `ImaterialC/Leave-it-to-Mimi` (`c90595dd` + local diff `_JP_QUIZ_ALLOW_TABLES`) & `ImaterialC/PriconneRe-TL/docs/glossary/` (update 2026-12-29: `+6,078` baris, `442 -> 816` entri `rule_view`)  
> **Status:** Plan awaiting owner review & approval (belum ada modifikasi kode sumber).

---

## 1. Ringkasan Eksekutif & Akar Masalah (Berbasis Bukti Live)

Audit langsung terhadap kode `src/mimi/` (`48,538 LOC`), database live `data/mimi.db` (`509 MB`, `200,796` active rows), hasil export `0_MasterDB/` (`409` files, `72,813` lines), dan simulasi A/B terhadap update Glossary v4 (`OLD 3220dc93` vs `NEW 756060b4`) menemukan akar masalah pasti dari semua keluhan:

| Keluhan / Tujuan | Akar Masalah Terbukti | Dampak Terukur |
| :--- | :--- | :--- |
| **"Harus bolak-balik buka aplikasi karena tidak semua keluar"** | **1) Deadlock `owner_scope` di `materialize_v4_unit_names`** (`src/mimi/workpack/materialize.py:466-571`): hanya memasukkan `unit_data`/`unit_profile`/`unit_background` ke `candidates`, lalu `_proofs()` menolak sendiri karena tabel saudara (`event_navi_comment`, `gacha_pickup`, dll.) berbagi `key_collapsed_sha`.<br>**2) Jebakan `fix_name()` + `soft_flag -> DRAFT` -> Infinite Re-Dispatch** (`src/mimi/workpack/importer.py:985-1062`, `src/mimi/glossary/contexts.py:22-66`, `src/mimi/ops/auto_flow.py:73`): `fix_name()` dijalankan di 44 tabel `unit_name` (termasuk varian musiman, musuh, nama dunia nyata, NPC), mem-flag semua yang tidak persis 1 baris di `characters.json` sebagai `ambiguous or unknown name` -> diturunkan ke `DRAFT` -> **tidak diekspor** (`min_status="REVIEWED"`) -> lalu `AUTO_ORDINARY_STATUSES` memasukkan `"DRAFT"` sehingga **di-dispatch ulang terus-menerus**.<br>**3) `materialize_literals()` tidak jalan di incremental collect** (`src/mimi/ops/auto_flow.py:1300-1305`), hanya saat `should_close=True`. | • **`1,098` baris nama unit playable** (`436` `unit_data`, `359` `unit_profile`, `303` `unit_background`) macet `UNTRANSLATED` -> **`42` nama unit playable hilang dari `0_MasterDB/`** (`ミサキ（サマー）`, `リン（レンジャー）`, `マホ（シンデレラ）`, dll.) + `48` kasus `REVIEW` `v4_reserved_name_conflict`.<br>• **`5,206` terjemahan valid** (`4,061` `fix_name`, `~1,145` `unc` caution) terjebak di `DRAFT` -> **`600` key unik sudah diterjemahkan tetapi tidak keluar di `0_MasterDB/`**, dan menyumbang **77.8%** dari `6,667` backlog `pending`.<br>• **`~384`** sisa asli (turunan `quest_data`, `equipment_data`, `hatsune_stationary_mission_data`, `story_detail`, serta quiz `taq_data`/`asm_data` sebelum patch `_JP_QUIZ_ALLOW_TABLES`). |
| **"Update kondisi translasi macet"** | **1) Bug self-kill permanen pada timeout 15 detik** (`src/mimi/ops/dashboard.py:396-501`): `AbortSignal.timeout(15000)` melempar `TimeoutError`, sementara `catch` hanya mengabaikan `AbortError` -> sekali lambat (saat DB `509 MB` terkunci oleh Collect/Sync atau Hybrid 19 batch), dashboard memanggil `setOfflineMode("stopped")` yang **secara permanen men-disable tombol `Check Batch Health` & `Auto-refresh`**.<br>**2) Global `inspect_lock` + SQLite lock** (`src/mimi/ops/health.py:2070-2206`): `/api/health` memblokir total saat DB sibuk.<br>**3) Static `file://` overwrite** (`dashboard.py:995-1006`): `dashboard.render()` selalu menulis `live: false`, dan server loopback mati saat `mimi.bat` ditutup.<br>**4) `run_launcher()` menjalankan `auto_sync()` penuh setelah SETIAP pilihan menu** (`auto_flow.py:1665-1668`). | Status berhenti ter-update permanen tanpa reload/buka ulang `mimi.bat`; setiap aksi launcher lambat karena ulang hash MasterDB + reload Glossary + scan DB `509 MB` + 3 pass materialisasi. |
| **Token membengkak & Over-engineering** | **1) Infinite `DRAFT` re-dispatch** (`5,185` baris di-dispatch ulang).<br>**2) `BATCH_RULE` (`540 B`) + profil `["speakers", ...]` penuh diulang di SETIAP turn** (`src/mimi/ops/protocol.py:259-277, 2073-2090`).<br>**3) Micro-pack 1–2 entri** (`b01` berisi `318` pack).<br>**4) `mimi.db` `509 MB`** (`workpack_items` `141.3 MB` + `meta` `33.6 MB` lintas 5 generasi tanpa pruning) + `workspace/` (`37,137` file) & `review_queue_latest.json` (`14,454` baris) ter-commit di Git.<br>**5) Kompleksitas berlebih:** `48,538 LOC`, `29` CLI subcommand paralel/legacy, `health.py` (`2,295 LOC`) dengan 5 cache manual terpisah + parser JSON duplikat. | Pemborosan ratusan ribu token (re-dispatch `DRAFT` + header wire berulang yang menyempitkan kapasitas `7,500 B/turn` sehingga menambah jumlah turn); query DB lambat (`12–66s`); repo Git berat. |
| **Adaptasi Update Glossary v4: Apakah jadi beban bagi Translator Worker?** | **YA — TANPA ADAPTASI, UPDATE INI MENJADI BEBAN BERAT & BERBAHAYA BAGI WORKER!**<br>Simulasi A/B read-only pada `15,609` baris MasterDB (`OLD 3220dc93` vs `NEW 756060b4`, `442 -> 816` entri):<br>• Hit `active_unmasked_terms` **naik 2x (`1,387 -> 2,794`, `+101%`)**, ukuran `terms` payload **naik 4.2x (`662 B -> 2,766 B`, `+318%`)**.<br>• **Polusi prompt parah oleh nama dunia nyata `prompt_only` 1–2 huruf tanpa word-boundary:** `える -> Lyrael` (**2,182 baris DB**, cocok di dalam verba `与える`/`増える`/`見える`), `より -> Yori` (**939 baris**, partikel `より`), `望 -> Nozomi` (**350 baris**, `希望`/`絶望`), `純 -> Jun` (**160 baris**, `単純`/`純粋`), `智 -> Tomo` (**157 baris**), `碧`, `りあ`, `鈴`, `宙`, `善`, `怜`.<br>• **Istilah generik `advisory` tanpa `avoid` membakar wire:** `魔物 -> Monster` (`1,133` baris), `スタミナ -> Stamina`, `ゴーレム -> Golem`, `精霊 -> Spirit` (`390` baris), `魔族 -> Demon` (`136` baris).<br>• **`soft_flag` naik `9x` (`5 -> 45` di sampel = `~540` baris DB)** dari `enforce: "warning"` baru.<br>• **BUG KORUPSI KRITIS `auto_swap`:** `id=1221` (`パック -> Puck`, `enforce: "warning"`, `avoid: ["Pack"]`) **LOLOS** `compute_safe_swap_avoids()` (`len("Pack") == 4`, tidak ada di `_COMMON_ENGLISH_AVOID_BLOCKLIST`), sehingga `worker.py step` akan **merusak `"Jewel Pack"` / `"vacuum-pack"` / `"face pack"` menjadi `"Jewel Puck"` / `"vacuum-Puck"` / `"face Puck"` secara diam-diam**. | Tanpa filter proyeksi & hardening `auto_swap`, translator worker kebanjiran hint salah, kapasitas window `7,500 B` menyusut (lebih banyak turn & token), risiko halusinasi nama meningkat, `soft_flag`/`DRAFT` meledak 9x, dan kata Inggris umum `"Pack"` korup menjadi `"Puck"`. |

---

## 2. Keputusan yang Memerlukan Persetujuan Owner

1. **Pemulihan `5,206` baris `DRAFT` eksisting:** Tambah perintah `mimi reconcile-drafts` (`--dry-run` & apply) untuk mempromosikan baris `DRAFT` yang lolos Gate 1–7 setelah perbaikan `fix_name` agar langsung diekspor ke `0_MasterDB/`.
2. **Kebijakan `unc` (`Review ambiguous reference`):**
   - **Opsi A (Direkomendasikan):** Tetap catat `unc` di `validation_json` & `review_queue_latest.json` untuk audit, tetapi promosikan ke `REVIEWED` bila bebas error Gate 1–7 dan bebas `avoid` violation `error`/`warning` (agar keluar ke game dan tidak re-dispatch).
   - **Opsi B (Ketat):** Tetap tahan di `DRAFT` sampai `mimi approve`, tetapi hapus `"DRAFT"` dari `AUTO_ORDINARY_STATUSES` agar tidak membuang token re-dispatch.
3. **Git Hygiene & Scope Pemangkasan:** Untrack `workspace/` dan `reports/glossary_v4/review_queue_latest.json` dari Git (`git rm --cached`, file lokal tetap aman); tahan penghapusan CLI legacy (`run`, `finish`, `dispatch`, `collect`) sampai ada telemetry terpisah.

---

## 3. Rencana Perubahan Bertahap

### Phase 1 (P0) — Kontrak Output & Hentikan Infinite Token Burn
- **`src/mimi/workpack/materialize.py`**: Perbaiki deadlock `owner_scope` pada `materialize_v4_unit_names()` agar `unit_data`/`unit_profile`/`unit_background` ter-materialize secara atomik bersama sibling `unit_name` yang kompatibel (tanpa melanggar `APPROVED`/`human` atau `requires_manual_review`), sekaligus menutup 48 kasus `REVIEW` `v4_reserved_name_conflict`.
- **`src/mimi/glossary/contexts.py`, `src/mimi/glossary/assignment.py`, `src/mimi/workpack/importer.py`**: Persempit cakupan `fix_name()` agar tidak mem-flag varian musiman, musuh, nama dunia nyata, atau NPC tak terdaftar sebagai `ambiguous or unknown name`; cek kecocokan terhadap `resolved_units` display canonical jika tersedia; pisahkan caution non-blocking dari status `DRAFT`.
- **`src/mimi/ops/auto_flow.py`**: Hapus `"DRAFT"` dari `AUTO_ORDINARY_STATUSES`; jalankan `materialize_literals()` juga pada incremental `auto_collect_apply` saat ada commit baru; tambah `reconcile-drafts`.
- **`src/mimi/ops/protocol.py`, `src/mimi/workpack/validator.py`**: Resmikan `_JP_QUIZ_ALLOW_TABLES` (`taq_data`, `asm_data`, `asm_4_choice_data`, `asm_many_answers_data`) dengan regression test.

### Phase 2 (P0) — Adaptasi Glossary v4 Tanpa Membebani Translator Worker
- **`src/mimi/glossary/auto_swap.py`**: Tambahkan `"pack"`, `"automaton"`, `"carbuncle"`, `"demon clan"`, `"elf forest"`, `"phantom cat"` ke `_COMMON_ENGLISH_AVOID_BLOCKLIST` (mencegah korupsi `"Pack" -> "Puck"`), sambil membiarkan typo proper-noun unambiguous baru (`Pempokorin`, `Lust Dragon`, `Mud Joe`, `Ghost Gorschin`, `Metamorph Monarch`, `Mini-Gryphon`, `Antibeast`, `Flora Lakeside`, `Mount Kajou`, `Plano Plains`, `Marugen Coast`, `St. Teresa's Girls' Academy`) ditangani otomatis oleh `auto_swap` (0 beban retry worker).
- **`src/mimi/ops/manifest.py`, `src/mimi/ops/protocol.py`**: Tambahkan **wire-projection noise filter** host-side:
  - Jangan emit `prompt_only` `real_world_given_name` atau nama karakter non-katakana `<= 2` huruf (`える`, `より`, `望`, `純`, `智`, `碧`, `りあ`, `鈴`, `宙`, `善`, `怜`, `栞`, `倭`) ke wire `["glossary", ...]` di luar konteks profil/nama dunia nyata atau exact standalone match.
  - Prioritaskan entri `error` > `warning` > proper noun > `term` non-generik pada wire (`WINDOW_MAX_GLOSSARY = 25`), dan tahan istilah generik `advisory` zero-`avoid` (`魔物`, `スタミナ`, `ゴーレム`, `精霊`, `魔族`) agar tidak membakar token wire.
  - Pastikan `notes` panjang tidak pernah masuk wire; sinkronisasi glossary update non-destruktif terhadap baris `REVIEWED`.

### Phase 3 (P1) — Perbaiki "Update Kondisi Translasi Macet"
- **`src/mimi/ops/dashboard.py`**: Naikkan timeout `/api/health` (`45s`/`90s`); pisahkan `TimeoutError`/busy dari server mati agar tombol `Check Batch Health` & auto-refresh **tidak pernah terkunci mati permanen**; tambahkan tombol `Reconnect`; aktifkan auto-refresh default ON untuk dispatch aktif; bersihkan teks basi `"coming in Slice 2B"`.
- **`src/mimi/ops/health.py`**: Jadikan `/api/health` non-blocking saat `inspect_lock` sibuk (kembalikan snapshot cache terakhir + `refresh_in_progress: true`); satukan 5 cache manual ke 1 registry cache deklaratif dengan kebijakan `deep=True` seragam (menutup F-02 & F-03); hapus duplikasi `_loads_strict` dan pakai `protocol.decode()`.
- **`src/mimi/ops/auto_flow.py`**: Ganti panggilan `auto_sync()` penuh di loop `run_launcher()` dengan `_refresh_launcher_summary()` (<100ms read-only); perbaiki duplikasi cetak `Open isolations` dan tampilkan breakdown backlog yang jelas.

### Phase 4 (P1/P2) — Efisiensi Token Wire, Micro-Pack & DB/Git Hygiene
- **`src/mimi/ops/protocol.py`**: Terapkan cadence `["rule", ...]` (penuh di `batch` & tiap 8 turn, 1-liner ~75 B di turn normal), delta/compact `["speakers", ...]` untuk speaker yang sama dalam sesi (penuh di `batch`/tiap 8 turn untuk compaction safety), coalesce `["sec", ...]` identik berurutan, dan satukan helper `read()`/`_read_child()` (tetap 1 file standalone zero-`mimi.*`-import).
- **`src/mimi/workpack/splitter.py`**: Coalesce micro-pack `1–2` entri non-dialogue sejenis agar mengurangi overhead file pack, SQLite, dan GitHub board.
- **`src/mimi/db/store.py`, `src/mimi/cli.py`, `.gitignore`**: Tambah `mimi prune-db [--keep-generations 2] [--vacuum]` untuk memangkas `workpack_items`/`workpack_binding:*` generasi lama (`509 MB` -> `< 220 MB`); untrack `workspace/` & `reports/glossary_v4/review_queue_latest.json` dari Git.

### Guardrails Anti-Overengineering (Yang Sengaja Tidak Dilakukan)
- Tidak menambah dependency pihak ketiga (tetap 100% Python 3.12 stdlib, tanpa MeCab/NLP).
- Tidak memecah `protocol.py` ke struktur yang mematahkan kontrak standalone `worker.py`.
- Tidak melonggarkan 7 validation gate, codec XUAT `%3D`, `.NET` skill verifier, atau write-ahead 2-hash undo.

---

## 4. Rencana Verifikasi

1. **Automated Suite:** `py -3.12 -m pytest -q --tb=short` dan `py -3.12 -m ruff check --no-cache tests src/mimi`, ditambah 5 grup test regresi baru (deadlock `unit_name`, `fix_name`/`DRAFT` no-redispatch, proteksi worker Glossary v4 termasuk `"Pack" != "Puck"` & filter `える`/`より`, recovery timeout dashboard + cache `deep=True`, serta penghematan wire cadence).
2. **Pengukuran A/B Read-Only pada `data/mimi.db` live:** Verifikasi pengurangan glossary wire noise `>80%`, `0` korupsi `"Pack" -> "Puck"`, dan kenaikan rata-rata jumlah entri per window `7,500 B`.
3. **Verifikasi Operasional:** `validate-glossary` exit 0; `reconcile-drafts --dry-run` -> apply -> `0` playable unit name hilang di `0_MasterDB/`; uji launcher & Live Dashboard saat Collect berlangsung (tidak pernah macet offline); `prune-db --vacuum` mengecilkan `data/mimi.db`.
