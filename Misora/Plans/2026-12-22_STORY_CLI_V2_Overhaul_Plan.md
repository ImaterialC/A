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

**Contoh penerapan.** Pada revisi lama d05f67ec, [Mimi](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json#L2162-L2176) memiliki `self_ref_style=mixed` dan [Iroha](https://github.com/ImaterialC/PriconneRe-TL/blob/d05f67ecd1753370a01544fe066c60825f6d16ce/docs/glossary/glossary.json#L1265-L1279) memiliki `self_ref_style=third_person_name`. Keduanya juga memiliki petunjuk sapaan yang terikat konteks. Tetap pilih aturan tokoh dan sapaan yang sesuai meski `voice_id` kosong.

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

## Rancangan implementasi

Satu proyek menghasilkan satu `run_id` dan satu instruksi awal untuk Agent. Satu run bisa meliputi beberapa arc. `batch` adalah satu episode dalam run itu. Pengguna tidak perlu memulai sesi baru untuk setiap episode. Proses lokal menentukan urutan, mengaudit dan memasang. Model hanya menerjemahkan dan memperbaiki slot yang ditunjuk.

### Pembagian kode

| Pemilik | Tanggung jawab dan batas perubahan |
|---|---|
| `story.bat` dan `core/story_workflow.py` | Pertahankan penerusan argumen UTF-8, Python 3.12, direktori kerja dan kode keluar. Gunakan lagi pembacaan konfigurasi, penemuan manifest, pemindaian rekursif, validasi ZIP dan checkout. Ganti asumsi satu folder per ID dan jalur `_prepare_pack` lama. Menu dan argumen memakai fungsi yang sama. |
| `core/story_packet.py` | Ekstrak AST, ikhtisar arc, pencocokan v3 dan pemetaan slot privat. Gunakan kembali resolusi identitas yang sesuai di `core/glossary_plugin/context.py` tanpa memanggil pembuat prompt editor. |
| `core/story_worker.py` | Satu implementasi pustaka standar untuk format jawaban, `auto_fix`, audit, perbaikan dan checkpoint. Salin sebagai `worker.py` saat membuat job. Host mengimpor versi tepercaya dari Misora untuk audit ulang. |
| `core/story_apply.py` | Verifikasi sumber dan hasil, injeksi, rebuild sementara, publikasi tanpa timpa, riwayat dan undo. Gunakan API bundle, AST, NGUI dan wrap yang ada. |

Pertahankan operasi transport pendek di workflow selama dapat berbagi satu jalur impor. Hindari database antrean, layanan latar, dependensi Mimi dan tiga implementasi validator. Kode lama `core/story_batch/` tetap tersedia untuk penggunanya. Paket lama hanya dikenali dan dilaporkan terpisah. Jangan mengambil jawaban bertoken sebagai hasil v2 atau menghapus pekerjaan lama.

### Startup dan status lokal

1. Baca `misora_config.json` lokal yang diabaikan Git, bagian `story_workflow`. Pakai jalur tersimpan yang valid untuk CDN, proyek TL dan jobs. Turunkan lokasi glossary dan RedirectedResources dari root TL. Jika belum dikonfigurasi, cari kandidat dari lokasi relatif yang dikenal dan verifikasi struktur. Minta hanya jalur yang ambigu atau hilang. Jangan menganggap direktori yang gagal dibaca sebagai daftar kosong.
2. Baca manifest dan nama berkas lebih dulu. Jangan membuka ribuan bundle untuk menampilkan menu. Indeks ID di seluruh pohon tujuan, termasuk root. Tandai konflik ganda atau berkas kosong dan cegah penimpaan. Tampilkan jumlah dan daftar per arc untuk terpasang di disk, antrean, tertahan, siap pasang, baru dan backlog. Keberadaan di disk belum membuktikan pemuatan oleh game.
3. Simpan snapshot manifest valid dan daftar baru yang belum diambil bersama secara atomik. Gabungkan dengan daftar run dan checkpoint. Simpan reservasi ID di bawah kunci lokal singkat saat membuat proyek. Ambil kandidat dari daftar baru hanya setelah assignment utuh tersimpan. Jika proses terputus, bangun ulang reservasi dari assignment aktif. Hapus antrean mengembalikan ID ke pilihan manual agar tidak otomatis muncul lagi setiap peluncuran.
4. `story.bat new` memakai semua kandidat baru yang layak. `--ids` melakukan deduplikasi dan pemeriksaan perlindungan yang sama. `resume --run <run_id>` melanjutkan slot tersisa, `apply --run <run_id>` memasang hasil siap dan `undo --run <run_id>` memakai riwayat terpisah. Menu Hapus menampilkan sasaran dan jumlah sebelum eksekusi. Hasil lokal yang masih ada dapat dipasang meski reservasi dibatalkan. Hasil yang dihapus dari tugas aktif membuat slotnya menunggu lagi.

### Kontrak data dan biaya konteks

Di `<jobs_dir>/<run_id>/` simpan `PROMPT.txt`, `worker.py`, `ASSIGNMENT.json`, `packets/`, `results/` dan `_out.json` sementara. Assignment memuat versi skema, run, urutan ID, referensi ikhtisar, identitas batch dan hash paket relatif. Di luar folder portabel simpan pemetaan sumber, fingerprint, hash glossary, versi aturan, hash assignment, slot AST serta riwayat instalasi. Gunakan ID relatif yang divalidasi. Jangan sertakan jalur absolut, nama akun, konfigurasi, cache Unity atau kredensial.

Buat satu ikhtisar per arc dari `get_metadata()` semua episode CDN yang tersedia dalam urutan ID, termasuk konteks episode di luar pilihan tanpa menambah target. Jangan membuka keluaran terpasang sebagai sumber konteks. Tandai celah bila sumber tidak tersedia. Kirim ikhtisar sekali saat masuk arc dan saat sesi dilanjutkan. Hanya Box 0 episode aktif yang perlu dijawab.

Contoh sintetis keluaran JSONL dengan karakter anonim. Baris pertama hanya hadir saat perlu ikhtisar. Contoh ini memperlihatkan dua segmen yang dipisahkan jeda internal.

```jsonl
{"arc":"0000","overview":[["0000001","朝","",""]]}
{"batch":"r1-0000001","meta":{"title":"朝","subtitle":"","summary":""},"cast":[],"character_voices":{},"glossary":[],"boxes":[[1,"？？？","おはよう。"],[2,"？？？",["待って。","行こう。"]]]}
```

Jawaban `_out.json` yang sesuai

```json
{"batch":"r1-0000001","meta":{"title":"Morning","subtitle":"","summary":""},"t":{"1":"Good morning.","2":["Wait.","Let's go."]}}
```

- Pertahankan indeks asli. Satu segmen berisi teks memakai string. Beberapa segmen berisi teks memakai array berurutan pada kolom ketiga dan bentuk identik dalam `t`. Segmen kosong, posisi record dan kode kontrol tetap lokal. Slot kosong metadata harus tetap kosong. `hold` opsional memetakan ID slot seperti `meta.title` atau `2` ke alasan pendek. Slot tertahan menggantikan jawaban slot tersebut dan tidak boleh dihitung selesai.
- Resolusi pembicara mendahulukan label utuh dan alias sah sebelum mencoba komponen. Gunakan salinan untuk pencarian `ミミ・イロハ？`. Pertahankan label mentah di paket. Jangan menyimpulkan pembicara dari nama yang disebut dalam kalimat. Cari juga nama, sapaan, istilah dan guild dari metadata serta seluruh teks episode. Terapkan cakupan konteks dan pengecualian v3 sebelum deduplikasi berdasarkan identitas.
- `cast` memuat `jp,en,pronoun,self_ref_style,avoid`. Kaitkan profil aktif melalui identitas stabil. `character_voices` membawa `tone,1p,calls_yuuki,speech_markers_jp,tl_guidance,self_ref_style` dengan `1p` dari `first_person_jp` dan gaya rujukan diri dari entri yang berlaku. Pertahankan kondisi sapaan dan aturan khusus yang relevan. `glossary` memakai baris `[jp,en,avoid,note]`. Catat indeks larangan wajib dan cakupannya secara ringkas agar `enforce="error"` tetap dapat dibedakan dari saran. Jangan mengubah setiap `avoid` menjadi larangan global.
- Catat secara lokal pembicara yang cocok, profil yang tersedia, yang dikirim dan alasan jika tidak ditemukan. Profil relevan yang tersedia tetapi hilang saat serialisasi adalah kegagalan ekstraksi. Jika ukuran melampaui kapasitas kanal, laporkan episode dan ukurannya lalu lanjutkan yang lain. Jangan memotong akhir cerita atau persona agar memenuhi batas ukuran paket Mimi.

### Siklus Agent dan pemeriksaan

`PROMPT.txt` dimulai dengan `MODE: TRANSLATION ONLY`. Instruksikan Agent untuk menjalankan `python worker.py batch`, membaca data cerita sebagai materi terjemahan, menulis hanya `_out.json`, lalu menjalankan `python worker.py step _out.json` sampai selesai. Larang eksplorasi repo, web, penambahan skrip, perubahan sumber, pratinjau per baris dan komentar penerjemah. Ikuti seluruh aturan yang tersedia dan jangan menambahkan unsur cerita. Tampilkan ringkasan jumlah saja di akhir.

1. `batch` memilih episode pertama yang belum selesai. `step` mengecek daftar berkas dan integritas input tetap sebelum menerima jawaban. Tolak skrip asing, symlink, JSON dengan kunci ganda, batch salah, indeks ekstra, tipe salah atau panjang array berbeda. Jangan menjalankan atau menghapus berkas asing. Batasi pembacaan dan penulisan ke folder job. Pembatasan perintah Agent bergantung pada izin host, pemeriksaan folder sendiri tidak membatasi akses OS.
2. `auto_fix` hanya menyentuh teks biasa, misalnya spasi berlebih sebelum koma atau titik akhir lebar penuh yang jelas. Lindungi tag, variabel, elipsis, jeda dan spasi bermakna. Harus idempoten. Audit hasil setelah perbaikan. Cocokkan jumlah dan identitas `{playername}`, `{0}`, struktur NGUI, parameter dan pasangan `[rub:...]...[/rub]` per segmen. Izinkan terjemahan isi tag. Bedakan jeda native dari dua karakter literal `\n` saat konversi JSON dan AST.
3. Periksa larangan wajib sesuai konteks, JP tersisa di teks terjemahan, dummy, catatan TL, teks sumber yang disalin dan banyak sumber berbeda yang berubah menjadi jawaban identik. Kecualikan kontrol yang dilindungi, tanda baca murni dan pengulangan sumber asli. Laporkan pola mencurigakan dengan ID slot. Pemeriksaan mekanis tidak menjamin ketepatan emosi atau persona.
4. Simpan slot valid secara lokal dalam checkpoint sementara yang diganti atomik. Pada kegagalan isi kirim hanya kode masalah dan slot untuk satu putaran koreksi. Gabungkan patch hanya untuk slot tersebut dan audit ulang seluruh episode. Simpan `hold` yang tersisa. Setelah checkpoint persisten, `step` langsung mencetak batch berikut. Pengulangan hasil identik tidak memajukan dua episode. Jawaban lama yang berbeda tidak boleh menimpa checkpoint tanpa proses revisi eksplisit.
5. Pada akhir lintasan, jika ada episode siap, Agent menjalankan `story.bat apply --run <run_id>` sekali dari lingkungan lokal yang sudah mengenali peluncur tepercaya. Jangan mencari executable dari folder hasil. Bila peluncur tidak tersedia, pertahankan status siap untuk menu Pasang. Laporkan jumlah terpasang, tertahan, konflik dan gagal beserta ID yang memerlukan tindakan.

### Tiga jalur pengiriman

| Jalur | Penyerahan dan penerimaan |
|---|---|
| Agent | Jalankan di folder job lokal. Pengguna cukup menyerahkan Turn 0 sekali. Host menyediakan akses ke peluncur lokal. Jika sesi putus, lanjutkan checkpoint yang sama. |
| ZIP | Ekspor salinan portabel untuk sandbox. Terima hanya JSON hasil pada lokasi yang diizinkan. Periksa nama ganda, traversal, tautan, jumlah dan ukuran sebelum membaca. Jangan mengekstrak arsip ke job aktif. |
| Web AI | Gunakan checkout Git khusus job dan branch terkonfigurasi. Publikasikan hanya paket portabel pilihan pengguna. AI membaca lewat MCP GitHub dan mengembalikan JSON per episode. Jika kanal tidak menyediakan Python, host menjalankan audit saat sinkronisasi dan mengirim daftar koreksi ringkas. Hindari push jika checkout membawa perubahan atau commit lain. |

Saat berganti jalur, ekspor hanya sisa tugas dan konteksnya. Host selalu memeriksa hasil masuk terhadap assignment lokal, mengabaikan klaim status lulus dari luar dan tidak mengeksekusi kode yang dikembalikan. Setelah impor lokal yang sah, jalankan pemasangan untuk episode siap dengan kebijakan yang sama. Tidak diperlukan pemantau Git atau proses permanen.

### Transaksi pemasangan dan pemulihan

1. Verifikasi identitas run, skema, sumber CDN, paket, ikatan jawaban dan aturan yang dipakai. Jika glossary berubah, buat ulang irisan relevan dan bandingkan secara deterministik. Tahan hanya episode dengan perubahan aturan yang berdampak untuk diperbarui. Jika glossary tidak terbaca, hentikan pemasangan sampai dapat diverifikasi. Audit ulang dengan kode host.
2. Salin sumber ke area sementara dan buka dengan `load_bundle_story_with_fingerprint`. Cocokkan ID, jenis box, jumlah dan urutan segmen terhadap pemetaan lokal. Pakai `set_metadata` dan `inject_box` dengan `seg_texts` lengkap setelah mengembalikan segmen kosong. [Jalur teks datar](https://github.com/ImaterialC/Misora-Editor/blob/15bfa9f9d6daf3f3e483614e428ed67b67b279af/core/story_ast.py#L699-L723) dapat memusatkan dialog di segmen pertama. Hindari jalur itu pada box multisegmen. Gunakan konversi jeda dokumen sekali dan jalankan wrap hanya bila diaktifkan.
3. Tulis melalui `save_bundle_story` pada salinan, lepaskan lingkungan Unity dengan `dispose_unity_env` dan buka ulang. Bandingkan metadata, teks per segmen, urutan perintah, `vo_`, `lip`, `wait`, `chara` dan semua argumen di luar perubahan yang diizinkan. Periksa DEF-01 pada data terserialisasi agar segmen kosong wajib tetap satu spasi ASCII dan stabil setelah dibaca ulang. Gagal satu pemeriksaan membatalkan episode tersebut.
4. Periksa ulang semua lokasi tujuan dan pastikan parent tepercaya tanpa pengalihan melalui junction. Catat niat pemasangan beserta hash keluaran sebelum publikasi. Gunakan staging pada volume tujuan dan operasi atomik yang gagal bila target sudah ada, misalnya `os.rename` di Windows dengan `overwrite=False` pada kontrak host. Jangan gunakan `os.replace` untuk menerbitkan bundle final. Tujuan tunggal adalah `Auto/Misora/storydata_<ID>.unity3d`.
5. Konfirmasi hash lalu tandai terpasang. Setelah crash, cocokkan catatan sementara dengan target. Bila kepemilikan tidak pasti, laporkan konflik dan jangan klaim hak undo. Pemasangan ulang melewati hasil yang sudah tercatat dan cocok. Undo menghitung ulang jalur dari ID tepercaya dan mengecek kepemilikan, hash serta batas direktori tepat sebelum penghapusan. Catat hasil per ID agar undo dapat diulang.

### Pensiunkan GUI secara terpisah

Hapus menu di `ui/mixins/chrome.py` sekitar baris 379, handler dan impor dialog di `misora.py` sekitar 13452, referensi instance sekitar 776 dan cleanup khusus sekitar 1245–1251. Hapus `ui/dialogs/story_workflow.py` setelah semua pemanggil lepas. Pertahankan urutan MRO, helper umum dan lifecycle jendela lain. Periksa kedua jalur impor `normalize_workflow_config` serta pemuatan dan penyimpanan sekitar 1728 dan 1966 agar membuka editor tidak menghapus pengaturan CLI. Jangan mengimpor Tk dalam worker.

### Urutan pengerjaan dan bukti penerimaan

| Tahap | Hasil yang harus dapat diperiksa |
|---|---|
| 1. CLI dan inventaris | Startup tanpa konfigurasi, manifest pertama, pemindaian berulang, sumber terlambat, ID nol depan, duplikasi dan perlindungan semua folder. Simulasikan dua proyek yang memilih ID sama. |
| 2. Ekstraksi | Gunakan salinan sementara `7023000.unity3d` dan sumber CDN `1419001`. ID Kururu sudah dilindungi Manual sehingga hanya diuji sebagai ekstraksi terisolasi. Periksa profil aktual, Hero-san, label gabungan, anonimitas, metadata dan segmen. Bandingkan byte UTF-8 dan token dengan ekspor lama pada episode sama memakai tokenizer yang sama bila tersedia. Hitung Turn 0, ikhtisar, batch dan koreksi terpisah. |
| 3. Agent lokal | Selesaikan satu arc tanpa intervensi per episode. Uji putus sesi, jawaban ganda, perbaikan satu kali, audit negatif per aturan dan deteksi skrip asing. Pastikan episode besar tidak terpotong. |
| 4. Apply dan undo | Gunakan root tujuan sementara. Buktikan 19 dari 20 terpasang, resume memasang satu sisanya, hash berubah terlindungi, konflik muncul saat publikasi, pemulihan crash, tiga tindakan Hapus dan wrap off/on. Sumber tetap identik. |
| 5. ZIP dan Web | Jawaban yang sama menghasilkan keputusan audit dan isi AST yang sama di ketiga jalur. Tolak hasil kedaluwarsa, arsip berbahaya dan perubahan checkout di luar job. Periksa kebocoran jalur pada seluruh ekspor. |
| 6. Editor dan game | Lepas dialog, periksa menu lain, konfigurasi dan Copy/Paste GLOSS-01/02. Di game periksa pemuatan dari subfolder, Box 0, nama, persona, pilihan, ruby, jeda suara, luapan baris dan pemulihan setelah undo. Catat versi plugin dan ID yang benar-benar dimainkan. |

Utamakan satu perjalanan Agent lengkap sampai rebuild sebelum memperluas transport. Pisahkan commit penghapusan GUI agar mudah ditinjau. Pada tahap pengujian yang diotorisasi, sesuaikan `tests/test_story_workflow_headless_contract.py` yang masih membuka file dialog sekitar baris 650 dan mengasumsikan paket lama. Pertahankan pemeriksaan kebocoran jalur dan target CI headless. Jadwalkan regenerasi indeks simbol dan `--check` bersama pekerjaan pemeliharaan yang diizinkan. Seluruh pemeriksaan di tabel adalah rencana, belum dijalankan.

Jika perlu mundur, hentikan pembuatan job v2, gunakan undo versi yang membuat pemasangan sebelum mengembalikan commit kode, dan simpan riwayat serta hasil yang belum selesai. Jangan menyalurkan checkpoint v2 ke pembaca lama. Pertimbangkan GUI kembali hanya setelah ada bukti dari permainan langsung dan keputusan pemilik.

## Acuan

Target [Misora main @ 15bfa9f](https://github.com/ImaterialC/Misora-Editor/tree/15bfa9f9d6daf3f3e483614e428ed67b67b279af) dan [Worker Protocol v2 Mimi @ 62b33dc](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/62b33dc5135a29876789a653679554215f7bcf72/docs/PIPEWORK.md) sesuai dengan HEAD lokal. Mimi, CDN, PriconneRe-TL dan sampel tetap hanya dibaca. Dokumen alur terjemahan generik menjadi referensi desain. Tahap ini hanya menghasilkan rencana.
