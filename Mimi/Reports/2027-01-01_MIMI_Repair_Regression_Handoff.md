# Mimi · Perbaikan sebelum pengujian ulang

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: Pada `src/mimi/workpack/materialize.py`, tiga pemanggilan yang tersisa kini memakai `is_reserved`. Kamus `reserved` tetap menyimpan istilah. Pada `src/mimi/xuat/exporter.py`, `_human_revisions` mengizinkan revisi manusia untuk literal dengan satu pemilik, sumber sama, nilai lama tercatat, nilai baru sesuai rencana dan hash file masih cocok.
- Test Focus: Log suite awal mencatat 24 TypeError dan satu penolakan ekspor. Dua kegagalan pada putaran terarah sebelumnya termasuk dalam masalah pemanggilan kamus. Ulangi materialisasi nama, penyelarasan glosarium dan `test_crash_resumable_full_undo_and_recover`. Periksa juga penolakan edit lokal, perubahan sumber, penghapusan dan pemilik ambigu.
- Remaining Chores: Belum ada pengujian ulang setelah perbaikan ini. Lanjutkan pemeriksaan dalam [serah terima awal](2027-01-01_MIMI_ConstText_Repair_Implementation_Handoff.md). Perubahan kode masih lokal.
