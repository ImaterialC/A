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

## Usulan sumber nama

Gunakan enam digit utuh sebagai `unit_data.unit_id`. [Pembaca DB untuk Name](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/core/database.py#L264) mengelompokkan ID menjadi empat digit. Caravan perlu mempertahankan ID lengkap saat mencari nama.

DB lokal yang dipilih saat ini, `D:\Kyouka-Asset-Explorer\master.db`, memuat 15 dari 16 kandidat. Usulannya adalah memilih `D:\Kyouka-Asset-Explorer\master_cdb_derived.db` untuk Caravan tanpa mengubah pilihan Name dan Serif. DB JP ini mencakup semua kandidat. Baca DB dalam mode hanya baca dan gunakan [aturan nama Quria](https://github.com/ImaterialC/Quria-Texture-Studio/blob/7cefd5e729655ba1e2c5358a7d64a30c4d6156a6/src/quria/core/name_resolver.py) untuk ejaan khusus, lalu `Text/Character/1_Names.txt` dan nama utama di `Other/unit_names.txt` jika diperlukan.

| ID | Temuan | Usulan teks |
|---|---|---|
| 101001 | マホ cocok dengan kamus utama. | Maho appears! |
| 118201 | ミソラ memakai nama pertama dari `Misora;Doruru`. | Misora appears! |
| 123001 | アメス memakai nama pertama dari `Ameth;Ames`. | Ameth appears! |
| 136901 | DB lama memakai Rurui. Kamus dan aturan Quria memakai Lului. | Lului appears! |
| 142401 | エウロス ada di DB JP dan kamus utama. ID ini belum ada di DB lama. | Euros appears! |

Kamus utama mencakup 14 kandidat dan kamus cadangan melengkapi dua lainnya. Konfigurasi lokal belum menunjuk ke kamus cadangan. Angka 16/16 menunjukkan ketersediaan data. Alur Caravan belum diimplementasikan.

## Pertanyaan terbuka

- Apakah Caravan memakai DB JP lengkap dan kedua kamus di atas? Usulannya, jika ID atau nama Inggris belum pasti, laporkan ID itu dan lanjutkan kandidat lain tanpa membuat PNG untuk ID tersebut.
- Kapan Quria menulis ke folder akhir dan bagaimana menangani hasil lama jika kemudian muncul terjemahan manual?
- Apakah cakupan juga mencakup aktivasi di gim? Dalam `src/BepInEx/config/local.alphaswap.cfg` lokal, `ExtraFolders` mencakup `Other\Alpha`, tetapi daftar aktif `NamePrefixes` belum mencantumkan `caravan_buddy_name_` atau `caravan_buddy_`. Pemuatan di gim belum diverifikasi.
