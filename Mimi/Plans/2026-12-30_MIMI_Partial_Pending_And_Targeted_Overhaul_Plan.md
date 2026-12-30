# Mimi — Partial Pending dan tiga menu terjemahan ulang

**Revisi 2 · 30 Desember 2026 · Rencana implementasi**

Acuan kode [Leave-it-to-Mimi @ 9926403](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/9926403f0f07f99de6954e1ed92df943e6b83afc) dan [verifikasi Glossary v4](../Reports/2026-12-30_MIMI_Architecture_Token_GlossaryV4_Verification.md). Semua menu dan flag overhaul di bawah ini masih berupa rancangan.

## Keputusan produk

Operator memilih **apa yang ingin diterjemahkan ulang**, lalu langsung memilih **metode terjemahan** yang biasa dipakai. Tambahkan tiga pilihan sejajar di menu utama `mimi.bat`. Semua kebutuhan glossary masuk satu pilihan. HomeScreen, GuildHouse, dialog lain, profil, dan teks UI yang terkait glossary diproses bersama dalam satu job.

```text
1. Start / Resume Translation
2. Collect & Apply to Game
3. Undo Last Apply
4. Hard Delete / Reset
5. Retry Isolated Entries
6. Overhaul — Glossary
7. Overhaul — Skill Effect (Regex)
8. Overhaul — Skill Desc
0. Exit
Select [0-8]
```

| Pilih | Cakupan otomatis | Layar berikutnya |
|---|---|---|
| **6 · Glossary** | Gabungan teks yang bergantung pada persona, sapaan, nama, atau istilah Glossary v4 | 1 Agent · 2 GitHub · 3 ZIP · 4 Hybrid · 0 Back |
| **7 · Skill Effect** | Popup efek skill yang sudah terverifikasi, per grup regex | Pemilih metode yang sama |
| **8 · Skill Desc** | Deskripsi skill yang sudah diterjemahkan, khusus `skill_data.description` | Pemilih metode yang sama |

Contoh penggunaan sehari-hari

- **6 → 4** menjalankan satu job Hybrid untuk seluruh cakupan glossary. Operator tidak perlu mengulang proses untuk HomeScreen dan GuildHouse atau memilih asal Global EN / worker.
- **7 → 1** mengirim grup efek ke Agent. Mimi merakit popup dan memverifikasi regex.
- **8 → 3** membuat paket ZIP berisi deskripsi skill saja. Nama skill boleh muncul sebagai konteks.

Setelah memilih metode, tampilkan ringkasan cakupan dan buka dashboard melalui alur `auto_start` yang sama. Tidak ada pemilihan preset, sumber terjemahan, tabel, unit, atau batas pack yang wajib dilewati. Gunakan **2** untuk collect dan apply seperti biasa. Satu dispatch hanya memiliki satu tujuan overhaul.

## Batas ketiga pilihan

### 6 · Glossary — satu seleksi lintas tabel

**Tujuan utama** adalah menerjemahkan ulang dari JP dengan pedoman Glossary v4 aktif, termasuk gaya bicara meski kalimatnya tidak memuat satu pun nama karakter.

1. Ambil terjemahan ordinary yang memenuhi syarat penggantian. Sisihkan target khusus menu 7 dan 8 terlebih dahulu.
2. Gabungkan bukti berikut dengan logika **ATAU** per entri, sebelum pengelompokan pack.
   - **Penutur** — dialog memiliki penutur yang berhasil diresolusikan oleh jalur Assignment v4. Untuk `unit_comments.description` (HomeScreen) dan `room_unit_comments.description` (GuildHouse), gunakan unit, target percakapan bila tersedia, dan konteks scene/time/card. Pakai `tone`, `calls_yuuki`, `tl_guidance`, `pronoun`, dan `self_ref_style` yang tersedia.
   - **Istilah atau sapaan** — Assignment pada JP entri tersebut menghasilkan token glossary, istilah aktif yang tidak dimask, atau aturan sapaan yang benar-benar berlaku. Perhitungkan alias, konteks, dan penyebutan terkonfirmasi untuk sumber yang sama. Ini juga menjangkau profil, UI, dan dialog di tabel lain.
3. Satu entri dengan beberapa alasan hanya dihitung sekali. Satukan kunci ekspor yang sama sesuai pemeriksaan di bawah. Alasan pemilihan boleh tampil di ringkasan tanpa menjadi submenu.
4. Gunakan logika bersama dari `ops/manifest.py::packet_assignment`, `glossary/assignment.py::Assignment.add` dan `glossary/contexts.py`. Label `dialogue`, kategori `Units`, kemunculan substring mentah, atau glossary milik entri lain dalam satu pack tidak cukup untuk memilih entri. Jangan menebak penutur dari pemilik unit pada dialog bersama. Laporkan identitas ambigu dan profil yang kurang lengkap. Pertahankan istilah yang tetap sah tanpa mengarang persona.

**Contoh batas** — sapaan pendek HomeScreen dengan penutur terpetakan masuk meski tanpa nama. Deskripsi item dengan istilah aktif juga masuk. Teks UI tanpa hubungan glossary dilewati. Bila deskripsi skill memuat istilah yang sama, **8** menanganinya dan tetap memakai glossary aktif.

### 7 · Skill Effect — terjemahkan isi popup, pertahankan struktur regex

- Sumber kerja adalah grup aktif `VERIFIED` di `data/skill_effects/state.json` dengan EN terisi dan asal worker Mimi yang dikenal. Pilih satu kali per `group_id`, termasuk grup multi-unit. Abaikan grup removed, held, pending, stale, terisolasi, manual, dan yang asalnya tidak bisa dipastikan.
- Gunakan pack `skill_effects`, JP popup, klausa, placeholder, serta panduan istilah dari `_match_skill_glossary`. Worker menerjemahkan teks. Mimi mempertahankan pola JP, menangani perakitan `clauses_v2` sesuai metadata, lalu mengompilasi dan menguji hasil. Pertahankan dukungan bentuk legacy yang valid.
- Pertahankan angka statis, slot `{n}`, syarat, dan urutan efek. Jika beberapa pemilik berbagi teks tetapi metadata durasi, radius, atau jangkauannya bertentangan, gunakan teks bersama dan hilangkan metadata yang diperselisihkan. Jangan memilih nilai dari satu pemilik.
- Wajib lulus pemeriksaan struktur, substitusi Python dan .NET, serta benturan dengan kandidat lain dan aturan aktif yang tetap dipakai. Ekspor melalui jalur regex popup yang ada. Jangan mengirim baris mentah `skill_action.*`, mengaktifkan semua `template_regex`, atau menjalankan `skill audit --reset-bad`.

### 8 · Skill Desc — deskripsi skill saja

- Pilih tepat pasangan `(skill_data, description)` dengan status ordinary yang memenuhi syarat. Cakup playable, shared, dan enemy-only sesuai kepemilikan yang sudah dipakai Mimi. Filter kategori `Skills` saja juga mengambil nama skill sehingga terlalu luas.
- Gunakan pack `ordinary`, glossary aktif, konteks skill, gaya orang ketiga netral, dan validasi placeholder/tag. Pertahankan penanganan BossDesc dan ekspansi `{0}` untuk deskripsi musuh yang memenuhi syarat.
- `config/extraction_schema.json` menetapkan field ini sebagai `literal`. Gunakan jalur ekspor tersebut. Jangan mengubah `skill_data.name`, grup popup, atau aturan regex efek.

### Ukuran data untuk merancang preview

Pembacaan lokal 30 Desember 2026 atas `data/mimi.db` secara read-only dan `data/skill_effects/state.json` memberi gambaran berikut. Jumlah akhir perlu dihitung saat dispatch, setelah pemeriksaan glossary, perlindungan, isolasi, deduplikasi, dan riwayat overhaul.

| Sumber | Aktif | Kondisi sebelum seleksi |
|---|---:|---|
| HomeScreen | 4.683 baris | 4.663 `REVIEWED` dengan sumber cocok dan EN terisi |
| GuildHouse | 9.421 baris | 9.394 `REVIEWED` dengan sumber cocok dan EN terisi |
| Skill Effect | 1.385 grup | 1.385 `VERIFIED`, termasuk 78 grup multi-unit |
| Skill Desc | 2.916 baris | 2.915 `REVIEWED` dan 1 `DRAFT`, dengan 1.860 nilai `key_collapsed_sha` berbeda di seluruh baris |

Dua tabel komentar hanya sebagian dari cakupan menu 6. Tampilkan jumlah baris, kunci unik atau grup, dan pack secara terpisah agar operator tahu berapa banyak pekerjaan yang dikirim.

## Alur launcher dan CLI

### Pekerjaan biasa tetap di menu 1

Jika ada job aktif, **1** melanjutkan dashboard job itu, termasuk overhaul. Jika belum ada, gunakan pilihan **Full Pending [Enter] / Partial Pending** dan pemilih metode standar. Partial Pending dapat mempersempit jenis ordinary/skill, kategori atau tabel ordinary, unit, dan jumlah pack. Pertahankan default backlog penuh serta status biasa `UNTRANSLATED`, `STALE`, `FLAGGED`, `SEEDED` dan grup skill `PENDING`/`STALE`. Pertahankan alur `reconcile-drafts` untuk `DRAFT`.

### Perilaku bersama menu 6–8

- Saat ada job aktif, tampilkan jenis, metode, dan ID job beserta opsi melanjutkan melalui **1** atau collect melalui **2**. Jangan menerbitkan job kedua atau mengubah tujuan job aktif.
- Untuk job baru, panggil satu pemilih metode bersama. **0** kembali tanpa membuat job. Ringkasan sebelum publikasi memuat tujuan, metode, jumlah lolos, jumlah sudah selesai, terlindungi, terisolasi, konflik kunci bersama, dan jumlah yang ditunda karena batas pack. Jika kosong, kembali ke menu tanpa publikasi, pembuatan job kosong, atau pengalihan ke backlog biasa.
- Tampilkan label seperti `[Overhaul · Skill Effect] [Hybrid]` pada Active Job, dashboard, dan hasil collect. Gunakan dashboard, pembagian worker, GitHub sharding, ZIP, dan deduplikasi lintas jalur yang sudah ada.

### Padanan CLI yang diusulkan

```powershell
.\mimi.bat auto-start --overhaul glossary     --mode hybrid
.\mimi.bat auto-start --overhaul skill-effect --mode agent
.\mimi.bat auto-start --overhaul skill-desc   --mode zip
.\mimi.bat auto-start --overhaul glossary     --mode github --unit 106001 --max-packs 20
.\mimi.bat auto-start --mode agent --table unit_comments.description --max-packs 5
```

- Gunakan satu argumen `--overhaul {glossary,skill-effect,skill-desc}`. Nilai itu sudah menetapkan cakupan. Tanpa flag, `auto-start` tetap mengikuti perilaku pending. Flag tanpa nilai, tujuan tak dikenal, atau beberapa tujuan sekaligus ditolak dengan exit code 2.
- `--unit` dan `--max-packs` opsional untuk ketiganya. Batas dan pembagian worker mengikuti aturan metode yang sudah ada. `--only`, `--table`, dan `--category` hanya untuk pending agar tidak menimpa tujuan overhaul. Untuk pending, `--table` menerima tabel atau `table.field` dari skema aktif, membatasi ke ordinary, dan menolak kombinasi dengan `--only skill`. Filter kosong atau tak dikenal tidak boleh memperluas cakupan.
- `--include-current` khusus overhaul untuk mengulang target yang sudah selesai pada revisi yang sama. Semua perlindungan tetap berlaku. Tidak ada flag pemilihan asal terjemahan atau menu terpisah untuk Global EN dan worker.

## Kontrak implementasi

### 1. Satu keputusan seleksi untuk preview dan dispatch

Di `src/mimi/ops/auto_flow.py` gunakan `overhaul_kind` bernilai kosong atau salah satu dari tiga nilai CLI. Pisahkan tujuan ini dari `mode` (metode) dan tipe pack. Teruskan hasil seleksi yang sama ke jalur berbatas maupun tanpa batas, termasuk Hybrid. Hindari menghitung ulang seluruh Assignment per metode atau saat banner digambar ulang.

| Tujuan | Tipe pack | Unit penggantian | Penyimpanan |
|---|---|---|---|
| `glossary` | `ordinary` | Satu kunci efektif beserta target terikat | `translations` di `mimi.db` |
| `skill-effect` | `skill_effects` | Satu `group_id` lengkap | `skill_effects/state.json` |
| `skill-desc` | `ordinary` | Kunci efektif khusus deskripsi beserta target terikat | `translations` di `mimi.db` |

- **Ordinary** — di `workpack/splitter.py`, pilih hanya baris aktif dari snapshot yang sesuai, EN terisi, sumber cocok, `REVIEWED` dan `effective_key_rank` 2 (Global) atau 4 (hasil terjemahan yang dapat diganti). Tetap lindungi `APPROVED`, human, origin otoritatif v4 dan deterministik, entri reserved/manual-review, serta isolasi terbuka. Abaikan pengecualian “Mimi done” hanya untuk ID overhaul yang lolos.
- **Kunci bersama** — cek seluruh grup `effective_ksha` melalui `MaterializationContext` sebelum memotong pack. Bila ada terjemahan terlindungi, target hidup di luar cakupan, atau satu jawaban tidak sah untuk semua anggota, lewati kunci itu dan tampilkan alasannya. Jangan memperluas pilihan unit, menyertakan nama skill, atau memecah satu kunci ke dua gelombang.
- **Skill Effect** — sesuaikan `_select_bounded_skill_state` dan `skill/workflow.py::build_skill_workpacks` yang saat ini memilih `PENDING`/`STALE`. Hanya jalur overhaul boleh menerima daftar grup `VERIFIED` yang lolos. Bila `--unit` dipakai, semua pemilik grup harus berada dalam pilihan. Lewati grup yang kepemilikannya tidak jelas atau melintasi filter. Tanpa filter, kirim setiap grup bersama satu kali.

### 2. Bekukan izin penggantian di host

- `ops/manifest.py::freeze` mengikat tujuan ke run, tipe pack, target, snapshot, dan revisi glossary aktif. Simpan baseline per target di artefak host yang terikat digest. Job biasa dan manifest lama tanpa tujuan overhaul tetap memakai aturan lama. Input worker tidak pernah memberi izin menimpa hasil.
- **Ordinary** — gunakan binding sumber, konteks, anggota, `prior_status`, `prior_origin`, dan `prior_en_sha256`. Terapkan pengecekan yang sama di `target_state`, `ops/health.py`, `ops/collector.py::verify_pending`, dan `workpack/importer.py`, termasuk receipt parsial. Dalam transaksi tulis, cek ulang kelayakan dan seluruh anggota kunci. Hentikan penggantian jika target sudah berubah atau menjadi terlindungi.
- **Skill Effect** — binding sumber saja tidak mendeteksi suntingan EN. Selain identitas DB, `group_id`, `group_content_sha256` dan pemilik, ikat status, origin, serta digest EN, klausa, mode/versi perakitan dan `compiled_rules` lama. Periksa di health dan `collector.py::collect_skills` sebelum commit. Fungsi `verify_pending` saat ini melewati pack skill, sedangkan `collect_skills` menolak grup yang sudah `VERIFIED`. Tambahkan pengecualian khusus grup terikat menu 7 di jalur tersebut.
- Kirim JP dan konteks yang relevan tanpa EN lama milik target sebagai `prior_english_hint` atau `prior_en`. Jangan mengubah status menjadi `STALE` demi memasukkan target ke antrean.

### 3. Collect, apply, dan retry tanpa kehilangan hasil lama

| Hasil | Tindakan host |
|---|---|
| Ordinary bersih dan baseline cocok | Ganti semua target terikat yang sah secara atomik sebagai `REVIEWED` beserta penanda selesai. |
| Popup lolos seluruh pemeriksaan | Simpan bersama EN, klausa, versi perakitan, regex terkompilasi, origin dan penanda sebagai `VERIFIED` melalui mekanisme journal skill yang ada. |
| `@hold`, soft flag, atau cacat dengan identitas pasti | Pertahankan terjemahan dan aturan aktif. Catat kandidat beserta alasan di isolasi. Lanjutkan target independen yang valid. |
| Identitas tidak pasti, binding berubah, atau pemeriksaan global tidak dapat dituntaskan | Tolak commit yang terdampak. Jangan mencatat sukses atau menandai target selesai. |

Untuk benturan regex, pertahankan aturan lama grup yang ditolak dan verifikasi ulang kumpulan final sebelum menyimpan grup lain. Kegagalan verifier tidak boleh membuat popup lama hilang. Hormati receipt yang sudah committed saat collect diulang, termasuk pada Hybrid. Jangan menyelesaikan isolasi hanya karena terjemahan lama masih berstatus `REVIEWED` atau `VERIFIED`.

**Menu 5** perlu mengenali kasus overhaul di `ops/retry_isolated.py`. Simpan tujuan dan identitas baseline bersama kasus. Retry hanya target gagal dengan baseline yang masih cocok, terpisah dari retry pending biasa. Bila ada beberapa jenis kasus, pisahkan berdasarkan tujuan sebelum dispatch. Tutup kasus saat penggantian sah berhasil atau ada penyelesaian eksplisit yang dapat dibuktikan.

**Menu 2** tetap menjalankan ekspor standar `0_MasterDB/` dengan backup dan undo LIFO. Hasil lama tetap tersedia sampai pengganti lolos. Bedakan keberhasilan collect dari keberhasilan apply. Bila apply gagal setelah collect, laporkan langkah pemulihan ekspor tanpa menerjemahkan ulang target yang sudah committed. Menu 3 memulihkan file hasil apply sesuai cakupan undo yang ada.

### 4. Gelombang berikutnya dan auto-sync

- Catat keberhasilan per target dengan `overhaul: true`, `overhaul_kind`, `overhaul_glossary_sha256`, dan identitas sumber serta hasil yang diterima. Gunakan `translations.validation_json` untuk ordinary dan metadata grup untuk skill. Simpan penanda hanya sesudah validasi dan commit berhasil, termasuk saat EN baru identik.
- Lewati target yang sudah selesai bila tujuan, revisi glossary, sumber, dan hasil aktif masih cocok. Dengan demikian `--max-packs` dapat dilanjutkan tanpa mengulang gelombang sebelumnya. Revisi glossary baru membuka kembali kandidat yang masih relevan saat menu itu dipilih. Perubahan JP mengikuti aturan stale dan pending biasa.
- Di `workpack/materialize.py` baca `validation_json` dan gunakan `is_overhaul_protected` pada pemeriksaan target serta saudara sekunci di `extract/global_masterdb.py`. Lindungi hasil overhaul ordinary yang masih valid dari impor ulang Global EN meski revisi glossary berganti. Perlindungan dari impor Global dan keputusan melewati gelombang berikutnya adalah dua pemeriksaan berbeda.
- Di `skill/state.py::sync_skill_state`, bawa penanda grup yang tetap valid ketika state dibangun ulang. Jangan menyalin penanda ke grup yang berubah sumber, hasil, atau identitasnya.

## Kriteria penerimaan dan verifikasi

Tambahkan skenario terfokus di `tests/test_partial_and_overhaul.py` dan perluas pengujian skill atau isolasi yang relevan. Gunakan workspace sementara dan keluaran game salinan.

| Pemeriksaan | Hasil yang harus dibuktikan |
|---|---|
| Launcher dan CLI | Masing-masing menu 6–8 langsung menawarkan keempat metode. Uji 12 kombinasi melalui parameterisasi tanpa publikasi eksternal. Uji Back, job aktif, nol kandidat, flag tidak sah, dan kesetaraan target launcher/CLI. |
| Menu 1 | Enter tetap memilih backlog penuh. Partial dengan kategori, tabel, unit dan batas pack hanya mengirim pending yang cocok. Resume tidak mengubah tujuan. |
| Menu 6 | Satu job mencakup HomeScreen dan GuildHouse, dialog tanpa nama dengan penutur sah, serta UI dengan istilah aktif. Satu entri dengan dua bukti dikirim sekali. Teks tak terkait, identitas tebakan, dan target khusus skill tidak bocor. |
| Menu 7 | Grup bersama dikirim sekali. Filter sebagian pemilik melewati grup. Uji placeholder, metadata konflik, perubahan EN tanpa perubahan JP, benturan regex dan kegagalan .NET. Hanya grup valid berubah. |
| Menu 8 | Deskripsi playable, shared, dan enemy-only termasuk kasus `{0}` mengikuti jalur ekspor masing-masing. Nama dan popup tetap sama. |
| Keamanan penggantian | Uji rank 2/4, perlindungan rank 0/1/3, kunci lintas cakupan, perubahan setelah dispatch, dan manifest lama. Hasil lama tetap tersedia sebelum collect dan saat hold, soft flag, atau gagal validasi. |
| Pemulihan | Uji collect bertahap, replay receipt Hybrid, retry kandidat terisolasi dengan hasil lama masih aktif, pemulihan journal, apply gagal, serta undo file. |
| Gelombang dan sync | Ulangi job berbatas, uji `--include-current`, revisi glossary baru, serta sync ulang. Pastikan Global EN tidak mengembalikan teks lama dan penanda grup skill bertahan pada sync tanpa perubahan. |

Jalankan pemeriksaan berikut setelah implementasi selesai.

```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTEST_ADDOPTS = "-p no:cacheprovider"
py -3.12 -m pytest -q --tb=short tests/test_partial_and_overhaul.py tests/test_pr9_full_backlog_dispatch.py tests/test_slice2a_host_isolation.py tests/test_pr7b_live_health.py tests/test_pr6b_skill_clauses_v2.py tests/test_skill_receipt_target_ids.py
py -3.12 -m pytest -q --tb=short
py -3.12 -m ruff check --no-cache tests src/mimi
```

Untuk uji manual, jalankan **6 → 4**, **7 → 1**, dan **8 → 3** pada salinan kecil dengan target yang diketahui. Periksa isi paket dan label dashboard, lalu gunakan **2** setelah setiap job. Bandingkan teks serta aturan ekspor sebelum dispatch, setelah collect dan apply, lalu setelah `auto-sync`. Ulangi pilihan yang sama untuk memastikan hasil selesai dilewati. Perbarui `docs/USAGE_GUIDE.md` saat fitur diimplementasikan.
