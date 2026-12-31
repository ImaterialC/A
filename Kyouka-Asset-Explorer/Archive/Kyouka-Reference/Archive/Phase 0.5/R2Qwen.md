Saya sudah melihat struktur repositori. Sekarang saya akan membaca isi draft rencana v1.3 dan kritik putaran pertama secara detail.
Saya sudah membaca seluruh paket v1.3 (`00_`–`04_` + 7 prompt fase), keempat audit R1, tabel resolver aktual di repo target (termasuk diff commit `8d792cf`), dan kode prior-art PAE. Berikut kritik putaran kedua — fokus pada temuan **baru** yang belum ditutup v1.3, plus verifikasi singkat bahwa patch R1 benar-benar mendarat. Semua usulan teks untuk disisipkan ke dokumen saya tulis dalam Bahasa Inggris agar patuh G4.

```markdown
# R2 — Audit Putaran Kedua: Kyouka v2 Master Plan & Phase Prompts v1.3
**Auditor:** Claude (holistic, repo-verified) · **Tanggal:** 2026-11-30
**Baseline:** KAE-UNIFY-004 v1.3 + 02_PHASE0_VERIFIED_BASELINE + 03_SHARED_CODEX_RULES
**Repo cross-check:** ImaterialC/Kyouka-Asset-Explorer @ 8d792cf (resolver-rule-table.md),
ImaterialC/priconne-asset-extractor (dataminer.py, version_finder.py, cysp2skel.py)
**Keputusan owner yang TIDAK dibuka kembali:** stack terkunci, CUT list, O1=D1, O2 PARKED,
T5 PARKED, T8 APPROVED, English-only. Tidak ada usulan ganti bahasa/arsitektur.

---

## 0. Verifikasi Penutupan R1 (sudah benar di v1.3 — jangan diutak-atik)
- B1 status resolver: diff 8d792cf MENGUBAH tabel ke Phase 0b (UNIT-01/02, VISUAL-01,
  ITEM-01, EVENT-02 = VERIFIED; EVENT-01, SKILL-01, DIALOGUE-01, STORY-04 = DISABLED;
  DATE-01 = VERIFIED/N/A). Sudah selaras dengan 02_ §5. ✔
- B2 endpoint 3-pool, B3 prefix icon_icon_*, B4 surrogateescape, B5 get_resource_path. ✔
- C1 editable install + pythonpath, C2 archive first-update, C3 IS NOT + quote_ident +
  EXCEPT fallback, C4 recursive guard + extracted_fts boundary, C5 media staging. ✔
- Split 5A/5B + §6 Public Interface Summary (token discipline). ✔
- A2 estertion-first + cooldown + bounded HEAD (menggantikan brute-force 30-paralel PAE). ✔
- Parser "first 7-column table only" aman terhadap tabel bukti 4-kolom. ✔

Catatan: raw-fetch saya sempat menampilkan tabel LAMA (cache); diff commit adalah sumber
kebenaran. Status di repo SEKARANG sudah Phase 0b. Jangan revert.

---

## 1. BLOCKER (wajib sebelum Phase 2 dieksekusi; patch di 03_ sebelum freeze)

### R2-B1 — Kolom "Exact Join SQL" berisi query SAMPEL, bukan template terparameter
**Lokasi:** docs/audit/resolver-rule-table.md (kolom ke-3) ↔ 03_ §5 A1 ("Zero guessed SQL")
↔ PHASE_2 §1.4.1–1.4.2.
**Masalah:** Isi kolom SQL adalah bukti verifikasi dengan `LIMIT 1` / `WHERE u.unit_id=100101`
/ `WHERE event_id=20001`. Contoh nyata:
  UNIT-02: `... JOIN story_detail s ON s.story_group_id=(u.unit_id / 100) WHERE u.unit_id=100101;`
A1 memerintahkan "setiap join rule MUST come from the table" + "zero guessed SQL", tetapi
tidak menyatakan apakah Codex harus (a) menjalankan SQL itu verbatim, atau (b) membangun
query terparameter dari kondisi join. Akibat ambigu:
  - Jika verbatim → resolver hanya me-resolve unit 100101 / event 20001 (rusak total).
  - Jika improvisasi → melanggar A1/G2 → Codex stall atau membakar token menebak.
Ini bukan masalah hitungan rule (sudah ditutup R1); ini masalah *eksekutabilitas* SQL.
**Patch (sisipkan ke 03_ §5 A1 dan PHASE_2 §1.4.1):**
```text
A1 clarification — SQL column semantics:
The "Exact Join SQL" column is VERIFICATION EVIDENCE, not an executable template.
It contains sample filters (WHERE <id>=...) and LIMIT 1 used during Phase 0b probes.
The resolver MUST NOT execute these sample clauses verbatim.
Instead, derive a parameterized query from the documented join condition in
"Tables & Columns" + the ON clause, binding the runtime entity ID as a parameter.
Strip any trailing LIMIT/WHERE sample-id clauses. Never interpolate user values.
"Zero guessed SQL" means: only join conditions present in the table may be used;
no new tables/columns/joins may be invented.
```
**Patch alternatif lebih hemat token (direkomendasikan):** hasilkan artefak mesin
`config/resolver-rules.json` dari tabel terverifikasi (satu kali, Phase 0b), berisi
`{rule_id, kind, enabled, joins:[{left,right,on}], patterns:[...], params:[...]}`.
MD tetap single-source-of-truth manusia; JSON adalah turunan deterministik yang di-load
resolver. Tambahkan test parity JSON↔MD. Ini menghilangkan kebutuhan Codex menafsirkan
SQL sampeL sama sekali.

### R2-B2 — Grammar template CDN Pattern tidak didefinisikan untuk sel nyata
**Lokasi:** resolver-rule-table.md kolom "CDN Pattern" ↔ PHASE_2 §1.4.1 (klasifikasi
`cdn_mapping`) ↔ PHASE_1/03_ (tidak ada grammar placeholder).
**Masalah:** Sel nyata mengandung bentuk yang tidak bisa diparse "concrete pattern" naif:
  - UNIT-01: `a/unit_chara_name_<unit_id//100>.unity3d`  → ada ARITMATIKA `//100`.
  - VISUAL-01: `a/storydata_still_<still_id>.unity3d` **and**
    `a/storydata_spine_still_<still_id>.unity3d` → DUA pattern dalam satu sel.
  - ITEM-01: `a/icon_icon_item_<item_id>.unity3d`; `a/icon_icon_equipment_<equipment_id>.unity3d`
    → dua pattern dipisah `;`.
  - EVENT-01 (DISABLED): `hatsune_<event_id> unresolved` → sel berisi PROSA.
Tanpa grammar terkunci, Codex akan mengarang parser ekspresi mini (token burn + bug).
**Patch (sisipkan ke PHASE_2 §1.4.1 + 03_ §5 A1):**
```text
CDN Pattern template grammar (locked):
- A cell may contain MULTIPLE patterns separated by ";" or " and ". Split into a list.
- Placeholder syntax: <column> or <column//N> (integer floor division by literal N).
  No other expressions are permitted. Evaluate //N with Python int //.
- A pattern is "concrete" iff every non-placeholder char matches [a-z0-9_/.] and it
  ends with ".unity3d". Cells containing prose (e.g. "unresolved", "not verified")
  are NEVER concrete; such a VERIFIED row must be treated as context_only and logged.
- Emit one candidate path per pattern per bound entity row; verify each against
  cdn_entries (Anti-404) independently.
Mandatory unit tests using the REAL rows: UNIT-01 (//100), VISUAL-01 (dual "and"),
ITEM-01 (dual ";"), EVENT-01 (prose -> never a candidate).
```

---

## 2. CONTRACT MISMATCH / EDGE-CASE GAP (tinggi; patch sebelum fase terkait)

### R2-C1 — Rebuild FTS5 tidak pernah menghapus baris lama → duplikasi hits
**Lokasi:** 03_ §5 A5 + PHASE_2 §1.3.2 ("clears fts_meta first, populates chunks").
**Masalah:** Tidak ada satu kalimat pun yang memerintahkan `DELETE FROM fts_db_text`
di awal rebuild. R1 E9/E11 sudah meminta ini, tetapi v1.3 hanya menghapus fts_meta.
Setiap update master.db akan MENUMPUK baris indeks (duplikat hasil pencarian).
**Patch (PHASE_2 §1.3.2 Step 1):**
```text
Step 1 (single writer transaction): DELETE FROM fts_db_text;
  then set fts_meta db_status='building' and clear db_sha256.
Search behavior while status != 'ready': return an explicit "index is building/missing"
status object, NEVER partial hits. (Restores R1 E9/E11 intent.)
```

### R2-C2 — Target LIKE fallback <3-karakter & quoting FTS5 MATCH tidak spesifikasi
**Lokasi:** 03_ §5 A5 + PHASE_2 §1.3.3.
**Masalah:** "fall back to LIKE over indexed text columns" ambigu: scan master.db
(~ratusan tabel, lambat, di thread mana?) atau `fts_db_text.content`? Selain itu query
FTS5 MATCH dengan substring JP harus dibungkus kutip-ganda dan kutip internal di-escape;
ini tidak disebut (hanya escaping LIKE yang disebut).
**Patch:**
```text
<3-char fallback runs LIKE against fts_db_text.content ONLY (the indexed scope),
on the background worker, never a full master.db scan on the GUI thread.
If index status != ready, return the status object instead of searching.
FTS5 MATCH (>=3 chars): wrap the user query as a quoted FTS5 string, doubling any
embedded '"' characters; treat it as a substring phrase. Never pass raw user text
as MATCH syntax.
```

### R2-C3 — reindex_workspace() tidak bisa memulihkan md5 penuh dari nama folder
**Lokasi:** PHASE_5A §1.1.2 (`reindex_workspace`) ↔ PHASE_3 output `<md5_hash[:8]>`.
**Masalah:** Folder output memakai md5 TERPOTONG 8 hex. Mem-parse path untuk mendapat
`md5_hash` penuh akan menghasilkan kunci salah → dedup `(logical_path, md5_hash)` gagal.
**Patch:**
```text
reindex_workspace MUST resolve (pool, logical_path, md5_hash) by joining the scanned
output_path against StateStore.local_inventory.output_path. NEVER reconstruct the
full md5 from the truncated <md5[:8]> directory component.
```

### R2-C4 — Ambang mass-change menghitung url_only/size_only → alarm palsu
**Lokasi:** PHASE_4 §1.1.2.
**Masalah:** `modified_count` mencakup semua change_kind. CDN re-hash tanpa perubahan
konten (url_only) bisa memicu warning >20% / >5000 palsu. R1 M8 baru diadopsi separuh
(change_kind added, tetapi ambang tetap memakai total MODIFIED).
**Patch:**
```text
mass_change_warning uses content_count (change_kind=='content') ONLY.
Report url_only_count and size_only_count separately in the summary; they never
trigger the mass-change banner.
```

### R2-C5 — keep_raw_originals=False tidak terdefinisi & bertabrakan dengan D1 handoff
**Lokasi:** 01_ §3.4 + PHASE_3 §1.3.1 + PHASE_3 §1.4.
**Masalah:** Tidak ada titik pruning yang didefinisikan untuk cache saat
keep_raw_originals=False. Handoff D1 menyalin RAW dari cache; jika cache dipruning
sebelum handoff, handoff gagal. R1 E16 meminta test pruning; v1.3 belum mendefinisikan.
**Patch:**
```text
Pruning contract: when keep_raw_originals=False, delete the cache file ONLY after
the convert stage succeeds AND no pending handoff references that (pool, md5_hash).
Handoff always reads from the verified cache BEFORE any pruning. add a test:
convert->handoff->prune ordering, and prune never removes a handoff-pending raw.
```

### R2-C6 — Stage `workspace/raw/` ada di layout tetapi tidak ada penulisnya
**Lokasi:** 01_ §3.4 (`workspace/{raw,extracted,converted}`) vs PHASE_3 (hanya
extracted/converted + cache + handoff).
**Masalah:** `raw` muncul di diagram/layout tetapi tidak ada modul yang menulisnya →
Codex bingung apakah harus membuat fitur ekspor raw tambahan (scope creep).
**Patch:** hapus `raw` dari layout 01_ §3.4 dan 03_ (cache = satu-satunya penyimpan raw),
ATAU definisikan `workspace/raw/` sebagai tujuan salinan keep_raw_originals. Pilih satu;
samakan 01_, 03_, PHASE_3.

### R2-C7 — user_labels.json diperlakukan sebagai resource bundled read-only
**Lokasi:** 03_ §3 (get_resource_path list) + PHASE_6 §1.2.1 (bundle ke _internal).
**Masalah:** user_labels.json adalah override PENGGUNA (mutable). Jika di-resolve via
_MEIPASS dan dibundel ke _internal, edit pengguna hilang saat update / folder read-only.
**Patch:**
```text
config/user_labels.json is MUTABLE runtime state: resolve via get_runtime_root()/config/,
seeded from a bundled config/user_labels.default.json on first run. Do NOT bundle
user_labels.json into _internal as the live file. settings.json already follows this rule.
```

### R2-C8 — Semantik `cli fetch --filter <pattern>` tidak didefinisikan
**Lokasi:** PHASE_5A §1.2.2.
**Masalah:** `--filter` bisa glob/regex, terhadap field apa, dan apakah bisa mem-bypass
opt-in movie/audio. Tanpa definisi, Codex improvisasi; berisiko menyeleksi seluruh
storydata (T5) atau media opt-in secara diam-diam.
**Patch:**
```text
--filter is a case-sensitive glob over logical_path within the ACTIVE snapshot only.
It never bypasses movie/audio opt-in unless those classes are explicitly named by the
user. The T5 >500 MB bulk guard still applies to --filter selections. Document examples.
```

### R2-C9 — db_delta ATTACH URI & baseline NULL belum ditangani eksplisit
**Lokasi:** PHASE_4 §1.2.1.
**Masalah:** ATTACH dengan URI `?mode=ro&immutable=1` hanya berfungsi jika koneksi utama
dibuka `uri=True`. Juga master.db yang ditaruh manual (tanpa updater) punya
db_versions.archive_path NULL → tidak ada baseline; harus pesan graceful, bukan crash.
**Patch:**
```text
Open the diff connection as sqlite3.connect(":memory:", uri=True), then
ATTACH DATABASE 'file:<prev>?mode=ro&immutable=1' AS prev and likewise curr.
If the baseline archive_path is NULL/missing, return a clear "no DB baseline available"
result (not an exception) and skip DB delta in build_whats_new_summary().
```

### R2-C10 — Tabel klasifikasi asset_class hanya memberi contoh story
**Lokasi:** PHASE_1 Commit 4 §5 (classify asset_class) + 03_ (tidak ada tabel).
**Masalah:** Hanya `a/storydata_<id> -> story` yang dicontohkan. subtitle/text/texture/
movie/audio/other tidak punya aturan deterministik → improvisasi, terutama subtitle
(0 baris live). Ini memengaruhi default_stop_at, tree, dan preset.
**Patch:** tambahkan tabel klasifikasi eksplisit (pool + manifest_name + prefix logical_path)
ke PHASE_1/03_, mis. Sound->audio, Movie->movie, storydata2->story, icon2/bg2/unit2/still2
->texture, manifest subtitle/prefix tertentu->subtitle, sisanya->other; sertakan fallback.

### R2-C11 — local_inventory tidak punya aturan upsert → IntegrityError saat re-run
**Lokasi:** 03_ §2 DDL (PK pool,logical_path,md5_hash,stage) + PHASE_3 §1.1.3.
**Masalah:** Download/extract ulang aset yang sama menabrak PK; tidak ada ON CONFLICT.
**Patch:**
```text
All local_inventory writes use INSERT ... ON CONFLICT(pool,logical_path,md5_hash,stage)
DO UPDATE SET output_path=excluded.output_path, updated_at=excluded.updated_at.
```

---

## 3. MINOR POLISH + DISIPLIN TOKEN (murah, mencegah rework Codex)

### R2-M1 — Tidak ada test otomatis untuk batas dependensi 03_ §4 & G3
**Lokasi:** 03_ §4 ("strictly enforced") + PHASE_6 (G3 check hanya di akhir).
**Masalah:** "strictly enforced" tanpa test = tidak enforced. Pelanggaran baru ketahuan
di Phase 6 → rework mahal.
**Patch (tambahkan ke SETIAP fase, mulai Phase 1):**
```text
tests/test_architecture_boundaries.py: AST-scan imports of every src/kyouka package and
assert the allowed/forbidden edges in 03_ §4 (incl. story_codec zero UnityPy, pipeline
never imports db/delta/ui, cli never imports ui/PySide6). Run every phase.
tests/test_cut_absence.py: grep src/kyouka for reinject_db|master_patched|_translation|
auto_redirect|match_existing|custom_pattern -> assert zero. Run every phase (cheap).
```

### R2-M2 — Precedensi prefix tree tidak dinyatakan (longest-match)
**Lokasi:** 03_ §3.3 tree_rules.json (`a/icon_icon_unit_` vs `a/icon_unit_`) + PHASE_1.
**Patch:**
```text
Tree prefix matching: longest matching prefix wins; each logical_path belongs to exactly
one group; unmatched -> fallback_group. Deterministic for identical input+rules.
```

### R2-M3 — Koleksi native decoder & notices frozen tidak lengkap
**Lokasi:** PHASE_6 §1.2.1 ("etcpak/texture2ddecoder if present") + §1.2.2 notices.
**Masalah:** UnityPy 1.25 menarik secara transitif `texture2ddecoder`, `etcpak`,
`astc-encoder-py`, `brotli`, `lz4`, `attrs` [[3]][[4]]. Teksture Unity 6 priconne dapat
memakai ASTC; tanpa collect astc-encoder-py, frozen build gagal decode. Notices v1.3
hanya menyebut PySide6/UnityPy/Pillow/requests/lz4.
**Patch:**
```text
PyInstaller: --collect-data UnityPy AND collect-submodules/binaries for texture2ddecoder,
etcpak, astc-encoder-py, lz4, brotli. Add these to THIRD_PARTY_NOTICES.md with their
licenses. Record full transitive versions in 02_ Phase 0 baseline for reproducibility.
Add a frozen smoke that decodes a tiny synthetic ETC2/ASTC texture, not just --version.
```

### R2-M4 — Mekanisme pengecualian lint G4 masih kabur → false-positive memblokir rilis
**Lokasi:** PHASE_6 §1.4.2.
**Patch:**
```text
G4 lint concrete exemptions: config/glossary.json values, tests/fixtures/**, Japanese
inside inline-code/fenced blocks in docs, and lines marked "# JP-DATA". Scan .py
comments/docstrings and non-exempt string literals only. Never exempt whole directories.
```

### R2-M5 — Import UnityPy di top-level memperlambat CLI & spawn
**Lokasi:** PHASE_3 §1.2 (_unity_env / unity_ops).
**Patch:**
```text
Import UnityPy LAZILY inside extract/convert worker functions (after configure_unitypy()),
not at module import. Keeps `kyouka --help` fast and avoids loading UnityPy in the parent
CLI process. configure_unitypy() stays idempotent per process.
```

### R2-M6 — Keputusan update roboninon saat token versi/ETag absen
**Lokasi:** PHASE_2 §1.2.1 (T3: ETag/Last-Modified absent).
**Patch:**
```text
If Content-Disposition version token is missing OR active db_versions.db_version is NULL,
do not decide from HEAD alone: stream download, then dedup via ON CONFLICT(sha256).
HEAD only short-circuits when a comparable version token exists.
```

### R2-M7 — Fitur PAE `.skel`/Spine SD & storydata.bytes->json hilang tanpa status
**Lokasi:** prior-art priconne-asset-extractor (cysp2skel.py, story_deserializer.py) vs
01_ CUT/Parking Lot.
**Masalah:** Kyouka v2 mengklaim "menggantikan legacy scripts", tetapi rekonstruksi
`.skel` dari `.cysp` (SD unit) dan konversi storydata.bytes->json milik PAE tidak masuk
CUT maupun Parking Lot → ambigu, dan klaim penggantian tidak jujur.
**Patch (owner sign-off):**
```text
Add to Parking Lot: "Spine .skel reconstruction from .cysp (PAE cysp2skel) and
unitanimation cysp assets — PARKED, owner sign-off to re-open." Document that Kyouka v2
story convert uses the v1 lossless .txt codec (distinct from PAE storydata.bytes->json).
```

### R2-M8 — Verifikasi "dedup PR" benar-benar mendarat + pin PySide6
**Lokasi:** 00_ §2 pre-flight + diff 8d792cf.
**Masalah:** Diff 8d792cf masih menampilkan DUA tabel bukti 4-kolom yang hampir identik
("Phase 0b live cross-check evidence" muncul dua kali). Parser first-7-col aman, tetapi
klaim pre-flight "PR deduplicating" harus benar. PySide6>=6.7 tanpa upper bound berisiko
drift API Qt.
**Patch:**
```text
Verify the merged PR actually removed the duplicate evidence table; if not, dedup now
(cosmetic; parser already safe). Pin PySide6 to a known-good range (e.g. >=6.7,<6.11)
and record the exact installed version in the Phase 5B Exit Report.
```

### R2-M9 — Disiplin token tambahan (langsung mengurangi kuota Codex)
**Lokasi:** 00_ §4 + 03_ G8.
**Patch:**
```text
Per-phase "Files You May Touch" allowlist; forbid opening 01_/02_/04_ during execution
(prompts are self-contained). Resolve unknown prior-phase interfaces via short
`python -c "import inspect,kyouka.x; print(inspect.signature(...))"` one-liners, never
by reading whole prior modules. Cap pytest output to the last 15 lines + failure
tracebacks only. Add a fast `ruff check` (or pyflakes) before pytest to catch unused
imports/boundary slips cheaply and cut iteration loops.
```

---

## 4. Daftar Patch Berurutan & Verdict

**Sebelum freeze paket (patch docs bersama):**
1. 03_ §5 A1 + PHASE_2 §1.4 → R2-B1 (semantik SQL) + R2-B2 (grammar pattern). [BLOCKER]
2. 03_ §5 A5 + PHASE_2 §1.3 → R2-C1 (DELETE fts) + R2-C2 (LIKE target & MATCH quoting).
3. 01_ §3.4 + 03_ + PHASE_3 → R2-C6 (stage raw) + R2-C5 (pruning/handoff).
4. 03_ §3 + PHASE_6 → R2-C7 (user_labels runtime).
5. Tambahkan R2-M1 (boundary + CUT test) ke semua fase; R2-M9 (token) ke 00_/03_.

**Phase 1 (boleh jalan setelah patch higiene di atas):**
6. PHASE_1 → R2-C10 (tabel asset_class) + R2-M2 (longest-prefix).

**Phase 2:** R2-B1, R2-B2, R2-C1, R2-C2, R2-M6 (+ R2-M3 baseline versi transitif).
**Phase 3:** R2-C5, R2-C6, R2-C11, R2-M5.
**Phase 4:** R2-C4, R2-C9.
**Phase 5A:** R2-C3, R2-C8.
**Phase 5B/6:** R2-M3, R2-M4, R2-M8.
**Owner sign-off:** R2-M7 (PARK .skel).

### Verdict: **REVISE BEFORE EXECUTION** (patch teks kecil, bukan redesign)
- **Phase 1 TIDAK terblokir** oleh temuanresolver; boleh dimulai setelah patch higiene
  (R2-M1/M2/M9/C10/C6/C7) mendarat.
- **Phase 2 WAJIB menunggu R2-B1 & R2-B2** (kontrak resolver) + R2-C1/C2 (FTS). Tanpa ini
  Codex akan stall di G2 atau membakar token menebak SQL/grammar — persis kegagalan yang
  ingin dihindari.
- Semua temuan lain adalah patch kalimat/satu-paragraf; tidak ada perubahan stack,
  arsitektur, atau keputusan owner yang terkunci.

**Yang saya pertahankan (sudah benar):** single-writer SQLite + WAL, reader-lease
immutable master.db, content-addressed MD5 cache + in-flight dedupe, ProcessPool spawn +
BrokenProcessPool replay, D1 RAW handoff, delta CDN/DB independen (A7), split 5A/5B,
§6 Interface Cheat Sheet, dan seluruh keputusan owner terkunci.
```

**Ringkasan untuk Anda (di luar block):** dua temuan paling bernilai yang **belum** ditangkap keempat audit R1 adalah **R2-B1** (kolom SQL di tabel resolver ternyata query sampel ber-`LIMIT 1`/`WHERE id=...`, bukan template terparameter — ini akan membuat Codex要么 stall要么 resolver hanya jalan untuk satu ID) dan **R2-B2** (sel CDN Pattern nyata berisi aritmatika `<unit_id//100>`, dua pattern per sel, dan prosa — grammar-nya belum dikunci). Keduanya saya verifikasi langsung dari diff commit `8d792cf`, bukan dari ringkasan. Sisanya (FTS tidak `DELETE` baris lama, ambang mass-change, pruning cache vs handoff, `user_labels.json` ikut dibundel, native decoder ASTC kurang di-collect) adalah gap konkret yang murah diperbaiki sekarang dan mahal jika dibiarkan sampai fase akhir.

Sumber klaim dependensi UnityPy: [[3]] https://github.com/richvam/NBA-Bounce-Mod-Manager dan [[4]] https://github.com/richvam/NBA-Bounce-Mod-Manager/blob/main/README.md (daftar dependensi auto-installed UnityPy 1.25.0: `etcpak`, `texture2ddecoder`, `astc-encoder-py`, `brotli`, `lz4`).

Mau saya lanjutkan dengan **menuliskan patch final siap-tempel** untuk `03_SHARED_CODEX_RULES_AND_CONTRACTS.md` dan `PHASE_2` (dua blocker itu) supaya Anda bisa langsung commit ke repo referensi sebelum eksekusi Codex?