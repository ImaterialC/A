# Rencana Audit & Perbaikan Arsitektur Leave-it-to-Mimi — Rev 2 (Kontrak, Regex/Deterministik, `mimi_lexicon`, Status Macet, Token & Adaptasi Glossary v4)

> **Tanggal:** 2026-12-29  
> **Target:** `ImaterialC/Leave-it-to-Mimi` (`c90595dd` + local diff `_JP_QUIZ_ALLOW_TABLES`), `ImaterialC/PriconneRe-TL/docs/glossary/` (`442 -> 816` entri, `167 -> 216` voices), & Handoff Notice Lead Glossary (`Mimi/Comms/2026-12-29_Glossary_v4_Expansion_Notice.md`)  
> **Status:** Plan Rev 2 awaiting owner review & approval (belum ada modifikasi kode sumber).

---

## 1. Ringkasan Eksekutif & Akar Masalah (Berbasis Bukti Live)

Audit penuh terhadap `src/mimi/` (`48,538 LOC`), `config/mimi_lexicon.json`, `config/pattern_rules.json`, `deterministic_rules.py`, `data/mimi.db` (`509 MB`, `200,796` active rows), `0_MasterDB/` (`409` files, `72,813` lines), Handoff Notice Lead Glossary, dan simulasi A/B `OLD 3220dc93` vs `NEW 756060b4` mengungkap **enam akar masalah utama**:

| Area / Keluhan | Akar Masalah Terbukti di Kode & Data Live | Dampak Terukur |
| :--- | :--- | :--- |
| **1. `mimi_lexicon.json` & Deterministik Role RUSAK oleh Glossary v4 baru!** *(Temuan Kritis Rev 2)* | `config/mimi_lexicon.json` (glossary internal Mimi) mendeklarasikan 8 battle role (`アタッカー..ジャマー`) dengan `"en"` statis (bukan `"v4_id"` seperti `heading.union_burst`). Di `src/mimi/config.py:55-76`, `Lexicon.scoped()` **memblokir semua atom `"en"` yang JP-nya muncul di Glossary v4** (`elif owners: blocked.add(...)`). Karena ekspansi Glossary v4 menambahkan 8 `unit_role_type` (`4234..4241`, ejaan EN **100% identik**) ke `terms.json`, `Lexicon.scoped()` langsung men-disable ke-8 atom role (`Disabled 8 contested or missing v4 atoms`) dan melumpuhkan 5 aturan deterministik role di `deterministic_rules.py:250-263`. | Begitu `auto-sync` dijalankan dengan Glossary v4 baru, **`1,048` baris 0-token langsung rusak (`no_longer_matched` -> `STALE`) dan membanjiri batch translator worker!** (`320` `item_data.item_name`, `320` `item_data.description`, `320` `unit_role_mastery_slot_data.name`, `80` `knight_mission_data.description`, `8` `labyrinth_summon_unit.name`). |
| **2. Celah Regex / Deterministik & Base Alignment (`reserved_alias`)** *(Temuan Rev 2)* | **a) Peta mesin zero-token/regex Mimi:** `deterministic_rules.py` (`16,235` baris) + `materialize_v4_*` (`6,583` baris) adalah mesin O(1) literal utama yang aktif; `template_regex` (`12` field, `185` baris, `100% REVIEWED`) & `skill/` (`1,385` grup `clauses_v2`, `100% VERIFIED`) adalah mesin regex aktif; sedangkan `config/pattern_rules.json` berisi `"rules": []` (`0` baris), dan `mine_patterns.py` (`766 LOC`) + `boss_pilot.py`/`boss.py` (`656 LOC`) adalah subsistem analisis/pilot offline yang tidak terhubung ke `auto_flow`.<br>**b) Mengapa literal deterministik belum keluar?** `14` `equipment_data` (`欠片`/`設計図`) & `12` `hatsune_stationary_mission_data` (`boss_kills`) gagal `ctx.base()` karena base-nya terjebak `DRAFT` (dan `_defer_derivatives()` mengeluarkannya dari batch sehingga hilang di dua sisi); `28 STALE` `story_detail.title` gagal karena `unit_name` deadlock; `14` `quest_data` (`プロピーナ岬 62-1..14`) beda ejaan dengan Ballot J (`Propiina Cape` vs `Propina Cape`); `13` `seven_story_data.title` (`オープニング`/`エンディング`) belum punya rule.<br>**c) `reserved_alias` drift (`materialize.py:424`):** `99` drift base non-race (`Mini-Gryphon`/`Petit Griffon`, `Antibeast`/`Anti-Beast`, `Flora Lakeside`/`Flora Lake`, `Themis Silver Ridge`/`Themis Snowpeaks`, `St. Teresa's`/`St. Theresa's`, `All-Purpose Doll`/`Omnifork`, `Red Mist Spirit`/`Spirit of the Red Mist`, `Metamorph Monarch`/`Metamorph Regnant`, dll.) + `484` `unit_profile.race` (`beastfolk` vs `Beastfolk`) akan memblokir `ctx.base()` jika tidak diselaraskan. | Ratusan baris turunan hilang dari output meski base sudah diterjemahkan; tanpa base fallback & Ballot J alignment, update Glossary v4 akan memicu gelombang `STALE` baru ke batch translator. |
| **3. "Bolak-balik buka aplikasi karena tidak semua keluar"** | **a)** Deadlock `owner_scope` di `materialize_v4_unit_names` (`materialize.py:466-571`).<br>**b)** Jebakan `fix_name()` di 44 tabel `unit_name` + `soft_flag -> DRAFT` + `"DRAFT"` masuk `AUTO_ORDINARY_STATUSES` (`importer.py:985-1062`, `contexts.py:22-66`, `auto_flow.py:73`) -> **infinite re-dispatch loop!**<br>**c)** `materialize_literals()` hanya jalan saat `should_close=True`, bukan saat incremental collect (`auto_flow.py:1300-1305`). | • **`1,098` nama unit playable** macet `UNTRANSLATED` -> **`42` unit hilang dari `0_MasterDB/`** + `48` `REVIEW` `v4_reserved_name_conflict`.<br>• **`5,206` terjemahan valid** (`4,061` `fix_name`, `~1,145` `unc`) terjebak `DRAFT` -> **`600` key unik tak keluar** (77.8% dari backlog `pending`). |
| **4. "Update kondisi translasi macet"** | **a)** `dashboard.py:396-501`: `AbortSignal.timeout(15000)` melempar `TimeoutError` (bukan `AbortError`) -> `catch` memanggil `setOfflineMode("stopped")` -> **tombol `Check Batch Health` & `Auto-refresh` mati permanen**.<br>**b)** Global `inspect_lock` + SQLite lock pada DB `509 MB` (`health.py:2070-2206`).<br>**c)** `dashboard.render()` selalu menulis `live: false`; `run_launcher()` menjalankan `auto_sync()` penuh setelah setiap menu (`auto_flow.py:1665-1668`). | Status berhenti ter-update permanen tanpa restart `mimi.bat`; menu launcher lambat di setiap aksi. |
| **5. Pembengkakan Token & Over-Engineering** | Infinite `DRAFT` re-dispatch (`5,185` baris); `BATCH_RULE` (`540 B`) + profil `["speakers", ...]` penuh diulang di tiap turn (`protocol.py:259-277, 2073-2090`); micro-pack 1–2 entri (`b01` = `318` pack); `mimi.db` `509 MB` (`workpack_items` `141.3 MB` + `meta` `33.6 MB` tanpa pruning); `workspace/` (`37,137` file) & `review_queue_latest.json` (`14,454` baris) ter-commit di Git; `health.py` (`2,295 LOC`) dengan 5 cache terpisah + parser JSON duplikat. | Pemborosan ratusan ribu token, kapasitas `7,500 B/turn` menyempit sehingga jumlah turn naik, query DB `12–66s`, Git berat. |
| **6. Adaptasi Glossary v4 & Beban pada Translator Worker** | **YA — TANPA ADAPTASI, UPDATE INI MEMBEBANI & MEMBAHAYAKAN WORKER!**<br>Meskipun `manifest.json` tidak breaking dan `#1221 パック` dibatasi ke `contexts: ["dialogue"]`, simulasi A/B membuktikan:<br>1. Polusi prompt parah oleh `real_world_given_name` 1–2 huruf `prompt_only`: `える -> Lyrael` (**2,182 baris** di `与える`/`増える`/`見える`), `より -> Yori` (**939 baris**), `望 -> Nozomi` (**350 baris**), `純 -> Jun` (**160 baris**), `智` (`157`), `碧`, `りあ`, `鈴`, `宙`, `善`, `怜`.<br>2. Wire `terms` membengkak `4.2x` (`+318%`, hit `+101%`) termasuk istilah generik `advisory` zero-`avoid` (`魔物 -> Monster`, `スタミナ -> Stamina`, `ゴーレム -> Golem`, `精霊 -> Spirit`, `魔族 -> Demon`).<br>3. **Bug korupsi `auto_swap` di DIALOGUE:** di `room_unit_comments` (`context="dialogue"`!), terdapat `お肌のケアにパックしながら` ("face pack") & `真空パックにして` ("vacuum-pack"). Karena `"pack"` belum ada di `_COMMON_ENGLISH_AVOID_BLOCKLIST`, `auto_swap.py` akan **diam-diam merusak `"face pack"` -> `"face Puck"` & `"vacuum-pack"` -> `"vacuum-Puck"`!**<br>4. `soft_flag` naik `9x` (`5 -> 45` di sampel). | Worker kebanjiran hint salah, kapasitas window menyusut, risiko halusinasi naik, `DRAFT` meledak, dan dialog `"face pack"`/`"vacuum-pack"` korup jadi `"Puck"`. |

---

## 2. Keputusan yang Memerlukan Persetujuan Owner

1. **Kebijakan `unc` (`Review ambiguous reference`, ~1,145 baris):**
   - **Opsi A (Direkomendasikan):** Tetap catat `unc` di `validation_json` & `review_queue_latest.json` untuk audit, tetapi promosikan ke `REVIEWED` bila bebas error Gate 1–7 dan bebas `avoid` violation `error`/`warning` (keluar ke `0_MasterDB/` & tidak re-dispatch).
   - **Opsi B (Ketat):** Tetap tahan di `DRAFT` sampai `mimi approve`, tetapi hapus `"DRAFT"` dari `AUTO_ORDINARY_STATUSES`.
2. **Pemulihan & Penyelarasan 0-Token (`reconcile-drafts` & `align-glossary-v4`):**
   - Tambah `mimi reconcile-drafts [--dry-run]` untuk memulihkan `5,206` baris `DRAFT` eksisting (sekaligus membuka `14` `equipment_data` & `12` `hatsune_stationary_mission_data` yang tertunda).
   - Tambah `mimi align-glossary-v4 [--dry-run]` untuk menyelaraskan `99` base drift Ballot J + `484` `unit_profile.race` non-`APPROVED`/non-`human` dengan 0 token AI agar `ctx.base()` tidak mem-flip turunan menjadi `STALE` dan `0_MasterDB/` langsung sinkron dengan Wave D Glossary Lead.
3. **Git Hygiene & Scope Pemangkasan:** Untrack `workspace/` & `reports/glossary_v4/review_queue_latest.json` dari Git (`git rm --cached`, file lokal tetap utuh); pertahankan CLI legacy & pilot offline untuk sementara agar 0 regresi test.

---

## 3. Rencana Perubahan Bertahap

### Phase 1 (P0) — Adaptasi `mimi_lexicon.json`, Mesin Deterministik & Penyelarasan Glossary v4
- **`config/mimi_lexicon.json` & `src/mimi/config.py`**: Ikat 8 atom `role.attacker`..`role.jammer` ke `"v4_id": 4234..4241` (sama seperti `heading.union_burst: 4007`); perluas `_parse_lexicon()`; perbaiki `Lexicon.scoped()` agar tidak pernah memblokir atom `"en"` yang cocok 100% dengan 1 entri aktif Glossary v4 (hanya blokir jika benar-benar konflik ejaan / ambigu). Menyelamatkan `1,048` baris mastery/role dari `STALE`.
- **`src/mimi/workpack/materialize.py` & `src/mimi/workpack/deterministic_rules.py`**:
  - Perbaiki deadlock `owner_scope` pada `materialize_v4_unit_names()` (`1,098` baris + `42` unit hilang di `0_MasterDB/` + `48` `REVIEW` `v4_reserved_name_conflict`).
  - Tambahkan fallback base canonical Glossary v4 di `MaterializationContext.base()` untuk lokasi/guild/area (`プロピーナ岬 62-1..14` -> `Propina Cape 62-1..14`, dll.).
  - Tambah rule `オープニング` / `エンディング` di `deterministic_rules.py` (`seven_story_data.title` / `event_story_detail.title`).
  - Tambah `align-glossary-v4` (0-token alignment untuk `unit_profile.race`, `unit_role_type`, lokasi, & 99 base Ballot J non-`APPROVED`/non-`human`).

### Phase 2 (P0) — Hentikan Jebakan `fix_name` / `DRAFT` & Infinite Re-Dispatch
- **`src/mimi/glossary/contexts.py`, `src/mimi/glossary/assignment.py`, `src/mimi/workpack/importer.py`**: Persempit `fix_name()` agar tidak mem-flag varian musiman, musuh, nama dunia nyata, atau NPC tak terdaftar sebagai `ambiguous or unknown name`; cek display canonical `resolved_units`; pisahkan caution `unc` dari `DRAFT`.
- **`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`, `src/mimi/ops/protocol.py`, `src/mimi/workpack/validator.py`**: Hapus `"DRAFT"` dari `AUTO_ORDINARY_STATUSES`; jalankan `materialize_literals()` juga pada incremental `auto_collect_apply`; tambah `mimi reconcile-drafts`; resmikan `_JP_QUIZ_ALLOW_TABLES` (`taq_data`, `asm_data`, `asm_4_choice_data`, `asm_many_answers_data`).

### Phase 3 (P0) — Lindungi Translator Worker dari Beban & Polusi Glossary v4 Baru
- **`src/mimi/glossary/auto_swap.py`**: Tambahkan `"pack"`, `"automaton"`, `"carbuncle"`, `"demon clan"`, `"elf forest"`, `"phantom cat"` ke `_COMMON_ENGLISH_AVOID_BLOCKLIST` (mencegah korupsi `"face pack" -> "face Puck"` & `"vacuum-pack" -> "vacuum-Puck"` di `room_unit_comments` dialogue!), sambil membiarkan typo proper-noun unambiguous baru (`Pempokorin`, `Lust Dragon`, `Mud Joe`, `Ghost Gorschin`, `Purey★Shiori`, `Metamorph Monarch`, `Mini-Gryphon`, `Antibeast`, `Flora Lakeside`, `Mount Kajou`, `Plano Plains`, `Marugen Coast`, `St. Teresa's Girls' Academy`) ter-auto-swap otomatis.
- **`src/mimi/ops/manifest.py`, `src/mimi/ops/protocol.py`**:
  - Saring `real_world_given_name` & short non-katakana `prompt_only` (`える`, `より`, `望`, `純`, `智`, `碧`, `りあ`, `鈴`, `宙`, `善`, `怜`, `栞`, `倭`) dari wire `["glossary", ...]` di luar konteks profil/nama dunia nyata atau whole-string match (`>3,800` noise hint hilang).
  - Saring istilah generik `advisory` zero-`avoid` (`魔物`, `スタミナ`, `ゴーレム`, `精霊`, `魔族`) dari wire; prioritaskan `error` > `warning` > proper noun > `term` non-generik (`WINDOW_MAX_GLOSSARY = 25`); pastikan `notes` panjang tidak pernah masuk wire.

### Phase 4 (P1) — Perbaiki "Update Kondisi Translasi Macet"
- **`src/mimi/ops/dashboard.py`**: Naikkan timeout (`45s`/`90s`); pisahkan `TimeoutError`/busy dari server mati agar tombol tidak pernah terkunci permanen; tambah tombol `Reconnect`; aktifkan auto-refresh default ON untuk dispatch aktif; bersihkan teks basi `"coming in Slice 2B"`.
- **`src/mimi/ops/health.py`**: Non-blocking `/api/health` saat `inspect_lock` sibuk (`refresh_in_progress: true`); satukan 5 cache manual ke 1 registry cache deklaratif dengan kebijakan `deep=True` seragam (tutup F-02 & F-03); hapus `_loads_strict` duplikat dan pakai `protocol.decode()`.
- **`src/mimi/ops/auto_flow.py`**: Ganti `auto_sync()` penuh di loop `run_launcher()` dengan `_refresh_launcher_summary()` (<100ms); perbaiki duplikasi `Open isolations` dan tampilkan breakdown backlog jujur.

### Phase 5 (P1/P2) — Efisiensi Token Wire, Micro-Pack & DB/Git Hygiene
- **`src/mimi/ops/protocol.py`**: Rule cadence (`540 B` di `batch` & tiap 8 turn, `~75 B` di turn normal); delta speaker profile (penuh di `batch` & tiap 8 turn); coalesce `["sec", ...]` identik berurutan; satukan helper `read()`/`_read_child()` (tetap 1 file standalone zero-`mimi.*`-import).
- **`src/mimi/workpack/splitter.py`**: Coalesce micro-pack non-dialogue kecil (`<= 5` entri).
- **`src/mimi/db/store.py`, `src/mimi/cli.py`, `.gitignore`**: Tambah `mimi prune-db [--keep-generations 2] [--vacuum]` (`509 MB` -> `< 220 MB`); untrack `workspace/` & `reports/glossary_v4/review_queue_latest.json` dari Git.

### Guardrails Anti-Overengineering
- Tetap 100% Python 3.12 stdlib (NO MeCab/NLP), tetap standalone `worker.py`, tidak membuat mesin regex baru di `pattern_rules.json` (tetap O(1) literals di `deterministic_rules.py` + `template_regex` + `skill/`), dan tidak melonggarkan 7 validation gate / codec XUAT `%3D` / `.NET` verifier / 2-hash undo.

---

## 4. Rencana Verifikasi

1. **Automated Suite:** `py -3.12 -m pytest -q --tb=short` & `py -3.12 -m ruff check --no-cache tests src/mimi`, ditambah 6 grup tes regresi baru (`mimi_lexicon` v4 role binding, `unit_name` + v4 base fallback, `fix_name`/`DRAFT` no-redispatch, proteksi worker Glossary v4 termasuk `"Pack" != "Puck"` di dialogue & filter `える`/`より`, recovery timeout dashboard + cache `deep=True`, serta penghematan wire cadence).
2. **Pengukuran A/B Read-Only pada `data/mimi.db` live:** `0` atom `mimi_lexicon` disabled, `0` regresi `1,048` role mastery, `0` korupsi `"Pack" -> "Puck"`, penurunan glossary wire noise `>80%`, kenaikan entri per window `7,500 B`.
3. **Verifikasi Operasional:** `validate-glossary` exit 0; `reconcile-drafts --dry-run` -> apply; `align-glossary-v4 --dry-run` -> apply; `0` playable unit name hilang di `0_MasterDB/`; uji launcher & Live Dashboard saat Collect berlangsung; `prune-db --vacuum`.
