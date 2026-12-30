# Audio movie Kyouka di USM dan MP4

Pada Gothic `521500601` dan Spring `514400601`, USM memuat musik, efek, dan dialog sebagai tiga stream ADX stereo. Audio MP4 hasil konversi cocok dengan dialog saja. Pada kedua ending, musik tersedia di USM dan MP4 praktis senyap.

## Perbandingan lokal

Sumber berupa pasangan `D:/CDN/m/t/usm/story_<id>.usm` dan `D:/CDN/m/t/story_<id>__story_<id>.mp4`. Angka menunjukkan RMS stereo dalam dBFS selama seluruh durasi setelah decoding 48 kHz. Nol berarti semua sampel bernilai nol. Tanda pisah berarti stream tidak tersedia.

| Movie | BGM | SE | VO | MP4 | Korelasi MP4 dengan VO |
| --- | ---: | ---: | ---: | ---: | ---: |
| 521500601 | -30.69 | -26.31 | -25.60 | -25.47 | 0.99969 |
| 514400601 | -26.72 | -30.25 | -24.96 | -24.81 | 0.99955 |
| 521500701 | -17.37 | Nol | — | -122.92 | — |
| 514400701 | -22.27 | Nol | — | -122.92 | — |
| 521505201 | Nol | -31.97 | -27.27 | -27.22 | 0.99969 |
| 521500000 | Nol | -26.46 | -25.55 | -25.44 | 0.99973 |
| 521500401 | Nol | Nol | — | -122.91 | — |
| 401004901 | -30.07 | -34.13 | -21.53 | -21.40 | 0.99976 |

Pemeriksaan membaca nama sumber dari direktori CRID dan memisahkan payload data @SFA menurut nomor stream di memori. FFmpeg mendekode tiap stream dan MP4. Korelasi silang memakai mono 8 kHz dengan pencarian pergeseran ±1 detik. Semua puncak VO berada di 0 ms. Pada dua adegan utama, korelasi maksimum MP4 dengan musik atau efek di bawah 0.005.

## Jalur konversi

Kyouka pada [movie_file.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer/blob/5cd8704284ea2622a6c6551bc8bc770d128357d1/src/files/movie_file.py#L154) memanggil UsmToolkit convert -c. Opsi -c membersihkan file sementara. Konfigurasi lokal memakai pan stereo dan AC3. Kode upstream menonaktifkan pemisahan stream dan memberi FFmpeg satu input audio. Pola keluaran lokal konsisten dengan hanya stream terakhir yang masuk. Versi biner lokal belum dicocokkan byte per byte dengan upstream. [Commands.cs](https://github.com/Rikux3/UsmToolkit/blob/master/UsmToolkit/Commands.cs#L92), [Helpers.cs](https://github.com/Rikux3/UsmToolkit/blob/master/UsmToolkit/Helpers.cs#L37)

Untuk memperbaiki konversi, pisahkan setiap stream sebelum tahap FFmpeg, sejajarkan waktu, campur stream aktif ke stereo dengan ruang level untuk mencegah clipping, lalu periksa hasil terhadap masing-masing sumber. USM lokal cukup untuk memulihkan musik dan efek yang terukur di atas.

## Batas bukti

Sampel `cutin_139001.usm` tidak memiliki payload audio @SFA. Pada `character_139031_000001` hanya SE yang aktif dan cocok dengan MP4 (0.99963). Kedua stream pada `character_139031_000002` senyap. Audio tambahan untuk kasus seperti ini memerlukan penelusuran pemutaran game. Pengujian ini tidak mengamati mixer game secara langsung.
