# [HANDOFF: READY FOR TESTING & CHORES]

Misora Story CLI v2 · 2026-12-22 · `feat/story-cli-v2-overhaul` dari `15bfa9f9d6daf3f3e483614e428ed67b67b279af`. Perubahan sumber masih lokal, tanpa commit atau PR.

## Changes

- `story.bat` dan `core/story_workflow.py` mengelola inventaris CDN, pengecualian ID yang sudah terpasang secara rekursif, antrean, pemilihan ID, resume, hapus antrean atau hasil lokal, apply dan undo. Legacy_Global hanya untuk deteksi ID. Default proyek baru mengambil semua ID baru yang memenuhi syarat. Contoh pilihan manual `story.bat new --ids 7023000 --via agent`.
- Agent menerima `PROMPT.txt` dan job portabel. Pengguna membuka job dengan agent pilihannya. Setelah itu prompt mengarahkan loop `py -3.12 worker.py batch` dan `py -3.12 worker.py step _out.json` hingga DONE, lalu `story.bat apply --run <run_id>` dari Misora. CLI tidak meluncurkan model sendiri. ZIP dan Web memakai paket yang sama dengan koleksi dan audit lokal.
- `core/story_packet.py` menyusun overview arc, Box 0, kotak dan segmen asli tanpa masking. Pencarian profil memakai bukti speaker asli termasuk kombinasi dan tanda tanya. Nama tampilan diterjemahkan hanya bila seluruh komponennya jelas. Penyebab historis hilangnya profil Kururu belum dibuktikan ulang dengan ekspor lama.
- `core/story_worker.py` menjalankan pemeriksaan struktur, token, tag, baris, teks sisa dan glossary di step. Perbaikan deterministik terbatas, satu kesempatan koreksi slot lalu hold agar episode lain bisa lanjut.
- `core/story_apply.py` mengaudit ulang hasil dan binding, membangun bundle sementara, membuka ulang untuk DEF-01, lalu menerbitkan tanpa menimpa melalui rename Windows atau hard link POSIX. Undo memakai jurnal per run dan hash. Word wrap default off untuk mempertahankan newline native.
- `ui/dialogs/story_workflow.py` dihapus bersama wiring di `ui/mixins/chrome.py` dan `misora.py`. Preferensi editor mempertahankan tipe dan kunci CLI. Versi 1.4.15.38, glossary plugin, GLOSS-01/02 dan story_batch tetap utuh.

## Test Focus

Audit `avoid` untuk `enforce="error"` mengikuti konteks sumber per slot. Nama baku diperiksa untuk kecocokan yang jelas termasuk istilah wajib prompt_only. Pemeriksaan menghindari pemaksaan nama pada rujukan diri dan kasus ambigu. Di luar judul dan subjudul, pronomina dapat membebaskan pemeriksaan, dengan pengecualian untuk ejaan yang sangat mirip nama panjang. Pronomina yang merujuk orang lain bisa menyembunyikan kesalahan. Parafrasa sah juga bisa tertahan. Tinjau sampel positif dan negatif sebelum memperketat aturan. Kepatuhan persona tetap perlu dibaca dalam konteks.

## Remaining Verification

- [ ] Pertama, ekstrak `1419001` dan sampel `7023000.unity3d` dengan program sebenarnya di root sementara. Pertahankan proteksi Manual di instalasi asli. Periksa Kururu, panggilan Hero-san, Mimi/Iroha, Box 0, urutan segmen dan kebocoran path.
- [ ] Jalankan batch, step, retry, resume dan apply/undo di sandbox. Simulasikan 19 lolos dari 20, satu hold, hasil rusak, perubahan hash sebelum undo, dan interupsi saat publish.
- [ ] Uji benturan tujuan Windows dan Ubuntu, proteksi Manual/Legacy_Global, audit ulang setelah perubahan sumber, placeholder, NGUI, ruby, vo_, lip, wait, chara dan DEF-01.
- [ ] Uji inventaris awal serta delta berikutnya, pilihan ID, simpan ulang prefs false, wrap opsional dengan Pillow dan font, ZIP round trip, Web checkout dan koleksi MCP. Periksa dialog, nama, suara karakter dan pemenggalan baris di game.

## Remaining Chores

Windows, `py -3.12 -B -W error::SyntaxWarning -` sekali dengan `compile()` dan utf-8-sig di memori. Enam file Python berhasil, nol gagal. Tidak ada suite, lint, regenerasi N-4, uji runtime atau game yang dijalankan.

Migrasikan `tests/test_story_workflow_headless_contract.py` yang masih merujuk API dan dialog lama. Lanjutkan pengujian, lint, dokumentasi dan regenerasi serta check indeks N-4. Bila memisahkan commit, dahulukan penghapusan GUI beserta wiring sebelum penggantian API CLI. Untuk rollback sumber simpan pekerjaan lokal dahulu lalu batalkan hanya delapan path di atas. Gunakan undo per run untuk instalasi yang hash-nya masih cocok.


## Test Update

- `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_batch_headless_contract tests.test_glossary_v3_dynamic_prompt_contract` — 16 tests passed.
- `py -3.12 -B -m unittest tests.test_story_workflow_headless_contract -v` — failed at import because it imports retired `_build_prompt_zip`. This is a stale test contract, and it did not exercise CLI v2.
- Migrate that suite before CI. CLI v2 runtime and game verification remain outstanding.
