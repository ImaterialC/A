# Misora Auto Story — Konteks dan kualitas terjemahan Agent dan Web

Misora Auto Story perlu menjaga makna, penutur, dan pilihan pemain sepanjang percakapan, termasuk ketika hanya satu baris yang diterjemahkan ulang.

## Cakupan yang disepakati
- **Agent.** Rombak cara Agent menerima konteks cerita pada terjemahan awal dan saat memperbaiki bagian bermasalah.
- **Web.** Rombak petunjuk pengiriman, format jawaban, dan pemeriksaan hasil sebelum diterapkan.
- **Pemulihan hasil lama.** Sertakan b01, b24, b25, dan batch lama lainnya. Pisahkan bagian yang sudah benar, bagian yang perlu dikoreksi, dan bagian yang belum kembali.
- **Kapasitas Agent.** Kaji ulang batas minimum, ukuran tugas per Agent, dan pengaruh jumlah Agent yang bekerja bersamaan terhadap retry dan pemadatan konteks otomatis (compact).

## Temuan pada 30 Desember 2026

[Pengaturan Hybrid](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_config.py#L35-L43) memakai estimasi 400.000 token untuk batch induk dan 45.000 per segmen. Angka 25.000 adalah batas bawah pengaturan batch induk. Jumlah Agent yang menerjemahkan bersamaan diatur terpisah dari pembagian ini. Pengaturan workers mengatur CPU lokal.

Tangkapan layar menunjukkan 67,2K dari 512K token terpakai dan 444,8K tersisa pada satu saat. Pemakaian puncak setiap Agent belum diketahui. Worker biasanya menampilkan paling banyak 120 slot atau 6.000 karakter sumber per langkah. Saat retry, tiga terjemahan sebelum target pertama bisa terlalu jauh dari target lain dalam kiriman yang sama.

[Audit b01](https://github.com/ImaterialC/A/blob/main/Misora/Reviews/2026-12-30-Auto-Story-b01-fastsh.md) mencatat 58 dari 59 ID yang diulang akhirnya tersimpan. Tujuh dari delapan isolasi berasal dari satu kiriman dengan perubahan tanda kurung. [Worker](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_worker.py#L858-L888) hanya mengulang otomatis jika 1–5 slot gagal pertama kali.

Log b01 baris 395–449 dan checkpoint menunjukkan 28 ID diulang dari 6.894 slot w01–w06, 31 dari 6.416 slot w07–w10, dan nol dari 117 slot w11. Dua kelompok pertama sempat berjalan bersamaan. Isi segmen berbeda dan waktu tiap retry tidak tersedia, sehingga angka ini belum mengukur efek jumlah Agent.

[Audit Web b24 dan b25](https://github.com/ImaterialC/A/blob/main/Misora/Reviews/2026-12-30-Auto-Story-Web-b24-b25.md) menemukan 92 dari 104 episode kembali. Episode 1390003 lolos pemeriksaan teknis meski penuturnya tertukar. Pada 1407003, pemeriksaan menandai baris 85 tetapi melewatkan kesalahan pilihan pemain di baris 52.

## Usulan yang perlu diuji
- **Konteks cerita.** Sertakan satu kotak dialog utuh, penutur, pilihan pemain, dan teks sekitar setiap bagian yang diulang. Tandai baris pendamping sebagai hanya-baca. Periksa kembali seluruh percakapan setelah koreksi.
- **Jumlah Agent.** Bandingkan 1, 2, 4, dan 6 Agent bersamaan pada salinan episode yang sama dengan ukuran segmen, model, instruksi, dan fastsh tetap. Ulangi pengukuran. Setelah itu, ubah ukuran tugas per Agent dengan jumlah Agent tetap. Pisahkan uji batas batch induk dari ukuran segmen dan konteks per langkah.
- **Ukuran keberhasilan.** Catat waktu total, puncak konteks dan kejadian compact per Agent jika tersedia, jumlah Agent aktif saat gagal, retry validasi per 1.000 slot, isolasi, gangguan layanan, dan kesalahan makna yang lolos. Bandingkan fastsh secara terpisah pada pekerjaan yang sama. Waktu satu perintah belum menunjukkan penghematan waktu seluruh batch.
- **Web.** Berikan contoh format jawaban lengkap dan periksa hasil sebelum Collect karena [Collect juga menjalankan Apply](https://github.com/ImaterialC/Misora-Editor/blob/c8b9db91702c6e3125395e8cafb6e60bbc392ae2/core/story_dispatch.py#L1012-L1025). Pisahkan kesalahan format, hasil yang belum ada, dan kesalahan makna.
- **Pemulihan.** Mulai dari 216 episode b01, b24, dan b25. Cocokkan sumber, glosarium, hasil Web, dan checkpoint per episode. Pertahankan 728 slot tersimpan dari dua episode parsial b01 yang belum memiliki JSON final. Tampilkan perbedaan bila hasil lokal sudah berubah. Jangan menebak ID atau menerapkan ulang seluruh run.

## Pertanyaan terbuka
- Setelah kualitas memenuhi syarat, bagaimana memilih antara lebih sedikit Agent dan waktu penyelesaian lebih singkat?
- Seberapa luas pemeriksaan makna pada episode lama yang sudah lolos pemeriksaan teknis?
- Jika hasil lama sudah diterapkan atau disunting manual, bagaimana pengguna memilih koreksi yang akan dipakai?
