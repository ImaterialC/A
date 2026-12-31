# Eris Android v330 · Nunito dan ukuran label NGUI

[HANDOFF: READY FOR TESTING & CHORES]

Branch lokal `feat/android-nunito-ngui-resize` dari `6245e351914fe7f704c88c6a285046e083d0fcfe`. Perubahan source belum di-commit. Input PriconneRe-TL `89d714c`. Dasar keputusan ada di [audit v330](https://github.com/ImaterialC/A/blob/9f55164/Eris/Reports/2026-12-31_Android-v330-Font-Override-and-Resize.md).

## Changes

- `compiler/eris_compiler/builders/{nunito,assets,ui_and_const}.py` membatasi konversi ke dua SHA-256 sumber Nunito Unity 6000. `convert_nunito` memeriksa struktur dan hash TTF sebelum dan sesudah penulisan target 13 LZ4, menyamakan nama bundle, membuang fallback dan dependensi CAB serta memperbaiki preload. `build_fonts` mendaftarkan hash akhir dalam `android_fonts.sha256`. `build_text_settings` merujuk font terdaftar untuk default dan aturan ExtraBold, serta mengisi dua state Shop yang hilang hanya bila tiga variasi lain sama.
- `runtime/src/unity/font_manager.{cpp,h}` memuat `fonts/glyph-v1/` lewat pemanggilan managed dengan pengecekan signature. Loader lama hanya memindai anak langsung `fonts/` sehingga teks tetap tersedia tanpa membuka dua bundle baru. Versi runtime tetap. `CoversRenderedText` memeriksa seluruh teks setelah markup. Kedua cmap yang dibaca memiliki 924 titik kode yang sama. Nunito mensyaratkan keanggotaan di cmap dan keberhasilan `HasCharacter`. Perubahan TTF memerlukan audit ulang hash dan tabel cakupan.
- `runtime/src/hooks/{ui_hook,monster_probe}.cpp` memulihkan binding stok untuk label yang gagal pemeriksaan, menyegarkan path dan menangani perubahan layout melalui `MarkAsChanged` setelah mutex dilepas, termasuk setter identik. Monster Details memilih font sebelum pengukuran dan mempertahankan ClampContent. `runtime/src/data/{text_settings,translation_store}.{cpp,h}` melacak key dan menerapkan `FitTranslatedLabel` secara selektif. Spacing −1 khusus tab. Aturan overflow eksplisit tetap menang. Tanpa suffix global atau penyamaan PartsShopTab03 dengan 04.

## Test Focus

- Gunakan satu build privat baru di MuMu #0 dengan pack hasil kompilasi baru. Periksa `[Font]` untuk Bold dan ExtraBold, shader, material, boot dingin, reload, sakelar font, serta klien lama yang harus mengabaikan subfolder. Uji Vulkan dan GLES sebelum rilis.
- Set `log_level` ke `"debug"`. Di `eris.log` cari `[Layout]`, maksimum 64 entri unik per kelompok layar per proses tanpa isi label. `key=global` berarti hanya aturan global cocok. Bandingkan `source`, `requested`, `entry`, `pre` dan `post` di sekitar ProcessText, `final` sesudah koreksi, font, overflow, spacingX dan width. `mFinalFontSize=-1` berarti field Int32 tidak tersedia. Angka mentah perlu dicocokkan dengan gambar layar.
- Characters harus menampilkan Fire, Water, Wind, Light, Dark dengan batas 16/14/16/16/16 dan All tetap utuh. Shop perlu diuji pada Normal/Active, WidgetOff, reparent dan buka ulang, termasuk ukuran 10/11/13. Periksa Demon/Snow untuk Episode N, delapan judul, dan clipping parent. Kartu yang sudah shrink tetap menggunakan layout asli.
- Uji EN → JP → EN, teks campuran, glif tak tersedia, `►`, serta wrapping dan tinggi baris Monster Details. Pastikan setter identik memperbarui geometri tanpa rekursi, dan label stok memulihkan font, material dan layout.

## Remaining Chores

Satu pemeriksaan sintaks AST Python lulus pada empat file. Sesuai AGENTS.md tahap implementasi, pengujian `compiler/tests/test_unityfs_and_assets.py` (gunakan `PRICONNE_TL_ROOT` untuk fixture asli), `runtime/tests/test_monster_detail.cpp`, suite regresi, lint, kompilasi C++/APK, pengujian perangkat, dokumentasi dan pengiriman source masih tertunda. Path dan hasil visual aktual v330 belum terverifikasi. `Archive/` dan `Apk/` tidak diubah. Tahan `pack-en-latest` hingga kedua font dan ketiga layar lolos uji perangkat.
