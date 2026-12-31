### ASSISTANT
Saya sudah melihat gambaran repo asli dan struktur foldernya. Sekarang saya akan membaca isi lengkap masterplan dan daftar semua file prompt/annex agar kritiknya berbasis isi aktual, bukan tebakan.
Saya sudah membaca seluruh paket v1.5 (6 dokumen inti + 11 annex + 11 prompt), membandingkannya dengan kode legacy KAE, dan **memverifikasi langsung ke CDN live Cygames serta blob Git asli** — bukan sekadar membaca draft. Hasilnya: rencana ini sudah ~90% siap eksekusi; arsitekturnya matang. Ada beberapa cacat spesifik yang kalau dibiarkan akan memicu G2 stop / rework di sesi awal. Di bawah ini kritik yang sudah saya saring agar Anda cukup menambal poin-poin ini lalu eksekusi sekali jalan.

## 1. Yang SUDAH terverifikasi benar — jangan "diperbaiki"

Supaya Anda tidak membuang token mengubah hal yang sudah tepat:

- **Tabel resolver sumber cocok dengan klaim v1.5.** Blob asli `docs/audit/resolver-rule-table.md` (sha `0b12a197…`, 7068 byte) memang menandai UNIT-01/02, STORY-01/02/03, EVENT-02, VISUAL-01, ITEM-01 = VERIFIED dengan pola konkret; EVENT-01, SKILL-01, DIALOGUE-01, STORY-04 = DISABLED; DATE-01 = context_only. ⚠️ Catatan penting: `raw.githubusercontent.com` sempat menyajikan **versi cache basi** (tabel Phase 0 lama yang DISABLED). Preflight Anda harus memverifikasi lewat **git/blob lokal**, bukan URL raw.
- **Urutan kolom CSV manifest v1.5 benar** (live: `path, md5(32hex), url_hash(16hex), group, size,` + kolom kosong trailing). Justru modul legacy `cdn_bridge.py` yang salah (membaca size dari kolom "every"). Fixture `test_manifest_parser_fixture.py` yang Anda pertahankan sudah benar.
- **URL pool berbasis `url_hash` valid.** Saya unduh bundle yang sama lewat dua bentuk: `/dl/pool/AssetBundles/5e/5e15c968…` (md5) dan `/dl/pool/AssetBundles/b5/b55b00b19a7766a5` (url_hash) — **keduanya mengembalikan biner UnityFS identik**. Jadi skema v1.5 (URL=url_hash, cache/integrity=md5) sah.
- **Normalisasi prefix `manifest/` wajib untuk data live** (index live memang berprefix `manifest/…`), bukan sekadar fixture legacy. Sudah ditangani v1.5.
- **Pin `UnityPy>=1.25.0,<1.26.0` valid** — PyPI terbaru 1.25.4, `requires_python>=3.8`.
- Endpoint Movie/Sound ada di path yang didokumentasikan; baris movie memang tidak memuat subtitle (konsisten dengan Phase 0b).

## 2. WAJIB ditambal sebelum Phase 1A (HIGH)

**H1 — Phase 1A menyuruh membuat config yang skemanya tidak boleh ia baca.**
`ANNEX_PHASE_1A` memerintahkan membuat `settings.default.json`/`tree_rules.json`/`presets.json` *"with the schema in ANNEX_PHASE_1B"*, padahal sesi 1A hanya load CORE_RULES + ANNEX_1A + prompt. JSON kanonik hanya ada di ANNEX_1B → 1A akan menebak atau G2.
**Fix (pilih satu, rekomendasi a):** (a) pindahkan pembuatan settings/tree/presets ke **Phase 1B** (1A hanya `glossary.json`); revisi allowed-files + task 6 prompt 1A dan bagian "Config responsibility" ANNEX_1A. Atau (b) salin blok JSON kanonik ke ANNEX_1A.
**Sekalian:** skema `glossary.json` tidak didefinisikan di mana pun. Tetapkan skema minimal di ANNEX_1A atau instruksi port dari `modules/glossary.py` legacy (file tunggal).

**H2 — `version_probe_step=10` salah; semantik 403 belum ditegaskan.**
Bukti live: `10071700` & `10071800` ada; `10071710` & `10071900` → **403 S3 AccessDenied**. Artinya increment **+100**, dan **objek hilang = 403 (bukan 404)**.
**Fix:** `cdn.version_probe_step = 100`. Di ANNEX_1B (discovery) & ANNEX_3A tegaskan: 403 S3 = tidak ada → probe skip/stop, downloader terminal `unavailable`. Tambah: estertion bisa **lag** (saya dapat `10071700` padahal CDN sudah `10071800`) → setelah versi estertion terverifikasi, probe maju +step beberapa kali untuk menangkap versi terbaru.

**H3 — Grammar resolver tidak mendukung zero-padding story ID.**
Manifest live memuat `a/storydata_0000011.unity3d` (7 digit, zero-padded) untuk id kecil, sedangkan grammar hanya `<column>` / `<column//N>`. Untuk `story_id` integer < 7 digit, path hasil substitusi tidak akan cocok → di-drop Anti-404 → story tutorial/common tak ter-resolve.
**Fix:** tambah specifier pad, mis. `<story_id:07d>` → `format(int(value),"07d")`; perbarui pola STORY-01/02/03 & UNIT-02 di tabel sumber (owner, dengan bukti) menjadi `a/storydata_<story_id:07d>.unity3d`; tambah test `story_id=11 → a/storydata_0000011.unity3d`. Preflight murah: cek `MIN(LENGTH(CAST(story_id AS TEXT)))` per tabel story — jika semua ≥7, padding tetap aman sebagai pengaman.

**H4 — `immutable=1` bisa membaca data basi dari DB WAL.**
Repo Anda **men-track `master.db-shm` (32KB) & `master.db-wal`** → DB owner pernah dalam mode WAL. `immutable=1` mengabaikan isi WAL → baris yang belum ter-checkpoint tidak terbaca.
**Fix:** (a) updater menormalkan DB staged ke `PRAGMA journal_mode=DELETE` sebelum promotion (ini salinan milik Kyouka, boleh) → active DB selalu bebas sidecar, immutable aman; (b) discovery legacy-root: baca header byte 18/19, jika WAL + sidecar non-empty buka `mode=ro` (bukan immutable), jangan sentuh original; (c) ATTACH DB aktif di ANNEX_4 ikut aturan ini. Tambah test.

**H5 — Guard bulk "T5 >500 MB" disebut tapi tidak didefinisikan.**
Prompt 5A & ANNEX_1B menyebut "T5"/">500 MB", tetapi tidak ada key config, definisi perilaku, maupun konfirmasi di GUI 5B-1.
**Fix:** definisikan `cdn.bulk_confirm_mb = 500` di settings + ANNEX_1B; tegaskan guard di `AppServices` preflight berlaku untuk **CLI (`--allow-bulk`/`--yes`) dan GUI (dialog konfirmasi)**; hapus label "T5" atau definisikan. Satu perilaku untuk kedua front-end.

## 3. Sebaiknya ditambal (MEDIUM, murah)

- **M1 — Characterization codec terlalu tipis.** Test legacy hanya 1 round-trip sintetis, padahal exit 1A menuntut byte-exact + surrogateescape. Tambah vektor: byte surrogateescape (0xDC80–0xDCFF), **marker escape PUA** (assert codepoint persis — karakter ini hilang bila disalin lewat renderer/LLM; port dari file di disk), trailing space/ideographic space, `unknown_<n>`, arg kosong, nama kategori sebagai arg.
- **M2 — Dispatch `story_detail → UNIT-02` ambigu.** UNIT-02 ber-key `unit_id`, bukan `story_id`. Perjelas di ANNEX_2B: dispatch per-hit `story_detail` = **STORY-01 saja**; konteks UNIT-02 untuk path story masuk lewat reverse-index scan `unit_data`. Ini mencegah implementer menulis lookup UNIT-02 `WHERE story_id=?` yang salah.
- **M3 — Kolom `fts_db_text.entity_type/entity_id` tak terdefinisi.** DDL 1B punya 6 kolom; ANNEX_2B hanya menyebut 4. Karena FTS meng-index semua kolom, definisikan isinya (mis. rule_id + PK) atau hapus — agar hasil pencarian deterministik.
- **M4 — First-run tanpa master.db belum eksplisit.** Tegaskan `active_path=None` → fitur DB nonaktif, CDN/pipeline tetap jalan, UI menampilkan "No master.db".
- **M5 — Smart Views sebaiknya dinamis.** Daftar rule view saat ini di-hardcode; generate dari resolver active rules (daftar sekarang jadi snapshot test), konsisten dengan prinsip dynamic-parity Anda sendiri.

## 4. Opsional / polish (LOW)

- Path Windows kehilangan backslash: `D:Kyouka-Asset-Explorer` → `D:\Kyouka-Asset-Explorer` (dan ZIP arsip).
- Default `unity_fallback_version=6000.0.58f2` tanpa provenance (legacy pakai `2021.3.20f1`). Bundle live punya typetree tertanam + versi `0.0.0`, jadi fallback jarang kritis — catat provenance atau verifikasi via `unity_version` bundle; tetap configurable.
- PyInstaller: native deps UnityPy (`texture2ddecoder`, `etcpak`, `astc-encoder-py`, `brotli`, `lz4`, `fmod_toolkit`, `fsspec`, `tpk_ar`) sering perlu hidden-import/data; wajib smoke decode texture pada build frozen.
- Lockfile single-instance (`data/.kyouka.lock`) mencegah GUI+CLI menjadi dua writer pada data dir yang sama.
- Spesifikasi logging singkat (lokasi `data/logs`, rotasi, level) di ANNEX_5A/5B1.
- Handoff: bila basename target sudah ada dengan MD5 berbeda → verifikasi/warn.
- Klarifikasi CORE_RULES: membaca **satu file legacy untuk porting** (`story_codec.py`, `glossary.py`) diizinkan; yang dilarang adalah dump seluruh tree legacy.
- Jangan port parsing CSV legacy `cdn_bridge.py` (size salah kolom); pakai fixture + format live terverifikasi, toleransi kolom kosong trailing.

## 5. Tambahan preflight sekali-jalan (owner)

1. Verifikasi tabel resolver lewat **git/blob lokal** (sha `0b12a197…`), bukan URL raw (cache basi).
2. Query DB: `PRAGMA journal_mode` master.db + cek sidecar; `MIN(LENGTH(...story_id...))` per tabel story.
3. Konfirmasi step CDN: HEAD manifest `10071800` (200) vs `10071710` (403). (Sudah saya verifikasi.)
4. Buat tag `legacy-v1-archive` di `19a30be…` — **tag remote masih kosong** (sudah saya cek) — lalu `ZipFile.testzip()`.

## 6. Peta tambalan cepat

| File | Perubahan |
|---|---|
| `ANNEX_PHASE_1A` + prompt 1A | Pindah ownership config ke 1B (atau inline JSON); definisikan skema glossary |
| `ANNEX_PHASE_1B` + `settings.default.json` | `version_probe_step=100`; `bulk_confirm_mb=500`; semantik 403; forward-probe |
| `ANNEX_PHASE_2B` + tabel sumber | Grammar pad `<col:07d>`; perjelas dispatch story_detail; definisikan entity_type/id |
| `ANNEX_PHASE_2A` + `ANNEX_PHASE_4` | Normalisasi journal_mode=DELETE staged; deteksi WAL legacy; aturan ATTACH |
| `ANNEX_PHASE_3A` | 403 S3 = missing; tegaskan terminal unavailable |
| `ANNEX_PHASE_5B1` | Smart Views dinamis; konfirmasi bulk GUI; logging |
| `03_CORE_RULES` | Klarifikasi baca-file-legacy untuk porting |
| README/preflight | Path `D:\…`; verifikasi via git blob; cek DB/step |

**Kesimpulan:** jangan redesain. Arsitektur inti (single-writer, reader leases, AppServices composition root, SelectionSpec/JobSpec immutable, isolasi ProcessPool, dynamic resolver parity, daftar CUT) sudah tepat dan hemat token. Terapkan ~5 tambalan HIGH + 5 MEDIUM di atas sebagai **satu commit revisi v1.5 → v1.6**, jalankan preflight murah, lalu eksekusi berurutan. Dengan itu peluang sesi berjalan sekali jalan tanpa revisi jauh lebih besar.

Kalau Anda mau, saya bisa langsung menuliskan **teks pengganti persis** untuk blok-blok yang berubah (JSON settings, bagian grammar resolver, bagian config 1A/1B, dan bagian WAL 2A) sehingga Anda tinggal tempel ke repo Reference.