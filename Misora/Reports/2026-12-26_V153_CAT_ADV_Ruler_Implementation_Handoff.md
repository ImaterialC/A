# Misora Editor v1.5.3 candidate | Step 1 handoff | 26 Desember 2026

**Siap diuji, belum siap merge.** Perubahan ada di working tree lokal `D:\Misora-Editor`, branch `feat/v153-cat-adv-ruler`, basis [main v1.5.2](https://github.com/ImaterialC/Misora-Editor/commit/13038ba3ebdb009d03dd098677d65d59857742c8). Belum ada staging, commit atau push source. Clone baru belum memuat perubahan ini. File lokal `misora_artificial_boxes.json` sudah ada sebelum pekerjaan dan harus dipertahankan.

Mengikuti [revisi CAT dan ruler](https://github.com/ImaterialC/A/blob/38afb439622af3dcfb5d5aa2fc35f35bf24c6df4/Misora/Plans/2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md) Step 1 serta [fondasi dan kriteria penerimaan](https://github.com/ImaterialC/A/blob/66c7ebb1631c610dddc25c7049a3ad8c7e4bc847/Misora/Plans/2026-12-26_V153_Ruler_Formula_And_ADV_Command_Foundation_Final_Plan.md). Step 2 untuk edit command bersama, opsi Settings/JSON dan guard save XUAT, serta Step 3 untuk override lokal “This box only” tetap pengiriman terpisah. Belum ada izin edit native atau penulisan command baru dari inspector.

| File kerja | Perubahan untuk diperiksa |
| --- | --- |
| `core/adv_commands.py` (baru), `core/__init__.py` | `resolve_document_adv_state`, proyeksi per UID dan PRINT, asal nilai dan rentang pengaruh, nama resmi untuk Raw read-only. |
| `core/ruler_tiers.py`, `ui/dialogue_ruler.py` (baru) | `evaluate_dialogue_resize` dan `draw_calibrated_ruler`, tujuh langkah Normal, tekanan horizontal dan vertikal independen, API legacy tetap tersedia. |
| `ui/adv_inspector.py` (baru), `ui/mixins/panels.py`, `ui/dual_view.py` | `AdvInspector`, Details terkunci, akses keyboard dan menu, layout adaptif dan penyelarasan header. |
| `misora.py`, `ui/dialogs/common.py`, `__init__.py` | `_current_adv_state`, `_measure_clean_dialogue`, `_apply_overflow_highlights`, indikator dan menu Size, keterangan wrap, versi kandidat 1.5.3. |

Satu pemeriksaan sintaks di Windows PowerShell dengan CPython 3.12.10 x64 berhasil, exit 0 untuk 10 file. Kompilasi di memori tidak menjalankan import. Seluruh tes, Tk, validasi fixture, lint, dokumentasi source, N-4 dan CI masih **UNVERIFIED**.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "import pathlib, sys; print(sys.version); files=sys.argv[1:]; [compile(pathlib.Path(f).read_bytes(), f, 'exec') for f in files]; print(len(files), 'files compiled in memory')" __init__.py core/__init__.py core/adv_commands.py core/ruler_tiers.py misora.py ui/adv_inspector.py ui/dialogue_ruler.py ui/dialogs/common.py ui/dual_view.py ui/mixins/panels.py
```

## Prompt agen testing dan chores

Salin blok ini ke agen yang memiliki akses ke working tree lokal di atas.

```text
[ALLOW_FULL]
Tuntaskan testing dan chores Misora Editor v1.5.3 Step 1 sampai commit, merge, push dan pembersihan jika semua syarat terpenuhi. Baca AGENTS.md, PROJECT_STATE.md dan docs/ai/CONTEXT_ROUTER.md. Ikuti rute dokumen proyek. Baca https://github.com/ImaterialC/A/blob/main/Misora/Reports/2026-12-26_V153_CAT_ADV_Ruler_Implementation_Handoff.md beserta kedua tautan rencana, terutama cek Step 1 dan §5 fondasi. Jangan menambahkan Step 2/3, membuat tag atau merilis build.

1. Kerjakan di D:\Misora-Editor pada feat/v153-cat-adv-ruler dengan basis 13038ba3ebdb009d03dd098677d65d59857742c8. Pastikan ada tujuh file berubah dan tiga file Python baru sesuai tabel. Catat status awal, HEAD, upstream, hash data lokal dan bytecode yang sudah ada. Fetch dan periksa origin/main. Jika basis versi berubah, perubahan hilang atau bertabrakan, hentikan integrasi dan laporkan. Pertahankan misora_artificial_boxes.json, konfigurasi, backup, data pengguna dan pekerjaan lain. Gunakan salinan fixture dan lingkungan sementara untuk tes yang menulis. Jangan menjalankan git clean, reset --hard atau staging massal.

2. Audit diff termasuk file baru. Tambah regresi terarah dalam suite terdaftar, mulai dari tests/test_pa01_layout_helpers.py dan tests/test_stab_w1_05_ast_voice_span.py serta suite ribbon dan live Tk yang relevan. Jaga kontrak discovery 43 suite, urutan mixin, Rule 22, BOM dan API legacy. Investigasi setiap kegagalan. Koreksi cacat Step 1 dalam lingkup dan ulangi pemeriksaan terdampak. Jangan melemahkan assertion, mengubah baseline diam-diam atau menghitung skip sebagai lulus.

3. Periksa seluruh 129 label, UID berbeda untuk ID tampilan berulang, record nonaktif, cabang dan continuation. Uji tanpa 36, Script 23, Inherited 38, Invalid, Mixed dan Unknown. Pastikan Default (~23) terbaca abu-abu dan tidak menulis 23. Periksa 36/85 dengan rentang pengaruh berbeda. Raw read-only boleh berlabel, Raw edit harus murni. Bandingkan AST, dirty state, undo, ekspor, XUAT dan serialisasi sebelum/sesudah inspeksi. Cek round trip v2 dan bundle scratch, Raw Apply dengan jumlah box tetap, undo/redo, reload dan pergantian dokumen. Pastikan ketikan biasa dapat memakai cache dan perubahan struktur membatalkannya. Inspector tetap terkunci walaupun JSON berisi adv_command_editing=true.

4. Cocokkan fixture kalibrasi dengan kedua rencana. Periksa batas 57/60/67/72/96/115/144 digit pada tepat dan ±1 piksel, 1–7 baris, ukuran tidak valid, dan 145×3 di luar rentang. Jangan tampilkan cap atau Q pasti untuk 36≠23, jendela non-Normal, 123 termasuk 0, flow ambigu, Mixed atau tag ukuran inline. Pastikan wrap 54, toleransi 59 dan preview legacy tetap berjalan. Uji transisi 3→4→5→3 baris, baris pertama 60d, keempat 65d lalu kosong. Periksa amber [57,60), merah mulai offset 60, garis bawah vertikal independen, gutter kosong, redraw 96→115→144, clipping, prioritas seleksi/search, NGUI, ruby, placeholder dan non-BMP.

5. Uji langsung Tk Windows pada 768p, DPI 125%, panel sempit, empat tema dan Dual View. Satu klik fokus, klik ganda pada Size/Window, Enter/Space dan menu ADV membuka Details yang sesuai tanpa prompt. Periksa Escape, fokus balik, scroll tanpa edit, kontras dan alignment saat Details berubah tinggi. Uji ruler dan nomor baris secara terpisah, Preview bolak-balik, Box 0, Quick Edit, All Script dan XUAT. Uji Size native, batal tanpa kehilangan seleksi, Inline size (Legacy), Close size tag, Undo, locked box dan isolasi prompt AI. Catat apa yang benar-benar terlihat dan setiap fixture atau kondisi yang tidak tersedia.

6. Jalankan lint/format sesuai aturan repo hanya pada lingkup terkait. Perbarui dokumentasi kanonis, termasuk amendemen DEC-08 yang sempit untuk clean Dialogue, spesifikasi, status, milestone, changelog dan manual QA sesuai bukti. Jangan menaikkan versi dua kali. Sebelum commit, jalankan gate lokal A, B, D dan E sesuai .github/workflows/ci-headless.yml di Python 3.12 pada salinan bersih dari kandidat lengkap tanpa cache impor lama. Gunakan checkout sementara untuk langkah yang berpotensi menghapus bytecode. Step C memerlukan commit source dan dijalankan pada langkah berikutnya. Catat perintah, versi, hitungan pass/fail/error/skip dan blocker. Jika ada gate wajib gagal, tidak dijalankan atau bukti belum cukup, hentikan pengiriman dan simpan bukti.

7. Setelah pemeriksaan awal hijau, review dan stage hanya jalur terkait, periksa diff staged, commit source, tes dan docs di branch fitur. Buat commit N-4 tersendiri setelah commit source dengan menjalankan
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
Periksa diff indeks dan commit hanya indeks. Jalankan ulang seluruh gate lokal A–E pada checkout bersih SHA final, termasuk C secara ketat. Jika lulus, push branch fitur tanpa force. Push branch fitur saja tidak memicu CI. Gunakan workflow_dispatch pada branch fitur atau CI PR ke main. Periksa job Windows dan Ubuntu Python 3.12 pada SHA kandidat dan pastikan C benar-benar lulus meski workflow PR mengizinkan warning. Tunggu hasilnya. Jika semua lulus, fetch ulang, verifikasi main belum bergeser, merge ke main sesuai aturan repo dan push main tanpa force. Jika proteksi branch mensyaratkan PR, ikuti jalur tersebut dan hormati review wajib. Jangan abaikan konflik, cek tertunda atau penolakan remote. Pastikan SHA main remote sesuai hasil integrasi dan CI final hijau.

8. Hanya setelah integrasi terverifikasi, bersihkan artefak dan worktree sementara milik tugas ini serta branch fitur lokal/remote yang terbukti sudah terintegrasi dan tidak dipakai lagi. Jangan hapus bukti, fixture, bytecode lama atau file pengguna. Bandingkan status dan hash awal/akhir. Publikasikan satu laporan hasil di ImaterialC/A/Misora/Reports, commit dan push hanya laporan itu. Berikan URL, SHA source/N-4/main, hasil gate lokal dan CI, status cleanup dan sisa risiko. Bila terblokir, laporkan titik berhenti dan pertahankan branch serta bukti. Untuk rollback setelah merge, gunakan revert khusus perubahan terintegrasi sesuai metode merge. Tidak ada migrasi story atau pengaturan dari Step 1.
```
