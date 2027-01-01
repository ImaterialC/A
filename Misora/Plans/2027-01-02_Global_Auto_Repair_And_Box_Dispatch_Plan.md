# Auto Repair Global dari CDN dan Auto Story per box

2 Januari 2027 · Revisi 2 · Rencana untuk ditinjau · Belum diimplementasikan

**Auto Repair melengkapi isi yang terbukti hilang. Auto Story hanya menerima bagian yang belum diterjemahkan dan disetujui pengguna.** Ukuran keberhasilan repair adalah semua tambahan yang disetujui ada tepat satu kali dan seluruh isi lama tetap utuh. Jumlah box akhir bisa berbeda dari JP jika Global memiliki adegan tersendiri.

## 1. Alur pengguna

**Check Integrity** hanya membaca. Selalu tampilkan **Auto Repair**, termasuk ketika jumlahnya nol. Pisahkan jumlah file yang bisa diperbaiki dari jumlah box yang bisa diterjemahkan. Tampilkan alasan dan tindakan berikutnya di baris yang sama. Hasil regional yang informasional tetap dapat dibuka dari kelompok ini.

**Auto Repair** memproses satu file di desktop atau pilihan batch di CLI. Setelah pengguna memilih tindakan, Misora otomatis menyalin konten JP yang memenuhi syarat dari CDN tanpa konfirmasi per baris. Cadangkan file terlebih dahulu. Tampilkan terpisah jumlah container yang diperbaiki, box baru, bagian teks yang diisi dalam box lama, dan file yang dilewati beserta alasannya. Jangan menjalankan rename, rewrap, atau karantina pada file Global sebagai efek samping.

**Tawaran Auto Story** muncul satu kali sesudah hasil dibuka ulang dan diverifikasi. Jika tidak ada yang perlu ditulis, tawaran tersedia langsung dari hasil pemeriksaan yang valid. Contoh ilustratif berikut memakai nomor box **setelah** penyisipan.

> **Global 4 box · JP 6 box · Hasil 6 box**
>
> 2 box ditambahkan. Terjemahan di 4 box lama tetap utuh.
>
> Box 2 memiliki 2 bagian JP. Box 5 memiliki 1 bagian JP.
>
> **Kirim 2 box ke Auto Story** · **Lihat daftar** · **Nanti**

**Lihat daftar** memperlihatkan episode, nomor box, nomor segmen, sumber temuan dan jumlah bagian yang akan dikirim. Pengguna dapat mengurangi pilihan. Hitungan pada tombol ikut berubah. Tanpa pilihan, tombol kirim nonaktif. Persetujuan repair tidak memberi izin untuk dispatch atau publikasi Web.

**Nanti**, menutup dialog, atau mode noninteraktif mempertahankan hasil repair dan daftar tertunda lokal. Buka kembali melalui **Check Integrity → Pending Auto Story**. Tampilkan status job aktif dan pilihan melanjutkan job yang sama. Jangan menawarkan pengiriman ulang saat pemindaian biasa. **Collect & Apply** melaporkan bagian selesai, tertunda, dan perlu diperiksa.

## 2. Kapan mengisi, menawarkan, atau melewati

Gunakan tiga salinan untuk episode dan keluarga yang sama. **G** adalah Global asli yang cocok dengan katalog, **L** adalah file lokal terkini, dan **J** adalah sumber CDN JP terverifikasi. Hitung box logis ADV tanpa kelanjutan sintetis PA-04. Catat jumlah G, L sebelum repair, J dan hasil. Jumlah PRINT, VO dan box fisik dilaporkan terpisah.

- **Isi otomatis** bila ada bukti bagian hilang di G, bagian itu masih hilang di L, dan penambahan dari J dapat divalidasi. Ini berlaku juga saat jumlah box sama. Jika G berisi terjemahan tetapi L kosong, perlakukan sebagai potensi edit lokal dan tawarkan perbandingan dengan G. Jangan otomatis menggantinya dengan JP.
- **Tawarkan dispatch** bila jumlah box G dan J berbeda, identitas file terkini sah, dan setidaknya satu bagian ADV lolos seleksi di bagian 5. Simpan selisih awal agar tombol tetap tersedia setelah jumlah L menyamai J. Jika G dan J sama tetapi L berbeda, periksa kerusakan atau edit lokal terlebih dahulu.
- **Jangan membuat job kosong.** Bila jumlah box berbeda tetapi semua sudah diterjemahkan, tampilkan “0 box perlu diterjemahkan”. Bila bukti belum cukup, tampilkan “Belum dapat ditentukan” dan alasan spesifik. Kedua keadaan ini berbeda.

| Kondisi terverifikasi | Hasil repair | Auto Story |
|---|---|---|
| G 4, J 6, dua sisipan pasti, empat box lain selesai | Tambah dua box di posisi sebenarnya | Tawarkan dua box |
| G 4, J 6, L sudah memiliki dua sisipan, satu sudah diterjemahkan | Tidak menulis ulang | Tawarkan satu box tersisa |
| G 4, J 6, dua sisipan dan satu box lama masih berisi satu bagian JP terverifikasi | Tambah dua box | Tawarkan tiga box. Pisahkan dua yang baru dari satu yang sudah ada |
| G 4, J 4, satu segmen teks terbukti hilang | Isi segmen itu, laporkan JP tersisa | Tanpa tawaran otomatis |
| G 5, J 4, satu box eksklusif Global, empat pasangan selesai | Pertahankan kelimanya | Nol. Jangan kirim box eksklusif Global |
| Selisih hanya PRINT, pemenggalan, PA-04 atau format | Jangan menambah apa pun berdasarkan jumlah itu | Tanpa tawaran otomatis |
| Struktur ambigu, sumber berubah, audio baru tidak terbukti atau penyimpanan gagal | Jangan pasang hasil file itu. Lanjutkan file aman lain | Tahan file itu. Tampilkan alasan dan **Compare with JP** bila tersedia |

**Contoh posisi.** Jika G berurutan `A B C D` dan J berurutan `A X B C Y D`, pertahankan teks lokal A, B, C, D. Hanya X dan Y yang ditambahkan. Bila X sudah ada di L dalam bentuk terjemahan, hanya Y yang ditambahkan dan ditawarkan. Mengambil dua box terakhir akan salah.

## 3. Apa yang dibuktikan oleh data pengguna

Lampiran berisi **243 entri ADV Global dengan rincian lengkap** pada TruthVersion `10072000`. Daftar menu di bagian akhir juga memuat file yang tidak memiliki rincian dalam cuplikan. Angka berikut hanya berlaku untuk 243 entri tadi.

| Perbandingan Global dengan JP | Lebih sedikit | Sama | Lebih banyak |
|---|---:|---:|---:|
| Box logis | 0 | 243 | 0 |
| PRINT | 174 | 60 | 9 |
| VO | 0 | 243 | 0 |

Dengan aturan di atas, **tidak ada pemicu tawaran otomatis berdasarkan jumlah box dalam 243 entri ini**. Sebanyak 223 entri mencatat bagian yang belum terpetakan. Ke-243 entri mencatat audio belum terverifikasi. Tidak satu pun dari kedua indikator itu membuktikan dialog hilang.

| Kasus nyata | Keputusan yang harus dapat dijelaskan di UI |
|---|---|
| `6029204` dan `6029206` | Keduanya 4 lawan 4 box. PRINT masing-masing 22 lawan 23 dan 23 lawan 22. Jangan menambah atau menghapus satu dialog hanya dari selisih ini. |
| `7006000` | Dua kolom kosong di box 30 dan 32 tidak punya pasangan JP terverifikasi. Tampilkan alasan, tanpa pengisian spekulatif. |
| `9005136` dan `9011176` | Tiga temuan `MISSING_EMPTY` mengarah ke penanda baris baru literal `\n`. Klasifikasikan sebagai format. Nol dialog baru, nol kiriman. |
| Movie `210200501` | Delapan baris kosong memiliki pasangan JP berisi teks. Periksa identitas dan timing tiap baris. Isi otomatis yang lolos tanpa mengubah timing. Tidak ada dispatch ADV. |
| `5007010` dari [perbandingan sebelumnya](2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) | Global 2 box dan JP 17, tanpa satu pun cue yang cocok. Tampilkan selisih +15 dan alasan konflik. Jangan menyisipkan 15 box atau mengirim 17 box. |
| `5002205` dari perbandingan yang sama | Global 5 box dan JP 1. Pertahankan konten Global. Jangan menghapus empat box agar hitungannya sama. |

Perbandingan sebelumnya mencatat hanya satu dari 2.366 pasangan ADV dengan Global lebih pendek, yaitu `5007010`. Karena kasus itu ambigu, **wajib ada contoh positif dengan pemetaan yang diketahui** untuk membuktikan fitur benar-benar bisa mengisi dan mengirim. Angka historis ini terpisah dari lampiran. Belum ada pemindaian ulang bundle.

## 4. Bukti minimum sebelum menulis

1. **Pastikan sumber.** Cocokkan keluarga, ID episode, aset internal, path, hash katalog Global, manifest, TruthVersion dan hash JP. Untuk Global yang telah diperbaiki, ikuti riwayat cadangan sampai ke G asli. Jika CDN belum tersedia, gunakan sinkronisasi Kyouka terarah pada ID yang diperlukan dalam alur repair, kemudian hitung ulang. Scan biasa tidak mengunduh. Sumber yang belum bisa dibuktikan tetap berstatus belum terverifikasi.
2. **Petakan dua kali.** Cocokkan G dengan J untuk menemukan kekurangan regional, kemudian cocokkan keduanya dengan L untuk mendeteksi sisipan lama, edit dan konflik. Setiap alamat tujuan hanya boleh dipakai sekali. Gunakan urutan langsung hanya ketika struktur berurutan identik tanpa kelanjutan sintetis. Saat struktur berubah, cocokkan konteks cabang, cue unik, peran, batas adegan, kontrol dan perubahan pembicara. Teks yang kebetulan sama tidak membuktikan identitas.
3. **Bedakan tiga jenis tambahan.** Untuk kolom kosong, wajib ada satu pasangan dengan teks bermakna. Untuk segmen atau box baru, buktikan batas kiri dan kanan yang unik, termasuk awal atau akhir adegan. Rentang lokal di antara batas harus kosong pada posisi tambahan atau seluruh isinya sudah terpetakan satu-ke-satu. Jika perbedaan bisa dijelaskan oleh penggabungan, pemecahan, perpindahan atau redaksi ulang, tahan untuk review. Jangan menganggap semua record JP yang tidak terpetakan sebagai sisipan.
4. **Periksa isi tanpa mengubahnya.** Kenali spasi, pemisah fisik dan literal sesuai aturan escape AST, placeholder, markup tanpa teks, tanda baca dan simbol tunggal. Jangan memakai `str.strip()` saja untuk menilai apakah sumber bermakna. Pertahankan markup, jeda dan variabel di sekitar teks nyata. Periksa setiap kemunculan, termasuk teks yang identik pada box berbeda.
5. **Validasi hasil sesuai format.** Untuk ADV, salin hanya rentang perintah yang terbukti milik sisipan. Pastikan VO, TOUCH, tujuan cabang, pilihan, batas box dan referensi aset tetap valid. Tolak rentang dengan dependensi melintas batas yang tidak dapat dibuktikan. `AUDIO_UNVERIFIED` pada cue lama tidak menghalangi isian teks yang tidak mengubah audio. Cue baru wajib memiliki bukti audio yang sesuai. Untuk movie, cocokkan metadata unik dan jaga timing float32. Untuk LipSync, cocokkan voice ID dan status aktif, lindungi placeholder dan baris nonaktif. Baris utuh yang hilang memerlukan bukti posisi dan metadata yang unik. Varian ganda tanpa target aktif yang jelas masuk review.
6. **Buktikan preservasi.** Mulai dari salinan L, bukan episode JP penuh. Setelah simpan sementara dan buka ulang, hapus secara konseptual hanya sisipan terdaftar dan kembalikan nilai kosong yang diisi. Urutan record, argumen, teks, metadata dan aset lain harus kembali setara dengan L sebelum repair. Periksa juga setiap tambahan terhadap J. Jika satu pemeriksaan gagal, batalkan transaksi file itu.

## 5. Hanya box yang belum diterjemahkan

**Unit pilihan adalah box. Unit pengiriman dan penulisan adalah bagian teks terkecil yang bisa diidentifikasi dengan aman.** Contoh berikut mengasumsikan jumlah box berbeda dan pengguna menyetujui semua kandidat.

| Box hasil | Isi | Yang keluar |
|---|---|---|
| 1 | Terjemahan Global | Tidak ada |
| 2 | Dua segmen JP baru | 2.1 dan 2.2 |
| 3 | Terjemahan manual, JP terverifikasi, terjemahan Global | Hanya 3.2 |
| 4 | Terjemahan yang sengaja dipertahankan walau identik dengan sumber | Tidak ada |
| 5 | Hanya penanda baris baru | Tidak ada |

Hasilnya **2 box, 3 bagian**. Setelah 2.1 dan 3.2 diterima, retry hanya boleh berisi **1 box, 1 bagian**, yaitu 2.2. Jangan memperluas retry ke semua segmen box 2.

### Seleksi dan pemeriksaan paket

- Kandidat hanya dialog atau narasi ADV yang baru disalin dari JP atau bagian lokal yang terpetakan unik dan sama persis dengan JP. Keduanya harus mengandung teks Jepang bermakna dan belum pernah diterima sebagai terjemahan. Kecualikan terjemahan tersimpan, bagian yang sengaja dipertahankan, label bersama, judul, pilihan, lokasi dan kolom di luar box. Tampilkan sisa di luar cakupan secara terpisah. Jika teks lama dan JP bercampur tanpa batas yang aman, tahan bagian itu. Jangan kirim seluruh kolom.
- Simpan daftar izin lokal berisi ID episode, hash sumber dan target, identitas box, indeks record, argumen, segmen, posisi bagian serta hash teks sebelum perubahan. Nomor tampilan bukan identitas. Petakan ulang sesudah sisipan. Setiap ID worker harus menunjuk tepat satu bagian yang disetujui. Jangan menggabungkan dua kemunculan teks yang sama.
- Hitung **bagian yang boleh keluar = pilihan pengguna ∩ kandidat yang masih sah − bagian selesai − bagian yang sedang dikerjakan job lain**. Terapkan per episode. Jika input berubah, batalkan pilihan lama dan hitung ulang. Kandidat baru memerlukan persetujuan baru.
- Bangun paket dari daftar ini sejak awal, sebelum assignment, deduplikasi, konteks atau estimasi token. Sertakan hanya teks sumber terpilih beserta informasi pembicara, istilah dan token yang diperlukan. Jangan sertakan terjemahan lama, teks tetangga, metadata cerita lain, hasil sebelumnya, cadangan atau salinan episode lengkap.
- Periksa dua batas keluaran, yaitu berkas Agent/ZIP/Hybrid/Web sebelum dipublikasikan dan permintaan yang ditampilkan worker pada setiap langkah. Setiap bagian harus berasal dari daftar izin. Gabungan ID dalam satu metode pengiriman harus tepat sama dengan pilihan yang masih sah, tanpa duplikasi antarbatch. Mode yang gagal memenuhinya tidak boleh beralih ke dispatch episode penuh.

### Titik perubahan yang wajib ditangani

| Pemilik | Risiko pada alur saat ini dan perubahan yang direncanakan |
|---|---|
| `installed_bundles.py`, `regional_integrity.py`, `translation_inspector.py` | `Slot.blank` memakai `strip()` dan `align` mengembalikan pasangan. Tambahkan klasifikasi isi serta bukti sisipan terpisah dari pasangan yang belum terselesaikan. |
| `bundle_integrity.py`, `regional_merge.py`, `global_reference.py` | Pertahankan `Health.can_repair` khusus container, `protect` dan `INSTALL_ENABLED` untuk alur lama. Beri izin terbatas untuk operasi pengisian terverifikasi dan pembatalannya. Tahap `_stage` lama dimulai dari JP sehingga tidak cocok untuk penyuntingan L. |
| `story_workflow.py`, `story_dispatch.py` | `Library.eligible`, `send`, `_reserves_episode`, verifikasi dan apply biasa menganggap episode terpasang sudah selesai atau berbenturan. Buat jenis job khusus yang terikat ke file terpasang. Periksa reservasi pada scan, dispatch, resume, collect, apply dan cancel tanpa melonggarkan aturan job biasa. |
| `story_packet.py`, `story_worker.py` | Petakan `fields` ke bagian terpilih sebelum `build`. Untuk job ini, jangan sertakan `prev`, `_build_retry_ctx`, atau `box_siblings` yang sudah valid. Mode konteks penuh tidak boleh memperluas cakupan. Di `story_dispatch.py`, jangan mengekspor jawaban lewat `_retry_seed` atau hasil siap pakai. Simpan kemajuan yang sah di sisi lokal. |
| `story_apply.py`, `story_workflow.py` | Validasi ulang daftar izin dan QC saat replay dan collect. Tulis hanya bagian yang sah pada hasil repair. Jangan menjalankan instalasi episode baru, mengubah label bersama atau menerapkan word wrap ke box lain. |
| `core/story_launcher.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py` | Gunakan satu hasil keputusan dari core untuk hitungan, alasan, tombol, batch dan daftar tertunda. Worker tidak menyentuh Tk. Tampilkan hasil di thread UI. |

## 6. Kegagalan, kelanjutan dan undo

- **Sebelum menulis**, periksa kembali kepemilikan path, mode baca saja, duplikat, konflik registry, dokumen kotor, job aktif, versi CDN dan hash file. Gunakan satu pemilik lock pada setiap operasi. Lepaskan saat menunggu pilihan pengguna dan validasi ulang setelahnya. Reservasi episode harus bertahan lintas proses selama job aktif.
- **Repair dan Apply memiliki transaksi terpisah.** Catat hash sebelum dan sesudah, backup terverifikasi, pemetaan, pilihan dan status pekerjaan secara lokal. Simpan jurnal sebelum penggantian atomik. Jika aplikasi terhenti, cocokkan hash lama untuk membatalkan atau hash baru untuk memverifikasi dan menyelesaikan pencatatan. Hash ketiga menandakan perubahan eksternal. Jangan menimpanya. Bila validasi atau pencatatan gagal, pulihkan backup hanya jika hasil masih dimiliki transaksi.
- **Pengiriman terputus.** Jika pasti belum terkirim, pertahankan daftar tertunda. Jika status publikasi belum pasti, cek identitas job dan hasil publikasi sebelum mencoba lagi. Jangan menciptakan job kedua. Pembatalan job melepaskan reservasi dan menolak balasan terlambat tanpa menghapus isi hasil repair.
- **Balasan parsial.** Tolak paket yang identitas job, versi, cakupan atau ID-nya tidak dapat dipercaya, termasuk ID asing dan ganda. Jika identitas sah dan hanya mutu teks yang gagal, simpan bagian valid dan sisakan yang gagal. Perbarui hash target serta pemetaan sisa setelah setiap apply yang berhasil. Pengiriman ulang jawaban yang sama tidak boleh menulis dua kali.
- **Undo berurutan.** Batalkan setiap Apply dari yang terbaru sampai kembali ke hasil repair, lalu Undo Repair mengembalikan file semula. Periksa hash pada setiap langkah, batalkan pekerjaan terkait dan segarkan hasil pemeriksaan. Kasus tanpa penulisan repair hanya memiliki Undo Apply.

## 7. Syarat penerimaan

| Tahap | Bukti yang harus ditunjukkan sebelum tahap berikutnya |
|---|---|
| 1. Deteksi tanpa menulis | Tabel keputusan di bagian 2 dan kasus di bagian 3 memberikan alasan yang tepat. Tambahkan contoh positif sisipan awal, tengah, akhir, segmen kosong, cue berulang, percabangan serta kelanjutan PA-04. |
| 2. Repair pada salinan | Uji buka ulang dan preservasi bagian 4. Repair kedua menghasilkan nol tambahan dan hash file tetap sama. Uji mode baca saja, CDN berubah, backup gagal, interupsi, konflik varian, undo dan playback untuk sisipan struktural. |
| 3. Dispatch terbatas | Uji contoh bagian 5 pada setiap metode secara offline. Periksa isi arsip, direktori, data Web sebelum publikasi, keluaran worker, resume dan retry. Cocokkan ID persis. Gunakan teks penanda unik pada terjemahan lama dan pastikan tidak muncul di keluaran mana pun. Uji dua proses bersamaan dan nol kandidat. |
| 4. Collect dan antarmuka | Buktikan hanya alamat terpilih berubah, termasuk pada balasan parsial. Uji ID asing, hash berubah, edit setelah Nanti, restart, cancel, undo berulang dan satu file gagal di tengah batch. Pastikan repair container dan Auto Story biasa tidak berubah. Tinjau tampilan CLI dan desktop saat hitungan nol maupun positif. |

Mulai pengujian mendatang dari `tests/test_v162_integrity_and_translation_inspection.py` dan `tests/test_story_workflow_headless_contract.py`. Lanjutkan Tier 1, Tier 2 dan QA Windows dengan salinan terpisah. Semua pemeriksaan implementasi di atas masih direncanakan.

## Acuan

- [Rencana integritas Global dan JP](2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) dan [status menu lokal](../Reports/2027-01-02_Regional_Integrity_Menu_Handoff.md). Perubahan kebijakan yang diusulkan hanya menyangkut pengisian otomatis atas kekurangan terverifikasi dan tawaran dispatch terbatas.
- [Misora-Editor main pada 8d9bd2d3](https://github.com/ImaterialC/Misora-Editor/tree/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81) beserta sembilan perubahan lokal yang sudah ada saat peninjauan. Perilaku menu lokal belum diverifikasi dalam aplikasi.
