# Auto Repair Global dari CDN dan Auto Story per box

2 Januari 2027 · Usulan untuk ditinjau · Belum diimplementasikan

**Tujuan.** Saat pengguna menjalankan **Auto Repair**, Misora otomatis mengambil konten dari CDN JP untuk melengkapi bagian yang terbukti hilang di Global. Jika jumlah box logis berbeda sebelum perbaikan, Misora menawarkan **Auto Story** untuk box yang masih membutuhkan terjemahan. Tidak ada pengiriman sebelum pengguna menyetujuinya. Terjemahan lama tidak boleh ikut dalam paket, termasuk sebagai konteks.

## Apa yang terlihat oleh pengguna

1. **Check Integrity** tetap hanya membaca. Tampilkan hitungan terpisah untuk perbaikan container, file Global yang bisa dilengkapi, box yang memerlukan terjemahan, dan kasus yang perlu diperiksa. Tampilkan alasan meskipun jumlah yang bisa diperbaiki nol.
2. **Auto Repair** menggunakan pilihan file atau cakupan batch yang sudah disetujui. Untuk setiap file yang aman, buat cadangan dan tambahkan isi CDN secara otomatis tanpa dialog per baris. Laporkan berapa box utuh dan berapa bagian teks yang ditambahkan. Teks JP yang disalin tetap berstatus belum diterjemahkan.
3. **Sesudah penyimpanan terverifikasi**, tampilkan satu tawaran dengan daftar episode dan nomor box pada hasil perbaikan. Misalnya, Global memiliki 4 box dan JP memiliki 6. Jika dua sisipan sudah terverifikasi, dialog bisa berbunyi “2 box ditambahkan. Kirim hanya box 2 dan 5 ke Auto Story?” Pilihan **Dispatch 2 boxes** atau **Later**. Menunda mempertahankan perbaikan dan daftar pekerjaan lokal. Pengguna dapat membukanya lagi setelah aplikasi ditutup.
4. **Collect & Apply** hanya mengubah bagian yang disetujui dan lulus validasi. Tampilkan jumlah selesai, masih tertunda, dan perlu diperiksa. Pemindaian berikutnya tidak boleh menambahkan konten yang sama lagi.

CLI dan desktop menggunakan hasil perhitungan yang sama. Pada mode tanpa interaksi, simpan pekerjaan tertunda dan tampilkan cara melanjutkannya. Jangan menganggap persetujuan batch sebagai izin pengiriman atau publikasi Web.

## Aturan keputusan

Hitung box logis ADV dari struktur cerita, tanpa kelanjutan sintetis PA-04. Simpan hitungan Global asli, lokal sebelum perbaikan, dan JP. Gunakan selisih Global–JP sebagai pemicu tawaran, lalu periksa kondisi lokal terkini untuk menentukan isinya. Simpan pemicu sebelum perbaikan karena jumlahnya bisa sama setelah penambahan.

| Kondisi | Tindakan Auto Repair | Tawaran Auto Story |
|---|---|---|
| Teks kosong dengan pasangan JP berisi, atau segmen JP yang terbukti hilang di dalam box yang ada | Isi hanya bagian yang hilang | Jika jumlah box sama, tampilkan sisa JP tanpa tawaran otomatis |
| Box JP utuh terbukti hilang | Sisipkan di posisi yang tepat beserta struktur yang diperlukan | Jika jumlah box berbeda, tawarkan hanya box yang masih punya teks belum diterjemahkan |
| Jumlah berbeda dan konten sudah lengkap secara struktur | Jangan menulis ulang file | Tawarkan hanya bila ada teks JP yang terverifikasi belum diterjemahkan |
| Global memiliki box tambahan | Pertahankan semua konten Global. Jangan memangkas agar jumlah sama | Jangan mengirim tambahan Global tanpa pasangan JP. Terapkan aturan biasa untuk pasangan yang terbukti |
| Hanya jumlah PRINT, format, atau box fisik berbeda | Selisih saja tidak membuktikan konten hilang | Tidak ada tawaran berdasarkan selisih itu |
| Pemetaan meragukan, sumber tidak tersedia atau hasil tidak aman | Tampilkan alasannya dan buka **Compare with JP** bila tersedia | Jangan mengirim kasus yang belum bisa diidentifikasi |

Jumlah box yang dikirim berasal dari daftar box unik yang memenuhi syarat. Selisih angka tidak menentukan nomor atau banyaknya box yang hilang. Jika tidak ada kandidat, tampilkan **0 untranslated boxes** dan jangan membuat job. Untuk LipSync dan movie, terapkan pengisian hanya pada baris yang terbukti hilang dengan identitas dan struktur tervalidasi menurut formatnya. Tawaran per box khusus ADV.

**Bukti dari lampiran.** Dari 243 entri dengan ketiga hitungan lengkap, semuanya memiliki jumlah box logis sama. Sebanyak 183 memiliki perbedaan jumlah PRINT. Pada `6029204` terdapat 4 box di ketiga versi, dengan 22 PRINT pada Local dan Global serta 23 pada JP. Periksa segmen yang berbeda. Jangan menyimpulkan ada satu box hilang. Ini pembacaan log pengguna, belum ada pemindaian ulang bundle.

## Cara menentukan apa yang aman ditambahkan

- Bandingkan tiga sumber melalui `core/global_reference.py`, `installed_bundles.py` dan `regional_integrity.py`. Verifikasi Global melalui katalog, salinan referensi atau cadangan yang terikat ke riwayat perbaikan. Gunakan JP dari CDN terkonfigurasi yang cocok dengan ID, keluarga, manifest, TruthVersion dan hash. Bila sumber belum ada, gunakan alur sinkronisasi Kyouka yang berlaku, lalu periksa ulang. Jangan mengambil sumber dari versi lain secara diam-diam.
- Perluas `align` agar menghasilkan pasangan satu-ke-satu, bagian khusus lokal, kekurangan yang terbukti dan bagian yang belum pasti. Cocokkan adegan, cabang, peran, batas kontrol dan urutan cue unik. Untuk sisipan, wajib ada batas kiri dan kanan yang jelas, termasuk awal atau akhir adegan yang terbukti. Pastikan rentang JP di antara batas itu belum terwakili oleh terjemahan yang digabung atau dipecah. Jangan memasangkan berdasarkan nomor urut setelah struktur berubah.
- Bedakan isian kosong yang sah, placeholder, tanda baca, nama karakter, dan bagian yang memang hilang. Pertahankan teks Global, edit lokal, variabel, markup, jeda, serta konten khusus regional. Jika teks lokal sengaja dihapus atau tujuan edit tidak dapat dipastikan, minta peninjauan. Untuk LipSync jaga pasangan suara dan status aktif. Untuk movie jaga identitas dan timing. Jangan menyalin baris nonaktif sebagai dialog.
- Gunakan salinan lokal sebagai dasar penyuntingan. Tambahkan hanya perubahan yang bisa dibuktikan. Untuk box baru, verifikasi VO, batas TOUCH, target cabang, pilihan, dan referensi aset setelah penyisipan. Jika ada dua pemetaan, cue berulang yang tak terbedakan atau cabang yang tak dapat dipertahankan, batalkan perubahan pada file itu dan lanjutkan file lain. `AUDIO_UNVERIFIED` bukan bukti kehilangan teks. Jika sisipan memerlukan audio baru yang tidak dapat diverifikasi, tahan sisipan tersebut untuk pemeriksaan.

## Batas mutlak paket Auto Story

**Satu box dapat memuat beberapa PRINT.** Sebuah box masuk daftar jika setidaknya satu bagian dialog atau narasi masih perlu diterjemahkan. Di dalam box campuran, kirim hanya bagian yang masih JP. Jika tiga bagian sudah diterjemahkan dan satu baru ditambahkan, paket berisi satu bagian. Jangan sertakan tiga bagian lain atau box tetangga.

1. Buat daftar izin lokal dari bagian JP yang baru disalin dan bagian lokal yang terbukti masih identik dengan JP serta lolos pemeriksaan teks. Keluarkan terjemahan yang sudah diterima, isian sah, token terlindungi yang berdiri sendiri, tanda baca, label, metadata, pilihan dan lokasi. Deteksi aksara Jepang saja tidak cukup. Tahan potongan campuran yang batasnya tidak dapat dipastikan.
2. Simpan secara lokal hubungan antara episode, identitas box, record, argumen, segmen, bagian teks, dan hash sebelum serta sesudah perbaikan. Cocokkan alamat pemeriksa dengan `story_packet.fields` secara eksplisit karena label dapat mencakup banyak record. Nomor box di layar hanya untuk navigasi.
3. Di `core/story_packet.py`, saring **sebelum** membangun assignment, konteks, deduplikasi, estimasi token dan berkas transport. Gunakan hanya teks sumber terpilih dan informasi minimum untuk pembicara, glosarium serta validasi. Jangan mengekspor episode penuh, salinan bundle, hasil lama, konteks dari box lain atau cadangan. Terapkan aturan yang sama pada Agent, ZIP, Hybrid, Web, checkpoint dan retry. Jika suatu jalur belum bisa menjamin batas ini, nonaktifkan jalur tersebut untuk pekerjaan ini.
4. Tambahkan jenis pekerjaan khusus di `story_workflow.py` dan `story_dispatch.py`. Alur biasa memilih episode dan melewati episode terpasang. Jangan melonggarkan aturan tersebut secara global. Pertahankan reservasi per episode, pemeriksaan job aktif, kepemilikan file dan satu pemilik lock. Tautkan hasil repair dengan ID pekerjaan dan daftar izin yang sama saat validasi ulang, collect dan undo. Cegah pengiriman ganda bila dipilih lagi. Saat melanjutkan, hitung ulang sisa yang valid. Jangan memperluas pilihan awal tanpa persetujuan baru.
5. Pada collect, tolak ID asing, duplikat, atau balasan dari versi lain. Lewatkan hasil yang sah melalui pemeriksaan worker dan QC. Jika identitas masih pasti, simpan hasil valid dan tahan hanya yang gagal. Retry hanya mengirim sisa yang belum selesai. Jika dasar file berubah, hentikan apply dan hitung ulang. Jangan memakai instalasi episode penuh dari JP untuk menimpa hasil repair.

## Penyimpanan dan pemulihan

Pertahankan `Health.can_repair` untuk container dan tambahkan pemeriksaan terpisah untuk pengisian Global di `core/bundle_integrity.py`. Jangan mematikan `global_reference.protect` atau membuka sakelar umum `regional_merge.INSTALL_ENABLED`. Jalur pengisian hanya berwenang menambah konten yang terbukti hilang. Periksa ulang sumber, target tunggal, konflik varian, dokumen dengan edit yang belum disimpan, mode baca saja, dan kepemilikan sebelum setiap penulisan.

Gunakan mekanisme backup dan penggantian atomik yang sesuai dari `regional_merge.py`. Tahap persiapan yang sekarang dimulai dari JP perlu jalur terpisah berbasis salinan lokal. Buka ulang hasil sementara dan cocokkan semua nilai lama, urutan kontrol dan daftar perubahan yang diizinkan sebelum mengganti file. Simpan catatan transaksi lokal yang mengikat lokasi, hash, versi, sumber, pemetaan, backup dan pekerjaan tersisa. Pulihkan file jika validasi atau penyimpanan catatan gagal. Saat aplikasi dibuka setelah gangguan, cocokkan hash transaksi sebelum melanjutkan. Jangan menimpa perubahan pihak lain.

Pisahkan transaksi **Repair** dan **Apply**. Undo Apply mengembalikan hasil repair. Undo Repair mengembalikan file semula setelah hasil apply dibatalkan dan menandai job terkait kedaluwarsa. Keduanya memerlukan kecocokan hash. Gagal dispatch atau memilih Later tidak membatalkan hasil repair.

## Urutan implementasi dan bukti penerimaan

| Tahap | Bukti yang diperlukan sebelum lanjut |
|---|---|
| 1. Analisis tanpa penulisan | Uji sisipan awal, tengah dan akhir, teks kosong sah, segmentasi berbeda, cue ganda, Global lebih panjang, PA-04 dan contoh 6029204. Daftar kekurangan harus menunjuk posisi yang tepat. |
| 2. Penambahan dari CDN | Buka ulang salinan hasil, buktikan semua terjemahan lama tetap sama, jalankan dua kali tanpa duplikasi. Simulasikan sumber berubah, backup gagal, interupsi, kegagalan pencatatan dan undo. Periksa playback untuk perubahan struktur pada salinan terpisah sebelum mengaktifkan penulisan. |
| 3. Pengiriman terbatas | Uji 4 → 6 box dengan dua sisipan di posisi 2 dan 5. Hanya kedua box itu boleh keluar jika empat lainnya sudah diterjemahkan. Uji terpisah untuk satu box campuran. Periksa isi berkas yang benar-benar keluar pada tiap metode secara offline. Bandingkan ID persis dengan daftar izin dan pastikan teks penanda dari box lama tidak muncul di mana pun. Uji nol kandidat, Later, restart, dua job bersamaan dan retry. |
| 4. Penerapan dan antarmuka | Uji balasan parsial, ID tambahan, file berubah, undo berurutan dan pemindaian ulang. Di CLI dan desktop, periksa hitungan sebelum dan sesudah, pilihan satu file, batch dan pembatalan. Pastikan Auto Story biasa dan repair container tetap berfungsi. |

Titik integrasi antarmuka ada di `core/story_launcher.py`, `ui/dialogs/bundle_audit_common.py` dan `ui/dialogs/bundle_integrity_dialog.py`. Gunakan hasil worker yang tidak dapat diubah dan tampilkan dialog melalui thread UI. Untuk verifikasi mendatang, mulai dari `tests/test_v162_integrity_and_translation_inspection.py` dan `tests/test_story_workflow_headless_contract.py`, lanjutkan Tier 1 dan 2 serta QA manual Windows. Seluruh pengujian tersebut masih direncanakan.

## Acuan

- [Rencana integritas Global dan JP](2027-01-01_Legacy_Global_Integrity_And_Merge_Plan.md) dan [status menu lokal](../Reports/2027-01-02_Regional_Integrity_Menu_Handoff.md). Perubahan kebijakan yang diusulkan hanya menyangkut pengisian otomatis atas kekurangan terverifikasi dan tawaran dispatch terbatas.
- [Misora-Editor main pada 8d9bd2d3](https://github.com/ImaterialC/Misora-Editor/tree/8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81) beserta sembilan perubahan lokal yang sudah ada saat peninjauan. Perilaku menu lokal belum diverifikasi dalam aplikasi.
