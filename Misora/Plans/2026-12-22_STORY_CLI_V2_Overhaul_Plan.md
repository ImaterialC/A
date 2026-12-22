# Perombakan Story CLI v2 Misora

Pemilik membuka `story.bat`, memilih **Buat Proyek Baru**, lalu memberi Agent satu tugas untuk semua konten baru yang memenuhi syarat. Agent menerjemahkan satu episode utuh per giliran sampai selesai. Misora mengurus antrean, pemeriksaan, kompilasi, dan pemasangan otomatis untuk setiap episode yang lolos.

## Ruang lingkup

- **Temukan cerita saat CLI dibuka.** Pakai konfigurasi lokal yang diabaikan Git dan deteksi jalur otomatis. Cocokkan ID CDN dengan berkas di `RedirectedResources/` secara rekursif, termasuk `Legacy_Global/`, `Manual/**` dan `Auto/Misora/`, tanpa bergantung pada `!!Index.md` atau `.gitignore`. Kelompokkan per arc dengan `ID[:4]`. Bedakan berkas terpasang, antrean aktif, hasil siap dipasang, dan kandidat yang belum diterjemahkan.
- **Jaga keaslian cerita resmi.** Gunakan `Legacy_Global/` hanya untuk mengenali ID yang sudah terpasang dan mencegah konflik. Jangan ambil isi cerita resmi sebagai contoh, acuan nama, sumber gaya bahasa atau tolok ukur QA. Kecualikan ID tersebut dari antrean otomatis dan pilihan manual. `apply`, hapus dan `undo` tidak boleh mengubah berkas resmi. Seluruh terjemahan penggemar mengikuti glossary v3. Berkas `Manual/**` yang sudah ada tetap dilindungi.
- **Ambil semua konten baru secara default.** Satu proyek dapat mencakup beberapa arc. Pemilik tidak perlu memilih ID satu per satu. Menu **Lanjutan** dan argumen CLI memungkinkan pemilihan ID tertentu, termasuk cerita lama yang belum diterjemahkan. Keduanya tetap memeriksa sumber, antrean dan hasil terpasang.
- **Sediakan empat tindakan.** Buat proyek, lanjutkan dari checkpoint, hapus antrean atau terjemahan, dan pasang hasil. Saat membuat atau melanjutkan, pilih Agent sebagai jalur utama, Web AI lewat MCP GitHub dan checkout lokal, atau ZIP pulang pergi. Ketiganya memakai paket yang sama tanpa jalur lokal.
- **Pertahankan konteks cerita.** Ambil data dari `bundle_io` dan `story_ast`. Berikan ikhtisar arc berurutan yang hanya bisa dibaca. Setiap paket memuat `meta` Box 0 (judul, subjudul, ringkasan) dan `boxes` berupa `[idx, speaker_jp, text_jp]`. Pertahankan nama asli. Singkirkan masking `[[G_...]]`, Sparse CSIF dan metadata teknis dari masukan penerjemah.
- **Sertakan persona yang relevan.** Pilih `character_voices` lengkap, `cast` aktif, istilah, panggilan dan guild yang cocok dari glossary v3. Pisahkan label gabungan dan tangani akhiran `？` hanya saat mencari identitas. Pastikan persona benar-benar sampai ke Agent tanpa mengirim seluruh kamus.
- **Otomatiskan pekerjaan.** Isolasi setiap run dengan `PROMPT.txt` berisi `MODE: TRANSLATION ONLY`, `worker.py` mandiri berbasis pustaka standar, `ASSIGNMENT.json`, `packets/` dan `results/`. `batch` mengeluarkan JSONL ringkas. `step _out.json` membaca `batch`, `meta`, `t` dan `hold` opsional, memeriksa berkas asing, memperbaiki spasi dan tanda baca yang aman, lalu mengaudit hasil. Simpan checkpoint secara atomik dan langsung berikan episode berikutnya.
- **Periksa ulang sebelum pemasangan.** Verifikasi identitas sumber dan hasil, kelengkapan slot, placeholder, tag NGUI dan ruby, larangan glossary tingkat error, sisa JP, isian palsu, catatan penerjemah, teks tak berubah dan banyak baris berbeda yang runtuh menjadi satu terjemahan. Nilai kesesuaian persona secara terpisah dari kelulusan pemeriksaan otomatis.
- **Lindungi hasil dan sumber.** Pada akhir tugas Agent dengan setidaknya satu episode siap dipasang, jalankan `story.bat apply --run <run_id>`. Pertahankan segmen dan perintah permainan saat mengisi `StoryDocument`. Bangun ulang di salinan sementara, buka kembali untuk memeriksa DEF-01, lalu pasang secara atomik hanya ke `Auto/Misora/storydata_<ID>.unity3d` tanpa menimpa berkas. Sediakan `undo` per run. Lindungi semua hasil manual dan global.
- **Pensiunkan dialog Story Translation.** Hapus `ui/dialogs/story_workflow.py` dan sambungan khususnya di `chrome.py` serta `misora.py`. Jaga kontrak editor, Copy/Paste GLOSS-01/02 dan `core/story_batch/` kecuali ada bukti bagian tertentu tak terpakai. GUI baru menunggu bukti kualitas CLI di dalam game.

## Penemuan dan pemilihan cerita

**Keputusan pemilik.** Buat proyek mengambil semua konten baru. Lanjutan mengganti pilihan otomatis dengan daftar ID eksplisit untuk proyek tersebut. Contoh sintaks yang diusulkan adalah `story.bat new --ids 7023000,7023001`. Pertahankan nol di depan ID tujuh digit. Laporkan ID yang dilewati beserta alasannya. Pilihan manual tidak menghabiskan daftar baru lainnya.

**Usulan untuk pemindaian pertama.** Bandingkan dua manifest CDN terbaru yang valid. Jika hanya ada satu, jadikan itu acuan awal dan tampilkan kandidat lama di Lanjutan. Simpan ID baru yang belum diambil meski CLI ditutup atau sumber masih diunduh. Pada pemindaian berikutnya, bandingkan dengan catatan lokal terakhir yang valid. Pemeriksaan tanpa membuat proyek tidak boleh menghilangkan kandidat.

| Kondisi ID | Tindakan yang diusulkan |
| --- | --- |
| Baru, sumber siap, belum terpasang dan bebas dari proyek lain | Masukkan sekali saat membuat proyek otomatis. Urutkan per arc lalu per episode. |
| Baru, sumber belum tersedia | Tampilkan sebagai menunggu sumber. Ambil setelah berkas tersedia. |
| Sudah terpasang, sedang dikerjakan atau siap dipasang | Tampilkan status yang ada. Jangan buat tugas kedua. |
| Lama dan belum diterjemahkan | Tetap dapat dipilih lewat Lanjutan. Jika daftar baru kosong, jangan mengirim backlog ke Agent. |
| ID sama, isi sumber berubah | Tandai perubahan untuk ditinjau. Cegah pemasangan dari sumber lama. |

Pada 22 Desember 2026, manifest lokal `10071800` dan `10071810` masing-masing memuat 9.541 ID cerita tujuh digit, tanpa penambahan, penghapusan atau perubahan hash konten. Selisih awalnya nol. [Laporan Option B](../Reports/2026-12-22_OPTION_B_CLI_Subfolder_Verification_Report.md) mencatat 7.163 cerita belum diterjemahkan pada pemindaian terdahulu. Kedua angka mengukur hal yang berbeda.

## Mengapa profil Kururu hilang

Ekspor lokal Kururu Natal episode 1 (`1419001`) memakai snapshot glossary dengan SHA-256 berawalan `50644de52909`, sama dengan berkas lokal pada `3c2ead54`. Kururu ada di daftar tokoh sebagai entitas `1009`, tetapi tidak memiliki profil di antara 27 entri suara. Manifest ekspor mencatat `included_voices=0`, `omitted_voices=0`, `truncated=false`. [Pembuat prompt lama](https://github.com/ImaterialC/Misora-Editor/blob/15bfa9f9d6daf3f3e483614e428ed67b67b279af/core/glossary_plugin/prompt_builder.py#L272-L317) melewati entitas tanpa profil. Anggaran token tidak menyebabkan hilangnya profil pada ekspor ini.

[Glossary revisi d05f67ec](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json#L7517) memuat 57 profil termasuk `kururu`. Mimi dan Iroha sudah memiliki data tokoh, tetapi masih belum memiliki profil suara tersendiri. Memperbarui format paket saja belum cukup jika berkas glossary yang dibaca tetap versi lama.

**Keputusan pemilik.** Glossary v3 adalah satu-satunya acuan aturan karakter. Gunakan semua aturan yang berlaku dan lanjutkan otomatis. Ketiadaan profil atau kolom opsional saja tidak menyebabkan `hold` atau menghalangi pemasangan. Agent menerjemahkan dialog sumber tanpa mengarang sifat, gaya bicara atau sapaan. Kesalahan membaca glossary dan pelanggaran aturan wajib tetap harus ditangani.

**Contoh penerapan.** Pada revisi yang sama, [Mimi](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json#L2162-L2176) memiliki `self_ref_style=mixed` dan [Iroha](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json#L1265-L1279) memiliki `self_ref_style=third_person_name`. Keduanya juga memiliki petunjuk sapaan yang terikat konteks. Tetap pilih aturan tokoh dan sapaan yang sesuai meski `voice_id` kosong.

**Usulan.** Ikat setiap run ke hash glossary yang dibaca. Tampilkan ringkasan lokal cakupan persona saat membuat proyek. Kirim setiap profil aktif sekali per episode tanpa pemotongan `tone` atau `tl_guidance`. Ambil `1p` dari `first_person_jp` dan `self_ref_style` dari entri tokoh. Hormati pengecualian suara dan jangan menebak identitas yang disamarkan. Saat melanjutkan, gunakan snapshot yang sama agar gaya tetap konsisten.

## Pemeriksaan dan pemasangan per episode

Untuk perbaikan slot, ikuti [perilaku Agent Mimi](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/src/mimi/ops/agent_job.py#L308-L325). Jika terjemahan gagal diperiksa, kembalikan hanya nomor slot dan penyebabnya. Agent cukup memperbaiki slot itu sekali. Bila tetap buntu, tandai `hold` beserta alasan singkat, simpan bagian yang valid dan lanjutkan episode berikutnya. Blokir episode yang sumber atau paketnya berubah. Jika identitas seluruh run tidak dapat diverifikasi, hentikan pemasangan.

**Keputusan pemilik.** Pasang otomatis setiap episode yang lengkap dan lolos pemeriksaan lokal walau episode lain masih berstatus `hold`. Dari 20 episode dengan satu yang tertahan, pasang 19 dan simpan satu di antrean. Satu slot tertahan menahan seluruh episode itu. Aturan ini berbeda dari syarat nol `hold` per tugas di Mimi.

**Usulan teknis.** Terapkan pemeriksaan yang sama pada pemasangan manual. Saat melanjutkan, tampilkan konteks episode tertunda secara utuh dan minta jawaban hanya untuk slot yang masih perlu dikerjakan. Lewati hasil yang sudah dipasang. Setelah perbaikan berhasil, pasang hanya episode ke-20.

Catat ID, lokasi dan hash setiap berkas yang berhasil dipasang dalam riwayat run yang sama. Simpan riwayat ini terpisah dari antrean agar `undo` tetap tersedia setelah antrean dihapus. Batasi `undo` pada berkas milik run di `Auto/Misora/` yang isinya masih cocok. Lewati dan laporkan berkas yang sudah berubah.

## Nama pembicara di dalam game

**Keputusan pemilik.** Nama, sapaan, istilah dan gaya bicara terjemahan penggemar mengikuti glossary v3. Label JP asli tetap terlihat di paket Agent.

**Usulan teknis.** Saat memasang hasil, Misora dapat mengisi nama Inggris dari entri yang cocok secara pasti dan berlaku dalam konteks itu. Pertahankan anonimitas dan jangan mengganti julukan dengan identitas asli. Untuk label gabungan, syaratkan semua nama cocok sebelum melakukan penggantian otomatis. Jaga urutan, tanda tanya, placeholder dan jenis kotak.

Gunakan `new_speaker=None` saat label harus dipertahankan. [StoryDocument](https://github.com/ImaterialC/Misora-Editor/blob/15bfa9f9d6daf3f3e483614e428ed67b67b279af/core/story_ast.py#L671-L682) dapat mengubah jenis kotak saat nama berubah dari kosong ke terisi atau sebaliknya.

## Glossary yang sudah diperbaiki

Pada [revisi 103de8b6](https://github.com/ImaterialC/PriconneRe-TL/blob/103de8b6d2dd39f76483dec65b083520f492a711/docs/glossary/glossary.json#L7661-L7679), lokal dan GitHub master sudah sama. Entri 2011, `calls_yuuki` dan panduan Kururu konsisten menggunakan `Hero-san`. Dari 163 profil, ketiganya tersedia untuk Kururu, Mimi dan Iroha. Gunakan ketiga profil yang relevan pada pemeriksaan paket baru 1419001. Tidak perlu pengecualian khusus Kururu atau aturan prioritas tambahan.

## Pemenggalan baris

**Keputusan pemilik.** Sediakan pengaturan lokal `"word_wrap": false` untuk Story CLI. Jika kunci tidak ada, gunakan `false`. Worker mengikuti pemenggalan baris native `\n`. Dalam mode default, `auto_fix` dan `apply` mempertahankan posisi jeda itu tanpa menambah, menghapus atau memindahkannya.

Gunakan format jeda dokumen saat menulis bundle. Verifikasi posisi jeda setelah dibuka kembali, termasuk baris kosong, jeda terakhir dan kotak dengan beberapa segmen. Bedakan escape JSON dari representasi jeda di bundle agar tidak terjadi escape ganda. Hanya jika diaktifkan, gunakan `core/word_wrap.py` dengan lebar terkalibrasi dan `reflow_existing_breaks=False`.

## Menu Hapus

**Keputusan pemilik.** Tiga tindakan berikut berdiri sendiri. Masing-masing hanya berlaku pada proyek yang dipilih.

| Tindakan | Yang berubah | Yang tetap tersedia |
| --- | --- | --- |
| Hapus antrean | Keluarkan tugas dari antrean aktif. | Hasil lokal, pemasangan dan riwayat run. |
| Hapus hasil terjemahan lokal | Hapus jawaban dan checkpoint terjemahan lokal yang dipilih. | Antrean, berkas terpasang dan riwayat run. |
| Undo pemasangan | Hapus hanya berkas milik run di `Auto/Misora/` yang masih cocok dengan hash pemasangan. | Antrean, hasil lokal dan berkas yang sudah berubah. |

Contoh penerimaan untuk pemasangan bertahap dengan 19 episode terpasang dan satu tertahan. Menghapus antrean lalu menghapus hasil lokal tetap memungkinkan pemilik menjalankan `undo`. Jika satu dari 19 berkas sudah diedit, pertahankan dan laporkan berkas itu. Hanya 18 berkas lainnya yang boleh dihapus.

## Acuan

Target [Misora main @ 15bfa9f](https://github.com/ImaterialC/Misora-Editor/tree/15bfa9f9d6daf3f3e483614e428ed67b67b279af) dan [Worker Protocol v2 Mimi @ 62b33dc](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/docs/PIPEWORK.md) sesuai dengan HEAD lokal. Mimi, CDN, PriconneRe-TL dan sampel tetap hanya dibaca. Dokumen alur terjemahan generik menjadi referensi desain. Tahap ini hanya menghasilkan rencana.
