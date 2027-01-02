# Opsi Caravan di Quria

Caravan menjadi opsi ketiga setelah Name dan Serif. Quria membuat tekstur Inggris untuk nama buddy yang belum diterjemahkan secara manual, tanpa memerlukan aset Global.

## Cakupan

- Baca `D:\CDN\a\caravan\texture\buddy\caravan_buddy_name_<ID>.png`. Ambil ID dari nama berkas dan gunakan nama Inggris karakter untuk membentuk teks `<nama> appears!`.
- Gunakan `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en` sebagai dasar kedua jalur berikut.
- Baca `Texture\Caravan` tanpa mengubah isinya. Cocokkan nama dasar setelah mengabaikan akhiran hash dalam kurung siku. Lewati ID yang sudah ada.
- Tempatkan seluruh PNG hasil akhir langsung di `Other\Alpha\Caravan` dalam satu folder.

## Tampilan yang dipilih

**Ikuti gambar JP asli sedekat mungkin.** Gunakan PNG JP untuk masing-masing ID sebagai acuan. Terjemahan manual menentukan ID yang dilewati.

Pada contoh JP `101001`, `127801` dan `132301`, huruf tebal membulat dengan sedikit variasi sudut. Isian bergradasi dari kuning muda ke jingga, dengan garis tepi cokelat dan lapisan putih di luar. Teks berada dalam satu baris pada kanvas transparan 512 × 128. Contoh `132301` memperlihatkan bagaimana teks yang lebih panjang memakai hampir seluruh lebar kanvas.

Usulan pemeriksaan visual saat implementasi adalah membandingkan gambar JP dan Inggris berdampingan pada ukuran asli. Periksa bentuk huruf, tinggi tulisan, warna, ruang tepi, keterbacaan dan tanda seru. Belum ada hasil render yang dinilai.

## Inventaris lokal

Pada 2 Januari 2027, folder buddy berisi 297 PNG. Pola `caravan_buddy_name_<6 digit>.png` memilih 99 tekstur nama. Semua 83 nama manual cocok dengan ID di CDN sehingga tersisa **16 kandidat**. Gambar buddy dan ikon tidak termasuk.

### Contoh yang harus dilewati

| ID dari CDN | Berkas manual yang ditemukan | Teks pada gambar |
|---|---|---|
| 127801 | `caravan_buddy_name_127801 [88BDB24FDB-CD16F0C9F9].png` | Wyrm appears! |
| 132301 | `caravan_buddy_name_132301 [0A863FDCE4-EC3B9B245F].png` | Louise Marie appears! |

## Sumber nama yang dipilih

**Caravan menggunakan DB JP dan kamus terjemahan Quria.**

Gunakan enam digit utuh sebagai `unit_data.unit_id`. [Pembaca DB untuk Name](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/core/database.py#L264) mengelompokkan ID menjadi empat digit. Caravan perlu mempertahankan ID lengkap saat mencari nama.

Pada mesin ini, `D:\Kyouka-Asset-Explorer\master_cdb_derived.db` mencakup semua kandidat. `master.db` yang dipilih saat ini hanya memuat 15 dari 16 kandidat. Usulan konfigurasi untuk Caravan adalah memilih DB JP lengkap secara terpisah agar pengaturan Name dan Serif tetap sama.

Baca DB dalam mode hanya baca dan gunakan [aturan nama Quria](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/core/name_resolver.py) untuk ejaan khusus, lalu `Text/Character/1_Names.txt` dan nama utama di `Other/unit_names.txt` jika diperlukan.

| ID | Temuan | Teks yang diharapkan |
|---|---|---|
| 101001 | マホ cocok dengan kamus utama. | Maho appears! |
| 118201 | ミソラ memakai nama pertama dari `Misora;Doruru`. | Misora appears! |
| 123001 | アメス memakai nama pertama dari `Ameth;Ames`. | Ameth appears! |
| 136901 | DB lama memakai Rurui. Kamus dan aturan Quria memakai Lului. | Lului appears! |
| 142401 | エウロス ada di DB JP dan kamus utama. ID ini belum ada di DB lama. | Euros appears! |

Kamus utama mencakup 14 kandidat dan kamus cadangan melengkapi dua lainnya. Konfigurasi lokal belum menunjuk ke kamus cadangan. Angka 16/16 menunjukkan ketersediaan data. Alur Caravan belum diimplementasikan.

Jika ID atau nama Inggris belum dapat dipastikan, usulannya adalah mencatat ID itu, melewatinya tanpa membuat PNG, lalu melanjutkan kandidat lain. Jangan memasukkan teks Jepang ke hasil Inggris.

## Penyimpanan hasil

**Run Pipeline → Preview → Promote.** Hanya Promote yang menyimpan PNG yang disetujui ke folder akhir.

[Quria saat ini](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/gui/main_window.py#L509-L518) memisahkan pembuatan draf dan penyimpanan ke folder aktif. Contoh berikut memakai ID `101001` yang belum diterjemahkan manual.

| Tindakan | Perilaku Caravan |
|---|---|
| Run Pipeline | Buat draf `Maho appears!` di folder kerja. Folder akhir tetap utuh. |
| Preview | Tampilkan JP dan Inggris berdampingan untuk diperiksa. |
| Promote | Periksa kembali folder manual. Jika ID masih memenuhi syarat, simpan `Other\Alpha\Caravan\caravan_buddy_name_101001.png` tanpa hash atau subfolder. |
| Terjemahan manual hadir sebelum Promote | Lewati ID tersebut meski draf sudah tersedia. Biarkan berkas manual tetap utuh. |

### Jika terjemahan manual muncul setelah Promote

**Lewati dan laporkan saja.** Misalnya, setelah `101001` dipromosikan, muncul `caravan_buddy_name_101001 [hash].png` di `Texture\Caravan`. Pada pemindaian berikutnya, laporkan ID dan kedua jalur agar pengguna dapat meninjau konflik. Lewati pembuatan draf dan Promote untuk ID tersebut. Jangan memindahkan, mengarsipkan, menimpa atau menghapus salah satu berkas. Lanjutkan ID lain.

Kedua berkas tetap ada. Laporan tidak menjamin versi mana yang akan muncul di gim.

## Batas integrasi AlphaSwap

**Perubahan hanya di Quria.** Quria memberi peringatan jika konfigurasi AlphaSwap menyaring nama Caravan. Pengguna mengelola konfigurasi plugin sendiri. Pemeriksaan ini tidak mengubah konfigurasi PriconneRe-TL dan tidak menghalangi pembuatan draf, Preview atau Promote.

Di salinan lokal PriconneRe-TL, `AutoTranslatorConfig.ini` memilih `en` dan `ExtraFolders` di `src/BepInEx/config/local.alphaswap.cfg` mencakup subfolder `Other\Alpha\Caravan`. Namun, daftar aktif `NamePrefixes` tidak menerima `caravan_buddy_name_101001.png`. Awalan `caravan_buddy_` hanya tercantum dalam komentar nilai bawaan.

SHA-256 DLL lokal cocok dengan [audit AlphaSwap](../Reviews/2026-12-18-serif-part-1-pass-alphaswap-binary-audit.md#lead-direct-static-verification--exact-alphaswap-dll). Berdasarkan pemeriksaan kode DLL dan konfigurasi tersebut, AlphaSwap akan menyaring PNG Caravan meskipun Promote berhasil. Pemuatan di gim belum diuji.

Usulan teknisnya adalah memakai [status WARNING pada pemeriksaan awal Quria](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/core/config.py#L376-L385). Periksa apakah nama PNG cocok dengan salah satu awalan aktif, termasuk awalan yang lebih umum. Daftar kosong menerima semua nama. Jika konfigurasi tidak dapat dibaca, laporkan bahwa pemuatan belum bisa dipastikan.

## Kriteria penerimaan

- Pada inventaris di atas, pemindaian menemukan 99 nama, melewati 83 ID manual dan memilih 16 kandidat. Hitung ulang ketika isi folder berubah.
- Preview memperlihatkan teks Inggris lengkap beserta tanda seru dan garis tepi pada kanvas 512 × 128. Bandingkan dengan JP pada ukuran asli, termasuk untuk nama terpanjang.
- Hanya PNG yang disetujui dan masih memenuhi syarat saat Promote yang masuk ke satu folder Caravan. Jika terjadi konflik, laporan memuat ID dan kedua jalur, dan kedua berkas tetap utuh.
- Dengan konfigurasi AlphaSwap lokal saat ini, Quria memberi peringatan dan tetap mengizinkan Promote. Pengaturan Name dan Serif, sumber CDN, DB, terjemahan manual dan konfigurasi plugin tetap utuh.
