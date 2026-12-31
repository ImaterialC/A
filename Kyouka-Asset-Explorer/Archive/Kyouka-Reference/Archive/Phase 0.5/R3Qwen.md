Saya sudah melihat struktur repositori. Sekarang saya akan membaca seluruh dokumen master plan v1.4 secara mendalam.
# Review & Penyempurnaan Master Plan Kyouka v2 (v1.4 → v1.4.1)

Saya sudah membaca **seluruh paket v1.4** (00–05 + 9 prompt) dan memverifikasi silang ke repo live (`Kyouka-Asset-Explorer`, `priconne-asset-extractor`, tree GitHub, PR #1, `resolver-rule-table.md`, `modules/story_codec.py`, dan kedua file test). Kesimpulan: **arsitektur dan disiplin eksekusinya sangat matang (~90% siap)**, tetapi ada **1 blocker fatal + beberapa jebakan yang hampir pasti memicu G2 stop / ronde revisi** kalau tidak ditambal dulu. Di bawah ini kritik berbasis bukti + patch siap-tempel (bahasa Inggris, sesuai G4), diurutkan prioritas.

---

## 0. Fakta live yang mengubah preflight

| Item | Status plan | Fakta live (saya cek) | Aksi |
|---|---|---|---|
| KAE PR #1 | "OPEN, merge dulu" | **Sudah MERGED** 2026-11-30 12:57 UTC (`merge_commit_sha 19a30be`) | Preflight langkah 1 cukup `git pull`; hapus instruksi "merge PR #1" |
| `tests/test_manifest_parser_fixture.py` | dikhawatirkan break saat cleanup | **Self-contained** (definisi parser sendiri, tanpa import legacy) | Aman dipertahankan; tidak perlu merge ke Commit 4 |
| `tests/test_story_codec_characterization.py` | migrasi Commit 2 | `from modules.story_codec import ...` | Urutan Commit 2 → Commit 3 di plan **sudah benar**; jangan dibalik |
| Fungsi codec legacy | whitelist port | Nama fungsi cocok (`parse_story`, `decode_arg`, `escape_arg`, `story_to_text`, `text_to_recs`, `build_story_bytes`, `StoryCodecError`, dll.) | Tambahkan "beserta private helper & konstanta terkait" agar `command_name/command_id/command_category/_invert_every_third_byte/_ESC_MAP` tidak tercecer |

---

## 1. BLOCKER — kontradiksi Resolver (wajib fix sebelum Phase 2)

**Ini temuan paling penting.** Seluruh paket (02 §5, 01 §3.3, prompt PHASE_2, 03 §7.11, 04 B1) asserting bahwa rule berikut **VERIFIED `cdn_mapping`**: `UNIT-01, UNIT-02, EVENT-02, VISUAL-01, ITEM-01`, dan `EVENT-01 = DISABLED`.

**Tabel sumber-kebenaran aktual** di `docs/audit/resolver-rule-table.md` (main, pasca-PR #1) berkata lain:

| Rule | Klaim plan | Fakta di file |
|---|---|---|
| UNIT-01 | VERIFIED cdn_mapping | **DISABLED** ("unit/prefab filename mapping not verified") |
| UNIT-02 | VERIFIED, join `unit_id/100` "verified Phase 0b" | **DISABLED**; join aktual `story_detail JOIN story_data`; provenance: hop `love_chara` **gagal** (`no such column: d.unit_id`) |
| EVENT-01 | DISABLED | **VERIFIED** tapi pattern prosa `"event-specific hatsune_* unresolved"` |
| EVENT-02 | VERIFIED cdn_mapping | **VERIFIED** tapi pattern prosa `"event-specific shiori_* unresolved"` |
| VISUAL-01 | VERIFIED cdn_mapping | **DISABLED** ("still asset prefix unresolved") |
| ITEM-01 | VERIFIED, 2 statement | **DISABLED**; tabel menyebut **3** tabel (`item_data`, `equipment_data`, `room_item.id`) |
| STORY-01/02/03, DATE-01 | sesuai | ✅ sesuai |

Konsekuensi kalau dieksekusi apa adanya:
- Test parity PHASE_2 §2.4 yang *hardcode* "`EVENT-02 = cdn_mapping`, `EVENT-01 = DISABLED`" **pasti FAIL** terhadap file asli.
- Lock 1 PHASE_2 mewajibkan binding UNIT/VISUAL/ITEM, padahal di lock yang sama tertulis *"Disabled rules have no executable binding"* → **kontradiksi internal → G2 stop**.
- §7.11 mewajibkan SQL UNIT-02 `unit_id/100` yang justru **tidak terverifikasi** di tabel.
- Tidak ada fase yang boleh mengedit `docs/audit/resolver-rule-table.md` (Allowed Files 1A/2 tidak memuatnya), jadi file tidak akan "menyesuaikan diri".

**Patch (prinsip evidence-first plan sendiri): turunkan teks plan agar cocok file, bukan sebaliknya.**

**(a) Ganti daftar di 02 §5 / 01 §3.3 menjadi:**
```text
- kind="cdn_mapping" (VERIFIED + concrete pattern): STORY-01, STORY-02, STORY-03.
- kind="context_only" (VERIFIED + N/A): DATE-01.
- DISABLED in table (enabled=False, no binding): UNIT-01, UNIT-02, STORY-04,
  VISUAL-01, SKILL-01, ITEM-01, DIALOGUE-01.
- VERIFIED but prose/non-concrete pattern (EVENT-01, EVENT-02): classified
  cdn_mapping, then pattern validation fails -> disabled-for-run with a
  structured warning (per §7.4). No executable binding.
```

**(b) Ganti bullet parity pertama PHASE_2 §2.4:**
```text
1:1 Parity Assertion: dynamically parse the first 7-column table and assert the
runtime registry's rule IDs, enabled flags, and kinds exactly match the
deterministic derivation from that table. Do NOT hardcode any rule ID, status,
or count in the test.
```

**(c) Ganti PHASE_2 "Execution Locks" butir 1:**
```text
Resolver: Markdown Exact Join SQL cells are sample evidence, never executable.
Implement parameterized resolver.RULE_BINDINGS in Python. Provide bindings ONLY
for rules that are VERIFIED with a concrete CDN pattern in the current table
(currently STORY-01/02/03 single-table story_id lookups) plus the DATE-01 static
context allowlist. DISABLED rules and VERIFIED-with-prose-pattern rules
(e.g. EVENT-01/EVENT-02) have NO executable binding and are disabled with a
structured warning. Do NOT implement UNIT-01/UNIT-02/VISUAL-01/ITEM-01 bindings
unless the table is first upgraded with verified evidence (optional Phase 0c).
```

**(d) 03 §7.11:** sisakan bentuk SQL wajib hanya `STORY-01/02/03` + allowlist `DATE-01`; pindahkan blok UNIT/VISUAL/ITEM ke catatan berlabel *"Future — inactive until resolver table upgraded"* (atau hapus). Hapus klaim "verified in Phase 0b" untuk hop `unit_id/100`.

> Catatan: klasifikasi **texture** untuk `a/storydata_still_*` / `spine_still_*` di Phase 1B tetap valid (itu bukti *path* manifest, bukan bukti *join* DB→path). Jangan tertukar dengan VISUAL-01.

---

## 2. BLOCKER kecil — bug config kanonik (copy-paste langsung rusak)

**(a) Regex glossary rusak** di 03 §3.2: `"^a/storydata_(d+).unity3d$"` (backslash hilang, titik tak di-escape → tak akan match ID numerik). Ganti:
```json
"regex": "^a/storydata_(\\d+)\\.unity3d$"
```

**(b) `tree_rules.json` §3.3 belum memuat prefix still** yang diwajibkan §7.13. Sisipkan **sebelum** `a/storydata_`:
```json
{"prefix": "a/storydata_still_",       "group": "textures_ui", "subfolder": "Story Stills"},
{"prefix": "a/storydata_spine_still_", "group": "textures_ui", "subfolder": "Spine Stills"},
```
Tanpa ini, executor yang menyalin §3.3 verbatim akan salah mengklasifikasi still sebagai ADV story.

---

## 3. HIGH — jebakan yang memicu revisi / G2 loop

| # | Masalah | Lokasi | Patch ringkas |
|---|---|---|---|
| 3.1 | **`requires-python` bercabang**: PHASE_1A `>=3.12,<3.13` vs 01 §2 & 02 §1 `>=3.11,<3.15` | 01, 02, 1A | Tetapkan **satu**: `>=3.12,<3.13` (hanya 3.12 yang diuji). Ubah wording 01/02 jadi "Python 3.12 (tested); pyproject is authoritative". |
| 3.2 | **Spesifikasi GUI yatim**: layout 3-panel, toolbar, search bar 3-scope, daftar Smart Views ada di 01 §3.1 — tapi 01 **dilarang dimuat** saat implementasi; prompt 5B-1/2 tidak memuatnya & tidak ada yang memiliki "unified search bar" | 5B-1, 5B-2 | Tambahkan blok "GUI Facts" ringkas ke 5B-1 (toolbar: DB status+Update, CDN status+Sync, Delta badge, search `[Catalog|DB→CDN|Extracted]`, Settings; panel 17/63/20; Smart Views: New&Modified, Database-Linked, Main/Bond/Event/Side, Textures&UI, Movies[opt-in]; kolom badge BepInEx opsional). **5B-1 memiliki shell toolbar + scope Catalog; 5B-2 menyambung scope DB→CDN (resolver+fts) & Extracted (extracted_fts).** |
| 3.3 | **Fitur P1 `export_raw_rows()` tanpa pemanggil** (CLI hanya sync/delta/fetch; GUI tak menyebut) → fitur mati | 5A | Tambah subcommand kecil: `kyouka export-db --table <name> [--query-hit ...] --format csv|json|sql --out <path>` (read-only, tanpa `*_translation`). Tombol export GUI opsional di 5B-2. |
| 3.4 | **PyInstaller lazy-import trap**: `main.py` lazy-import `cli`/`ui`; entry GUI = `main.py` langsung → risiko `ModuleNotFoundError` beku & masalah `sys.path` | 6 | Tambah `src/kyouka/gui_entry.py` (mirror `cli_entry.py`: `freeze_support()` lalu `from kyouka.main import main; main()`); spec pakai `gui_entry.py`+`cli_entry.py`, `pathex=['src']`, `hiddenimports=['kyouka.cli','kyouka.ui.main_window']` + `collect_submodules('kyouka')`. Smoke ProcessPool 1-item sudah wajib — pertahankan. |
| 3.5 | **Smart View "Textures & UI" vs `asset_class`**: lock 1B hanya mengklasifikasi icon2/unit2→texture; `bg2`/`still2` → `other`, padahal tree group textures_ui memuat bg2/still2 | 1B, 5B-1 | Definisikan Smart View "Textures & UI" berdasarkan **keanggotaan manifest/tree-group** (icon2, unit2, bg2, still2 + prefix still), **bukan** `asset_class`. |
| 3.6 | **Path absolut tidak diatur**: preflight dual-drive mengimplikasikan cache/workspace bisa beda drive, tapi §3 hanya path relatif | 03 §3, 1B | Satu kalimat: "Absolute `paths.*` values are honored as-is; relative values resolve against `get_runtime_root()`." |

---

## 4. MEDIUM/LOW — polesan anti-gesekan (murah, cegah loop)

- **Terminologi**: PHASE_4 `reports.py` masih menulis "First Observed" → ganti **"First Seen"** (konsisten v1.4).
- **Kolom FTS yang dikecualikan**: samakan ke `start_time, end_time, shop_start, shop_end` di 03 A5 & PHASE_2 (bukti DATE-01 memuat `shop_start/shop_end`).
- **Model lintas fase**: tambahkan `SelectionSpec` & `ResolvedContext` ke daftar dataclass `core/models.py` di 1B (saat ini hanya disebut di lock), supaya Phase 2/5B import dari satu tempat.
- **Perintah install ganda** di 1A (`pip install -e ".[dev]"` vs exit-gate `--no-deps -e .`): kanonikkan satu; exit-gate cukup verifikasi `py -3.12 -m kyouka --version`.
- **Header versi**: judul 02/03/04 & 01 masih "v1.3" → retile "v1.4" agar executor tidak ragu dokumen mana yang otoritatif.
- **Mekanika lint G4** (Phase 6) rentan false-positive → beri algoritma pasti: lint komentar/docstring via `tokenize` di `src/`+`tests/` (string literal bebas); CJK di docs hanya boleh dalam code-span/tabel/nilai glossary; kecualikan `docs/audit/`, `.github/`, `.gdrive-sync-filter`; daftar token Indonesia pakai word-boundary eksplisit.
- **Catatan README (Phase 6)**: (a) job queue tidak persist antar-restart (resume via `.part` + inventory + re-selection); (b) `data/db/history/` + snapshot keep-all tumbuh ~puluhan MB/minggu — pruning di Parking Lot.
- **Struktur repo 01 §4** belum memuat `core/selection.py`, `delta/jobs.py`, `cli_entry.py`, `gui_entry.py` → tambahkan (drift kosmetik; Allowed Files tetap otoritatif).

---

## 5. Keputusan owner opsional — "Phase 0c" (jangan diselundupkan ke Phase 2)

Kalau Anda *ingin* mapping UNIT/VISUAL/ITEM/EVENT aktif (ikon unit, still, item/equipment, event), itu **fitur bernilai** tapi **belum terverifikasi**. Cara benar sesuai filosofi plan:

1. Tugas kecil terpisah (owner-run, 1 skrip): query `master.db` lokal + cek hit manifest live untuk pola kandidat; catat bukti.
2. Update `docs/audit/resolver-rule-table.md` via PR (status/pattern/provenance) — **sebelum** Phase 2.
3. Phase 2 parity otomatis mengikuti file; binding baru ditambahkan hanya untuk rule yang naik jadi VERIFIED+concrete.

**Default demi "tanpa revisi": jalankan tanpa 0c** (hanya STORY-01..03 + DATE-01 aktif). Registry binding tetap dirancang extensible sehingga upgrade nanti = tambah entri, bukan refactor.

---

## 6. Rekomendasi penghematan token (tujuan utama Anda)

Paket memaksa tiap sesi memuat `03_SHARED` (**34 KB ≈ 8–9 ribu token**) yang masih berisi **body v1.3 + overlay v1.4 yang saling bertentangan** (mis. reverse index singular vs list; §3.3 vs §7.13; daftar resolver di §5 vs §7.11). Executor harus merekonsiliasi mental tiap sesi → boros token & rawan salah.

**Saran tunggal berdampak terbesar:** lakukan **satu pass konsolidasi editorial → v1.4.1** yang *melipat overlay ke body, menghapus teks v1.3 yang sudah superseded, dan menerapkan patch §1–§4 di atas*. Ini bukan redesign (semua keputusan produk tetap), dan bisa memangkas ~30–40% ukuran 03. Prompt singkat untuk pass itu:

```text
Fold every "v1.4 Binding Overlay/Clarifications/Locks" section into the main body
of 01/02/03/04 and the phase prompts; delete superseded v1.3 wording; apply the
attached v1.4.1 patch list verbatim; keep all product decisions, CUT list, schema,
and guardrails unchanged; output clean files titled v1.4.1. No new features.
```

Setelah itu, urutan eksekusi **tidak berubah** (1A→1B→2→3→4→5A→5B-1→5B-2→6) dan tiap sesi cukup memuat 03 yang sudah ramping + prompt + G8 sebelumnya.

---

## 7. Checklist kesiapan eksekusi (final)

- [ ] `git pull` KAE (PR #1 sudah merged) — preflight lokal tag `legacy-v1-archive` + ZIP tetap diverifikasi di mesin Windows (plan benar: jangan asumsikan dari dokumen).
- [ ] Terapkan patch **§1 (resolver)** — blocker.
- [ ] Terapkan patch **§2 (regex glossary + prefix still)** — blocker.
- [ ] Terapkan patch **§3.1–3.6** (requires-python, GUI facts/search ownership, export-db, gui_entry/hiddenimports, smart-view textures, path absolut).
- [ ] Terapkan polesan **§4** (murah).
- [ ] Putuskan **§5 Phase 0c**: default *skip*.
- [ ] (Disarankan) konsolidasi **§6 → v1.4.1**, lalu eksekusi.

**Verdict:** dengan patch di atas, paket ini layak dieksekusi efisien dan tepat sasaran. Tanpa patch §1 dan §2, Phase 2 dijamin berhenti di test parity/binding dan config glossary/tree akan salah sejak Commit 1 — persis ronde revisi yang ingin Anda hindari.

Kalau Anda mau, saya bisa langsung menuliskan **file 03_SHARED v1.4.1 hasil konsolidasi lengkap** (siap commit ke `Kyouka-Reference`) atau **diff per-file** untuk seluruh patch di atas — tinggal pilih format yang paling hemat token untuk alur kerja Anda.