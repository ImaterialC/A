# Perombakan Story CLI v2 Misora

Pemilik membuka `story.bat`, memilih cerita, lalu memberi Agent satu tugas untuk seluruh proyek. Agent menerjemahkan satu episode utuh per giliran sampai selesai. Misora mengurus antrean, pemeriksaan, kompilasi, dan pemasangan otomatis ketika hasil bersih.

## Ruang lingkup

- **Temukan cerita saat CLI dibuka.** Pakai konfigurasi lokal yang diabaikan Git dan deteksi jalur otomatis. Cocokkan ID CDN dengan berkas di `RedirectedResources/` secara rekursif, termasuk `Legacy_Global/`, `Manual/**` dan `Auto/Misora/`, tanpa bergantung pada `!!Index.md` atau `.gitignore`. Kelompokkan per arc dengan `ID[:4]`. Bedakan berkas terpasang, antrean aktif, hasil siap dipasang, dan kandidat yang belum diterjemahkan.
- **Sediakan empat tindakan.** Buat proyek, lanjutkan dari checkpoint, hapus antrean atau terjemahan, dan pasang hasil. Saat membuat atau melanjutkan, pilih Agent sebagai jalur utama, Web AI lewat MCP GitHub dan checkout lokal, atau ZIP pulang pergi. Ketiganya memakai paket yang sama tanpa jalur lokal.
- **Pertahankan konteks cerita.** Ambil data dari `bundle_io` dan `story_ast`. Berikan ikhtisar arc berurutan yang hanya bisa dibaca. Setiap paket memuat `meta` Box 0 (judul, subjudul, ringkasan) dan `boxes` berupa `[idx, speaker_jp, text_jp]`. Pertahankan nama asli. Singkirkan masking `[[G_...]]`, Sparse CSIF dan metadata teknis dari masukan penerjemah.
- **Sertakan persona yang relevan.** Pilih `character_voices` lengkap, `cast` aktif, istilah, panggilan dan guild yang cocok dari glossary v3. Pisahkan label gabungan dan tangani akhiran `？` hanya saat mencari identitas. Telusuri kasus Kururu Natal episode 1 sampai ke keluaran prompt. Pastikan persona benar-benar sampai ke Agent tanpa mengirim seluruh kamus.
- **Otomatiskan pekerjaan.** Isolasi setiap run dengan `PROMPT.txt` berisi `MODE: TRANSLATION ONLY`, `worker.py` mandiri berbasis pustaka standar, `ASSIGNMENT.json`, `packets/` dan `results/`. `batch` mengeluarkan JSONL ringkas. `step _out.json` membaca `batch`, `meta`, `t` dan `hold` opsional, memeriksa berkas asing, memperbaiki spasi dan tanda baca yang aman, lalu mengaudit hasil. Simpan checkpoint secara atomik dan langsung berikan episode berikutnya.
- **Periksa ulang sebelum pemasangan.** Verifikasi identitas sumber dan hasil, kelengkapan slot, placeholder, tag NGUI dan ruby, larangan glossary tingkat error, sisa JP, isian palsu, catatan penerjemah, teks tak berubah dan banyak baris berbeda yang runtuh menjadi satu terjemahan. Nilai kesesuaian persona secara terpisah dari kelulusan pemeriksaan otomatis.
- **Lindungi hasil dan sumber.** Pada akhir tugas Agent yang bersih, jalankan `story.bat apply --run <run_id>`. Pertahankan segmen dan perintah permainan saat mengisi `StoryDocument`. Bangun ulang di salinan sementara, buka kembali untuk memeriksa DEF-01, lalu pasang secara atomik hanya ke `Auto/Misora/storydata_<ID>.unity3d` tanpa menimpa berkas. Sediakan `undo` per run. Lindungi semua hasil manual dan global.
- **Pensiunkan dialog Story Translation.** Hapus `ui/dialogs/story_workflow.py` dan sambungan khususnya di `chrome.py` serta `misora.py`. Jaga kontrak editor, Copy/Paste GLOSS-01/02 dan `core/story_batch/` kecuali ada bukti bagian tertentu tak terpakai. GUI baru menunggu bukti kualitas CLI di dalam game.

## Pertanyaan terbuka

1. Pada pemindaian pertama, berapa banyak cerita yang masuk satu proyek secara default? [Verifikasi Option B](../Reports/2026-12-22_OPTION_B_CLI_Subfolder_Verification_Report.md) pernah mencatat 7.163 episode belum diterjemahkan. Usul awalnya tampilkan semua kandidat, pilih satu arc per proyek, lalu tandai ID yang baru muncul sejak pemindaian sebelumnya.
2. Jika satu episode berstatus `hold`, apakah Agent melanjutkan episode lain? Tentukan kapan hasil boleh dipasang dan batas tindakan hapus terhadap hasil yang sudah terpasang.
3. Apakah nama pembicara dalam bundle tetap JP atau dilokalkan? Apakah pembungkusan baris otomatis sudah cukup andal untuk diaktifkan saat pemasangan?

## Acuan

Target [Misora main @ 15bfa9f](https://github.com/ImaterialC/Misora-Editor/tree/15bfa9f9d6daf3f3e483614e428ed67b67b279af) dan [Worker Protocol v2 Mimi @ 62b33dc](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/docs/PIPEWORK.md) sesuai dengan HEAD lokal. Mimi, CDN, PriconneRe-TL dan sampel tetap hanya dibaca. Dokumen alur terjemahan generik menjadi referensi desain. Tahap ini hanya menghasilkan rencana.
