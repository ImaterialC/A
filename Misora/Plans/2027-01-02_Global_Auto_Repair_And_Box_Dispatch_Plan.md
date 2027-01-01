# Auto Repair Global dari CDN dan Auto Story per box

2 Januari 2027 · **Revisi 3** · Rencana implementasi · Belum diimplementasikan

**Satu rekap, satu pilihan dispatch, satu tugas Agent untuk semua kandidat yang instruksinya cocok.** Kategori integritas menjelaskan kondisi file kepada pengguna. Misora menggabungkan pekerjaan sebelum membuat tugas agent. Agent hanya menerima bagian yang belum diterjemahkan dan disetujui.

Auto Repair melengkapi isi yang terbukti hilang. Ukuran keberhasilannya adalah semua tambahan terpasang tepat satu kali dan seluruh isi lama yang dipertahankan tetap utuh. Jumlah box akhir boleh berbeda dari JP jika Global memiliki adegan tersendiri.

## 1. Dari pemeriksaan ke tindakan

1. **Check Integrity** membaca seluruh instalasi tanpa mengubah bundle, konfigurasi atau antrean dan tanpa mengunduh. Setelah pemeriksaan selesai, buat dua HTML lokal di luar instalasi dan buka rekap. CLI dan desktop menampilkan ringkasan yang sama. Jangan meminta keputusan selama iterasi file.
2. **Pilih tindakan per kelompok.** Tampilkan **Auto Repair**, **Tinjau penggantian Global**, **Tinjau file tanpa teks**, **Periksa konflik** dan **Siapkan Auto Story**, beserta jumlah dan alasan bila nonaktif. Izinkan penyaringan, pemilihan satu atau banyak file, pengecualian dan pembatalan. Auto Repair tetap terlihat saat nol. Penghapusan tidak ikut tombol repair massal.
3. **Auto Repair** mencadangkan dan melengkapi semua kekurangan yang lolos pada pilihan pengguna dari CDN JP tanpa konfirmasi per baris. Pisahkan hasil perbaikan container, sisipan box, isian segmen dan file yang dilewati. Jangan menjalankan rename, rewrap atau karantina sebagai efek samping.
4. **Satu tawaran Auto Story.** Buka ulang hasil yang berubah, verifikasi ulang, gabungkan dengan kandidat valid yang tidak perlu ditulis, lalu tampilkan satu daftar final. Sertakan yang dipilih dari alur CDN. Tampilkan family, episode, nomor box dan segmen setelah repair, sumber temuan, jumlah tugas Agent dan alasan bila lebih dari satu. Pengguna bisa mengurangi pilihan. Perbarui hitungan dan nonaktifkan tombol kirim saat kosong. Persetujuan repair, penghapusan, masuk query, dispatch dan publikasi Web tetap terpisah.
5. **Nanti** atau menutup dialog menyimpan pilihan yang sudah disetujui secara lokal tanpa mengirim. Mode noninteraktif tidak memberi persetujuan implisit. Buka lagi melalui **Check Integrity → Pending Auto Story**. Tampilkan job aktif dan opsi melanjutkannya. Scan berikutnya tidak membuat job ulang. **Collect & Apply** melaporkan bagian selesai, tertunda dan perlu diperiksa.

> **Contoh setelah repair** · Global 4 box · JP 6 box · Hasil 6 box
>
> Dua box ditambahkan. Empat terjemahan lama tetap utuh. Box 2 memuat dua bagian JP dan box 5 satu bagian JP.
>
> **Kirim 2 box ke Auto Story** · **Lihat daftar** · **Nanti**

## 2. Keputusan per file

Gunakan tiga salinan untuk episode dan keluarga yang sama. **G** adalah Global asli yang cocok dengan katalog, **L** file lokal terkini, dan **J** sumber CDN JP terverifikasi. Hitung box logis ADV tanpa kelanjutan sintetis PA-04. Catat G, L sebelum repair, J dan hasil. Laporkan PRINT, VO dan box fisik secara terpisah.

**Nilai teks yang dapat tampil di game.** Periksa semua lokasi tampilan yang dikenali, termasuk narasi, dialog, judul, pilihan, nama yang terlihat dan subtitle aktif. Abaikan nama aset, ID voice, perintah, debug, tag dan placeholder murni sebagai bukti bahasa Inggris. Huruf Latin saja tidak membuktikan terjemahan. Bedakan teks Inggris yang berguna, JP bermakna, kosong, format dan tidak pasti. Catat cakupan parser dan contoh per lokasi. Teks di luar cakupan dispatch tetap diperhitungkan saat melindungi file.

| Kondisi yang terbukti | Tindakan | Masuk query bersama |
|---|---|---|
| Lengkap dan selesai | Pertahankan | Tidak |
| Ada terjemahan berguna dan konten hilang di G serta L | Lengkapi otomatis dari J saat Auto Repair | Hanya bagian yang masih belum diterjemahkan |
| Ada Inggris dan JP, termasuk saat jumlah box sama | Lindungi terjemahan lama | Hanya bagian JP terverifikasi |
| Global seluruhnya JP atau kosong, L tidak punya terjemahan berguna, J memiliki teks | Tawarkan **Buang Global & Gunakan CDN** | Opsional setelah beralih ke J |
| G, L dan J terbukti tanpa teks tampilan | Tawarkan **Hapus & Ingat** | Dikecualikan |
| Pasangan tidak unik atau berbeda struktur | Bandingkan dan selesaikan pemetaan | Hanya bagian independen yang sudah aman |
| Identitas file, bahasa atau pembacaan tidak meyakinkan | Pertahankan dan jelaskan bukti yang kurang | Tahan cakupan yang tidak dapat dipercaya |

Utamakan bukti identitas dan perlindungan edit lokal. Jika G berisi terjemahan tetapi L kosong, tawarkan perbandingan dengan G. Jika L memiliki terjemahan tambahan, lindungi meskipun G seluruhnya JP. Jangan otomatis mengisi atau membuang seluruh file yang memenuhi alur penggantian. Bahasa lain, nama ambigu, simbol yang mungkin ditampilkan, format tak dikenal, parser gagal, CDN hilang atau angka nol akibat pembacaan parsial tidak memenuhi syarat penghapusan.

### 2.1 Pencocokan gagal

Setelah pemeriksaan di bagian 4, tampilkan titik kegagalan beserta pasangan alternatif. Sediakan **Compare & Resolve** untuk memetakan manual dan memvalidasi ulang, **Translate Japanese Only** untuk bagian independen yang pasti, **Keep Global**, serta **Rebuild from CDN** dengan pratinjau kehilangan isi, backup dan persetujuan khusus. Jangan menebak berdasarkan urutan. Jika konflik dapat mengubah alamat tujuan, tahan seluruh file. Rebuild tidak mengizinkan pengiriman ulang terjemahan yang sudah tersedia. Selesaikan pemetaan terjemahan yang harus dipertahankan sebelum melanjutkan.

### 2.2 Tidak ada terjemahan Inggris, J memiliki teks

> **Tidak ditemukan teks Inggris yang dapat ditampilkan dalam game.** Sumber CDN JP memiliki teks. Tinjau bukti sebelum membuang Global dari instalasi.
>
> **Buang Global & Gunakan CDN** · **Pertahankan** · **Lihat bukti**
>
> Pilihan terpisah · **Sertakan dalam query dispatch Auto Story**

- Tunjukkan jumlah dan sampel G/L/J serta alasan tidak ada terjemahan yang akan hilang. Setelah konfirmasi, cadangkan L di luar direktori yang dipindai, keluarkan salinan aktif dan periksa ulang duplikat, varian yang menjadi aktif dan registry. Jika tujuan masih terisi, tahan dan tampilkan konflik.
- Gunakan J terverifikasi langsung sebagai sumber Auto Story. Jangan memasang JP mentah sebagai terjemahan. Bedakan sumber Misora dari perilaku fallback game yang perlu diuji. Catat **Pending CDN Translation** agar tetap dapat ditemukan setelah restart. Tanpa pilihan masuk query, jangan menyertakannya otomatis melalui jalur New atau job lain.
- Masuk query tidak mengirim data. Keputusan dispatch dilakukan sekali di bagian 5. Setelah hasil sah, pasang melalui jalur instalasi yang sesuai. Jangan menandai kasus ini sebagai tanpa teks.

### 2.3 Tidak ada teks pada kedua sisi

> **Tidak ditemukan teks Inggris yang bermanfaat untuk ditampilkan dalam game.** Perbandingan dengan CDN JP memastikan tidak ada teks yang dapat diterjemahkan.
>
> **Hapus & Ingat** · **Pertahankan** · **Lihat bukti**

- Wajib berhasil memeriksa seluruh G, L dan J yang sesuai. Semua lokasi tampilan harus terbukti tanpa teks. Ketiadaan huruf Inggris dan Jepang saja tidak cukup. Bila J memiliki teks, gunakan bagian 2.2 jika memenuhi syarat. Jika satu sumber gagal, tampilkan **Belum dapat ditentukan**.
- Hanya **Hapus & Ingat** yang mencadangkan, mengeluarkan file dari instalasi dan mencatat bukti setelah penghapusan terverifikasi. **Pertahankan** tidak menghapus atau menulis pengecualian.
- Usulan konfigurasi Misora `story_workflow.verified_no_text` menyimpan lingkup instalasi, family, ID, SHA-256 G/L/J, TruthVersion dan identitas manifest, versi pemeriksa, waktu, alasan, rujukan bukti dan backup. Pertahankan data saat konfigurasi disimpan ulang oleh CLI maupun desktop.
- Selama bukti berlaku, kecualikan dari New, Missing Translation, Auto Repair, unduh ulang dan dispatch. Tampilkan **Verified No Text** pada rekap terpisah dari file aktif. Periksa identitas manifest sebelum melewati unduhan. Perubahan sumber, TruthVersion, pemeriksa atau kemunculan file lokal baru membatalkan pengecualian dan memicu verifikasi ulang. Bukti kedaluwarsa tidak mengizinkan penghapusan baru. Sediakan **Periksa ulang** dan **Undo**.

### 2.4 Jumlah box dan kelayakan

Selisih jumlah box memicu pemeriksaan. Tawaran ditentukan oleh bagian yang memenuhi syarat meski jumlah sama. Simpan selisih awal agar hasil repair tetap dapat dijelaskan. Jika G dan J sama tetapi L berbeda, periksa edit atau kerusakan lokal dahulu. Bedakan **0 box perlu diterjemahkan** dari **Belum dapat ditentukan**. Jangan membuat job kosong.

| Kondisi terverifikasi | Hasil repair | Auto Story |
|---|---|---|
| G 4, J 6, dua sisipan pasti, empat box lain selesai | Tambah dua box di posisi sebenarnya | Tawarkan dua box |
| G 4, J 6, L sudah memiliki dua sisipan, satu sudah diterjemahkan | Tidak menulis ulang | Tawarkan satu box tersisa |
| G 4, J 6, dua sisipan dan satu box lama berisi JP terverifikasi | Tambah dua box | Tiga box dalam satu tugas, asal masing-masing terlihat di rekap |
| G 4, J 4, satu segmen terbukti hilang dalam file berisi terjemahan | Isi segmen | Tawarkan hanya bagian JP itu |
| G 5, J 4, satu box eksklusif Global, empat pasangan selesai | Pertahankan kelimanya | Nol. Jangan kirim box eksklusif Global |
| Selisih hanya PRINT, pemenggalan, PA-04 atau format | Jangan menambah berdasarkan jumlah | Selisih ini sendiri tidak menghasilkan kandidat |
| Sumber berubah, audio baru tidak terbukti atau penyimpanan gagal | Jangan pasang hasil file itu. Lanjutkan file aman lain | Tahan file itu dan tampilkan alasannya |

**Contoh posisi.** Jika G berurutan `A B C D` dan J berurutan `A X B C Y D`, pertahankan teks lokal A, B, C, D. Hanya X dan Y yang ditambahkan. Bila X sudah ada di L dalam bentuk terjemahan, hanya Y yang ditambahkan dan ditawarkan. Mengambil dua box terakhir akan salah.

## 3. Apa yang dibuktikan oleh data pengguna

Lampiran berisi **243 entri ADV Global dengan rincian lengkap** pada TruthVersion `10072000`. Daftar menu di bagian akhir juga memuat file yang tidak memiliki rincian dalam cuplikan. Angka berikut hanya berlaku untuk 243 entri tadi.

| Perbandingan Global dengan JP | Lebih sedikit | Sama | Lebih banyak |
|---|---:|---:|---:|
| Box logis | 0 | 243 | 0 |
| PRINT | 174 | 60 | 9 |
| VO | 0 | 243 | 0 |

Seluruh 243 entri memiliki jumlah box yang sama. Revisi 3 tetap memeriksa JP yang tersisa per bagian. Sebanyak 223 entri mencatat bagian yang belum terpetakan. Ke-243 entri mencatat audio belum terverifikasi. Kedua indikator ini belum membuktikan dialog hilang dan tidak menentukan jumlah kandidat dispatch.

| Kasus nyata | Keputusan yang harus dapat dijelaskan di UI |
|---|---|
| `6029204` dan `6029206` | Keduanya 4 lawan 4 box. PRINT masing-masing 22 lawan 23 dan 23 lawan 22. Jangan menambah atau menghapus satu dialog hanya dari selisih ini. |
| `7006000` | Dua kolom kosong di box 30 dan 32 tidak punya pasangan JP terverifikasi. Tampilkan alasan, tanpa pengisian spekulatif. |
| `9005136` dan `9011176` | Tiga temuan `MISSING_EMPTY` mengarah ke penanda baris baru literal `\n`. Klasifikasikan sebagai format. Nol dialog baru, nol kiriman. |
| Movie `210200501` | Delapan baris kosong memiliki pasangan JP berisi teks. Larang Verified No Text. Periksa semua bidang tampilan dan bukti timing. Bila tidak ada terjemahan yang dilindungi, tawarkan bagian 2.2 dengan aturan subtitle. |
| `5007010` dari [perbandingan sebelumnya](2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) | Global 2 box dan JP 17, tanpa satu pun cue yang cocok. Tampilkan selisih +15 dan alasan konflik. Jangan menyisipkan 15 box atau mengirim 17 box. |
| `5002205` dari perbandingan yang sama | Global 5 box dan JP 1. Pertahankan konten Global. Jangan menghapus empat box agar hitungannya sama. |

Perbandingan sebelumnya mencatat hanya satu dari 2.366 pasangan ADV dengan Global lebih pendek, yaitu `5007010`. Karena kasus itu ambigu, **wajib ada contoh positif dengan pemetaan yang diketahui** untuk membuktikan fitur benar-benar bisa mengisi dan mengirim. Angka historis ini terpisah dari lampiran. Belum ada pemindaian ulang bundle.

## 4. Bukti minimum sebelum menulis

1. **Pastikan sumber.** Cocokkan keluarga, ID episode, aset internal, path, hash katalog Global, manifest, TruthVersion dan hash JP. Untuk Global yang telah diperbaiki, ikuti riwayat cadangan sampai ke G asli. Jika CDN belum tersedia, gunakan sinkronisasi Kyouka terarah pada ID yang diperlukan dalam alur repair, kemudian hitung ulang. Scan biasa tidak mengunduh. Sumber yang belum bisa dibuktikan tetap berstatus belum terverifikasi.
2. **Petakan dua kali.** Cocokkan G dengan J untuk menemukan kekurangan regional, kemudian cocokkan keduanya dengan L untuk mendeteksi sisipan lama, edit dan konflik. Setiap alamat tujuan hanya boleh dipakai sekali. Gunakan urutan langsung hanya ketika struktur berurutan identik tanpa kelanjutan sintetis. Saat struktur berubah, cocokkan konteks cabang, cue unik, peran, batas adegan, kontrol dan perubahan pembicara. Teks yang kebetulan sama tidak membuktikan identitas.
3. **Bedakan tiga jenis tambahan.** Untuk kolom kosong, wajib ada satu pasangan dengan teks bermakna. Untuk segmen atau box baru, buktikan batas kiri dan kanan yang unik, termasuk awal atau akhir adegan. Rentang lokal di antara batas harus kosong pada posisi tambahan atau seluruh isinya sudah terpetakan satu-ke-satu. Jika perbedaan bisa dijelaskan oleh penggabungan, pemecahan, perpindahan atau redaksi ulang, tahan untuk review. Jangan menganggap semua record JP yang tidak terpetakan sebagai sisipan.
4. **Periksa isi tanpa mengubahnya.** Kenali spasi, pemisah fisik dan literal sesuai aturan escape AST, placeholder, markup tanpa teks, tanda baca dan simbol tunggal. Jangan memakai `str.strip()` saja untuk menilai apakah sumber bermakna. Pertahankan markup, jeda dan variabel di sekitar teks nyata. Periksa setiap kemunculan, termasuk teks yang identik pada box berbeda.
5. **Validasi hasil sesuai format.** Untuk ADV, salin hanya rentang perintah yang terbukti milik sisipan. Pastikan VO, TOUCH, tujuan cabang, pilihan, batas box dan referensi aset tetap valid. Tolak rentang dengan dependensi melintas batas yang tidak dapat dibuktikan. `AUDIO_UNVERIFIED` pada cue lama tidak menghalangi isian teks yang tidak mengubah audio. Cue baru wajib memiliki bukti audio yang sesuai. Untuk movie, cocokkan metadata unik dan jaga timing float32. Untuk LipSync, cocokkan voice ID dan status aktif, lindungi placeholder dan baris nonaktif. Baris utuh yang hilang memerlukan bukti posisi dan metadata yang unik. Varian ganda tanpa target aktif yang jelas masuk review.
6. **Buktikan preservasi.** Untuk Auto Repair, mulai dari salinan L. Setelah simpan sementara dan buka ulang, hapus secara konseptual hanya sisipan terdaftar dan kembalikan nilai kosong yang diisi. Urutan record, argumen, teks, metadata dan aset lain harus kembali setara dengan L sebelum repair. Periksa juga setiap tambahan terhadap J. Jika satu pemeriksaan gagal, batalkan transaksi file itu.

## 5. Satu query hingga tugas agent

**Aturan utama.** Satukan semua kandidat yang dipilih dan kompatibel sebelum membentuk tugas. Jangan membuat satu job per kategori lalu menyatukan tampilannya di dashboard. Untuk mode Agent yang kompatibel, hasil nyata harus berupa satu tugas, satu folder kerja, satu instruksi awal, satu antrean worker dan satu alur pengumpulan. Episode tetap memiliki identitas, urutan adegan, glossary, pembicara dan alamat hasil masing-masing.

### 5.1 Penggabungan dan kualitas terjemahan

1. **Gabungkan** bagian JP hasil repair, sisa JP di file campuran, bagian terverifikasi setelah pemetaan manual dan kandidat dari sumber CDN yang disetujui. Sertakan sisa pilihan tertunda yang dipilih kembali. Kategori hanya menjadi label bukti lokal. Jangan memasukkan backlog lain tanpa pilihan pengguna.
2. **Hilangkan duplikasi berdasarkan identitas.** Gunakan family, episode, revisi sumber, box logis dan alamat bagian yang telah dipetakan. Satu bagian dari tiga temuan hanya keluar sekali. Dua kemunculan dialog identik pada posisi berbeda tetap dua bagian. Jika versi sumber, tujuan atau pemetaan saling bertentangan, tahan konflik. Jangan memilih salah satunya secara diam-diam.
3. **Tentukan instruksi yang diperlukan.** Pertahankan urutan arc, episode dan box. Terapkan aturan umum sekali dan aturan khusus yang kompatibel pada cakupan yang tepat. Perbedaan speaker, istilah, sumber, folder instalasi, status repair dan metode apply ditangani per item. Semuanya dapat berada di tugas yang sama. Jangan meminta agent memilih cara instalasi atau menangani kategori integritas.
4. **Pisahkan tugas penerjemah hanya jika instruksi benar-benar bertentangan dan menggabungkannya berisiko menurunkan mutu.** Contoh, aturan subtitle movie mengharuskan teks ringkas, mempertahankan vokalisasi dan melarang tebakan speaker. Jika aturan ini dapat dibatasi secara andal pada item movie, tetap gabungkan. Jika aturan satu prompt akan merusak atribusi dialog ADV, pisahkan hanya kelompok tersebut. Nama family saja tidak cukup. Tampilkan aturan yang bertentangan, dampaknya dan jumlah tugas sebelum persetujuan.
5. **Pertahankan batas teknis metode yang dipilih.** Estimasikan token setelah seleksi. Pertahankan batas transport, ukuran, slot dan urutan arc yang berlaku untuk Hybrid/ZIP/Web. Bila perlu beberapa paket atau langkah worker, pertahankan satu penugasan logis dan satu progres untuk instruksi yang kompatibel. Jangan mengubah segmen teknis menjadi tugas agent per kategori. Bila metode tidak mampu memuat pilihan secara aman, jelaskan batasnya dan tawarkan metode yang mendukung atau pengurangan pilihan sebelum kirim. Jangan menghilangkan item diam-diam.
6. **Pisahkan penulisan hasil di Misora.** Simpan relasi lokal dari ID worker ke sumber dan tujuan per episode. Patch hanya alamat yang disetujui pada L yang masih cocok. Untuk CDN setelah pelepasan Global, periksa kembali ketiadaan target, gunakan sumber J yang terikat dan jalur instalasi baru yang tervalidasi. Jangan memasang salinan mentah atau menimpa instalasi baru. Satu kegagalan lokal tidak membatalkan hasil sah episode lain.

**Contoh wajib untuk mode Agent** — semua kandidat di bawah memakai instruksi ADV yang sama.

| Episode ilustratif | Asal temuan | Bagian terpilih | Cara memasang hasil |
|---|---|---|---|
| A | Dua box dipulihkan dari J | Box 2 dan 5 | Patch L |
| A | Pemeriksa juga menemukan JP di box 5 | Bagian yang sama di box 5 | Alamat yang sama, hitung sekali |
| B | Campuran Inggris dan JP | Box 3 segmen 2 | Patch L |
| C | Global seluruhnya JP, pengguna memilih CDN | Box 1 dan 2 dari J | Instalasi dari J |
| D | Pemetaan manual selesai | Box 7 | Patch L |

Dengan satu segmen per box terpilih, rekap menunjukkan **4 episode · 6 box unik · 6 segmen · 1 tugas Agent**. Menukar urutan temuan atau menambah label integritas tidak boleh mengubah isi, urutan atau jumlah tugas. Tidak ada prompt terpisah untuk A, B, C atau D.

### 5.2 Hanya bagian yang belum diterjemahkan

**Unit pilihan ADV adalah box. Unit pengiriman dan penulisan adalah bagian teks terkecil yang bisa diidentifikasi dengan aman.** Jumlah box Global dan JP boleh sama. Contoh berikut berlaku setelah pengguna menyetujui semua kandidat.

| Box hasil | Isi | Yang keluar |
|---|---|---|
| 1 | Terjemahan Global | Tidak ada |
| 2 | Dua segmen JP baru | 2.1 dan 2.2 |
| 3 | Terjemahan manual, JP terverifikasi, terjemahan Global | Hanya 3.2 |
| 4 | Terjemahan yang sengaja dipertahankan walau identik dengan sumber | Tidak ada |
| 5 | Hanya penanda baris baru | Tidak ada |

Hasilnya **2 box, 3 bagian**. Setelah 2.1 dan 3.2 diterima, retry hanya boleh berisi **1 box, 1 bagian**, yaitu 2.2. Jangan memperluas retry ke semua segmen box 2.

### 5.3 Seleksi dan pemeriksaan paket

- Untuk ADV, pilih dialog atau narasi dalam box yang baru dipulihkan, bagian lokal yang terpetakan unik dan sama persis dengan JP, atau bagian dari J setelah pengguna memilih penggunaan CDN. Syaratnya adalah JP bermakna dan belum ada terjemahan yang diterima. Periksa juga riwayat sebelum penggantian. Kecualikan bagian yang sengaja dipertahankan, label bersama, judul, pilihan, lokasi dan kolom di luar box. Tampilkan sisa di luar cakupan secara terpisah. Bila teks lama dan JP bercampur tanpa batas aman, tahan bagian itu.
- Untuk movie dan LipSync, gunakan jalur serta identitas asli masing-masing. Pilih hanya baris aktif yang belum diterjemahkan dan terverifikasi. Jangan mengubahnya menjadi box ADV. Hitung baris terpisah dari box. Lindungi timing, pemisah, placeholder dan batas suara. Jika filter per bagian tidak bisa dijamin untuk suatu format, tahan item itu dengan alasan. Jangan mengirim satu episode penuh sebagai pengganti.
- Simpan daftar izin lokal berisi family, ID episode, hash sumber dan target atau bukti target belum ada, identitas box, indeks record, argumen, segmen, posisi bagian serta hash teks sebelum perubahan. Gunakan alamat sumber yang stabil sebagai identitas meskipun nomor tampilan berubah. Petakan ulang sesudah sisipan. Setiap ID worker harus menunjuk tepat satu bagian yang disetujui. Jangan menggabungkan dua kemunculan teks yang sama.
- Hitung **bagian yang boleh keluar = pilihan pengguna ∩ kandidat yang masih sah − bagian selesai − bagian yang sedang dikerjakan job lain**. Terapkan per episode sebelum penggabungan akhir. Jika input berubah, batalkan pilihan lama dan hitung ulang. Kandidat baru memerlukan persetujuan baru.
- Saring dengan daftar izin, hilangkan duplikasi menurut bagian 5.1, lalu bentuk assignment, konteks dan estimasi token dari hasilnya. Sertakan hanya teks sumber terpilih beserta informasi pembicara, istilah dan token yang diperlukan. Jangan sertakan terjemahan lama, teks tetangga, metadata cerita lain, hasil sebelumnya, cadangan atau salinan episode lengkap.
- Periksa dua batas keluaran, yaitu berkas Agent/ZIP/Hybrid/Web sebelum dipublikasikan dan permintaan yang ditampilkan worker pada setiap langkah. Setiap bagian harus berasal dari daftar izin. Gabungan ID dalam satu metode pengiriman harus tepat sama dengan pilihan yang masih sah, tanpa duplikasi antarbatch. Mode yang gagal memenuhinya tidak boleh beralih ke dispatch episode penuh.

## 6. Dua laporan HTML per sesi

Simpan tepat dua berkas HTML lokal dalam `IntegrityReports/<waktu-ID-sesi>/`. Keduanya membaca hasil pemeriksaan yang sama, memuat ID sesi, waktu, versi pemeriksa, TruthVersion, status kelengkapan scan serta tautan timbal balik langsung ke file dan temuan yang sama. Simpan di luar instalasi dan paket agent. Buka **integrity_report.html** otomatis setelah laporan siap. Sediakan **Open Technical Log**, hormati `--no-open` dan tampilkan kedua path jika browser gagal. Kegagalan membuat atau membuka laporan harus terlihat di CLI dan desktop.

### integrity_report.html — keputusan pengguna

- Tampilkan rekap berdasarkan tindakan, lalu detail yang dapat dibuka. Awali dengan cakupan pemeriksaan, jumlah file terinstal, episode unik, box, segmen dan baris. Sertakan file sehat, varian nonaktif, konflik dan yang gagal dibaca. Satu file fisik mendapat satu kategori utama. Urutan prioritasnya adalah gagal verifikasi, konflik, tinjau penghapusan atau penggantian, repair, JP tersisa, sehat. Gunakan label tambahan untuk temuan lain. Jumlah kategori harus sama dengan total file pada snapshot tersebut. Pisahkan riwayat file yang dikeluarkan, Verified No Text dan kandidat CDN dari jumlah instalasi aktif.
- Sediakan pencarian ID, nama dan path, filter family, kondisi dan rekomendasi. Per file tampilkan lokasi dan varian aktif, G/L/J berdampingan, jumlah box logis/fisik, PRINT, VO, teks Inggris/JP/kosong/tidak pasti, contoh teks dan alamat segmen, bukti pencocokan, alasan kegagalan, pemeriksaan yang belum selesai, tindakan yang ditawarkan dan dampaknya. Bedakan **tidak diperiksa**, **tidak ditemukan** dan **terbukti kosong**.
- Perlihatkan sebelum dan sesudah, terjemahan yang dilindungi, daftar tepat bagian yang akan keluar, jumlah tugas agent, status pending, hasil apply dan undo. Kelompokkan bukti berdasarkan kategori tanpa mengubah daftar dispatch. HTML bersifat baca saja. Konfirmasi tindakan dilakukan di Misora.

### integrity_log.html — bukti teknis

Catat urutan kejadian dengan waktu, versi, sumber, manifest dan hash, cakupan parser, keputusan pemetaan, perbedaan box/PRINT/VO, validasi dan kegagalan. Sertakan pilihan pengguna, alasan melewati file, status backup dan rollback, hash sebelum/sesudah, ID job, deduplikasi, alasan pemisahan instruksi, hasil collect dan apply. Tautkan setiap kejadian ke detail rekap. Hindari token akses dan rahasia.

**Perilaku bersama.** Keduanya bekerja offline. Escape teks game, nama file dan pesan kesalahan agar tidak dijalankan sebagai HTML atau skrip. Perbarui kedua berkas dari snapshot yang sama setelah tindakan, termasuk kegagalan dan undo. Pertahankan bukti awal dan riwayat tindakan. Tampilkan nomor pembaruan agar kegagalan sebagian terlihat. Jangan membuka tab baru setiap pembaruan. CLI cukup menampilkan total, tindakan kelompok, peringatan penting dan lokasi kedua laporan.

## 7. Titik perubahan yang wajib ditangani

| Pemilik | Risiko pada alur saat ini dan perubahan yang direncanakan |
|---|---|
| `installed_bundles.py`, `regional_integrity.py`, `translation_inspector.py` | `Slot.blank` memakai `strip()` dan `align` mengembalikan pasangan. Tambahkan klasifikasi isi serta bukti sisipan terpisah dari pasangan yang belum terselesaikan. |
| `bundle_integrity.py`, `regional_merge.py`, `global_reference.py` | Pertahankan `Health.can_repair` khusus container, `protect` dan `INSTALL_ENABLED` untuk alur lama. Beri izin terbatas untuk operasi pengisian terverifikasi dan pembatalannya. Tahap `_stage` lama dimulai dari JP sehingga tidak cocok untuk penyuntingan L. |
| `story_workflow.py`, `story_dispatch.py` | `Library.eligible` dan `send` dapat melewati instalasi aktif. Tambahkan koordinasi lintas sumber dengan ikatan tujuan per episode dan per family. Pertahankan validasi jalur biasa. Periksa `_reserves_episode` pada scan, dispatch, resume, collect, apply dan cancel. |
| `story_dispatch.py`, `story_family.py` | `_batch_prompts` dan `render_agents_md` saat ini menerima satu family. Satukan pilihan sebelum `send`, pembentukan instruksi dan pembagian paket. Gunakan identitas family pada setiap item, termasuk bila beberapa jalur internal berbagi satu tugas. Periksa instruksi awal, aturan di folder dan setiap langkah worker agar konsisten. |
| `story_packet.py`, `story_worker.py` | Saring `fields` sebelum `build`. Jangan sertakan `prev`, `_build_retry_ctx`, `box_siblings` yang sudah valid, `_retry_seed` atau hasil siap pakai. Konteks penuh tidak boleh memperluas cakupan. Simpan kemajuan secara lokal. Pertahankan worker standalone stdlib. |
| `story_apply.py`, `story_workflow.py` | Periksa ulang izin dan QC saat replay dan collect. Bedakan patch instalasi dari instalasi baru sesuai bagian 5.1. Lindungi label bersama dan word wrap di luar pilihan. |
| `story_config.py`, `story_workflow.py` | Validasi dan simpan pengecualian melalui `save_workflow_config`. Terapkan di discovery, status, pemilihan dan unduhan. Pisahkan daftar CDN tertunda dari pengecualian. |
| `story_launcher.py`, `story_dashboard.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py` | Gunakan satu hasil keputusan dari core untuk rekap, tombol, batch, HTML dan daftar tertunda. Gunakan pola `open_dashboard` untuk membuka rekap. Worker tidak menyentuh Tk. Tampilkan hasil di thread UI. |

## 8. Kegagalan, kelanjutan dan undo

- **Sebelum menulis**, periksa kembali kepemilikan path, mode baca saja, duplikat, konflik registry, dokumen kotor, job aktif, versi CDN dan hash file. Gunakan satu pemilik lock pada setiap operasi. Lepaskan saat menunggu pilihan pengguna dan validasi ulang setelahnya. Reservasi episode harus bertahan lintas proses selama job aktif.
- **Repair dan Apply memiliki transaksi terpisah.** Catat hash sebelum dan sesudah, backup terverifikasi, pemetaan, pilihan dan status pekerjaan secara lokal. Simpan jurnal sebelum penggantian atomik. Jika aplikasi terhenti, cocokkan hash lama untuk membatalkan atau hash baru untuk memverifikasi dan menyelesaikan pencatatan. Hash ketiga menandakan perubahan eksternal. Jangan menimpanya. Bila validasi atau pencatatan gagal, pulihkan backup hanya jika hasil masih dimiliki transaksi.
- **Pengiriman terputus.** Jika pasti belum terkirim, pertahankan daftar tertunda. Jika status publikasi belum pasti, cek identitas job dan hasil publikasi sebelum mencoba lagi. Jangan menciptakan job kedua. Pembatalan job melepaskan reservasi dan menolak balasan terlambat tanpa menghapus isi hasil repair.
- **Balasan parsial.** Tolak paket yang identitas job, versi, cakupan atau ID-nya tidak dapat dipercaya, termasuk ID asing dan ganda. Jika identitas sah dan hanya mutu teks yang gagal, simpan bagian valid dan sisakan yang gagal. Perbarui hash target serta pemetaan sisa setelah setiap apply yang berhasil. Pengiriman ulang jawaban yang sama tidak boleh menulis dua kali. Resume melanjutkan tugas yang sama. Untuk retry, gabungkan hanya sisa bagian yang gagal sesuai bagian 5.1 tanpa memecahnya menurut kategori awal. Bila hasil CDN parsial sudah terpasang, ikat sisa pekerjaan ke hash instalasi itu sebelum patch lanjutan.
- **Undo berurutan.** Batalkan setiap Apply dari yang terbaru sampai kembali ke hasil repair, lalu Undo Repair mengembalikan file semula. Periksa hash pada setiap langkah, batalkan pekerjaan terkait dan segarkan hasil pemeriksaan. Patch tanpa repair hanya memiliki Undo Apply.
- **Pelepasan Global dan konfigurasi.** Catat niat, bukti, backup dan keadaan registry/config sebelumnya dalam jurnal yang dapat dipulihkan. Verifikasi pengeluaran file sebelum menyimpan status pending atau pengecualian. Jika langkah berikut gagal, pulihkan file dan status milik transaksi tanpa menimpa perubahan lain. Jika tidak aman, tampilkan konflik pemulihan dan tahan dispatch. Jangan biarkan pengecualian aktif untuk penghapusan yang gagal.
- **Undo penggantian atau penghapusan.** Batalkan reservasi terkait, mundurkan apply terkait lebih dahulu, pulihkan backup dan status sebelumnya termasuk registry, hapus hanya entri pending atau pengecualian milik transaksi, lalu pindai ulang. Jangan menyentuh sumber CDN. Perubahan eksternal memerlukan review.

### Pertanyaan terbuka — kapan hasil CDN pertama kali dipasang?

Bagian 2.2 mengeluarkan Global dari instalasi. Jika hanya sebagian terjemahan lolos, bagian 5.1 perlu menentukan kapan tujuan yang masih kosong berubah menjadi file terpasang. Keputusan ini hanya menyangkut instalasi pertama dari J. Episode lain dalam tugas yang sama tetap diproses.

**Contoh.** Dari 10 box JP, pengguna memilih 2. Satu terjemahan lolos dan satu gagal. Simpan hasil sah. Hanya satu box yang gagal boleh ditawarkan untuk retry. Delapan box di luar pilihan tetap memerlukan persetujuan baru, termasuk setelah restart.

| Pilihan | Dampak saat ini | Setelah retry berhasil |
|---|---|---|
| Pasang hasil parsial saat Collect & Apply | File berisi 1 box Inggris dan 9 JP. Status tetap parsial. | Perbarui satu box pada file yang sama setelah memeriksa hash. |
| Tunggu seluruh pilihan lolos | Simpan 1 hasil sah secara lokal. Tujuan masih kosong. | Pasang file berisi 2 box Inggris dan 8 JP setelah memastikan tujuan masih kosong. |

**Usulan untuk ditinjau.** Tunggu seluruh bagian yang dipilih untuk episode itu lolos, lalu pasang sekali. Alur saat ini [menyimpan bagian yang lolos](https://github.com/ImaterialC/Misora-Editor/blob/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81/core/story_workflow.py#L1128-L1132) dan [melewati episode yang masih bermasalah](https://github.com/ImaterialC/Misora-Editor/blob/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81/core/story_workflow.py#L1233-L1238). Pemasangan lebih awal mengubah tujuan retry karena [pengiriman biasa melewati episode terinstal](https://github.com/ImaterialC/Misora-Editor/blob/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81/core/story_dispatch.py#L903-L906).

Uji dengan menutup dan membuka kembali Misora sebelum retry. Daftar kirim harus tetap berisi tepat satu box. Jangan pasang J mentah jika tidak ada hasil sah.

## 9. Syarat penerimaan

| Tahap | Bukti yang harus ditunjukkan |
|---|---|
| 1. Deteksi | Uji keputusan bagian 2 dan kasus bagian 3. Sertakan sisipan awal, tengah, akhir, segmen kosong, cue berulang, percabangan, PA-04, hitungan sama dengan JP tersisa, teks Inggris hanya di metadata, pilihan Inggris yang terlihat, simbol ambigu dan edit lokal. Scan tidak mengubah instalasi atau konfigurasi. |
| 2. Repair | Uji buka ulang dan preservasi bagian 4. Repair kedua menghasilkan nol tambahan dan hash tetap. Uji mode baca saja, CDN berubah, backup gagal, interupsi, konflik varian, undo dan playback untuk sisipan struktural. |
| 3. Penggantian dan pengecualian | Uji JP penuh, Global kosong dengan J berisi teks, kedua sisi tanpa teks, parser gagal dan sumber hilang. Uji pertahankan, ganti tanpa query, masuk query tanpa kirim, backup gagal, varian aktif baru, kegagalan simpan konfigurasi, restart, simpan ulang CLI/desktop, invalidasi bukti dan undo. Pastikan hanya kasus tanpa teks yang sah dikecualikan. |
| 4. Satu tugas nyata | Jalankan contoh bagian 5.1. Hitung tugas, folder, instruksi dan antrean aktual serta enam ID unik. Ubah label dan urutan temuan, hasil harus identik. Uji instruksi khusus yang bisa dibatasi per item lalu dua instruksi yang sungguh bertentangan. Hanya kasus kedua memerlukan pemisahan dengan alasan. Uji batas paket teknis tanpa pembagian per kategori. |
| 5. Isi kiriman | Uji bagian 5.2–5.3 pada Agent, ZIP, Hybrid dan Web secara offline. Periksa direktori, arsip, data sebelum publikasi, keluaran worker, resume dan retry. Cocokkan ID persis. Letakkan penanda unik pada terjemahan lama dan pastikan tidak muncul di keluaran agent. Uji dua proses bersamaan dan nol kandidat. |
| 6. Collect dan pemulihan | Dalam satu tugas, buktikan patch L dan instalasi dari J menuju target masing-masing. Uji hasil parsial, ID asing/ganda, hash berubah, target terisi sesudah persetujuan, edit setelah Nanti, restart, cancel, undo berulang dan satu file gagal di tengah batch. Repair container dan Auto Story biasa tetap berfungsi. |
| 7. Rekap | Uji nol, banyak file, varian, scan parsial dan kategori bertumpuk. Rekonsiliasi total aktif dan pengecualian. Verifikasi tepat dua HTML, navigasi dua arah, detail bukti, escape teks, pembukaan otomatis satu kali, `--no-open`, browser gagal dan pembaruan setelah tindakan. Bandingkan CLI, desktop dan HTML menggunakan sesi yang sama. |

Mulai pengujian mendatang dari `tests/test_v162_integrity_and_translation_inspection.py` dan `tests/test_story_workflow_headless_contract.py`. Lanjutkan Tier 1, Tier 2 dan QA Windows dengan salinan terpisah. Semua pemeriksaan implementasi di atas masih direncanakan.

## Acuan

- [Rencana integritas Global dan JP](2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) dan [status menu lokal](../Reports/2027-01-02_Regional_Integrity_Menu_Handoff.md).
- [Misora-Editor main pada 8d9bd2d3](https://github.com/ImaterialC/Misora-Editor/tree/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81) beserta sembilan perubahan lokal yang sudah ada saat peninjauan. Perilaku menu lokal belum diverifikasi dalam aplikasi.
- [Revisi 2](https://github.com/ImaterialC/A/blob/64cbc55bc85e225513e2327f6797e61086360170/Misora/Plans/2027-01-02_Global_Auto_Repair_And_Box_Dispatch_Plan.md) sebagai riwayat keputusan. Revisi 3 menggantikan syarat selisih jumlah box, menambahkan keputusan instalasi dan dua laporan HTML, serta menyatukan tugas agent.
