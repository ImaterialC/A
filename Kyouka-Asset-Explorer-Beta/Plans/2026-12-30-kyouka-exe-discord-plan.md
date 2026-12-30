# Rilis EXE dan pengumuman Discord Kyouka

Pengguna Kyouka Asset Explorer bisa mengunduh EXE Windows setiap kali ada pembaruan. Di Discord, Kyouka mengabarkan apa yang berubah dengan tutur kata yang sesuai dengan kepribadiannya dan situasi tiap rilis.

## Ruang lingkup

- Terbitkan satu EXE Windows mandiri yang mendukung GUI dan CLI untuk setiap kenaikan versi mulai dari `1.1.0`.
- Simpan seluruh data Kyouka secara portabel di folder `KyoukaData` di samping EXE.
- Umumkan rilis melalui Discord dengan secret `KYOUKA_DISCORD_WEBHOOK` yang sudah disiapkan pemilik.
- Gunakan bahasa Inggris sebagai bahasa utama pengumuman Discord, dengan sedikit ungkapan Jepang.
- Sesuaikan sapaan dengan isi rilis dan kepribadian Kyouka di `A/Glossary`. Gunakan Misora dan Kokkoro sebagai acuan untuk variasi pesan.

## Peralihan ke 1.1.0

**Keputusan pemilik.** Mulai dari versi resmi `1.1.0`, setiap kenaikan versi mendapat EXE dan pengumuman Discord, termasuk perubahan yang hanya menyentuh dokumentasi. Setelah peralihan ini, aturan satu kenaikan patch per PR berlanjut di seri `1.1.x`. Contohnya, jika PR berikutnya hanya memperjelas README, versi `1.1.1` tetap mendapat EXE dan pengumuman tentang panduan tersebut.

**Kondisi saat diperiksa.** `main` masih di [1.0.154](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/__init__.py#L1). [Aturan proyek](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/AGENTS.md#L53), [arsitektur](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/docs/ledger/ARCHITECTURE.md#L81) dan [tes versi](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/tests/test_startup_splash.py#L143) masih mengunci seri 1.0.x. Saat implementasi, selaraskan aturan dan tes dengan seri 1.1.x, lalu cocokkan versi di `src/__init__.py`, README, LEDGER, tag, EXE, dan pesan.

**Usulan alur.** Setelah [CI Windows dan Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/52328267115) lulus untuk commit yang sama di `main`, bangun dan periksa EXE, terbitkan GitHub Release, lalu pastikan unduhan tersedia sebelum mengirim pesan. Jika Discord gagal, pertahankan rilis dan periksa status pesan sebelum mengirim ulang.

## Bentuk unduhan

**Satu EXE seperti [Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/tools/release/build_exe.py#L14-L15).** Pengguna bisa mengunduh dan membuka Kyouka tanpa mengekstrak ZIP atau memasang Python. Saat memperbarui, pengguna cukup mengganti EXE. Alat konversi eksternal yang opsional tetap perlu dibedakan dari kebutuhan untuk membuka aplikasi.

**Penyimpanan sepenuhnya portabel.** Saat pertama dibuka, EXE membuat `KyoukaData` di sampingnya. Pengaturan, cache, basis data, log, unduhan, dan ekspor bawaan berada di dalamnya. Pengguna dapat mengganti EXE tanpa menimpa data atau memindahkan keduanya bersama ke drive lain. Kyouka tidak menyimpan data permanen di AppData, folder kerja terminal, atau folder ekstraksi sementara.

**Contoh perpindahan.** Saat pengguna memindahkan folder aplikasi dari `D:\Kyouka` ke `E:\Kyouka`, EXE membaca `E:\Kyouka\KyoukaData`. Jalur yang menunjuk ke dalam folder data perlu tetap relatif setelah pengguna menyimpan pengaturan. [GUI saat ini](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/gui.py#L5265-L5313) mengubah jalur keluaran menjadi absolut sebelum menyimpannya.

**Usulan penanganan kegagalan.** Jika folder tidak bisa ditulisi, tampilkan lokasi bermasalah dan minta pengguna memindahkan EXE beserta folder data ke lokasi yang bisa ditulisi. Khusus EXE, hindari mengambil konfigurasi lama dari [folder kerja saat peluncuran](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/config.py#L459-L471) secara otomatis. Pertahankan perilaku versi Python dan berkas lama pengguna.

**Kompatibilitas.** [Peluncur Kyouka](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/priconne_asset_extractor.py#L217-L264) mendukung antarmuka grafis dan perintah terminal. [Sinkronisasi Story di Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/core/story_kyouka.py#L102-L138) memerlukan `kyouka_asset_explorer.py` dan Python. Pertahankan jalur tersebut. Menambahkan CLI ke EXE saja tidak mengubah cara Misora memanggil Kyouka.

**GUI dan CLI dalam satu EXE.** Klik dua kali atau gunakan `--gui` untuk membuka aplikasi tanpa menyisakan jendela terminal. Jalankan EXE yang sama dengan `--cli` untuk membuka menu interaktif atau berikan perintah ekspor langsung. [Opsi `--app-version`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/cli.py#L733-L739) menampilkan versi Kyouka. [`--version`](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/cli.py#L802) tetap menerima nomor versi data game.

**Uji terminal Windows.** Sebelum menetapkan opsi pengemasan seperti `--windowed` milik Misora, uji EXE di PowerShell dan cmd. Pastikan terminal menunggu hingga proses selesai, input interaktif berfungsi, JSON yang dialihkan ke berkas tetap valid, dan diagnostik masuk ke `stderr`. Periksa kode keluar saat berhasil, gagal, dan [ketika ekspor hanya berhasil sebagian](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/tests/test_cli_bundle_json.py#L326-L340).

**Usulan pengujian.** Di Windows tanpa Python, simpan pengaturan, unduh sampel, tutup aplikasi, ganti EXE, lalu pindahkan seluruh folder ke drive lain. Jalankan dari folder kerja berbeda dengan drive lama tidak tersedia. Periksa pengaturan, basis data, unduhan, ikon dan katalog alias. Uji juga folder tanpa izin tulis serta pembatalan [konversi paralel](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/dataminer_workers.py#L307) tanpa membuka jendela aplikasi tambahan.

## Suara Kyouka

**Bahasa pengumuman.** Kyouka berbicara dalam bahasa Inggris dengan sesekali menyisipkan ungkapan Jepang. Pembaca yang tidak memahami bahasa Jepang tetap bisa memahami perubahan, petunjuk unduhan, dan peringatan.

**Sapaan adaptif.** Pilih *Everyone* atau *Minna-san* saat Kyouka ingin menarik perhatian seluruh komunitas. Ia juga bisa langsung menunjukkan temuannya. Gunakan *Hentai Fushinsha-san* sesekali saat bercanda akrab, mengikuti [nada menggoda di akhir adegan ini](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/BondStory/BondStory_1036.md#L798-L803).

**Contoh penerapan.** Untuk rilis perdana, Kyouka bisa meminta perhatian pembaca sebelum menunjukkan cara membuka EXE. Saat panduan diperbarui, ia bisa langsung menunjukkan langkah yang lebih mudah ditemukan. Jika ada risiko kehilangan data, awali dengan tindakan yang perlu dilakukan dan lewatkan candaan.

**Usulan penggunaan rōmaji.** Sesekali gunakan satu ungkapan pendek sesuai suasana. Dalam [cerita musim panas](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5098.md#L698-L702), Kyouka berdeham sebelum menjelaskan sesuatu dengan serius (*Kohon…*). Di [Bond Story](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/BondStory/BondStory_1036.md#L154-L161), ia tertawa kecil (*Ehehe…*) saat mengakui bahwa ia baru menguasai gerakan yang lama dilatihnya. Ungkapan ini bisa muncul di tengah pesan. Lewati sisipan saat ada peringatan mendesak atau jika ungkapannya terasa dipaksakan.

**Usulan berdasarkan dialog.** Kyouka berlatih untuk [menyambut pengunjung festival](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5144.md#L868-L873), lalu menenangkan Suzume yang gugup. Untuk 1.1.0, ia bisa terdengar siap dan sedikit bangga sebelum menunjukkan cara membuka aplikasi. Untuk pembaruan panduan, gunakan gaya sabarnya saat mengajari Mimi dan tunjukkan satu langkah yang kini lebih jelas.

Pilih satu fakta rilis sebagai alasan Kyouka bicara. Variasikan cara membuka pesan, ritme, dan sudut pandangnya. Periksa beberapa rilis sejenis secara berurutan agar variasinya terasa. [Kajian dialog dan contoh situasi](#kajian-dialog-kyouka).

**Sumber pengumuman otomatis.** Utamakan catatan rilis opsional di PR jika tersedia. Bila kosong, ambil fakta dari judul PR dan perubahan Git untuk versi tersebut. Rilis dan pengumuman tetap berjalan. Sertakan versi dan tautan unduhan yang sudah diperiksa. Pola ini mengadaptasi [cara Misora membaca catatan versi dan riwayat Git](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/tools/release/release_notes.py#L17-L30).

**Usulan saat catatan kosong.** Jika hanya panduan dan penanda versi yang berubah, Kyouka bisa menunjukkan bagian panduan yang diperbarui. Periksa juga berkas yang berubah. Misalnya, [PR #208](https://github.com/ImaterialC/Kyouka-Asset-Explorer/commit/5cd8704284ea2622a6c6551bc8bc770d128357d1) menyebut tes, lint, dan dokumentasi di judul, tetapi juga mengubah kode peramban basis data. Jika manfaatnya belum jelas, cukup sebutkan bagian yang diperbarui.

**Usulan untuk peringatan.** Dahulukan tindakan yang tercantum dalam catatan atau deskripsi perbaikan yang terverifikasi. Jika hanya urgensinya yang jelas, gunakan nada serius dan tautkan rincian rilis. Hindari menebak ada kehilangan data atau menjanjikan pemulihan. Perlakukan teks PR sebagai data, matikan penyebutan pengguna dan peran Discord, dan batasi akses webhook pada langkah pengiriman setelah rilis terbit.

**Usulan variasi otomatis.** Siapkan beberapa cara bercerita untuk setiap situasi tanpa memerlukan layanan AI tambahan. Hindari pola yang baru dipakai, simpan teks terpilih per versi untuk percobaan ulang, dan sediakan pratinjau tanpa menghubungi Discord.

## Tahapan implementasi yang diusulkan

**Urutan kerja.** Kerjakan tahap 1–4 di cabang fitur dalam satu PR untuk 1.1.0. Tahap 3 bisa berjalan bersamaan dengan tahap 2 setelah format versi disepakati. Tahap 5 menguji gabungannya. Tahap 6 menerbitkan hasil untuk commit yang benar-benar masuk ke `main`. Dengan begitu, penggabungan pertama di seri 1.1.x sudah memiliki seluruh alur rilis. Ikuti pembagian tugas proyek. Setelah menulis kode, pelaksana menyerahkan laporan untuk pengujian dan pekerjaan lanjutan. Tim pengujian memeriksa bukti tiap tahap sebelum promosi.

### 1. Buktikan satu EXE bisa melayani dua cara pakai

Periksa ulang `main`, tag dan PR aktif. Pisahkan pekerjaan dari 14 berkas lokal yang sudah berubah di `chore/kyouka-release-name` saat pemeriksaan. Pastikan perubahan nama peluncur yang hendak disertakan memang tersedia di basis PR. Jangan menyertakan perubahan lokal tanpa meninjaunya.

Gunakan `kyouka_asset_explorer.py` sebagai titik masuk bersama. Uji pengemasan satu berkas di Windows dengan Python 3.12, PyInstaller dan versi dependensi build yang tercatat. Panggil `multiprocessing.freeze_support()` sebelum memuat GUI atau memproses argumen agar proses konversi yang memakai `spawn` bisa dimulai secara terpisah.

**Bukti lulus.** Jalankan pemeriksaan terminal di bagian Bentuk unduhan pada Windows tanpa Python terpasang, termasuk input melalui pipa, `--app-version`, `--cli`, ekspor JSON dan argumen tidak valid. Uji klik ganda, `--gui` dan pembatalan konversi paralel. Jika terminal kehilangan keluaran, kode keluar, atau kendali atas proses, perbaiki cara peluncuran sebelum menetapkan konfigurasi build.

### 2. Pisahkan aset bawaan dan data portabel

Gunakan lokasi EXE untuk menentukan `KyoukaData` dan lokasi paket untuk membaca ikon, gambar, `config/aliases.json` serta `config/event_aliases.json`. Telusuri pemakaian `APP_ROOT`, `runtime_state_path` dan jalur bawaan di pengaturan, GUI, CLI, cache, basis data, riwayat kegagalan serta ekspor. Pertahankan tujuan yang pengguna berikan secara eksplisit.

Batasi pencarian otomatis data lama pada EXE. Uji dengan `master.db` dan konfigurasi pengecoh di folder kerja, terutama untuk sumber basis data lama yang diperiksa [CLI](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/cli.py#L1067-L1075) dan [GUI](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/gui.py#L3412-L3419). Pertahankan migrasi lama pada jalur Python.

**Bukti lulus.** Bandingkan isi folder sebelum dan sesudah penggantian EXE serta perpindahan drive. Pastikan GUI dan CLI membaca data yang sama, dapat melanjutkan pekerjaan yang gagal, serta tidak mengubah berkas pengecoh. Uji lokasi dengan spasi dan karakter Jepang, folder tanpa izin tulis, dan konverter opsional yang tidak terpasang. Periksa bahwa pembatalan atau kegagalan konversi tetap menyisakan unduhan asli.

### 3. Susun fakta dan pratinjau suara Kyouka

Ambil versi dari `src/__init__.py` pada commit sasaran. Baca bagian opsional `Release notes` dari PR terkait, lalu gunakan perubahan sejak versi sebelumnya jika perlu. Untuk 1.1.0, gunakan perubahan PR peralihan agar tag lama tidak menarik seluruh riwayat proyek. Simpan fakta, tingkat urgensi, tautan rilis dan unduhan, serta sumber setiap klaim untuk ditinjau bersama pratinjau.

Susun inventaris dialog Inggris orisinal menurut situasi dalam kajian. Variasikan urutan fakta, penjelasan, reaksi, sapaan dan penutup. Bandingkan dengan tiga pengumuman terakhir dan hindari pembuka atau pola yang sama berurutan. Simpan pilihan bersama versi agar pengiriman ulang memakai teks yang sama. Riwayat harus bertahan saat pelaksana GitHub Actions berganti.

**Bukti lulus.** Tinjau pratinjau 1.1.0, tiga pembaruan panduan beruntun, rilis campuran seperti #208, perbaikan kecil, catatan kosong, judul ambigu, serta peringatan mendesak di hari ulang tahun. Setiap klaim harus bisa dilacak. Awali pesan mendesak dengan peringatan dan hilangkan humor. Periksa pula tautan, batas panjang, karakter khusus, pencegahan ping dan hasil identik saat mengulang versi yang sama.

### 4. Hubungkan pemeriksaan, penerbitan, dan Discord

Tambahkan pekerjaan rilis setelah kedua pemeriksaan dalam [Python quality checks](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/.github/workflows/quality.yml) berhasil. Pada PR, bangun EXE dan pratinjau tanpa akses webhook atau izin terbit. Pada push ke `main`, gunakan SHA pemicu yang sama untuk memeriksa kenaikan versi, membangun dan menguji ulang EXE, serta menyiapkan tag `vX.Y.Z`.

**Urutan publikasi.** Cantumkan SHA-256 EXE di catatan rilis. Siapkan rilis draf, unggah EXE, periksa berkas lalu terbitkan. Unduh kembali aset terbit dan cocokkan ukuran serta SHA-256 sebelum mengumumkannya di Discord. Batasi izin menulis rilis pada pekerjaan penerbitan dan akses `KYOUKA_DISCORD_WEBHOOK` pada langkah pengiriman. Jangan simpan nilai secret di EXE, pratinjau, atau log.

**Pemulihan.** Kunci proses per versi. Simpan SHA commit, SHA-256 EXE, pratinjau tetap dan status pengiriman di metadata rilis yang dapat dibaca kembali, lalu catat ID pesan saat terkonfirmasi. Gunakan kembali aset yang sudah terverifikasi saat mengulang. Jika tag mengarah ke SHA lain atau isi aset berbeda dari catatan, hentikan alur tanpa menimpa apa pun. Uji dua kenaikan berdekatan agar keduanya terbit dan versi lama tidak mengambil alih penanda rilis terbaru.

**Jika Discord gagal.** Minta konfirmasi pengiriman beserta ID pesan. Bila webhook tidak tersedia atau kiriman ditolak, tandai pengumuman tertunda dan pertahankan EXE. Bila koneksi terputus setelah permintaan terkirim, periksa kanal sebelum mengulang karena pesan mungkin sudah masuk. Lewati pengiriman yang sudah dikonfirmasi. Uji alur ini dengan respons tiruan.

### 5. Siapkan PR peralihan dan periksa hasilnya

Terapkan pengecualian resmi 1.1.0 sekali, lalu tegakkan kenaikan satu patch per PR. Selaraskan berkas dan tes versi di bagian Peralihan ke 1.1.0. Dokumentasikan cara mengunduh, menjalankan CLI, memindahkan data, mengganti EXE dan memulihkan pengumuman tertunda di dokumen pemiliknya. Tinjau kembali `main` sebelum promosi agar versi tidak bertabrakan.

**Bukti lulus.** Pelaksana pengujian menjalankan tes terarah untuk konfigurasi, migrasi, proses paralel, CLI, versi dan otomasi rilis. Lanjutkan dengan kompilasi, impor, seluruh rangkaian `unittest`, pengujian EXE Windows, dan simulasi tanpa webhook. Pastikan kegagalan CI, versi tetap atau turun, benturan tag, serta aset rusak menghentikan langkah yang sesuai. Lampirkan hasil, SHA, dan pratinjau pada PR. Tunggu CI pada commit terakhir PR sebelum penggabungan.

### 6. Verifikasi rilis perdana dan pengulangan

Sesudah penggabungan yang diizinkan, cocokkan SHA `main`, hasil CI, tag `v1.1.0`, versi EXE, dan pesan Discord. Catat URL rilis, SHA-256, ID pesan, dan hasil pemeriksaan unduhan. Jalankan kembali alur dengan versi yang sama untuk membuktikan rilis dan pengumuman yang sudah terkonfirmasi dilewati. Simulasikan pembaruan khusus dokumentasi 1.1.1 tanpa menerbitkan versi fiktif.

**Kriteria selesai.** Pengguna memperoleh satu EXE 1.1.0 yang berfungsi dalam kedua mode dan tetap membaca datanya setelah dipindahkan. Satu pengumuman terkonfirmasi mengarah ke berkas yang diperiksa. Laporkan terpisah jika rilis tersedia tetapi Discord masih tertunda. Selama tahapan ini belum dijalankan, cakupan di atas merupakan rencana pengujian.

## Kajian dialog Kyouka

Kajian mencakup 2.985 baris berlabel tepat `キョウカ: ` di 44 berkas `Glossary/*Story/*.md` pada revisi `4cfbe88`. Angka ini menghitung baris, termasuk pengulangan. Pembacaan konteks berfokus pada adegan terpilih. Dialog bersama, nama anonim, 鏡華, dan CSV tidak masuk hitungan.

Kyouka adalah [murid teladan dari Little Lyrical](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/profile_ui.csv#L417-L429) yang suka belajar. Ia berusaha menjelaskan sesuatu dengan tertib, lalu kegembiraannya muncul saat ia menemukan hal kecil yang layak diperhatikan. Dalam [teks Inggris yang ditandai berasal dari Global](https://github.com/ImaterialC/PriconneRe-TL/blob/2622d355d2c760680676dd59ca5740d082c930a3/src/BepInEx/Translation/en/Text/0_MasterDB/Units/Kyouka_103601.txt#L25-L31), satu ucapan dimulai tegas lalu melunak karena ia melihat lawan bicaranya kecewa. Di ucapan lain ia memecah rasa bangga menjadi tiga kalimat pendek.

| Situasi | Dasar dalam cerita | Usulan cara menyampaikan |
| --- | --- | --- |
| Penemuan aset | [Kyouka beralih dari bertanya ke mengamati](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5098.md#L372-L387) | Ajak pembaca melihat satu detail yang kini bisa ditemukan. Sebut tempat mencarinya. |
| Koreksi filter | [Ia menyadari petunjuk arah telah diubah](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/GuildStory/GuildStory_3013.md#L18-L39) | Mulai dari hasil yang tadinya janggal, lalu tunjukkan apa yang kini benar. |
| Perbaikan kecil | [Ia bangga bertambah tinggi satu milimeter](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/homescreen.csv#L546-L550) | Rayakan satu gangguan kecil yang hilang. Gunakan angka hanya jika terukur. |
| Panduan | [Ia membantu Mimi dan menghargai usaha Misogi](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5002.md#L410-L429) | Tunjukkan satu langkah yang diperjelas. Bedakan panduan baru dari fitur baru. |
| Perbaikan mendesak | [Ia mengakui batas kemampuan dan mencari bantuan](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/BondStory/BondStory_1227.md#L330-L345) | Utamakan dampak, tindakan pembaca, dan batas perbaikan. Tiadakan selingan hari khusus. |
| Apresiasi | [Ia berterima kasih atas bantuan memperoleh bibit](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/BondStory/BondStory_1307.md#L237-L255) | Sebut bantuan yang benar-benar tercatat dan apa manfaatnya. |

### Usulan untuk menjaga variasi

- Gunakan satu fakta dari catatan rilis sebagai pokok pesan. Pilih cara Kyouka menanggapinya, misalnya mengoreksi dugaan, menunjukkan penemuan, atau menawarkan bantuan. Jaga versi, tautan, dan peringatan tetap jelas.
- Dalam korpus ini, 56 baris memuat `へんたいふしんしゃさん`. [Hubungannya dengan Yuuki berubah setelah ia mendapat bantuan](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/BondStory/BondStory_1036.md#L260-L271). Hindari menjadikan julukan itu sapaan rutin untuk publik. Begitu pula gaya bangsawan di [adegan bermain peran](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5215.md#L538-L572).
- [Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/tools/release/misora_announce.py#L21-L88) merotasi variasi menurut konteks dan versi. [Kokkoro](https://github.com/ImaterialC/PriconneRe-TL/blob/2622d355d2c760680676dd59ca5740d082c930a3/.github/scripts/make_announce.ps1#L325-L385) memperhitungkan riwayat acara. Untuk Kyouka, periksa juga kemiripan pembuka, ritme, dan sudut pandang antarversi. Gunakan kembali pratinjau versi yang sama jika perlu dikirim ulang.
- Nilai pratinjau beberapa rilis dokumentasi berturut-turut, rilis campuran, perbaikan mendesak pada hari ulang tahun, dan percobaan ulang pada hari lain. Pembaca harus bisa mengenali perubahan tanpa membuka tautan dan mengenali Kyouka tanpa bergantung pada julukan.
