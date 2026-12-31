# KYOUKA ASSET EXPLORER v2
## Independent Technical Planning Audit & Remaining Gap Analysis

**Reviewer:** GPT-6 — Independent Technical Reviewer  
**Tanggal audit:** 1 Desember 2026  
**Status:** Rekomendasi perbaikan terarah sebelum implementasi  
**Dokumen utama:** Kyouka v2 Master Plan & Phase Prompts v1.6

---

## 1. Executive Verdict

### Kesimpulan utama

Rencana Kyouka v2 sudah memiliki fondasi arsitektur yang kuat. Saya tidak merekomendasikan mengganti bahasa pemrograman, mengganti framework, atau menyusun ulang seluruh masterplan.

Keputusan mempertahankan Python 3.12, PySide6, UnityPy, SQLite, AppServices, serta pemisahan pekerjaan berdasarkan fase adalah keputusan yang masuk akal untuk target aplikasi ini.

Versi v1.6 juga jauh lebih matang daripada v1.5. Beberapa masalah penting sudah diperbaiki, termasuk:

- Status dan target archive tag lama.
- Perlindungan database SQLite yang menggunakan WAL.
- Pemisahan `tree_group`, `tree_subfolder`, dan `asset_class`.
- Koreksi dispatch resolver `story_detail` dan `UNIT-02`.
- Dukungan zero-padding untuk Story ID.
- Path traversal protection dan pemeriksaan containment.
- Output extraction melalui staging dan atomic publication.
- Pemisahan pekerjaan download dengan Unity processing.
- Dukungan aplikasi ketika MasterDB belum tersedia.
- Kontrak AppServices yang lebih lengkap sebelum GUI dibuat.
- Convert toggle dan media opt-in.
- Perhitungan multiplicity untuk tabel MasterDB yang tidak mempunyai primary key.
- Pemisahan CYSP-to-Spine menjadi Phase 7 yang tidak menghambat core release.

Semua perubahan tersebut sebaiknya dipertahankan.

**Namun, saya belum menyarankan langsung menjalankan seluruh implementasi tanpa addendum kecil terhadap v1.6.** Masih terdapat beberapa kontrak yang belum cukup eksplisit, dan beberapa di antaranya berpotensi menghasilkan bug yang baru ditemukan setelah beberapa fase selesai.

### Rekomendasi akhir

<badge color="warning">Conditional approval</badge>

**v1.6 dapat dijadikan fondasi eksekusi, tetapi perlu menyelesaikan blocker yang relevan sebelum fase pemilik masalah tersebut dimulai.**

Tidak perlu membuat v1.7 sebagai masterplan baru yang mengulang semuanya. Lebih efisien membuat addendum terarah, misalnya `v1.6.1 — Remaining Engineering Clarifications`, lalu memperbarui hanya annex dan prompt yang terdampak.

---

## 2. Dasar dan Batas Audit

Audit ini memeriksa:

1. Masterplan dan prompt v1.5.
2. Masterplan, core rules, traceability, reconciliation, sebelas fase utama dan Phase 7 pada v1.6.
3. Source repository Kyouka-Asset-Explorer.
4. Source resolver `docs/audit/resolver-rule-table.md`.
5. Implementasi lama `modules/cdn_bridge.py` dan `modules/story_codec.py`.
6. Struktur file referensi visual Kyouka dan aset splash dari Misora-Editor.
7. Dokumentasi resmi SQLite serta informasi distribusi UnityPy.

**Perubahan versi yang perlu diperhatikan:**

Repository Kyouka-Reference sudah memiliki commit terbaru yang menggabungkan v1.6:

`2e48a74d382c63354046392ff2ac400528c77ab9`

Dokumen v1.6 secara eksplisit menyatakan bahwa v1.5 sudah menjadi versi historis dan tidak boleh dicampur dengan prompt v1.6.

Referensi:
- [Kyouka Masterplan v1.5](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.5)
- [Kyouka Masterplan v1.6 — versi terbaru](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.6)
- [Kyouka-Asset-Explorer](https://github.com/ImaterialC/Kyouka-Asset-Explorer)
- [Resolver Evidence Table](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/docs/audit/resolver-rule-table.md)

**Batas pemeriksaan:** Saya dapat memverifikasi repository dan tag GitHub, tetapi tidak dapat memastikan keberadaan ZIP backup, kondisi working tree, database lokal, atau instalasi Python pada komputer pemilik. Semua pemeriksaan lokal dalam Owner Preflight tetap wajib dilakukan.

---

## 3. Temuan yang Sudah Diperbaiki oleh v1.6

Bagian ini sengaja dicantumkan agar kritik lama tidak dibuka kembali tanpa alasan.

| Area | Masalah v1.5 | Status v1.6 |
|---|---|---|
| Archive tag | Mengasumsikan remote tag belum ada | Sudah dikoreksi |
| Settings/config | Kepemilikan file konfigurasi antar fase belum rapi | Sudah dipisahkan |
| StateStore | API penulisan lintas fase kurang lengkap | Generic writer API ditentukan |
| Resolver | `story_detail` berpotensi dikirim ke UNIT-02 | Sudah dikoreksi |
| Story ID | Format ID pendek dengan zero-padding belum tertangani | Aturan zero-padding ditambahkan |
| WAL | Pembacaan MasterDB berpotensi mengabaikan WAL | Sudah memiliki aturan WAL-aware |
| Path safety | Risiko path manifest keluar dari folder aplikasi | Sudah memiliki validasi containment |
| Inventory | Tidak memiliki informasi error terminal | `error_code` dan `detail` ditambahkan |
| Pipeline | Output parsial berpotensi dianggap selesai | Staging dan atomic publish ditambahkan |
| Downloader | Validasi resume HTTP belum cukup ketat | Content-Range dan body length diperiksa |
| DB Delta | `EXCEPT` tidak mempertahankan duplikasi | Multiset comparison ditambahkan |
| AppServices | GUI berisiko membangun service sendiri | Public facade ditentukan |
| Convert | Tidak ada kontrak toggle yang konsisten | Effective `stop_at` ditentukan |
| GUI worker | Potensi QRunnable dihapus terlalu dini | Lifecycle worker diperjelas |
| CYSP | Berpotensi mencemari scope core | Dipisahkan ke Phase 7 |

Ini merupakan kemajuan yang substansial. Saya tidak merekomendasikan membuka kembali keputusan-keputusan tersebut tanpa bukti baru.

---

# 4. Remaining Critical Findings

## C-01 — MasterDB WAL: Snapshot dan SHA-256 Belum Didefinisikan dengan Tepat

**Severity: P0 — Harus diselesaikan sebelum Phase 2A**

Ini salah satu temuan paling penting.

v1.6 sudah benar dalam menyadari bahwa MasterDB dapat menggunakan SQLite WAL. Bahkan repository KAE memiliki jejak file `master.db-wal` dan `master.db-shm`.

Namun, masih ada dua pertanyaan teknis yang belum dijawab secara eksplisit:

1. Bagaimana membuat salinan history yang konsisten dari database yang sedang menggunakan WAL?
2. Apa sebenarnya objek yang di-hash untuk menentukan identitas dan versi MasterDB?

Dalam mode WAL, transaksi yang sudah committed dapat berada di file `-wal`, bukan hanya file utama `master.db`.

Karena itu, operasi berikut berisiko:

- Menghitung SHA-256 hanya dari `master.db`.
- Menyalin hanya `master.db` untuk history archive.
- Menggunakan SHA file utama untuk menentukan apakah FTS masih sesuai dengan isi database.

Database yang terlihat sama pada file utama dapat memiliki isi logis berbeda apabila WAL-nya berbeda.

### Rekomendasi

Gunakan SQLite Online Backup API atau mekanisme snapshot SQLite setara untuk membuat salinan konsisten.

Alur yang disarankan:

1. Buka database sumber dengan mode read-only yang sesuai dengan kondisi WAL.
2. Buat snapshot konsisten ke file staging milik Kyouka.
3. Validasi hasil snapshot dengan `quick_check`.
4. Normalisasi journal mode hanya terhadap snapshot staging milik Kyouka.
5. Hitung SHA-256 dari snapshot hasil backup.
6. Gunakan snapshot tersebut untuk history, identitas DB, dan sumber fingerprint FTS.

Database dan sidecar milik pengguna tidak boleh di-checkpoint, dihapus, atau dimodifikasi oleh proses backup Kyouka.

SQLite sendiri menyediakan Online Backup API untuk menghasilkan snapshot database yang konsisten tanpa mengharuskan aplikasi menyalin file utama secara manual. [Dokumentasi SQLite](https://sqlite.org/backup.html). Mode WAL memang menyimpan perubahan committed pada file WAL secara terpisah. [Dokumentasi SQLite WAL](https://www.sqlite.org/wal.html).

### Acceptance tests wajib

- Buat fixture MasterDB yang menggunakan WAL.
- Tambahkan transaksi yang sudah committed tetapi belum di-checkpoint.
- Buat snapshot melalui mekanisme yang ditentukan.
- Pastikan data dari WAL muncul di snapshot.
- Pastikan source `master.db`, `-wal`, dan `-shm` tidak berubah.
- Pastikan SHA-256 mewakili snapshot logis yang sama dengan database yang sedang dibaca.
- Pastikan history archive dapat dibuka dan memiliki isi yang sama.

**Kesimpulan:** aturan WAL-aware v1.6 sudah benar arahnya, tetapi mekanisme backup dan fingerprint harus diputuskan secara eksplisit. Jangan membiarkan implementer memilih sendiri antara file copy dan SQLite backup.

---

## C-02 — FTS5 Short Query Berpotensi Menjadi Full Table Scan

**Severity: P0 — Harus diselesaikan sebelum Phase 2B**

v1.6 menetapkan:

- Query dengan panjang minimal tiga karakter menggunakan FTS5 trigram.
- Query lebih pendek menggunakan `LIKE` dengan escaping dan `LIMIT`.

Masalahnya, `LIMIT` hanya membatasi jumlah hasil yang dikembalikan. Itu tidak otomatis membatasi jumlah baris yang diperiksa.

SQLite menjelaskan bahwa trigram tokenizer membutuhkan setidaknya tiga Unicode character agar dapat memanfaatkan pencarian trigram. Dokumentasi SQLite juga menyebut bahwa penggunaan `LIKE` dengan `ESCAPE` tidak dapat dioptimalkan oleh indeks trigram. [SQLite FTS5 — Trigram Tokenizer](https://www.sqlite.org/fts5.html). 

Artinya, query dua karakter yang menggunakan fallback tersebut berpotensi membaca seluruh isi FTS table.

Masalah ini lebih berbahaya apabila MasterDB sangat besar.

### Rekomendasi

Tentukan kebijakan pencarian pendek secara eksplisit.

Saya merekomendasikan:

**Pilihan utama:** pencarian substring minimal tiga Unicode character.

Untuk pencarian satu atau dua karakter:

- Berikan pesan bahwa query terlalu pendek.
- Tetap izinkan pencarian exact ID atau exact field melalui jalur indexed lookup.
- Jangan menjalankan substring scan seluruh FTS table secara diam-diam.

Apabila pencarian substring dua karakter benar-benar wajib, buat mekanisme indeks khusus untuk kebutuhan tersebut. Jangan mengandalkan `LIMIT 500` sebagai pembatas beban database.

### Acceptance tests wajib

- Query 1 karakter Jepang.
- Query 2 karakter Jepang.
- Query 3 karakter Jepang.
- Query ASCII pendek.
- Query dengan `%`, `_`, tanda kutip dan karakter khusus.
- Periksa query plan dan jumlah baris yang diperiksa.
- Pastikan cancellation benar-benar membatalkan pekerjaan tanpa mengganggu reader lain.

**Catatan:** Jangan menerima tes yang hanya memastikan hasil tidak lebih dari 500 baris. Tes harus membuktikan bahwa beban pencariannya juga terkendali.

---

## C-03 — Zero-Padding Story ID Belum Sepenuhnya Tersambung dengan Evidence Source

**Severity: P0 — Harus diselesaikan sebelum Phase 2B**

v1.6 sudah memperbaiki masalah Story ID pendek, misalnya:

`story_id = 11`

menjadi:

`a/storydata_0000011.unity3d`

Namun, terdapat celah pada kontrak sumber datanya.

Resolver evidence table saat ini masih menuliskan pola:

`a/storydata_<story_id>.unity3d`

Sementara annex Phase 2B meminta dukungan format:

`<column:07d>`

Masalahnya, evidence table merupakan sumber otoritatif yang tidak boleh diedit oleh implementer Phase 2B. Pola `:07d` belum tercantum pada source tersebut.

Jadi, harus ditentukan dari mana aturan zero-padding itu berasal.

### Rekomendasi

Pilih salah satu pendekatan:

**Opsi A — Owner memperbarui evidence source sebelum implementasi.**

Tambahkan format zero-padding yang sudah diverifikasi ke resolver evidence table.

**Opsi B — Buat explicit path-format binding.**

Evidence table tetap tidak berubah, tetapi binding registry memiliki formatter khusus yang mencantumkan:

- Rule ID.
- Kolom sumber.
- Format path.
- Referensi bukti.
- Test case.

Saya lebih menyukai opsi B apabila keputusan bahwa evidence table tidak boleh diubah merupakan aturan permanen.

Jangan membiarkan implementer menyimpulkan bahwa semua ID harus selalu tujuh digit hanya berdasarkan satu contoh.

### Acceptance tests wajib

- `11` menghasilkan `0000011`.
- `1001001` tetap menghasilkan `1001001`.
- ID dengan lebih dari tujuh digit tidak dipotong.
- Hasil akhir diverifikasi terhadap manifest yang sesuai.
- Tidak ada perubahan status resolver hanya untuk membuat test berhasil.

---

## C-04 — Definisi Subtitle Masih Memiliki Kontradiksi

**Severity: P0 — Harus diselesaikan sebelum Phase 3B**

Saya menemukan ketidaksesuaian langsung antara Phase 0 evidence dan Phase 3B.

Pada `02_PHASE0_EVIDENCE.md`, v1.6 menyebut bahwa subtitle TextAssets berasal dari Unity bundle ketika sudah diverifikasi secara struktural.

Namun, pada `ANNEX_PHASE_3B.md`, aturan subtitle menyebut:

- Extract `MonoBehaviour.recordList`.
- Missing, empty, atau unsupported menghasilkan status eksplisit.

Dua jalur tersebut belum tentu merupakan format data yang sama.

Kita perlu memastikan apakah subtitle sebenarnya berasal dari:

1. Unity `TextAsset`.
2. Unity `MonoBehaviour.recordList`.
3. Kombinasi keduanya untuk format atau jenis bundle yang berbeda.

Ini tidak boleh diputuskan melalui tebakan implementer.

### Rekomendasi

Tambahkan satu bagian khusus dalam Phase 0 evidence:

`Subtitle Source Characterization`

Isinya minimal:

- Contoh logical path dan pool asal.
- Unity object type.
- `path_id` atau metadata identifikasi.
- Nama field yang menyimpan subtitle.
- Struktur record.
- Hasil ekstraksi yang diharapkan.
- Apakah format tersebut sudah ditemukan pada live asset atau hanya fixture lama.

Jika belum memiliki bukti nyata, subtitle harus tetap dianggap `unsupported/evidence-pending`, bukan feature yang sudah terbukti.

### Acceptance tests wajib

Minimal satu fixture yang mewakili struktur subtitle nyata atau synthetic equivalent yang mengikuti struktur terverifikasi.

Jika tidak ada fixture nyata, Phase 3B tidak boleh mengklaim subtitle extraction siap digunakan.

---

# 5. Important Engineering Gaps

## G-01 — Output Directory Menggunakan MD5 Prefix 8 Karakter

**Severity: P1 — Sebelum Phase 3B**

v1.6 menentukan output directory menggunakan:

`<md5_hash[:8]>`

Delapan digit heksadesimal hanya memberikan ruang identitas 32-bit.

Walaupun tabrakan sangat jarang dalam penggunaan normal, desain penyimpanan sebaiknya tidak mengandalkan probabilitas untuk menentukan identitas file.

Dua asset dengan logical path sama dan MD5 berbeda dapat mempunyai delapan karakter awal yang sama.

Dalam kondisi itu, keduanya berpotensi menggunakan output directory yang sama.

### Rekomendasi

Gunakan full MD5 sebagai bagian identitas directory, atau mekanisme identitas lengkap lain yang tidak mengandalkan prefix pendek.

StateStore tetap menyimpan full MD5 seperti yang diwajibkan v1.6.

Selain itu, tentukan kebijakan ketika final output sudah tersedia:

- Source sama dan output tervalidasi sama: no-op.
- Source sama tetapi hasil converter berbeda: reprocess dengan staging dan atomic replacement.
- Source berbeda: identitas output berbeda.
- Output tidak dikenal atau bukan milik Kyouka: jangan overwrite.
- Output staging gagal: bersihkan hanya staging milik job tersebut.

Tambahkan juga recovery untuk kondisi ketika output sudah dipublikasikan tetapi proses berhenti sebelum inventory berhasil diperbarui.

---

## G-02 — Catalog Search Belum Memiliki Kontrak Performa yang Cukup

**Severity: P1 — Sebelum Phase 5B-2**

v1.6 sudah menetapkan search scope Catalog, DB → CDN, dan Extracted.

Namun, FTS yang didefinisikan pada StateStore hanya meliputi:

- `fts_db_text`
- `fts_extracted_text`

Belum terdapat kontrak khusus mengenai cara melakukan pencarian substring pada katalog CDN.

Index B-tree yang tersedia sangat membantu untuk exact lookup dan prefix lookup. Namun, pencarian pola seperti:

`logical_path LIKE '%keyword%'`

tidak otomatis menggunakan index tersebut secara efektif.

Untuk 300.000 atau lebih entry, fitur pencarian katalog perlu ditentukan sejak awal agar tidak berakhir sebagai full scan yang lambat.

### Rekomendasi

Definisikan perilaku pencarian Catalog secara spesifik:

- Exact ID.
- Exact logical path.
- Path prefix.
- Manifest lookup.
- Tree group.
- Glossary code.
- General substring search.

Setiap jenis pencarian perlu memiliki query strategy dan index yang sesuai.

Tidak harus membangun FTS baru apabila indexed lookup yang ada sudah cukup. Namun, jika pencarian substring memang diinginkan, tentukan strategi indeksnya sekarang.

### Acceptance tests

Gunakan synthetic catalog minimal 300.000 row.

Tes harus memeriksa:

- EXPLAIN QUERY PLAN.
- Pagination.
- Search latency.
- Cancellation.
- Tidak mengambil seluruh katalog ke memori.

---

## G-03 — In-Flight Download Deduplication dan Cancellation Belum Memiliki Aturan Subscriber

**Severity: P1 — Sebelum Phase 3A**

v1.6 mengharuskan downloader melakukan deduplication berdasarkan:

`(pool, md5_hash)`

Ini tepat karena beberapa logical path dapat menunjuk blob yang sama.

Namun, terdapat skenario yang belum dijelaskan:

- Job A meminta file X.
- Job B meminta file X.
- Keduanya berbagi satu proses download.
- Job A dibatalkan.
- Apakah `.part` yang sedang digunakan bersama akan dihapus?

Jika cancellation salah ditangani, Job B dapat ikut gagal.

### Rekomendasi

Gunakan model shared download task dengan subscriber/refcount.

Aturannya:

- Cancel satu job hanya melepaskan subscriber milik job tersebut.
- Download bersama tetap berjalan selama masih ada subscriber aktif.
- Transfer baru dibatalkan dan `.part` dihapus ketika seluruh subscriber membatalkan pekerjaan.
- Pause dan cancel harus memiliki perbedaan perilaku yang jelas.

### Acceptance tests

- Dua job dengan hash yang sama.
- Satu job dibatalkan.
- Satu job tetap selesai.
- Kedua job dibatalkan.
- Transfer bersama dihentikan dengan bersih.
- Tidak ada `.part` yang rusak atau terhapus ketika masih diperlukan.

---

## G-04 — Granularity Extracted FTS Belum Ditentukan

**Severity: P1 — Sebelum Phase 5A**

Schema `fts_extracted_text` memiliki:

- logical_path
- md5_hash
- source_kind
- output_path
- content

Tetapi belum cukup eksplisit mengenai satu record FTS mewakili apa.

Satu Unity bundle dapat mempunyai lebih dari satu TextAsset atau output text.

Jika indexing hanya menganggap satu pasangan `logical_path + md5_hash` sebagai satu dokumen, ada risiko beberapa output berbeda tidak ikut terindeks.

### Rekomendasi

Pilih salah satu:

1. Satu dokumen FTS untuk setiap output file/object.
2. Satu dokumen gabungan untuk seluruh TextAsset dalam satu bundle.

Saya lebih menyarankan satu dokumen per output file/object karena provenance dan navigasi hasilnya lebih baik.

Jika memilih pendekatan tersebut, unique identity harus menyertakan `output_path` atau document ID yang stabil.

### Acceptance tests

- Bundle dengan satu TextAsset.
- Bundle dengan beberapa TextAsset.
- TextAsset dengan isi sama tetapi path berbeda.
- Reindex dua kali tanpa duplikasi.
- Perubahan hasil extraction dengan source MD5 tetap sama.
- Hasil pencarian dapat mengarah ke file yang benar.

---

## G-05 — HTTP 403 Perlu Dibedakan dari Asset Tidak Ada

**Severity: P1 — Sebelum Phase 3A**

v1.6 sudah memperbaiki penanganan HTTP 403 pada version discovery. Namun, downloader masih mengelompokkan respons 403, 404, dan 410 sebagai terminal unavailable.

Meskipun semuanya dapat menghentikan percobaan otomatis, maknanya berbeda.

- 404 dapat berarti resource tidak ditemukan.
- 410 dapat berarti resource sudah tidak tersedia.
- 403 dapat berarti akses ditolak, header atau kebijakan akses tidak sesuai, atau kondisi server tertentu.

Jangan mengubah respons 403 menjadi kesimpulan bahwa logical path salah atau asset sudah dihapus dari CDN.

### Rekomendasi

Simpan kode error secara terpisah dan tampilkan pesan yang sesuai.

Contoh:

- `HTTP_403_ACCESS_DENIED`
- `HTTP_404_NOT_FOUND`
- `HTTP_410_GONE`

403 boleh menghentikan retry otomatis untuk sesi tersebut, tetapi tetap harus dapat dicoba ulang secara eksplisit.

Jangan pernah mengubah CDN catalog snapshot berdasarkan kegagalan download satu asset.

---

# 6. Additional Improvements

Berikut hal yang tidak harus menghambat Phase 1A, tetapi sebaiknya dirapikan sebelum rilis.

### 6.1 StateStore schema migration

v1.6 sudah menentukan `user_version=1` dan menyatakan perubahan DDL selanjutnya perlu persetujuan owner.

Namun, belum ditentukan mekanisme migrasi database saat versi aplikasi meningkat.

Tambahkan:

- Migration number.
- Migration execution order.
- Backup sebelum migrasi.
- Rollback atau recovery ketika migrasi gagal.
- Test membuka database versi sebelumnya.
- Test aplikasi mati di tengah migrasi.

Jangan mengandalkan perubahan DDL manual setiap kali ada fitur baru.

### 6.2 Dependency locking dan reproducible build

Versi UnityPy yang direncanakan masih berada pada rentang yang masuk akal. PyPI saat ini menyediakan UnityPy 1.25.4 wheel untuk CPython 3.12 Windows x64. Jadi saya tidak melihat alasan untuk mengganti Python atau UnityPy hanya karena kompatibilitas platform. [UnityPy PyPI](https://pypi.org/project/UnityPy/).

Namun, PySide6 dan PyInstaller belum memiliki versi build yang benar-benar dikunci.

Untuk aplikasi desktop yang didistribusikan sebagai EXE, rentang dependency yang terlalu terbuka dapat membuat hasil build berbeda pada waktu berbeda.

Rekomendasi:

- Gunakan lockfile release.
- Catat versi Python, PySide6, Qt, UnityPy, Pillow, requests dan PyInstaller.
- Catat hasil `pip freeze`.
- Jalankan frozen smoke test pada Windows bersih, bukan hanya komputer developer.
- Dokumentasikan runtime prerequisite apabila ditemukan dependency native.

Ini tidak berarti harus memilih versi paling baru. Pilih versi yang sudah lulus pengujian.

### 6.3 Single-instance lock

v1.6 sudah mewajibkan lock pada `data/.kyouka.lock`.

Pastikan implementasinya memakai OS-level exclusive file lock atau mekanisme setara, bukan sekadar memeriksa apakah file lock sudah ada.

File lock yang tertinggal setelah crash tidak boleh mengunci pengguna secara permanen.

### 6.4 No-PK MasterDB delta

v1.6 sudah benar dalam meninggalkan pendekatan EXCEPT biasa karena tidak mempertahankan multiplicity.

Satu tambahan yang saya sarankan: tentukan representasi row yang type-safe untuk perbandingan multiset.

Perhatikan:

- NULL.
- BLOB.
- TEXT.
- INTEGER.
- REAL.
- Duplicate rows.

Jangan mengubah seluruh nilai menjadi string sebelum perbandingan karena itu dapat menghilangkan perbedaan tipe data.

### 6.5 Subtitle dan media tetap evidence-driven

Tetap pertahankan prioritas:

1. Story dan text.
2. Subtitle yang sudah memiliki bukti struktur.
3. Texture/UI.
4. Movie dan Sound sebagai opt-in.

Jangan menaikkan status suatu fitur hanya karena parser atau model datanya sudah tersedia.

Keberadaan parser belum membuktikan bahwa format asset live sudah ditemukan.

### 6.6 Phase 5B-1 asset source

Saya memeriksa struktur repository referensi yang disebut pada v1.6:

- `Kyouka-Reference/beta/KyoukaV.jpg`
- `Kyouka-Reference/beta/About.jpg`
- `Kyouka-Reference/beta/support.jpg`
- `Misora-Editor/assets/Splash_1.jpg` sampai `Splash_8.jpg`
- `Misora-Editor/assets/misora.ico`
- `Misora-Editor/assets/misora_chibi.png`

Aset yang disebut memang tersedia di repository tersebut.

Namun, prompt Phase 5B-1 sebaiknya menetapkan source path yang boleh dibaca, commit sumber, serta daftar file yang boleh disalin. Dengan begitu, agent tidak perlu menebak file mana yang boleh diambil dari repository Misora.

---

# 7. Review terhadap Phase 7 — CYSP to Spine Builder

Saya mendukung keputusan v1.6 untuk menghidupkan kembali fitur CYSP → Spine `.skel`, tetapi menjadikannya Phase 7 terpisah.

Ini keputusan yang tepat.

Alasannya:

- Fitur tersebut memiliki kebutuhan format dan binary reconstruction tersendiri.
- Membutuhkan validasi terhadap unit mapping.
- Menggunakan kombinasi common asset dan unit-specific asset.
- Tidak semua unit harus diasumsikan kompatibel.
- Hasilnya harus dibandingkan terhadap output lama PAE.
- Tidak seharusnya menambah risiko pada downloader dan standard Unity pipeline.

### Satu aturan tambahan

Jangan mulai Phase 7 hanya karena Phase 3B sudah bisa menyimpan file CYSP.

Harus ada bukti bahwa:

1. CYSP yang diperlukan benar-benar ditemukan.
2. Komponen asset dapat dipetakan.
3. Unit ID dapat dipetakan dengan benar.
4. Golden output PAE tersedia.
5. Hasil builder dapat dibandingkan.

Jika golden output belum tersedia, Phase 7 sebaiknya tetap BLOCKED.

Jangan menambahkan enemy support atau semua unit support hanya demi menyatakan fitur selesai.

Core v2.0.0 harus tetap dirilis tanpa bergantung pada Phase 7.

---

# 8. Recommended Action Order

Saya tidak menyarankan membongkar seluruh dokumen v1.6. Cukup tambahkan klarifikasi pada file yang memang terdampak.

| Prioritas | Sebelum fase | Tindakan |
|---|---|---|
| P0 | Phase 1A | Owner preflight: backup ZIP, tag, local DB/WAL, live CDN probe |
| P0 | Phase 2A | Tetapkan snapshot dan SHA fingerprint MasterDB yang WAL-safe |
| P0 | Phase 2B | Putuskan kebijakan short FTS query |
| P0 | Phase 2B | Selesaikan sumber aturan zero-padding Story ID |
| P0 | Phase 3B | Selesaikan konflik definisi subtitle |
| P1 | Phase 3A | Tentukan subscriber-aware download cancellation |
| P1 | Phase 3A | Klasifikasi HTTP 403 secara tepat |
| P1 | Phase 3B | Full hash output identity dan reprocess policy |
| P1 | Phase 5A | Tentukan granularitas dokumen Extracted FTS |
| P1 | Phase 5B-2 | Tentukan query strategy dan index Catalog Search |
| P2 | Phase 1B | Migration framework StateStore |
| P2 | Phase 6 | Dependency lockfile dan clean-machine packaging test |
| P2 | Phase 5B-1 | Asset source allowlist dan provenance |

---

# 9. Minimum Additional Acceptance Test Suite

Saya merekomendasikan delapan kelompok pengujian berikut ditambahkan ke masing-masing annex.

**A. MasterDB WAL**
- Database dengan committed WAL transaction.
- Snapshot tanpa mengubah source.
- Snapshot SHA dan history benar.
- FTS tidak menggunakan fingerprint lama.

**B. FTS**
- Query 1, 2 dan 3 Unicode character.
- Query pendek tidak melakukan full scan tersembunyi.
- Cancellation aman.
- Metadata tidak ikut dianggap sebagai isi teks.

**C. Resolver**
- Story ID pendek.
- Story ID normal.
- Story ID lebih panjang dari lebar padding.
- Story detail tidak pernah memanggil UNIT-02.
- ITEM-01 dan VISUAL-01 tidak tercampur.

**D. Subtitle**
- Satu fixture dengan struktur Unity yang terverifikasi.
- Empty result.
- Unsupported object.
- Malformed record.
- Tidak membuat subtitle palsu.

**E. Downloader concurrency**
- Dua logical path dengan MD5 sama.
- Dua job berbagi transfer.
- Cancel satu subscriber.
- Cancel seluruh subscriber.
- Retry setelah transfer gagal.

**F. Filesystem/output**
- MD5 prefix collision.
- Sanitized path collision.
- Reprocess output yang sudah ada.
- Crash setelah output publish.
- Recovery inventory.

**G. Catalog/Search**
- Synthetic catalog 300.000 row.
- Exact ID lookup.
- Prefix lookup.
- Manifest lookup.
- General substring.
- Query plan dan cancellation.

**H. Release**
- Build dari lockfile.
- Windows x64 clean machine.
- GUI startup tanpa console.
- CLI dari working directory berbeda.
- Texture2D dan Sprite extraction.
- SQLite FTS5.
- External tool missing.
- Raw data tetap utuh.

---

# 10. Final Recommendation

### Hal yang harus dipertahankan

Saya menyarankan mempertahankan arsitektur utama v1.6:

- Python 3.12.
- PySide6.
- UnityPy 1.25.x.
- SQLite StateStore.
- Single writer queue.
- MasterDB reader leases.
- Evidence-based resolver.
- Immutable SelectionSpec dan JobSpec.
- AppServices sebagai composition root.
- Parent download + child Unity processing.
- Separate CDN dan DB delta.
- Raw-only Misora handoff.
- Media opt-in.
- Phase 7 sebagai extension terpisah.

Tidak ada alasan kuat untuk melakukan perubahan besar terhadap keputusan tersebut.

### Hal yang harus diperbaiki

Empat hal paling penting menurut saya adalah:

1. **WAL snapshot dan MasterDB fingerprint.**
2. **FTS short-query performance.**
3. **Zero-padding resolver evidence.**
4. **Definisi subtitle yang konsisten dengan bukti Unity.**

Keempatnya memiliki potensi menghasilkan masalah yang sulit diperbaiki setelah integrasi lintas fase dimulai.

Setelah itu, selesaikan isu output identity, cancellation download, Catalog Search dan extracted FTS sebelum fase pemiliknya dijalankan.

### Keputusan akhir

**Saya merekomendasikan v1.6 sebagai baseline resmi, dengan satu addendum v1.6.1 untuk menyelesaikan remaining gaps di atas.**

Jangan membuat ulang masterplan dari awal. Jangan mengganti teknologi hanya untuk mencari desain yang terlihat lebih modern. Jangan menambahkan fitur tambahan ke core hanya karena secara teknis memungkinkan.

Tujuan sekarang adalah mengurangi ambiguitas implementasi, menjaga agar setiap fase memiliki kontrak yang dapat diuji, dan memastikan kesalahan tidak baru diketahui setelah fase berikutnya bergantung pada hasil fase sebelumnya.

Dengan pendekatan tersebut, Kyouka v2 dapat dibangun secara bertahap tanpa memindahkan beban keputusan teknis yang belum jelas kepada implementer di tengah pekerjaan.

---

## 11. Referensi Teknis

**Repository dan dokumen proyek**

- [Kyouka-Asset-Explorer — main](https://github.com/ImaterialC/Kyouka-Asset-Explorer)
- [Kyouka-Reference — Masterplan v1.6](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.6)
- [Kyouka-Reference — Masterplan v1.5](https://github.com/ImaterialC/Kyouka-Reference/tree/main/Kyouka_v2_MasterPlan_and_All_Phase_Prompts_v1.5)
- [Resolver evidence table](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/docs/audit/resolver-rule-table.md)
- [Legacy CDN implementation](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/main/modules/cdn_bridge.py)
- [Kyouka visual reference assets](https://github.com/ImaterialC/Kyouka-Reference/tree/main/beta)
- [Misora temporary assets](https://github.com/ImaterialC/Misora-Editor/tree/main/assets)

**Technical references**

- [SQLite FTS5 — Trigram tokenizer](https://www.sqlite.org/fts5.html) — batas pencarian trigram dan optimasi LIKE. 
- [SQLite Online Backup API](https://sqlite.org/backup.html) — snapshot database yang konsisten.
- [SQLite Write-Ahead Logging](https://www.sqlite.org/wal.html) — perilaku penyimpanan transaksi pada WAL.
- [UnityPy on PyPI](https://pypi.org/project/UnityPy/) — distribusi dan kompatibilitas runtime.

---

**End of Independent Technical Planning Audit**