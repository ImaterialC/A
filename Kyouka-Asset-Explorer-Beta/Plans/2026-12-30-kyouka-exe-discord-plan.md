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

## Pertanyaan terbuka

- Apakah perlu menguraikan urutan implementasi dan cara memeriksa tiap tahap sebelum meninjau rencana akhir?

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
