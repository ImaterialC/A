# Rilis EXE dan pengumuman Discord Kyouka

Pengguna Kyouka Asset Explorer bisa mengunduh EXE Windows setiap kali ada pembaruan. Di Discord, Kyouka mengabarkan apa yang berubah dengan tutur kata yang sesuai dengan kepribadiannya dan situasi tiap rilis.

## Ruang lingkup

- Terbitkan satu EXE Windows mandiri seperti Misora untuk setiap kenaikan versi mulai dari `1.1.0`.
- Umumkan rilis melalui Discord dengan secret `KYOUKA_DISCORD_WEBHOOK` yang sudah disiapkan pemilik.
- Pelajari contoh Misora dan Kokkoro di PriconneRe-TL. Gunakan lore dan dialog Kyouka di `A/Glossary` untuk menentukan cara menyapa, pilihan kata, dan variasi nada.

## Peralihan ke 1.1.0

**Keputusan pemilik.** Mulai dari versi resmi `1.1.0`, setiap kenaikan versi mendapat EXE dan pengumuman Discord, termasuk perubahan yang hanya menyentuh dokumentasi. Setelah peralihan ini, aturan satu kenaikan patch per PR berlanjut di seri `1.1.x`. Contohnya, jika PR berikutnya hanya memperjelas README, versi `1.1.1` tetap mendapat EXE dan pengumuman tentang panduan tersebut.

**Kondisi saat diperiksa.** `main` masih di [1.0.154](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/__init__.py#L1). [Aturan proyek](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/AGENTS.md#L53), [arsitektur](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/docs/ledger/ARCHITECTURE.md#L81) dan [tes versi](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/tests/test_startup_splash.py#L143) masih mengunci seri 1.0.x. Saat implementasi, selaraskan aturan dan tes dengan seri 1.1.x, lalu cocokkan versi di `src/__init__.py`, README, LEDGER, tag, EXE, dan pesan.

**Usulan alur.** Setelah [CI Windows dan Ubuntu](https://github.com/ImaterialC/Kyouka-Asset-Explorer/actions/runs/52328267115) lulus untuk commit yang sama di `main`, bangun dan periksa EXE, terbitkan GitHub Release, lalu pastikan unduhan tersedia sebelum mengirim pesan. Jika Discord gagal, pertahankan rilis dan periksa status pesan sebelum mengirim ulang.

## Bentuk unduhan

**Satu EXE seperti [Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/tools/release/build_exe.py#L14-L15).** Pengguna bisa mengunduh dan membuka Kyouka tanpa mengekstrak ZIP atau memasang Python. Saat memperbarui, pengguna cukup mengganti EXE. Alat konversi eksternal yang opsional tetap perlu dibedakan dari kebutuhan untuk membuka aplikasi.

**Usulan penyimpanan.** Pisahkan ikon dan katalog bawaan dari data yang ditulis aplikasi. Seperti [Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/core/boot_guard.py#L17-L22), simpan pengaturan, cache, dan basis data di `%LOCALAPPDATA%\Kyouka` agar tetap tersedia saat EXE dipindah atau diganti. Alternatif portabel memakai subfolder `KyoukaData` di samping EXE dan membutuhkan izin tulis di sana. Unduhan dan ekspor tetap mengikuti folder keluaran pilihan pengguna. Hindari penulisan data ke folder ekstraksi sementara.

**Kompatibilitas.** [Sinkronisasi Story di Misora](https://github.com/ImaterialC/Misora-Editor/blob/00957ffcddbda0549e84198aa6ae869193536f78/core/story_kyouka.py#L102-L135) mencari `kyouka_asset_explorer.py`. Pertahankan jalur Python yang ada. EXE mandiri untuk membuka Kyouka belum menjamin Misora bisa memanggil EXE tersebut secara langsung.

**Usulan pengujian.** Di Windows tanpa Python, buka dua kali dari folder kerja berbeda. Pastikan pengaturan, basis data dan hasil unduhan tetap ada setelah pembaruan. Periksa ikon dan katalog alias, lalu jalankan dan batalkan konversi paralel tanpa membuka jendela aplikasi tambahan. [Lokasi data](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/config.py#L96) dan [proses pekerja](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/dataminer_workers.py#L307) perlu diperiksa dalam bentuk EXE.

## Suara Kyouka

**Usulan berdasarkan dialog.** Kyouka berlatih untuk [menyambut pengunjung festival](https://github.com/ImaterialC/A/blob/4cfbe884f96746d91b224e1f2799d83ec9a3b9ec/Glossary/EventStory/EventStory_5144.md#L868-L873), lalu menenangkan Suzume yang gugup. Untuk 1.1.0, ia bisa terdengar siap dan sedikit bangga sebelum menunjukkan cara membuka aplikasi. Untuk pembaruan panduan, gunakan gaya sabarnya saat mengajari Mimi dan tunjukkan satu langkah yang kini lebih jelas.

Pilih satu fakta rilis sebagai alasan Kyouka bicara. Variasikan cara membuka pesan, ritme, dan sudut pandangnya. Periksa beberapa rilis sejenis secara berurutan agar variasinya terasa. [Kajian dialog dan contoh situasi](#kajian-dialog-kyouka).

## Pertanyaan terbuka

- Di mana EXE menyimpan pengaturan, cache, dan basis data secara permanen?
- Bahasa dan sapaan apa yang cocok untuk pembaca Discord Kyouka?
- Apakah satu EXE ini juga perlu menerima perintah CLI, atau cukup pertahankan CLI melalui Python?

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
