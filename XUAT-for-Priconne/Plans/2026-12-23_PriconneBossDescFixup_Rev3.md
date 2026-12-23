# PriconneBossDescFixup.dll — rancangan Rev 3

Pemain tetap mendapat terjemahan saat beberapa berkas memuat kunci yang sama. Penguji cukup menyalin satu DLL untuk mengamati satu boss dan menilai urutan pemanggilan sebelum mengaktifkan penggantian hook.

## Ruang lingkup

- Pertahankan target BepInEx 6 IL2CPP dan .NET 6 serta empat hook monster yang ditemukan dalam [audit Rev 2](./2026-12-23_PriconneBossDescFixup_Implementation_Plan_Rev2.md). Fitur lain milik Dakari tetap aktif.
- Gunakan cache XUAT bila memungkinkan. Hindari parser kedua, pengelolaan reload terpisah dan karantina duplikat. Periksa apakah cache dapat menunjukkan sumber yang dipakai dan diabaikan.
- Lakukan satu pemeriksaan saat startup. Jika identitas atau keempat target tidak cocok, catat CONFLICT dan biarkan hook lama aktif. Pemulihan dilakukan dengan menutup game, menghapus plugin baru dan memulai ulang.
- Gabungkan Observe dan mode aktif dalam satu build. Untuk pemeriksaan awal, gunakan satu profil dengan plugin lama dan satu boss. Targetkan sekitar sepuluh baris log yang memperlihatkan batas plate sebelum penggabungan, posisi 【物理】, SetText dan callback XUAT.
- Pertahankan teks Jepang untuk Alt+T. Periksa tampilan dan scroll dalam mode aktif sebelum merilis paket tanpa MobsRegex.txt dan ShadowRegex.txt. Satu observasi hanya membuktikan kasus yang dibuka.

## Pertanyaan terbuka

- Jika cache memilih terjemahan lain, apakah plugin harus mengikuti XUAT atau selalu mendahulukan Enemies.txt? Audit Rev 2 menemukan 17 kunci bersama dengan nilai berbeda. Jumlah ini tidak menunjukkan jumlah boss.
- Apakah TryGetTranslation dengan allowRegex=false dan allowToken=false menyediakan hasil dan informasi sumber yang cukup pada versi distribusi? Periksa juga cara menangani duplikat dalam satu berkas dan perubahan setelah reload.
