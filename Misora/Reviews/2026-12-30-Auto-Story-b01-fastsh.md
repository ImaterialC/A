# Misora Auto Story b01 — evaluasi batch dan fastsh

30 Desember 2026 · [Misora-Editor main, c8b9db91](https://github.com/ImaterialC/Misora-Editor/tree/c8b9db91702c6e3125395e8cafb6e60bbc392ae2) · Tinjauan baca-saja

**Pertahankan pembagian segmen dan fastsh. Prioritaskan QA satu kotak dialog setelah retry.** Worker menyimpan 99,94% slot. Beberapa kalimat kehilangan makna meski semua slot dalam kalimat itu sudah diterima. Tidak ada alasan dari hasil ini untuk mengulang seluruh batch.

## Rekonsiliasi hasil

- Ke-112 episode unik tercakup tepat sekali dalam 11 segmen. Seluruh 114 hash masukan di ASSIGNMENT cocok. Worker pada paket identik dengan sumber yang ditinjau.
- 13.427 slot = 13.419 tersimpan + 8 terisolasi. Tidak ada hold atau sisa. Status akhir worker adalah `Completed with isolations`.
- 110 JSON hasil lengkap memuat 12.691 slot dan cocok dengan checkpoint. Dua episode parsial menyumbang 728 slot tersimpan lainnya, yaitu 301 pada `1007011` dan 427 pada `1008402`. Menyalin JSON hasil saja akan melewatkan pekerjaan ini.
- Dari 59 ID yang tercatat dalam `retried`, 58 akhirnya tersimpan dan satu tetap terisolasi. Ini mengukur penerimaan teknis. Riwayat lengkap draf awal tidak tersedia.

## Delapan isolasi yang perlu ditangani

| Episode | ID | Temuan dan tindakan |
|---|---|---|
| 1007011 | 6 | Kandidat memakai token Miyako milik #7 dan kehilangan variabel pemain `{0}`. Baca #5–7 bersama. #7 yang sudah diterima menyebut tujuan membeli puding tetapi kehilangan aksi pergi bersama. Pastikan aksi, pelaku, dan tujuan masing-masing muncul sekali. |
| 1008402 | 2, 6, 65, 94, 98, 103, 114 | Ketujuh kandidat menulis nama guild dengan kurung ASCII yang dibaca sebagai tag baru. Pertahankan `【…】` untuk nama guild dan biarkan markup asli tetap utuh. Pada #94 dan #103, nama guild berasal dari #93 dan #102. Periksa pasangan itu bersama. |

Worker memberi satu kesempatan langsung jika 1–5 slot dalam satu kiriman gagal. Tujuh ID di atas tidak masuk daftar retry, konsisten dengan batas tersebut. Petunjuk eksplisit tentang kurung guild sebelum menerjemahkan lebih tepat daripada melonggarkan validasi tag. Lihat [pengenalan tag](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_worker.py#L189-L193) dan [aturan retry](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_worker.py#L858-L888).

## Risiko pada slot yang lolos

Saya membandingkan jumlah setiap token glosarium `[[G_…]]` pada sumber dan hasil per ID tersimpan, lalu mencocokkan ID dengan kotak ADV. Dari 909 slot tersimpan yang sumbernya bermasker, 33 di 19 episode berkurang satu token masing-masing. Ada 28 dialog dan 5 narasi. Sebagian dapat diterima, misalnya nama Misogi tetap tertulis pada `1004012` #15. [Worker](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_worker.py#L291-L317) mengizinkan perubahan hitungan pada dialog dan narasi. [Glosarium host](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/glossary_v4/masking.py#L593-L621) membedakan elipsis yang diizinkan dan peringatan.

| Jarak dari ID lain yang mendapat retry dalam kotak yang sama | Slot sumber bermasker yang tersimpan | Berkurang token |
|---|---:|---:|
| 1–2 nomor ID | 39 | 29 |
| Selebihnya | 870 | 4 |

Empat sisanya adalah #253 dan #406 di `1008501` dan `1008502`. Sumber dan hasil pada setiap pasangan ID itu beserta ID berikutnya identik dengan versi `1008402`. Pola ini membantu menentukan prioritas QA. Data satu batch tidak membuktikan retry menyebabkan semua penghilangan atau bahwa teks disalin.

**Mengapa satu kotak perlu dibaca utuh.** Ketika token berpindah ke ID tetangga, worker dapat menerima bagian yang kehilangan token dan menolak bagian yang mendapat token asing. Saat retry hanya bagian yang ditolak dikirim untuk diperbaiki. Terjemahan akhirnya bisa mengulang frasa atau kehilangan objek kalimat. Ringkasan akhir log juga melewatkan catatan QA w10 di baris 547.

| Prioritas pemeriksaan | Masalah pada hasil tersimpan |
|---|---|
| 1010500 #71–73 | Perayaan Maho bersama Ouji-han berubah menjadi perayaan Maho saja. Kembang api disebut dua kali. #73 sudah diulang. |
| 0000106 #1–3 dan 0000416 #24–25 | Frasa tentang misi dan mimpi berulang. Konteks awal perjalanan dan berada di sisi Aruji-sama hilang. |
| 1008401 dan 1008402 #228–229 | Permintaan Karin-san hilang dan penemuan monster dinyatakan dua kali. |
| 1008401, 1008402, 1008501, 1008502 #253–254 | Perintah menjauh kehilangan rujukan kepada Aruji-sama. Tiga versi terakhir mengulang perintahnya. |
| 1007011 #279–280, 1007012 #271–272 dan #283–284 | Frasa menggantung atau berulang. Baca kembali objek ancaman dan alasan dendam Miyako. |
| 1009010 #64–65 dan 1009011 #293–294 | Sapaan berganti ucapan terima kasih berulang. Kalimat tentang dua perasaan Anna berganti pengulangan bahwa lawan bicara mengerti. |

### Daftar lengkap untuk QA

Nomor berikut adalah ID sumber yang kehilangan token. Baca bersama bagian lain dalam kotak yang sama. Daftar ini terpisah dari delapan isolasi.

| Episode | ID | Episode | ID |
|---|---|---|---|
| 0000082 | 22 | 1007012 | 271, 283 |
| 0000106 | 2 | 1008401 | 182, 228, 253, 338 |
| 0000416 | 24 | 1008402 | 228, 253, 406 |
| 0001004 | 46, 91 | 1008501 | 253, 406 |
| 1003500 | 19 | 1008502 | 253, 406 |
| 1004012 | 15 | 1009010 | 64, 137 |
| 1004500 | 27 | 1009011 | 293 |
| 1005009 | 11 | 1010500 | 71 |
| 1006012 | 215, 251 | | |
| 1007010 | 5, 44, 175 | | |
| 1007011 | 7, 279 | | |

## Apa yang dihemat fastsh

Sembilan durasi perintah yang tampak di log utama berjumlah 3.054 ms. Dua pemanggilan worker untuk seluruh b01 memakan 1.240 dan 1.221 ms. Tiga pemeriksaan progres memakai 94, 96, dan 78 ms. Panggilan segmen w11 memakai 104 dan 135 ms. Inventaris Python memakai 84 ms dan jq bawaan 2 ms. Log tidak mencakup setiap operasi agen anak, latensi model, biaya token, atau waktu total. Rentang waktu modifikasi akhir checkpoint pertama hingga terakhir adalah 7 menit 52 detik. Rentang ini hanya menunjukkan periode keluarnya hasil episode.

**Pengukuran tambahan, Windows dan Python 3.12.** Kedua perintah berikut dijalankan lewat fastsh secara berurutan dengan cache hangat, lima kali per perintah. Jumlah episode per segmen identik. jq bawaan tercatat 0 ms pada resolusi alat di kelima pengukuran. Python eksternal membutuhkan 61–68 ms dengan median 64 ms. Pengukuran ini membandingkan dua cara membaca JSON lewat fastsh. Percepatan total dibanding menjalankan pekerjaan tanpa fastsh belum terukur.

```sh
jq -c '[.segments[] | length]' ASSIGNMENT.json
py -3.12 -B -c "import json;print(json.dumps(list(map(len,json.load(open('ASSIGNMENT.json',encoding='utf-8'))['segments'].values())),separators=(',',':')))"
```

**Urutan perbaikan yang disarankan**

1. Tampilkan catatan QA lintas segmen bersama status akhir. Prioritaskan kotak yang kehilangan token di dekat retry dan variasi episode dengan keluaran identik. Pertahankan slot sehat dan periksa kalimat lengkap sebelum menyetujui koreksi.
2. Jika jumlah agen dibatasi, uji memulai segmen berat lebih awal dan isi kapasitas segera saat tersedia. w07–w10 memuat 6.416 slot (47,8%) dan baru muncul setelah kelompok awal. w10 paling besar (2.038) dan selesai terakhir. w01 juga perlu dipertimbangkan karena 31 episode pendek menghasilkan 34 tampilan jendela worker, dibanding 24 pada w10. Catat waktu mulai, selesai, jumlah jendela, retry dan durasi perintah per segmen sebelum mengubah ukuran batch.
3. Gunakan fastsh untuk ringkasan singkat dan pemeriksaan independen. Baca tiap checkpoint sekali per pemeriksaan. Tiga perintah progres di log mendekode berkas yang sama hingga tiga kali. Batasi keluaran diagnostik, pertahankan teks terjemahan worker secara utuh. Tetap gunakan worker untuk validasi dan penyimpanan.

## Batas tinjauan

Bukti berasal dari log (SHA-256 `41e991f9720878e697e5828089803a8f62c08116f6b66af024aa6cfaa2cb0b42`), assignment, paket, hasil, checkpoint dan pemetaan kotak lokal. Acuan pengujian yang dibaca adalah [segmen](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/tests/test_story_cli_resilience_and_ui.py#L463-L478) dan [isolasi](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/tests/test_story_workflow_headless_contract.py#L2200-L2218). Tidak ada pengujian aplikasi, Collect & Apply, pengubahan batch, atau verifikasi dalam game. Pemeriksaan token mencakup semua slot tersimpan. Pembacaan makna terbatas pada contoh dan konteks terpilih.
