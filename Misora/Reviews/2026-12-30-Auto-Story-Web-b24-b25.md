# Misora Auto Story • Kualitas terjemahan Web b24 dan b25

30 Desember 2026 · Run `20261230-3d2a2f95ae` · Review JP → EN

**Tahan penerapan massal kedua batch.** Sebagian dialog Inggris terasa hidup dan sesuai karakter. Masalah terbesarnya adalah siapa yang mengucapkan kalimat tersebut di dalam game. Saya menemukan sedikitnya 20 episode dengan teks yang berpindah ke pembicara lain, mengisi pilihan pemain yang salah, atau kehilangan makna penting. Salah satunya lolos seluruh pemeriksaan teknis episode.

## Hasil pada snapshot ini

| Status episode | b24 | b25 | Total |
|---|---:|---:|---:|
| Ditugaskan | 48 | 56 | 104 |
| Belum ada berkas hasil di main | 8 | 4 | 12 |
| Berkas hanya berisi hold | 0 | 1 | 1 |
| Ada terjemahan, format ditolak pembaca Web | 24 | 16 | 40 |
| Terbaca, gagal audit isi | 10 | 32 | 42 |
| Lolos audit dan QC teknis tanpa perubahan | 6 | 3 | 9 |

Dari 92 berkas, 91 berisi terjemahan untuk 28.121 slot. Satu berkas lain, `1403003`, berisi 281 penanda hold dan alasan kegagalan menyelaraskan slot. Sintaks hold itu sendiri ditolak parser. Dua belas episode yang belum muncul berada di w279, w282 dan w291. Status tersebut berlaku untuk snapshot main, tanpa menyimpulkan keadaan antrean Web.

- **b24** punya 24 berkas dengan ID dan isi berdampingan pada satu baris. Dalam simulasi terpisah, delapan di antaranya lolos pemeriksaan teknis setelah dipetakan ke bentuk yang diharapkan. `1387003` tetap bermasalah secara bahasa.
- **b25** memiliki delapan berkas dengan ID dan teks sebaris, empat berupa baris berurutan tanpa ID slot (w285), dan empat berupa tabel bertab (w292). Hanya `1404001` yang lolos simulasi dari 16 berkas tersebut. Urutan w285 adalah asumsi untuk membaca sampel dan tidak layak dipakai sebagai bukti kecocokan.
- Dari 51 berkas yang terbaca langsung, **semua memiliki set ID yang tepat**. Audit menemukan 174 slot bermasalah dalam 42 episode. Ada 102 penolakan bertanda `empty translation`, 41 perubahan bagian terlindungi, 13 masalah mask, 10 perubahan jumlah token terstruktur, 7 masalah ruby dan 1 masalah tag/variabel. Label kosong juga bisa muncul untuk reaksi dengan tanda baca saja atau placeholder. Angka 174 tidak mengukur jumlah kesalahan makna.

## Bukti bahasa dan urutan adegan

Nomor merujuk ke slot paket. Entri bertanda † dibaca secara diagnostik karena format berkas asli ditolak. Setiap baris mengidentifikasi satu episode berbeda. Rentang menunjukkan tempat memulai pemeriksaan dan dapat berlanjut hingga dialog kembali selaras.

| b24 | Slot | Temuan |
|---|---|---|
| 1380004 † | 171–175 | Pilihan yang menanyakan apakah pakaian itu cocok untuk makan berubah menjadi lanjutan ucapan Sumire tentang darah. |
| 1381004 † | 118–123 | Pertanyaan pemain tentang melihat pembuatan kue pindah ke ucapan Eru. Pemain justru memberi izin. |
| 1387003 † | 243–249 | Awal komentar penggemar laki-laki masuk ke akhir ucapan penggemar perempuan. Di #183 istilah Bandy Sisters juga berubah menjadi Bandit Sisters, bertentangan dengan glosarium. |
| **1390003** | **40–50** | **Lolos teknis.** Gadis bangsawan yang meminta kepala pelayan ikut mengucapkan penolakan Kyouka. Kyouka kemudian mengucapkan pembelaan perekrutan milik gadis itu. Perbaiki seluruh pertukaran. |
| 1393003 † | 80–85 | Jawaban setuju pemain pindah ke baris Maho. Pilihan pemain memulai komentar Maho berikutnya. |
| 1394002 | 289–295 | Bunyi Erika mengunyah masuk ke dialog Croce. Keterangan tingkat kematangan makanan juga terdengar seperti warna alat panggang. |
| 1394003 | 139–147 | Permintaan Erika untuk melambat masuk ke giliran Croce yang seharusnya melaporkan objek besar. |
| 1394004 | 301–307 | Narasi perpisahan masuk ke giliran Kokkoro. Bagian akhir pertanyaan Kokkoro berpindah ke Erika. |

| b25 | Slot | Temuan |
|---|---|---|
| 1395003 † | 160–164 | Jika dibaca menurut urutan, pemain meneruskan kalimat Lily dan Lily mengucapkan persetujuan pemain. Pastikan ID dari sumber sebelum memakai hasil. |
| 1396001 | 169–177 | Permintaan pemain agar lawan meminta maaf kepada Quria pindah ke mulut lawan. Pilihan di #173 hanya berisi tanda baca. |
| 1396003 | 122–126 | Sapaan terakhir Lily pada pengakuan perasaannya masuk ke respons Quria. |
| 1397001 | 140–146, 155–160 | Ajakan mencoba lagi pindah ke Precia. Deskripsi kamar gelap diulang dan fragmen makanan bergeser. |
| 1397002 | 76–82 | Pilihan tentang pandangan masing-masing atas kebenaran menjadi satu kata penutup ucapan Precia. |
| 1399002 | 159–167 | Nasihat Sono agar tidak buru-buru dewasa hilang di #163. Jawaban Louise Marie kehilangan konteks. |
| 1399003 | 143–149 | Ajakan Louise Marie muncul sebagai pilihan pemain. Kekhawatiran pemain mengenai penularan flu berpindah ke Louise Marie. |
| 1399004 | 212–218 | Jawaban pemain bahwa hal itu sulit diucapkan Ameth. Pilihan mengambil awal sanggahan Ameth. |
| 1407003 | 48–56 | Saren mulai menjelaskan bekal, pemain menyelesaikan kalimatnya, lalu Saren mengucapkan seruan gembira pemain. Satu-satunya penolakan teknis ada di #85. |
| 1407004 | 148–152 | Jawaban bahwa semua orang penting berpindah dari pemain ke Saren. |
| 1408001 † | 216–220 | Pilihan pemain berisi teknik mengatur berat badan pada sayap. Pujian atas kestabilan terbang justru diucapkan Ameth. |
| 1408004 † | 45–52 | Salam pemain kepada Ameth dibaca oleh Ameth. Respons singkat Ameth menjadi pilihan pemain. |

### Bagian yang layak dipertahankan

- `1391002` #157 dst. mempertahankan nada Kyaru yang blak-blakan. Peringatan singkat di #260 juga masih menyampaikan tekadnya untuk tidak menyerah.
- `1406004` #93–98 menjawab pertanyaan negatif dengan wajar dalam bahasa Inggris dan mempertahankan nada ceria Chie. Pengulangan sapaan #52–54 memang ada di sumber.
- `1399001` #185 dst. mempertahankan perubahan cepat dari lamunan romantis ke koreksi diri. `1405001` #137 dst. menangkap intonasi mengancam yang terdengar manis. Keduanya tetap memerlukan perbaikan teknis di lokasi lain.
- Untuk penyuntingan ringan, cek koma yang mengganggu kelancaran di `1388004` #171 dst. dan seragamkan nama kolaborasi di judul `1393001` dan `1394001`. Periksa pilihan romanisasi berdasarkan glosarium karakter sebelum menggantinya.

## Urutan penanganan yang disarankan

1. **Prioritaskan review akhir delapan kandidat** yang lolos teknis dan belum menunjukkan kesalahan besar di sampel. b24 mencakup `1388004`, `1390001`, `1390002`, `1390004`, `1391002`. b25 mencakup `1397004`, `1398001`, `1406004`. Sisihkan `1390003` untuk perbaikan. Periksa semua pergantian penutur dan pilihan di delapan kandidat dahulu.
2. **Pulihkan format hanya jika ID eksplisit dapat dicocokkan satu per satu.** Sembilan kandidat simulasi adalah `1380001`, `1381003`, `1383001`, `1383003`, `1387001`, `1387002`, `1387003`, `1393001`, `1404001`. Tetap tahan `1387003` untuk perbaikan isi. Untuk w285 minta hasil dengan ID eksplisit. Minta ulang `1403003` dan periksa status tiga segmen tanpa berkas sebelum mengirim ulang.
3. **Untuk salah penutur, kerjakan ulang percakapan utuh** dari sebelum pergeseran sampai kembali sinkron. Sertakan ID, pemilik dialog, pilihan pemain, batas kotak, dan konteks sekitar. Memperbaiki hanya slot yang ditolak host akan melewatkan kasus seperti `1407003`. Uji hasil dengan parser, audit dan QC yang sama, lalu baca ulang per penutur.
4. Untuk pengiriman Web berikutnya, gunakan satu format keluaran dengan contoh valid, validasi berkas sebelum dikembalikan, dan coba satu segmen berisi banyak pergantian penutur sebelum memperbesar batch. Data ini tidak mengisolasi pengaruh model, ukuran segmen, Web, atau fastsh.

## Dasar pemeriksaan

- Misora-Editor `c8b9db91702c6e3125395e8cafb6e60bbc392ae2`, publikasi paket `3ca4da323cd0764d225ddb1cb3b4708ec6185330`, hasil Misora-Reference main `fbc3d2f3e1e620bb2d30b6baa357963bafc52618`, jalur `0a8aa23aab/s01`.
- Windows, Python 3.12 dengan `-B -X utf8`. Seluruh 104 paket (32.704 slot) cocok dengan assignment Web, hash dan replay lokal memakai snapshot glosarium run. Input publikasi tidak berubah pada 26 segmen. Pembacaan dilakukan dari objek Git terisolasi.
- Pemeriksaan berkas asli memakai `story_worker.decode_episode_reply`, `Library.replay`, `story_worker.audit` dan `story_qc.check_translation_qc`. Kegagalan audit dipetakan dengan `audit_partial`. Simulasi terpisah membaca pola 40 berkas salah format di memori. Kandidat lolos asli dan simulasi dikonfirmasi lagi lewat `Library.review`.
- Pembacaan kontekstual JP–EN mencakup setidaknya satu sampel kotak dari masing-masing 91 episode berteks, disertai pemeriksaan terarah pada pilihan, pengulangan dan pergantian pembicara. Dua puluh kasus di atas adalah batas bawah. Sampel dipilih berdasarkan risiko sehingga tidak menghasilkan estimasi persentase akurasi. Tidak ada pengujian tampilan dalam game, collect, apply, perubahan terjemahan atau pengiriman ulang.

## Lampiran per segmen

Gabungkan awalan dengan 001 sampai 004 untuk mendapat ID episode. V berarti berkas asli terbaca, F berarti hanya dapat dipetakan dalam simulasi, H berarti hold penuh dan — berarti belum ada hasil. Angka setelah huruf menghitung slot yang ditolak dalam audit per episode. V0 dan F0 tetap memerlukan pemeriksaan bahasa.

| Batch | Segmen | Awalan | 001 | 002 | 003 | 004 |
|---|---|---|---|---|---|---|
| b24 | w273 | 1380 | F0 | F4 | F6 | F4 |
| b24 | w274 | 1381 | F1 | F1 | F0 | F1 |
| b24 | w275 | 1382 | F5 | F5 | F6 | F1 |
| b24 | w276 | 1383 | F0 | F3 | F0 | F3 |
| b24 | w277 | 1387 | F0 | F0 | F0 | F1 |
| b24 | w278 | 1388 | V4 | V4 | V3 | V0 |
| b24 | w279 | 1389 | — | — | — | — |
| b24 | w280 | 1390 | V0 | V0 | V0 | V0 |
| b24 | w281 | 1391 | V1 | V0 | V2 | V4 |
| b24 | w282 | 1392 | — | — | — | — |
| b24 | w283 | 1393 | F0 | F3 | F2 | F2 |
| b24 | w284 | 1394 | V6 | V6 | V8 | V12 |
| b25 | w285 | 1395 | F5 | F3 | F7 | F4 |
| b25 | w286 | 1396 | V1 | V5 | V1 | V12 |
| b25 | w287 | 1397 | V3 | V3 | V6 | V0 |
| b25 | w288 | 1398 | V0 | V1 | V2 | V5 |
| b25 | w289 | 1399 | V4 | V2 | V3 | V2 |
| b25 | w290 | 1400 | V2 | V10 | V6 | V2 |
| b25 | w291 | 1401 | — | — | — | — |
| b25 | w292 | 1402 | F4 | F2 | F4 | F2 |
| b25 | w293 | 1403 | V4 | V6 | H | V6 |
| b25 | w294 | 1404 | F0 | F2 | F3 | F4 |
| b25 | w295 | 1405 | V4 | V2 | V7 | V3 |
| b25 | w296 | 1406 | V1 | V4 | V2 | V0 |
| b25 | w297 | 1407 | V1 | V3 | V1 | V10 |
| b25 | w298 | 1408 | F23 | F10 | F10 | F22 |

### Lokasi kegagalan teknis

V memakai isi asli. F memakai pemetaan diagnostik dan seluruh berkas F tetap ditolak parser Web. Kode E berarti isi dinilai kosong, P bagian terlindungi berubah, M mask berubah, T jumlah token terstruktur berubah, R ruby bermasalah, dan G tag atau variabel berubah. Nomor di bawah tidak mencakup semua masalah makna.

| Segmen | Episode | Bentuk | Kode dan slot |
|---|---|---|---|
| w273 | 1380002 | F | E 149, 249, 253, 268 |
| w273 | 1380003 | F | E 35, 124, 136, 173, 289, 314 |
| w273 | 1380004 | F | E 64, 185, 205, 363 |
| w274 | 1381001 | F | E 85 |
| w274 | 1381002 | F | E 441 |
| w274 | 1381004 | F | E 5 |
| w275 | 1382001 | F | P 6, 7 · M 169, 216 · E 227 |
| w275 | 1382002 | F | M 57, 148, 338, 493 · E 426 |
| w275 | 1382003 | F | T 2 · E 50, 326 · M 193, 265, 284 |
| w275 | 1382004 | F | E 326 |
| w276 | 1383002 | F | T 2 · E 150, 161 |
| w276 | 1383004 | F | T 2 · E 112 · P 134 |
| w277 | 1387004 | F | E 222 |
| w278 | 1388001 | V | T 2 · M 75, 341, 375 |
| w278 | 1388002 | V | T 2 · E 66, 274 · P 75 |
| w278 | 1388003 | V | T 2 · P 50, 52 |
| w281 | 1391001 | V | E 160 |
| w281 | 1391003 | V | E 179, 259 |
| w281 | 1391004 | V | E 15, 134, 215, 231 |
| w283 | 1393002 | F | P 7 · E 263, 288 |
| w283 | 1393003 | F | P 328, 330 |
| w283 | 1393004 | F | E 235, 255 |
| w284 | 1394001 | V | T 1, 2, 220 · M 6, 221 · E 161 |
| w284 | 1394002 | V | T 1, 2 · M 188, 291 · E 277 · P 285 |
| w284 | 1394003 | V | T 1 · E 143, 171, 214, 254 · M 144, 147, 154 |
| w284 | 1394004 | V | T 1 · P 2 · E 23, 68, 117, 139, 179, 259, 269 · M 296, 305, 312 |
| w285 | 1395001 | F | E 41, 177 · M 65, 138 · P 137 |
| w285 | 1395002 | F | E 120 · T 157 · M 223 |
| w285 | 1395003 | F | T 162, 212, 287 · M 163, 213, 288 · E 175 |
| w285 | 1395004 | F | M 6, 340 · P 7 · E 258 |
| w286 | 1396001 | V | E 173 |
| w286 | 1396002 | V | E 75, 197, 207, 226, 294 |
| w286 | 1396003 | V | E 56 |
| w286 | 1396004 | V | E 6, 18, 60, 112, 140, 196, 218, 223, 244, 259, 268 · G 238 |
| w287 | 1397001 | V | P 6, 7, 238 |
| w287 | 1397002 | V | E 133, 215 · P 260 |
| w287 | 1397003 | V | R 60, 61, 62, 297, 298, 299 |
| w288 | 1398002 | V | P 327 |
| w288 | 1398003 | V | E 37, 87 |
| w288 | 1398004 | V | E 18, 111, 246 · P 62, 198 |
| w289 | 1399001 | V | E 91, 109, 150, 179 |
| w289 | 1399002 | V | E 163, 180 |
| w289 | 1399003 | V | E 126, 160, 161 |
| w289 | 1399004 | V | P 108 · E 150 |
| w290 | 1400001 | V | E 33, 229 |
| w290 | 1400002 | V | E 170, 182, 218, 234, 259, 281, 288, 293, 306, 321 |
| w290 | 1400003 | V | E 50, 127, 140, 168, 170, 182 |
| w290 | 1400004 | V | E 55, 212 |
| w292 | 1402001 | F | M 157, 263 · P 158, 262 |
| w292 | 1402002 | F | M 6 · P 7 |
| w292 | 1402003 | F | E 7 · M 143, 145 · P 144 |
| w292 | 1402004 | F | T 186 · M 271 |
| w293 | 1403001 | V | P 16, 131, 248, 267 |
| w293 | 1403002 | V | E 39, 156, 246 · P 64, 136, 218 |
| w293 | 1403004 | V | E 106, 143, 191, 289 · P 185, 206 |
| w294 | 1404002 | F | R 384 · P 390 |
| w294 | 1404003 | F | R 134 · E 169, 198 |
| w294 | 1404004 | F | R 102, 236 · P 189, 209 |
| w295 | 1405001 | V | P 214, 301, 302 · E 279 |
| w295 | 1405002 | V | E 24, 29 |
| w295 | 1405003 | V | E 11, 16, 20, 22, 222 · P 171, 244 |
| w295 | 1405004 | V | E 7 · P 96, 105 |
| w296 | 1406001 | V | R 42 |
| w296 | 1406002 | V | E 99, 120, 124, 147 |
| w296 | 1406003 | V | E 103, 358 |
| w297 | 1407001 | V | P 191 |
| w297 | 1407002 | V | P 46, 82, 175 |
| w297 | 1407003 | V | P 85 |
| w297 | 1407004 | V | P 54, 111, 113, 116, 117, 131, 132 · E 121, 144, 179 |
| w298 | 1408001 | F | T 2 · M 50, 60, 70, 71, 175, 212 · P 68, 69, 94, 103, 104, 105, 106, 135, 136, 153, 178, 179, 208, 210, 293, 294 |
| w298 | 1408002 | F | T 21, 144, 155 · P 57, 67, 81, 96, 166, 191 · M 190 |
| w298 | 1408003 | F | T 2, 34, 175 · M 7 · E 71, 104 · P 82, 83, 85, 184 |
| w298 | 1408004 | F | T 39, 49, 79, 120, 192, 198 · M 48, 78, 118, 164, 172, 190, 196, 202 · P 58, 59, 94, 96, 98, 163, 165 · E 144 |
