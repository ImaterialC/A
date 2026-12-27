# v1.5.5 CAT ADV Step 3 — Serah terima implementasi

27 Desember 2026 · [Rencana final @269e3a0](https://github.com/ImaterialC/A/blob/269e3a04b1ec36fc2023fd7da8d92889d785ceeb/Misora/Plans/2026-12-27_V155_CAT_ADV_Step3_Local_Override_Final_Plan.md) · [Basis main @3f556802](https://github.com/ImaterialC/Misora-Editor/commit/3f5568020fb9c7e9c3c7a9e08420068933e6920a)

**Source masih lokal dan belum di-commit** di `D:\Misora-Editor-v155-cat-adv`, branch `feat/v155-cat-adv-local-override`. Worktree terpisah menjaga pekerjaan lama di `D:\Misora-Editor`. Belum ada PR atau push source.

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: `__init__.py` menetapkan 1.5.5. `core/adv_edits.py` menambahkan `assess_adv_scopes`, `plan_local_adv_override`, simulasi, `replay_local_override_matches`, nilai tersimpan dan perluasan `command_only`. `core/undo_journal.py` menambah `native_adv_override` dan validasi. `misora.py` menghubungkan `_commit_adv_change`, Apply, replay dan checkpoint. `ui/adv_inspector.py` menangani scope, persetujuan dan penanda efektif.
- Test Focus: preservasi semua box dan VO, PA-04, riwayat atomik, Save/Inject/XUAT dan UI dua scope.
- Remaining Chores: tes dan fixture, live Tk, lint sesuai workflow, docs, N-4, CI dan pengiriman. Live game dikecualikan.

## Pemeriksaan implementasi

Windows x64, CPython 3.12.10. Satu pemeriksaan sintaks dalam memori selesai dengan exit 0 untuk 5/5 file.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; import sys; print(sys.version); files = ('__init__.py', 'core/adv_edits.py', 'core/undo_journal.py', 'misora.py', 'ui/adv_inspector.py'); [compile(Path(f).read_bytes(), f, 'exec') for f in files]; print('Compiled', len(files), 'files in memory')"
```

Tidak ada kegagalan sintaks. Satu pencarian teks dengan wildcard path Windows menghasilkan OS error 123 dan berhasil dibaca kembali dengan filter glob. Sesuai batas implementasi, belum ada tes yang ditulis atau dijalankan, lint, pengukuran UI, verifikasi bundle, regenerasi indeks atau CI. Seluruh hasil perilaku masih **UNVERIFIED**.

## Prompt untuk agent tester

Salin instruksi berikut ke sesi tester di mesin yang sama.

> Ambil alih v1.5.5 CAT ADV Step 3 untuk testing, chores dan pengiriman. Bekerja di `D:\Misora-Editor-v155-cat-adv` pada `feat/v155-cat-adv-local-override`. Konfirmasi HEAD awal `3f5568020fb9c7e9c3c7a9e08420068933e6920a`, kelima modifikasi lokal di atas dan drift origin. Jangan checkout ulang atau menimpa implementasi. Ikuti AGENTS.md, router dan [rencana final §1–5](https://github.com/ImaterialC/A/blob/269e3a04b1ec36fc2023fd7da8d92889d785ceeb/Misora/Plans/2026-12-27_V155_CAT_ADV_Step3_Local_Override_Final_Plan.md). D1–D10 tetap. Jangan jalankan live game.
>
> 1. Tambahkan cakupan di empat suite yang sudah ada. Pertahankan 43 suite hosted dan kontrak Step 2. Di `test_stab_w1_05_ast_voice_span.py`, uji 36/85, Default 23/1, restore token asli termasuk 050 dan 101, reset/EOF, VO, PRINT ganda, 41/10, cabang, shadowing, malformed, UID dan round-trip biner/v2. Pastikan semua box lain tetap setara. Uji klasifikasi penambahan, penghapusan dan perubahan campuran.
> 2. Di `test_bugfix_w1b_replace_undo_save_kernel.py`, lengkapi fixture host. Uji preview stabil, proposal kedaluwarsa, consent salah, penggantian dedicated, tuple lama, +1/+2, UID dan teks lain, tombstone, lifetime, manipulasi delta, serta kegagalan rebuild, publikasi dan checkpoint saat Apply/Undo/Redo. Periksa kedua stack termasuk limit dan redo, revisi, dirty, ketiga baseline, Save aktif/inaktif, Inject, kegagalan tulis dan XUAT tertunda.
> 3. Di `test_pa04_headless_contract.py`, tolak target/tetangga continuation. Verifikasi pergeseran +1/+2, tap awal/akhir, SHA output, registry, reopen, pemulihan link dan delete serta kontrol negatif. Jalankan tiga modul headless dengan `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_stab_w1_05_ast_voice_span tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_pa04_headless_contract`. Ulangi delapan kasus JP 7023000, 9000003 dan 4015001 sesuai tabel rencana pada salinan sekali pakai. Cocokkan hash asli sebelum/sesudah dan lakukan Save/reopen bundle aktual.
> 4. Jalankan `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v154_adv_live_tk` terpisah di Windows. Perbarui skenario lama untuk memilih `shared_radio` secara eksplisit sebelum consent. Nilai saat ini tetap ditampilkan dan dikecualikan dari pilihan baru. Uji Local awal, alasan scope nonaktif, lock, keyboard, reset consent, dedicated, Default, badge target dan tetangga sepanjang Save/Undo/Redo. Ukur Dual View sempit 125% dan 768p, Dark/Light, spacer setelah idle, clipping dan kontras ≥4.5:1. Catat DPI dan dimensi aktual.
> 5. Selesaikan DEC-08, Technical Spec, PROJECT_STATE, MILESTONES, CHANGELOG dan MANUAL_QA sesuai §5. Jangan naikkan versi lagi. Jalankan `py -3.12 -B tools/generate_symbol_index.py` lalu mode `--check`. Ikuti ci-headless A–E pada salinan bersih kandidat, inventaris bytecode nol sebelum/sesudah dan periksa Rule 22 dalam proses baru. Jangan lemahkan assertion atau ubah cakupan CI.
> 6. Pengguna mengizinkan commit dan push branch setelah semua pemeriksaan lokal wajib hijau. Buat PR dan verifikasi CI hosted pada SHA yang sama. Merge dan push hasil sesuai alur repo hanya setelah semua gate wajib hijau. Verifikasi main, lalu bersihkan hanya branch, worktree dan artefak sementara milik tugas yang sudah aman. Lindungi pekerjaan lain dan input asli. Jangan merge atau bersihkan jika ada kegagalan, bukti wajib belum tersedia atau CI tertunda.
> 7. Laporkan **semua kegagalan**, termasuk yang kemudian diperbaiki, perintah, lingkungan, bukti, jumlah pass/skip/fail/error, item UNVERIFIED, SHA lokal/remote, PR, CI dan status cleanup. Publikasikan laporan hasil ke ImaterialC/A dan kembalikan URL. Untuk rollback, matikan opsi native, gunakan Undo selama sesi atau pulihkan backup beserta registry untuk data tersimpan. Revert pengiriman kode bila perlu. Jangan menebak pasangan setter setelah reopen.
