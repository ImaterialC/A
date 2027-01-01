# Auto Repair Revisi 3 — pemulihan instalasi dan publikasi Web

[HANDOFF: READY FOR TESTING & CHORES]

Misora main, basis `8d9bd2d3e5048f8635e834efcc97b5f0e7c7fc81`, v1.6.10. Perubahan lokal di D:\Misora-Editor melanjutkan implementasi Revisi 3. Kedua temuan [QA sebelumnya](2027-01-02_Global_Auto_Repair_Revision_3_QA.md) menunggu verifikasi ulang.

## Changes

- `core/repair_state.py` dan `core/repair_session.py` menyediakan **Pulihkan instalasi** untuk fase `Installing` di CLI dan GUI. `recover_install` memeriksa input dan backup. Hash hasil memakai jalur `_finish_install` yang sama dengan pemasangan biasa. Kondisi sebelum penggantian mengembalikan draf ke `Ready` untuk **Collect & Apply**. Pemindaian hanya membaca jurnal.
- `core/repair_story.py` menyimpan board, prefix dan identitas tugas sebelum publikasi. **Collect & Apply** memakai `_reconcile_web` untuk memulihkan bukti publikasi atau mengembalikan episode yang belum terkirim ke `Pending`. `core/story_web.py` membaca satu snapshot remote melalui Git lokal, managed Git atau API. Periksa `web_verified_sha` untuk commit yang diamati saat pemulihan.

## Test Focus

1. Gunakan salinan terisolasi. Hentikan proses setelah jurnal Installing, setelah penggantian atomik, lalu setelah receipt sebelum Installed. Buka ulang sesi setiap kali. Periksa hash awal, tujuan kosong setelah pelepasan Global, hash hasil, receipt lama yang cocok, idempotensi, terjemahan tersimpan dan Undo. Pastikan hash ketiga, varian ganda, backup rusak, perubahan CDN atau registry dan konflik receipt menahan pemulihan.
2. Simulasikan interupsi di tengah reservasi, sebelum push, setelah remote menerima publikasi dan selama penyimpanan receipt API. Periksa satu tugas multi-episode dengan balasan yang sudah masuk, receipt hilang dari versi lama, status partial, pengulangan Collect, dan ketiadaan push kedua. Cocokkan ASSIGNMENT.json, WORKER_RULES.md dan semua paket.
3. Uji board berubah, dua prefix, paket hilang atau berubah, ref pekerja tanpa tugas, kegagalan jaringan dan data terpotong. Status ambigu harus mempertahankan reservasi. Verifikasi Stop, balasan terlambat, Agent, ZIP dan Hybrid.

## Remaining Chores

Belum ada pemeriksaan sintaks, tes atau lint pada perubahan ini. Jalankan regresi terfokus dan Tier 2, lanjutkan verifikasi bundle nyata dan playback yang masih terbuka, lalu selesaikan lint, dokumentasi, versi, indeks simbol beserta mode --check dan delivery sesuai hasil QA. Source belum di-commit atau di-push. Untuk rollback kode, pisahkan perubahan pemulihan dari implementasi lokal sebelumnya dan pertahankan jurnal serta backup.
