# Mimi · Serah terima ConstText, teks dinamis dan koreksi retroaktif

1 Januari 2027 · [Rencana](../Plans/2027-01-01_MIMI_ConstText_Dynamic_Text_Retroactive_Correction_Plan.md) · Basis lokal Leave-it-to-Mimi `13d47b77`. Perubahan sumber masih di working tree. Hanya laporan ini yang dipublikasikan.

[HANDOFF: READY FOR TESTING & CHORES]

- Changes: 17 file di `src/mimi/`. Paket baru `repair/` berisi `__init__.py`, `sources.py` (snapshot ConstText melalui Kyouka dan observasi dinamis), `corpus.py` (TXT, ZIP, cache, alias dan regex), `inventory.py` (kepemilikan, riwayat, Skill dan validasi), `review.py` (audit, antrean, keputusan dan resume), `apply.py`, `journal.py` dan `service.py` (preview, perbandingan lookup, transaksi, pemulihan dan penguncian). `cli.py` dan `ops/auto_flow.py` membuka alur operator. `db/store.py`, `extract/extractor.py`, `extract/global_masterdb.py`, `ops/rescue.py`, `workpack/materialize.py`, `xuat/exporter.py` dan `xuat/archiver.py` menangani perlindungan manual, riwayat kunci, keluaran terpisah dan undo.
- Test Focus: mulai pada salinan terisolasi. Periksa 12 nama bab dengan dan tanpa 《R》 serta dua pesan pertukaran yang sudah diterjemahkan. Uji sumber hilang, ID ganda, perubahan nama, edit manual sebelum dan sesudah preview, kepemilikan ambigu, alias, ZIP, cache, scope, konflik r:/sr:, placeholder, Skill, ekspor biasa setelah repair dan orphan. Bandingkan hash serta nilai efektif manual. Uji penolakan kandidat, satu koreksi yang sah, replay, interupsi di batas transaksi, recovery, undo dan dua audit berturut-turut sebelum memperluas ke seluruh salinan.
- Remaining Chores: satu kali pemeriksaan sintaks `ast.parse` berhasil pada 17 file. Semua pengujian, pemeriksaan impor, lint, dokumentasi operator, verifikasi runtime, pengukuran korpus dan pengiriman kode sumber belum dilakukan. Tidak ada migrasi, audit aktif, pengiriman worker, apply atau perubahan terjemahan dalam sesi ini.

## Batas implementasi yang perlu dinilai

Alur eksplisit dimulai dari `audit --full`, lalu `repair plan`, `repair review`, `repair preview` dan `repair apply` per gelombang. Ada `repair resume` dan jalur undo/recovery. Tinjauan bahasa dapat memakai paket lokal. Entri dengan asal meragukan dibatasi untuk tinjauan. Riwayat ejaan lama mulai dicatat saat ekstraksi berikutnya. Ejaan yang sudah hilang sebelum itu belum tentu dapat direkonstruksi.

Teks dinamis dibatasi pada bentuk yang teramati dan pola angka yang dikenali. Template lain memerlukan tinjauan. `--previous` melacak selisih ID ConstText. Pemeriksaan .NET terarah pada pilot dan kandidat terkait. Inventaris statis belum membuktikan cakupan bahasa atau perilaku game. Keamanan data manual dan pemulihan masih perlu dibuktikan melalui pengujian.
