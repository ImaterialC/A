### USER
saya berencana membuat ulang program datamine
https://github.com/ImaterialC/Kyouka-Asset-Explorer

semua masterplan dan draft prompt ada di:
https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.6

tugas anda adalah menyempurnakan masterplan ini dengan menemukan celah. ide, dan informasi lain. dalam perencanan pembuatan KAE ini sehingga saat dieksekusi minim masalah di pertengahan.


### ASSISTANT
Baik, saya akan mulai dengan menelaah kedua repositori tersebut — program KAE asli dan masterplan v1.6 — sebelum mencari celahnya.
Ekstraksi awal kosong, saya coba pendekatan lain (README raw + API GitHub).
Repositori berhasil diakses. Sekarang saya baca seluruh dokumen masterplan dan daftar isi folder `annexes` serta `prompts`.
Struktur paket v1.6 sudah terbaca. Sekarang saya baca annex teknis per fase untuk audit detail.
# Audit Masterplan KAE v2 (v1.6) — Celah, Risiko & Penyempurnaan

Saya sudah membaca seluruh paket v1.6 (dokumen 00–05, 12 annex, prompt), kode legacy KAE (`story_codec.py`, tabel evidence resolver, tests, workflow CI), repo PAE, aset referensi beta/Misora, dan melakukan **probe live** per 1 Desember 2026. Penilaian umum: paket ini sudah sangat matang — phase gate, ownership per fase, G2 three-strikes, path safety, WAL policy, dan token discipline sudah kelas produksi. Namun ada **6 kontradiksi/celah yang berpotensi memblokir di tengah eksekusi**, plus sejumlah celah operasional. Berikut hasilnya, diurutkan berdasarkan prioritas.

---

## A. Fakta terverifikasi terbaru (memperkuat/mengoreksi evidence Phase 0)

| Item | Status per 1 Des 2026 | Implikasi |
|---|---|---|
| Estertion `last_version_jp.json` | Live, mengembalikan `TruthVersion: 10071800` ([sumber](https://redive.estertion.win/last_version_jp.json)) | Sama dengan sampel Phase 0; default `version_probe_step=100` masih masuk akal, tetap recheck saat preflight |
| `a/storydata_0000011.unity3d` | **Ada di live manifest** 10071800 (md5 `5e15c968…`, group `tutorial0`, size 3148) | Bukti kunci untuk amendment K1 di bawah |
| Format CSV manifest live | Baris punya **kolom trailing kosong ke-6** (`…,3148,`) | Annex 1B sudah mengantisipasi ("optional trailing empty columns") — terkonfirmasi benar |
| UnityPy | **1.25.4 tersedia di PyPI**  | Pin `>=1.25.0,<1.26.0` valid, bukan blocker. Tapi ada laporan regresi load aset tertentu di 1.25  → wajib smoke test bundle Priconne asli + lockfile |
| PR #1 KAE | Sudah merged (dedup tabel resolver) | Preflight item 1 akurat |
| Repo PAE `priconne-asset-extractor` | `src/cysp2skel.py`, `dataminer.py`, `asset_bundle.py`, `mdb.py`, `files/` semuanya ada | Input Phase 7 valid |
| Aset referensi | `beta/KyoukaV.jpg`, `About.jpg`, `support.jpg` ada; `Splash_1..8.jpg`, `misora.ico`, `misora_chibi.png` ada di Misora-Editor | Phase 5B-1 tidak akan kekurangan bahan |
| `tests/test_manifest_parser_fixture.py` | **Self-contained** (parser sendiri, tidak import `modules/`) | Cleanup Phase 1A aman untuk test ini |
| CI KAE | Hanya `backup-to-gdrive.yml` (rclone sync, `--delete-excluded`), **tidak ada CI test** | Lihat T12 |
| Sumber master.db | PR #8 di repo Beta mengonfirmasi `roboninon.win/db/download` menyajikan `PriconneMasterDatabase_<versi>.db` via header Content-Disposition, SQLite mentah ±52 MB ([sumber](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/pull/8)) | Evidence yang hilang dari Phase 0 — lihat K5 |

---

## B. Temuan KRITIS (perbaiki sebelum fase terkait, bukan di tengah fase)

### K1. Kontradiksi zero-padding STORY: tabel evidence vs tes wajib Phase 2B ⚠️ paling berbahaya
- Annex 2B & prompt 2B mewajibkan tes `story_id=11 → a/storydata_0000011.unity3d` **dan** melarang mengubah tabel evidence saat implementasi.
- Tapi [tabel resolver](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/docs/audit/resolver-rule-table.md) menulis pattern STORY-01/02/03 dan UNIT-02 sebagai `a/storydata_<story_id>.unity3d` **tanpa `:07d`**. Grammar `<column:07d>` diadopsi di R4, tetapi tidak satu pun rule sumber memakainya.
- Akibatnya: implementer yang patuh pada evidence akan menghasilkan `a/storydata_11.unity3d` → tes gagal → G2 stop, atau dia diam-diam mengubah evidence → melanggar aturan read-only. **Dua aturan saling mengunci.**
- **Perbaikan (owner, sebelum 2B):** update kolom CDN Pattern STORY-01/02/03 + UNIT-02 menjadi `a/storydata_<story_id:07d>.unity3d`, dengan provenance baris live `a/storydata_0000011.unity3d` (sudah saya verifikasi ada di manifest 10071800; ID 7-digit render identik). Ini perubahan evidence yang sah oleh owner + re-run evidence gate, bukan "mengubah tabel demi lolos tes".

### K2. Smart Views dimiliki Phase 1B, tapi resolver baru ada di Phase 2B
Annex 1B: "Generate Smart Views from currently enabled resolver rules" — padahal registry resolver dinamis baru dibangun di 2B, dan 1B tidak boleh meng-import modul yang belum ada. Implementer 1B akan terpaksa menduplikasi parser evidence (melanggar ownership) atau hardcode (dilarang annex).
**Perbaikan:** pindahkan implementasi Smart Views ke 2B (setelah registry ada), ekspos via facade 5A; 1B hanya menyiapkan kontrak/kosong. Revisi satu kalimat di annex 1B + traceability.

### K3. Facade AppServices dibekukan di 5A, tapi ada fitur GUI yang tidak punya API
Facade "frozen before GUI work begins", namun:
- **Pause/Resume tidak ada**: annex 3A mewajibkan pause (preserve `.part`) dan 5B-1 menampilkan tombol pause, tapi `run_jobs(jobs, progress_cb, cancel_event)` hanya punya cancel. → tambah `pause_event`/`pause_jobs()`/`resume_jobs()` + DTO progres.
- **Retry failed** di queue 5B-1 tidak punya helper facade (mis. `get_failed_identities()` / rebuild jobs dari inventory error).
- **BepInEx badge (P1)** tidak punya method facade sama sekali; pastikan DTO `get_asset_page` memuat flag badge + status index scan (scan rekursif harus di worker, bukan GUI thread).
- **ID decoder** (6/7-digit unit/story ID, fitur legacy `decode`) disebut di annex 1A ("belong in tested decoder logic") tapi **tidak ada fase yang memilikinya** dan tidak ada di traceability. → tugaskan ke 2B (`context/id_decoder.py`, evidence dari `modules/glossary.py` legacy) atau CUT eksplisit.
- **`user_labels.json`** disebut di 5B-2 dan Phase 6 tetapi tidak pernah didefinisikan/dimiliki fase mana pun (dangling reference). → definisikan schema + owner (5B-2) atau hapus semua referensinya.

### K4. Aturan baca ledger terlalu ketat untuk fase 2A–4
Core rules: hanya 5A/5B/6 yang membaca `INTERFACE_LEDGER.md`. Padahal 2B butuh DDL FTS persis dari 1B, 3B butuh field `JobSpec` dari 1B, 4 butuh API delta/selection. Annex fase tidak memuat签名 lengkap → implementer akan menebak atau meminta file di luar allowed-list (G2 stop).
**Perbaikan:** wajibkan ledger dibaca **mulai Phase 2A** (maks 120 baris, murah secara token). Revisi 03_CORE_RULES + 00_README §4.

### K5. Sumber master.db tidak punya evidence & default di paket v1.6
Annex 2A menyebut `db.download_url` tanpa nilai default; Phase 0 tidak memverifikasi endpoint DB sama sekali (hanya CDN). Padahal updater 2A bergantung pada perilaku endpoint (header versi, format payload, redirect/Cloudflare).
**Perbaikan:** tambahkan ke 02_PHASE0_EVIDENCE + annex 2A: default `https://roboninon.win/db/download`, evidence dari PR #8 Beta (Content-Disposition `PriconneMasterDatabase_<TruthVersion>.db`, SQLite mentah ±52,7 MB, validasi `quick_check` + ≥50 tabel), enumerasi "expected core tables" dari tabel resolver (`unit_data`, `unit_profile`, `story_detail`, `event_story_detail`, `tower_story_detail`, `shiori_event_list`, `still`, `item_data`, `equipment_data`, …), daftar format kompresi yang didukung eksplisit (mis. hanya gzip/zip; selain itu diagnostik), dan owner live-HEAD recheck saat preflight.

### K6. Ambiguitas topologi repo + hygiene data di repo Beta
Paket menargetkan `ImaterialC/Kyouka-Asset-Explorer` main, tetapi faktanya ada **4 repo terkait**: KAE (target v2), **KAE-Beta** (aktif, push hari ini, berisi GUI PAE + PR Codex terbuka), `priconne-asset-extractor` (evidence Phase 7), dan `PriconneAssetExtractor` (lama). Tanpa keputusan eksplisit, sesi implementasi bisa salah repo atau "melanjutkan" Beta yang arsitekturnya berbeda.
Selain itu, **KAE-Beta meng-commit `PriconneMasterDatabase_10071800.db` (52,7 MB) secara publik** — bertentangan dengan legal notice KAE ("no copyrighted DB distribution"), membebani clone/backup GDrive, dan permanen di history Git.
**Perbaikan:** (1) tulis keputusan topologi di 00_README (KAE = target v2; Beta = sandbox legacy, freeze/archive; PAE hyphen = read-only evidence); (2) jadikan Beta private atau purge DB-nya (keputusan owner, di luar G5 KAE); (3) aktifkan exclusion `*.db/*.sqlite/*.unity3d` di `.gdrive-sync-filter` (sekarang dikomentari) — perhatikan workflow backup memakai `rclone sync --delete-excluded`, jadi cleanup 1A akan **ikut menghapus** salinan Drive; jadikan itu item preflight G5 yang disadari owner.

---

## C. Celah teknis/operasional (tidak memblokir desain, tapi akan menggigit saat eksekusi)

| # | Celah | Perbaikan konkret |
|---|---|---|
| T1 | **FTS rebuild memonopoli single-writer queue.** Build trigram atas master.db bisa menit-menit; satu transaksi raksasa = inventory download & status GUI macet total | Wajibkan build FTS **chunked** (mis. 5–10 ribu baris per `store.write`), checkpoint cancel antar-chunk, progres via `fts_meta`. Tambahkan estimasi ukuran `state.sqlite` (trigram ±3–5× konten) ke disk preflight + strategi `VACUUM`/`auto_vacuum` pasca-rebuild |
| T2 | **"403 storm" downloader.** 403 bundle dianggap terminal unavailable; jika Akamai memblokir sementara (UA salah/rate-limit), ribuan aset ditandai unavailable permanen | Circuit breaker: jika N beruntun 403 lintas identitas, pause batch + diagnostik access-error; verifikasi UA via 1 fetch bundle known-good saat preflight (mirror logika version-probe yang sudah bagus) |
| T3 | **Tidak ada recovery orphan.** `.part` (pause) dan direktori staging unik (3B) tertinggal setelah crash; tidak ada aturan sweep startup | Startup reconciliation: sweep `*.part` & staging dir yang tidak terdaftar di job aktif (hapus/resume), sebelum job baru diterima |
| T4 | **Multiplier disk per-class.** Extract texture (ASTC/ETC2→PNG) bisa >4× input; default extract=4.0 underestimate untuk seleksi texture-heavy | Tabel multiplier per `asset_class` (texture extract mis. 8–12×), tetap berlabel estimate; preflight sudah bagus, tinggal parameterisasi |
| T5 | **MAX_PATH Windows.** Path workspace dalam + logical path + suffix objek bisa >260 karakter; annex hanya membahas reserved names | Kebijakan long-path (prefix `\\?\` atau manifest `longPathAware` pada PyInstaller) + tes path dalam; dokumentasikan batas |
| T6 | **Mekanisme single-instance lock tidak ditentukan.** "Safely handled after process death" tanpa mekanisme = risiko stale-lock deadlock | Specify: `msvcrt.locking` pada handle terbuka (lepas otomatis saat proses mati) + pesan kontensi CLI-vs-GUI yang jelas (kedua EXE berbagi data dir) |
| T7 | **Tidak ada kebijakan retensi.** Arsip history DB (±52 MB/update), output workspace versi lama (folder `md5[:8]` baru per versi), dan baris inventory identitas lama menumpuk tanpa batas | Config `db.history_keep` (≥2 untuk delta), aksi "prune superseded outputs" berbasis inventory, dan aturan collision suffix untuk `md5[:8]` yang sama |
| T8 | **UnityPy range pin bisa menarik regresi.** 1.25.4 ada , tapi 1.25 punya laporan regresi load  | Lockfile/constraints untuk build rilis; differential smoke: codec+extractor baru vs legacy pada N bundle asli lokal (ignored) di gate 1A/3B; verifikasi versi Unity bundle terkini untuk default `unity_fallback_version` (legacy hardcode 2021.3.20f1) |
| T9 | **Watchdog job & frozen spawn GUI.** Annex承认 native decoder bisa hang tanpa interupsi; GUI exe `console=False` + multiprocessing spawn adalah kombinasi PyInstaller yang rawan | Timeout per-job (config) → kill child disposable → replay unfinished (sesuai desain 3B); tambah smoke eksplisit: spawn child **dari GUI exe frozen**, bukan hanya CLI |
| T10 | **Sorting tabel vs keyset pagination.** Order stabil `(pool,logical_path)` dikunci, tapi GUI AssetTable biasanya sortable (Size/Name) — kontrak sorting tidak ada | P0: nonaktifkan sorting kolom (dokumentasikan); P1: sort key terbatas dengan index pendukung. Plus: debounce search, dan index Extracted FTS sebaiknya atas **teks argumen yang sudah di-unescape**, bukan markup v2 mentah (baris `b64:`/command/category mengotori snippet) |
| T11 | **Runtime root frozen = direktori exe.** Jika exe ditaruh di Program Files, data dir tidak writable; update onedir juga berisiko menimpa data user | Default: exe-dir jika writable, else `%LOCALAPPDATA%/Kyouka`; dokumentasikan mode portabel. Edge WAL: DB user di direktori read-only + header WAL tanpa `-shm` → `SQLITE_READONLY_CANTINIT`; tambah diagnostik + tes |
| T12 | **Tidak ada CI test.** Satu-satunya workflow adalah backup GDrive; regresi antar-fase hanya tertangkap lokal | Tambah `ci.yml` (windows-latest, py3.12, `pytest -m "not slow"`, ruff). **Penting:** file ini di luar allowed-list 1A → owner harus memasukkannya ke allowed files 1A secara eksplisit, kalau tidak G2 justru menghentikan penambahan yang benar |

---

## D. Ide tambahan (nilai tambah, opsional, jangan sampai mengganggu scope)

1. **Differential codec test di gate 1A** (owner-local, ignored): jalankan codec legacy vs port pada seluruh bundle story lokal yang dimiliki; byte-exact diff = bukti port paling kuat, menangkap drift PUA/escape yang tidak terlihat oleh fixture sintetis. (Annex sudah benar melarang PUA diketik ulang via chat — saya sendiri melihat karakter PUA-nya "hilang" saat ekstraksi teks, jadi aturan ini krusial.)
2. **Offline-first version fallback**: jika Estertion down, jadikan `truth_version` snapshot lokal terakhir sebagai kandidat probe forward (bounded), sebelum `truth_version_override` manual.
3. **CLI `search` headless** (P2, di luar P1 sync/delta/fetch/export-db) — sangat berguna untuk skrip tim TL; cukup panggil facade yang sudah ada.
4. **Persistent queue** (P2): simpan JobSpec ke StateStore agar pause/resume lintas restart; sekarang queue in-memory (lihat T3).
5. **MIGRATION.md di rilis Phase 6**: pemetaan workflow v1 (`search`, `export-category`, `reinject-db`) → v2 + Misora-Editor + handoff D1, supaya pengguna v1 tidak merasa fitur "hilang" tanpa penjelasan.
6. **Checklist input owner sebelum 5B-1**: URL donasi/kontak terkonfirmasi (About/Support dilarang mengarang URL), daftar link proyek, dan keputusan artwork final — jadikan prasyarat prompt 5B-1, bukan improvisasi implementer.
7. **Skrip sampler palet** (Pillow) yang membaca `KyoukaV.jpg` dan menghasilkan token hex terdokumentasi — membuat aturan "derive from image, jangan mengarang hex" bisa dieksekusi & diuji, bukan sekadar instruksi prose.
8. **Catatan rilis**: EXE PyInstaller unsigned akan kena SmartScreen/AV — dokumentasikan (atau code-signing bila ada budget); sertakan.notice LGPL Qt/PySide6 di THIRD_PARTY_NOTICES.
9. **Keputusan bahasa dokumentasi**: G4 mewajibkan prose Inggris; v1 punya `TUTORIAL_ID.md`. Jika ingin panduan Indonesia untuk pengguna, putuskan sekarang (mis. pengecualian G4 untuk docs pengguna) agar tidak menjadi "deviation" di tengah fase.

---

## E. Ringkasan tindakan owner (checklist tambahan di luar preflight yang sudah ada)

| Kapan | Tindakan |
|---|---|
| **Sebelum 1A** | Keputusan topologi repo (K6) + status Beta/DB publik; tambah `.github/workflows/ci.yml` ke allowed-files 1A (T12); sadari efek `--delete-excluded` pada backup GDrive; harden `.gdrive-sync-filter` |
| **Sebelum 2A** | Tetapkan default `db.download_url` + evidence roboninon & daftar core tables (K5); live-HEAD recheck |
| **Sebelum 2B** | **Amendment tabel resolver `:07d` untuk STORY-01/02/03 + UNIT-02 dengan bukti live** (K1); pindahkan ownership Smart Views (K2); putuskan nasib ID decoder & `user_labels.json` (K3) |
| **Sebelum 5A** | Bekukan facade yang sudah dilengkapi pause/resume, retry, BepInEx badge (K3); wajibkan ledger sejak 2A (K4) |
| **Sebelum 5B-1** | Checklist link About/Support & artwork (D6) |
| **Sebelum 6** | Lockfile dependensi (T8); smoke spawn child dari GUI exe frozen (T9); kebijakan runtime root (T11) |
| **Sebelum 7** | Konfirmasi repo PAE hyphen sebagai satu-satunya sumber evidence; siapkan golden unit lokal (sudah di annex, pertegas repo-nya) |

**Kesimpulan:** arsitektur v1.6 tidak perlu didesain ulang — yang perlu adalah *satu putaran amendment kecil* (K1–K6) yang dieksekusi **sebelum** fase terkait, plus kontrak operasional T1–T12 yang ditambahkan ke annex masing-masing. Tanpa K1 dan K3, hampir pasti ada sesi yang berhenti di tengah karena aturan saling bertentangan; tanpa K4/K5, implementer akan menebak kontrak antar-fase.

Kalau mau, langkah berikutnya saya bisa susunkan **draft dokumen amendment v1.6.1** (diff per file: 00_README, 03_CORE_RULES, annex 1B/2A/2B/5A, plus entri evidence baru untuk resolver `:07d` dan roboninon) dalam format yang sama dengan paket Anda, siap Anda review dan commit ke Kyouka-Reference.