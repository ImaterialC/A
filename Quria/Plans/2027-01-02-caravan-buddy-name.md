# Opsi Caravan di Quria

Caravan menjadi opsi ketiga setelah Name dan Serif. Quria membuat tekstur Inggris untuk nama buddy yang belum diterjemahkan secara manual, tanpa memerlukan aset Global.

## Cakupan

- Baca `D:\CDN\a\caravan\texture\buddy\caravan_buddy_name_<ID>.png`. Ambil ID dari nama berkas dan gunakan nama Inggris karakter untuk membentuk teks `<nama> appears!`.
- Gunakan `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en` sebagai dasar kedua jalur berikut.
- Baca `Texture\Caravan` tanpa mengubah isinya. Cocokkan nama dasar setelah mengabaikan akhiran hash dalam kurung siku. Lewati ID yang sudah ada.
- Tempatkan seluruh PNG hasil akhir langsung di `Other\Alpha\Caravan` dalam satu folder.

## Contoh yang harus dilewati

| ID dari CDN | Berkas manual yang ditemukan | Teks pada gambar |
|---|---|---|
| 127801 | `caravan_buddy_name_127801 [88BDB24FDB-CD16F0C9F9].png` | Wyrm appears! |
| 132301 | `caravan_buddy_name_132301 [0A863FDCE4-EC3B9B245F].png` | Louise Marie appears! |

## Pertanyaan terbuka

- Apakah gaya huruf mengikuti terjemahan manual Inggris atau bentuk huruf tebal dan miring pada gambar Jepang?
- Sumber nama Inggris mana yang mencakup ID tersisa, dan bagaimana menangani nama yang belum pasti?
- Kapan Quria menulis ke folder akhir dan bagaimana menangani hasil lama jika kemudian muncul terjemahan manual?
- Apakah cakupan juga mencakup aktivasi di gim? Dalam `src/BepInEx/config/local.alphaswap.cfg` lokal, `ExtraFolders` mencakup `Other\Alpha`, tetapi daftar aktif `NamePrefixes` belum mencantumkan `caravan_buddy_name_` atau `caravan_buddy_`. Pemuatan di gim belum diverifikasi.
