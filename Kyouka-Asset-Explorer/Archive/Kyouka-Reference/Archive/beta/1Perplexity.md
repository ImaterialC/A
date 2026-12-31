# Laporan Review Kode — Kyouka Asset Explorer Beta

- Repositori: `ImaterialC/Kyouka-Asset-Explorer-Beta` (HEAD `70476bd`, versi `1.0.19`)
- Cakupan: `src/` (seluruh modul), `pae_gui.py`, `tests/`, `.github/workflows`, `.github/scripts`
- Metode: membaca kode manual, menjalankan analisis statis (ruff, aturan luas), dan menjalankan test suite (`284 lulus, 2 gagal` di Python 3.14)
- Nomor baris bersifat perkiraan (bisa bergeser ±beberapa baris). Tanda `~` berarti area sekitar baris tersebut.

## Legenda

| Field | Arti |
|---|---|
| Kategori | Bug, Potensi Bug, Celah Keamanan, Coding Tidak Lazim, Performa, Tes/CI |
| Severity | Tinggi / Sedang / Rendah |
| Status Evaluasi | Diisi oleh evaluator: Valid / Tidak Valid / Perlu Diskusi |

## Ringkasan

| Severity | Jumlah |
|---|---|
| Tinggi | 8 |
| Sedang | 29 |
| Rendah | 27 |
| Total | 64 |

---

## A. GUI dan Alur Kerja Utama

### BLOK-01 — Loop `_drain_queue` berhenti permanen jika satu event melempar exception
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/gui.py` ~6622–6690
- Deskripsi: `try/except` hanya menangkap `queue.Empty`. Jika `on_done`/`on_error` callback, `_append_log`, atau update widget melempar exception lain, eksekusi keluar dari fungsi sebelum `self.root.after(60, self._drain_queue)` dipanggil.
- Dampak: Antrian UI tidak pernah dikuras lagi; log, progress, dan status "done" berhenti tampil, dan tombol tetap dalam status busy sampai aplikasi ditutup.
- Rekomendasi: Pindahkan penjadwalan ulang `after()` ke blok `finally`, dan bungkus pemrosesan per event dengan `try/except Exception` yang mencatat error.
- Status Evaluasi:

### BLOK-02 — Event `done`/`error` bisa dibuang oleh antrian UI yang dibatasi
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/gui.py` `_queue_ui_event` ~6606–6620
- Deskripsi: Saat antrian penuh (5000), event tertua dibuang tanpa melihat jenisnya. Event `done`/`error` juga bisa terbuang jika masih ada producer lain (thread deteksi versi, log yang terlambat). Selain itu, log error penting juga bisa hilang.
- Dampak: `_set_busy(False)` tidak pernah dipanggil sehingga UI terkunci "busy". Pesan error bisa hilang.
- Rekomendasi: Gunakan antrian terpisah (atau prioritas) untuk event kontrol (`done`, `error`, `version`), dan hanya izinkan event `progress`/`stage` yang digabung atau dibuang.
- Status Evaluasi:

### BLOK-03 — Counter `_dropped_ui_events` diubah dari banyak thread tanpa lock
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/gui.py` ~6616, ~6619, ~6679
- Deskripsi: `+= 1` dijalankan dari thread worker, sedangkan reset `= 0` dijalankan dari thread UI. Operasi ini tidak atomik.
- Dampak: Jumlah event yang dibuang bisa salah dilaporkan atau hilang.
- Rekomendasi: Gunakan `threading.Lock` atau `itertools.count`.
- Status Evaluasi:

### BLOK-04 — Worker hanya menangkap `Exception`, bukan `BaseException`
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/gui.py` `_worker` ~6596–6601
- Deskripsi: `KeyboardInterrupt`/`SystemExit`/`GeneratorExit` dari task tidak menghasilkan event `done`/`error`.
- Dampak: UI bisa tertahan dalam status busy.
- Rekomendasi: Tambahkan `finally` yang selalu mengirim event penutup.
- Status Evaluasi:

### BLOK-05 — Menutup jendela saat task berjalan langsung `destroy()` tanpa menunggu worker
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/gui.py` `_on_close` ~7465–7473
- Deskripsi: `_cancel_event.set()` langsung diikuti `root.destroy()`. Worker adalah thread daemon sehingga mati mendadak saat interpreter keluar, dan child process converter bisa tertinggal.
- Dampak: File `.part`, `failed_tasks.json`, state delta, atau output konversi bisa terpotong di tengah penulisan. Proses vgmstream/UsmToolkit bisa menjadi orphan.
- Rekomendasi: Setelah cancel, tunggu `join(timeout)` sambil menampilkan status "Stopping…", lalu destroy. Pastikan semua penulisan file bersifat atomik.
- Status Evaluasi:

### BLOK-06 — Exception saat membuka URL/folder ditelan diam-diam
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/gui.py` `_open_external_url` ~783–787 (`except Exception: pass`), `_open_folder_in_os` ~408–416
- Deskripsi: Kegagalan `webbrowser.open` tidak dicatat. `_open_folder_in_os` memanggil `mkdir` pada path apa pun (efek samping saat hanya ingin "membuka"), dan `Popen` tanpa penanganan `FileNotFoundError` jika `xdg-open` tidak tersedia.
- Dampak: Pengguna tidak mendapat umpan balik. Folder bisa terbuat tanpa sengaja.
- Rekomendasi: Catat ke log aktivitas, tangani `FileNotFoundError`, dan jangan membuat folder secara implisit.
- Status Evaluasi:

### BLOK-07 — Variabel tak terpakai dan sisa kode
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/gui.py` ~7501 (`deadline` tidak dipakai), ~246 (`setattr` dengan nama atribut konstan)
- Deskripsi: Sisa refactor membuat kode lebih sulit dibaca.
- Rekomendasi: Hapus atau gunakan langsung.
- Status Evaluasi:

### BLOK-08 — `gui.py` monolitik (~7500 baris)
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/gui.py`
- Deskripsi: Satu kelas menangani layout, state, worker, export, metadata, dan preset sekaligus.
- Dampak: Sulit diuji dan rawan regresi (contohnya BLOK-01/02).
- Rekomendasi: Pecah per tab/fitur (controller + view), pindahkan logika non-UI ke modul yang bisa diuji.
- Status Evaluasi:

---

## B. Dataminer / Pipeline

### BLOK-09 — Ctrl+C saat download paralel tertahan sampai download berjalan selesai
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` ~2456–2516
- Deskripsi: `KeyboardInterrupt` keluar dari blok `with ThreadPoolExecutor(...)`, yang menjalankan `shutdown(wait=True)` lebih dulu, baru kemudian `except KeyboardInterrupt: dl.cancel()` dieksekusi.
- Dampak: CLI terlihat hang saat dibatalkan sampai seluruh download yang sedang berjalan selesai.
- Rekomendasi: Tangkap interrupt di dalam blok `with`, panggil `dl.cancel()` dan `pool.shutdown(wait=False, cancel_futures=True)`.
- Status Evaluasi:

### BLOK-10 — Tahap content-filter pipeline tanpa penanganan error SQLite
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` `_run_pipeline` ~2565–2585
- Deskripsi: `inventory.contains_bundle()` / `has_current_text_scan()` dipanggil tanpa `try/except`, padahal `preview_targets` membungkus panggilan yang sama.
- Dampak: Satu error DB (locked/corrupt) setelah download selesai menggagalkan seluruh pipeline dan konversi tidak berjalan.
- Rekomendasi: Samakan perlakuannya dengan `preview_targets`: tangkap error, catat, lalu anggap bundle "belum terindeks".
- Status Evaluasi:

### BLOK-11 — Record tugas gagal kehilangan identitas integritas (MD5, manifest, TruthVersion)
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/dataminer.py` `_handle_download_result`, `_failed_record_for_target`, `retry_failed`
- Deskripsi: Record di `failed_tasks.json` tidak menyimpan `content_md5`, `manifest_name`, dan `truth_version`. Saat retry, `AssetBundle` dibuat ulang tanpa hash.
- Dampak: File hasil retry tidak diverifikasi MD5 (file korup bisa lolos), dan identitas inventory tidak cocok sehingga bundle diindeks dengan manifest kosong.
- Rekomendasi: Simpan seluruh identitas target di record dan validasi saat retry.
- Status Evaluasi:

### BLOK-12 — `failed_tasks.json` global, tidak per folder output
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` (path failed tasks di root aplikasi)
- Deskripsi: Identitas record tidak menyertakan output dir.
- Dampak: Retry setelah mengganti folder output bisa menulis ke lokasi yang salah atau mencampur riwayat antar workspace.
- Rekomendasi: Simpan per output dir, atau sertakan output dir di record.
- Status Evaluasi:

### BLOK-13 — Cache level kelas dipakai bersama antar thread tanpa lock
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` (`Dataminer._mdb`, `_cysp2skel`), `src/cysp2skel.py` (`_unit_class_data`, `_default_base`)
- Deskripsi: Inisialisasi lazy tanpa sinkronisasi. `reset_database_cache` bisa menutup koneksi yang sedang dipakai thread lain, dan race pada properti `mdb` bisa membuat dua koneksi.
- Dampak: `sqlite3.ProgrammingError: Cannot operate on a closed database` secara acak, koneksi bocor.
- Rekomendasi: Gunakan lock + double-checked init, atau jadikan cache sebagai atribut instance.
- Status Evaluasi:

### BLOK-14 — `assert` dipakai untuk kontrol alur
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/dataminer.py` (`assert content_index is not None`)
- Deskripsi: `assert` dihapus saat Python berjalan dengan `-O`.
- Dampak: Error yang terjadi kemudian berupa `AttributeError` yang membingungkan.
- Rekomendasi: Ganti dengan `if ...: raise RuntimeError(...)`.
- Status Evaluasi:

### BLOK-15 — `convert_local_files` tidak menyimpan record gagal di `finally`
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` `convert_local_files`
- Deskripsi: `_save_failed_records` hanya dipanggil di jalur normal.
- Dampak: Saat cancel atau exception, daftar kegagalan hilang.
- Rekomendasi: Pindahkan ke `finally`.
- Status Evaluasi:

### BLOK-16 — Pembatalan tidak menghentikan job proses yang sedang berjalan
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/dataminer.py` `_iter_worker_results`
- Deskripsi: `ProcessPoolExecutor` tidak bisa menghentikan job yang sudah jalan, sehingga cancel menunggu sampai `converter_timeout`. Keluar lebih awal dari generator juga memblokir saat shutdown pool.
- Dampak: Cancel terasa tidak responsif (bisa sampai beberapa menit).
- Rekomendasi: Gunakan `shutdown(cancel_futures=True)` dan terminasi child process eksplisit, atau jalankan tool eksternal via `subprocess` yang bisa di-kill.
- Status Evaluasi:

### BLOK-17 — Regex dependensi spine tidak di-anchor
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/dataminer.py` `download_spine_dependencies`
- Deskripsi: Pola tanpa `^...$` bisa cocok dengan nama lain yang memuat substring yang sama.
- Dampak: Mengunduh file yang tidak diperlukan.
- Rekomendasi: Gunakan `fullmatch` atau anchor.
- Status Evaluasi:

### BLOK-18 — Penulisan `.skel` dan variabel loop yang ditimpa
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/dataminer.py` `get_skel` (tulis non-atomik), ~1933 (variabel loop ditimpa, PLW2901), ~710/716 (`zip` tanpa `strict=True`), `getattr(self, "_version", ...)`
- Deskripsi: Pola rapuh yang bisa menyembunyikan mismatch panjang data atau meninggalkan file setengah jadi.
- Rekomendasi: Tulis atomik (tmp + `os.replace`), gunakan `zip(..., strict=True)`, dan definisikan atribut di `__init__`.
- Status Evaluasi:

---

## C. Download, Manifest, dan Integritas File

### BLOK-19 — Path traversal dari path manifest/container
- Kategori: Celah Keamanan
- Severity: Tinggi
- Lokasi: `src/manifests/*.py` (`base_dir / path`), `src/files/bundle_file.py` (`_base_dir / rel_parent / name`), `src/downloader.py` (dest)
- Deskripsi: Path dari manifest CDN dan container path di dalam bundle dipakai langsung tanpa normalisasi. Nilai seperti `../../x`, path absolut, atau drive Windows (`C:\...`) akan keluar dari folder output.
- Dampak: Manifest atau bundle berbahaya (atau mirror pihak ketiga yang disusupi) bisa menimpa file di luar workspace.
- Rekomendasi: Resolve path lalu pastikan `resolved.is_relative_to(base.resolve())`, dan tolak komponen `..`, path absolut, serta drive letter.
- Status Evaluasi:

### BLOK-20 — Retry untuk semua exception, termasuk HTTP 403/404
- Kategori: Performa
- Severity: Sedang
- Lokasi: `src/downloader.py`
- Deskripsi: Error non-transien tetap di-retry dengan backoff.
- Dampak: Pemborosan waktu (setiap file hilang menunggu siklus retry penuh).
- Rekomendasi: Retry hanya untuk timeout, 5xx, 429, dan error koneksi.
- Status Evaluasi:

### BLOK-21 — Tidak ada verifikasi ukuran saat `expected_size = 0`
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/downloader.py`
- Deskripsi: Jika manifest tidak menyediakan ukuran, `Content-Length` juga tidak dicek, sehingga koneksi terputus menghasilkan file terpotong yang dianggap sukses.
- Rekomendasi: Bandingkan jumlah byte dengan `Content-Length` bila ada.
- Status Evaluasi:

### BLOK-22 — Mode SKIP menghitung MD5 penuh setiap file cache di setiap run
- Kategori: Performa
- Severity: Sedang
- Lokasi: `src/downloader.py`
- Deskripsi: Untuk cache berukuran puluhan GB, setiap run membaca ulang seluruh data.
- Rekomendasi: Cache hasil verifikasi (size + mtime + hash) di index, dan hash ulang hanya jika metadata berubah.
- Status Evaluasi:

### BLOK-23 — Nama file `.part` memakai thread ident
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/downloader.py`
- Deskripsi: Thread ident bisa sama di proses berbeda (dua instance CLI/GUI) dan bisa dipakai ulang.
- Dampak: Dua proses menulis ke `.part` yang sama sehingga file korup.
- Rekomendasi: Gunakan `tempfile.NamedTemporaryFile(dir=..., delete=False)` atau sertakan PID + UUID.
- Status Evaluasi:

### BLOK-24 — `raise` tanpa `from` di downloader
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/downloader.py` ~241 (ruff B904)
- Deskripsi: Traceback asli tidak terhubung.
- Rekomendasi: Gunakan `raise ... from exc`.
- Status Evaluasi:

### BLOK-25 — Satu baris manifest rusak menggagalkan seluruh manifest
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/manifests/*.py` (`int(size)`)
- Deskripsi: `ValueError` tidak ditangani per baris.
- Dampak: Satu entri anomali membuat seluruh kategori aset tidak bisa diproses.
- Rekomendasi: Lewati baris rusak dengan peringatan dan hitung jumlahnya.
- Status Evaluasi:

### BLOK-26 — Hash sub-manifest tidak dipakai untuk verifikasi
- Kategori: Celah Keamanan
- Severity: Sedang
- Lokasi: `src/manifests/*.py`
- Deskripsi: Hash tersedia di manifest induk tetapi isi sub-manifest tidak diverifikasi. URL dengan hash kosong juga menghasilkan URL tidak valid.
- Dampak: Manifest korup atau termodifikasi diterima apa adanya.
- Rekomendasi: Verifikasi MD5 sub-manifest dan validasi hash non-kosong sebelum membangun URL.
- Status Evaluasi:

### BLOK-27 — Protocol tidak sesuai implementasi dan `__slots__` tidak efektif
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/manifests/protocols.py`
- Deskripsi: `download()`/`extract()` dideklarasikan `-> None` tetapi implementasi mengembalikan `str`. `__slots__` pada kelas dengan basis Protocol/Generic tanpa slots tidak menghemat memori.
- Rekomendasi: Perbaiki anotasi, hapus `__slots__` yang tidak berguna atau tambahkan di seluruh hierarki.
- Status Evaluasi:

### BLOK-28 — Konstruktor `BundleFile` memicu `obj.read()` untuk semua objek
- Kategori: Performa
- Severity: Sedang
- Lokasi: `src/files/bundle_file.py` `__init__`
- Deskripsi: Menghitung `self.name`/`self.path` membaca seluruh objek secara eager.
- Dampak: Lonjakan memori dan waktu pada bundle besar, padahal yang dibutuhkan hanya sebagian.
- Rekomendasi: Jadikan property lazy (`functools.cached_property`), gunakan `obj.peek_name()` atau metadata container.
- Status Evaluasi:

### BLOK-29 — Inkonsistensi klasifikasi dan import di `bundle_file.py`
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/files/bundle_file.py`
- Deskripsi: `from src.story_deserializer` absolut (modul lain relatif, sehingga gagal jika paket diimpor dengan nama lain). `is_spine` memanggil classify tanpa nama bundle (berbeda dengan `is_storydata`). Typo `extention`. Fallback storydata melempar error di setiap run walaupun `.raw` sudah ada.
- Rekomendasi: Gunakan import relatif, samakan argumen klasifikasi, perbaiki typo, dan cek file `.raw` lebih dulu.
- Status Evaluasi:

### BLOK-30 — Statistik `extract_matching` tidak konsisten dan handle file tidak ditutup
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/asset_bundle.py`
- Deskripsi: Mismatch profil dihitung sebagai skipped, tetapi mismatch regex tidak. `del env` tidak menutup file handle (di Windows file tetap terkunci). `BundleContentIndex.save` memakai nama tmp tetap dan menulis ulang seluruh JSON.
- Rekomendasi: Samakan penghitungan, tutup reader UnityPy secara eksplisit, dan gunakan tmp unik.
- Status Evaluasi:

---

## D. Konversi Audio / Video / Spine / Story

### BLOK-31 — Pola output vgmstream tidak cocok dengan glob pencarian hasil
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/files/sound_file.py` ~110, ~127–147
- Deskripsi: Output memakai `?n_?s.wav` (nama stream internal), tetapi pencarian hasil memakai stem nama file. Glob juga tidak di-escape (nama dengan `[ ]` gagal).
- Dampak: Muncul error palsu "did not produce WAV", dan file hasil tertinggal sebagai orphan.
- Rekomendasi: Konversi ke direktori sementara unik per file lalu ambil semua `*.wav` di sana, atau gunakan `glob.escape`.
- Status Evaluasi:

### BLOK-32 — Rename subsong menimpa satu sama lain
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/files/sound_file.py` ~160–164
- Deskripsi: `file.stem.split(";")[0]` menghasilkan nama yang sama untuk banyak subsong, lalu `replace()` menimpa file sebelumnya.
- Dampak: Kehilangan data audio (hanya subsong terakhir yang tersisa).
- Rekomendasi: Pertahankan indeks subsong pada nama output dan deteksi tabrakan nama.
- Status Evaluasi:

### BLOK-33 — Blok filter `matched_files` duplikat dan deteksi `.acb` berbasis substring
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/files/sound_file.py` ~57, ~135–142
- Deskripsi: Filter yang sama ditulis dua kali (copy-paste). `".acb" in name` juga cocok untuk nama seperti `x.acb.bak`/`foo.acbx`.
- Rekomendasi: Hapus duplikasi, gunakan `suffix == ".acb"`.
- Status Evaluasi:

### BLOK-34 — Mode overwrite menyisakan output subsong lama dan `TimeoutExpired` tidak ditangani
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/files/sound_file.py`, `src/files/movie_file.py`
- Deskripsi: File subsong lama tidak dihapus sebelum konversi ulang. `subprocess.TimeoutExpired` tidak ditangkap, sehingga muncul sebagai exception umum dan proses anak bisa tertinggal.
- Rekomendasi: Bersihkan output lama, tangkap `TimeoutExpired`, kill proses, dan laporkan sebagai kegagalan konversi.
- Status Evaluasi:

### BLOK-35 — Deteksi perubahan video berbasis (size, mtime_ns)
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/files/movie_file.py`
- Deskripsi: Pada filesystem dengan resolusi mtime kasar (FAT/exFAT, SMB), perubahan bisa tidak terdeteksi atau muncul error palsu.
- Rekomendasi: Gunakan hash ringan atau toleransi resolusi mtime.
- Status Evaluasi:

### BLOK-36 — Jumlah animasi `.skel` ditulis sebagai 1 byte
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/cysp2skel.py` ~76, ~182 (`bytes([count & 0xFF])`)
- Deskripsi: Format binary Spine memakai varint. Nilai >127 dengan 1 byte akan dibaca sebagai varint multi-byte, dan nilai >255 terpotong. Placeholder hanya 1 byte sehingga tidak bisa memuat varint panjang.
- Dampak: File `.skel` korup untuk unit dengan banyak animasi.
- Rekomendasi: Tulis varint yang benar dan bangun ulang buffer (bukan patch in-place), atau validasi `count <= 127` dan gagal dengan pesan jelas.
- Status Evaluasi:

### BLOK-37 — Parsing CYSP tanpa validasi batas
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/cysp2skel.py` ~64–66, ~175–177, `_read_byte`
- Deskripsi: `f.seek((count+1)*32)` mengasumsikan layout header tanpa cek ukuran file. `_read_byte` saat EOF menghasilkan `struct.error`. File opsional yang hilang diabaikan diam-diam.
- Dampak: Error tidak informatif, atau `.skel` tidak lengkap tanpa peringatan.
- Rekomendasi: Cek magic/ukuran header, lempar `ValueError` yang deskriptif, dan log file yang dilewati.
- Status Evaluasi:

### BLOK-38 — Cache `_default_base` tidak pernah di-invalidasi
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/cysp2skel.py` ~80–82 (class attribute `_default_base`)
- Deskripsi: `BufferedReader` kelas dipakai bersama semua instance dan thread (`seek(0)` + `read()` tidak thread-safe), dan tidak dibersihkan saat output dir berubah atau base `000000` diunduh ulang. Pembungkus `BufferedReader(BytesIO)` juga tidak lazim.
- Dampak: Hasil skel memakai base lama atau tercampur antar thread.
- Rekomendasi: Simpan `bytes` immutable, buat `BytesIO` baru per pemakaian, dan reset bersama `reset_database_cache`.
- Status Evaluasi:

### BLOK-39 — Deserializer story melanjutkan parsing pada data rusak
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/story_deserializer.py`
- Deskripsi: Variabel `i`/`num` hanya bookkeeping yang selalu bernilai `fs + 2` (redundan). Jika panjang argumen melebihi sisa data, loop argumen berhenti tetapi loop luar terus membaca dari offset yang tidak sejajar. `b64decode` tanpa `validate=True` membuang karakter tak valid diam-diam.
- Dampak: Output story berisi data sampah tanpa error, dan fallback `.raw` tidak terpicu.
- Rekomendasi: Gunakan satu offset, lempar exception saat data terpotong, dan gunakan `validate=True`.
- Status Evaluasi:

### BLOK-40 — Atribusi speaker dan TAG pada story
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/story_deserializer.py` `deserialize_story`
- Deskripsi: Nama di-`setdefault` per blok sehingga perubahan speaker tanpa BUSTUP dikaitkan ke speaker pertama. TAG menulis ke `story[num+1]` sehingga membuat blok kosong jika tidak diikuti BUSTUP. `CommandId.UNKNOWN=112` melompati 111.
- Rekomendasi: Buat blok baru saat speaker berubah, dan bersihkan blok kosong.
- Status Evaluasi:

---

## E. Database, Updater, Delta, Metadata

### BLOK-41 — Redirect HTTPS ke HTTP diizinkan pada updater DB
- Kategori: Celah Keamanan
- Severity: Sedang
- Lokasi: `src/db_updater.py` (`urlopen` ~317, ~323, ~486, ~492)
- Deskripsi: Validasi `https://` hanya untuk URL awal. `urlopen` mengikuti redirect ke HTTP. Tidak ada batas ukuran unduhan maupun checksum pinning untuk DB pihak ketiga.
- Dampak: MITM bisa menyuntikkan `master.db` palsu, dan DB raksasa bisa memenuhi disk.
- Rekomendasi: Gunakan redirect handler yang menolak downgrade, batasi ukuran maksimum, dan verifikasi hash/signature bila tersedia.
- Status Evaluasi:

### BLOK-42 — `Content-Length` dari HEAD dipakai sebagai ukuran GET dan ETag dinamis
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/db_updater.py`
- Deskripsi: Server/CDN bisa memberi ukuran berbeda (kompresi). ETag yang berubah setiap request memicu unduh ulang terus-menerus.
- Rekomendasi: Gunakan `Content-Length` dari respons GET, dan fallback ke `Last-Modified`/hash.
- Status Evaluasi:

### BLOK-43 — `os.replace` ke `master.db` yang masih terbuka gagal di Windows
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/db_updater.py`
- Deskripsi: Koneksi `MDB` aktif di cache kelas mengunci file.
- Dampak: Update gagal dengan `PermissionError` di Windows.
- Rekomendasi: Tutup semua koneksi (reset cache) sebelum replace, dan retry singkat.
- Status Evaluasi:

### BLOK-44 — `PRAGMA quick_check` di setiap startup
- Kategori: Performa
- Severity: Rendah
- Lokasi: `src/db_updater.py`
- Deskripsi: Pemeriksaan ini lambat untuk DB besar.
- Rekomendasi: Jalankan hanya setelah unduh/adopsi, atau saat hash/mtime berubah.
- Status Evaluasi:

### BLOK-45 — `MDB.__del__` dan properti `c` membuka akses tanpa lock
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/mdb.py`
- Deskripsi: `__del__` memanggil `close()` saat interpreter shutdown (modul bisa sudah di-teardown). Properti `c` mengekspos cursor sehingga lock internal bisa dilewati.
- Rekomendasi: Gunakan context manager / `weakref.finalize`, dan hapus atau batasi `c`.
- Status Evaluasi:

### BLOK-46 — Key snapshot delta tidak stabil untuk tabel tanpa primary key
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/delta_update.py`
- Deskripsi: Key `rowid` / `row:{digest}:{index}` berubah saat DB diregenerasi.
- Dampak: Banyak baris palsu dilaporkan "changed", sehingga antrian terjemahan membengkak.
- Rekomendasi: Gunakan key alami (kolom ID) per tabel, atau hash isi baris tanpa indeks posisi.
- Status Evaluasi:

### BLOK-47 — State delta korup menimpa antrian pending tanpa backup
- Kategori: Bug
- Severity: Tinggi
- Lokasi: `src/delta_update.py` `_load_state`
- Deskripsi: Saat JSON korup atau schema berbeda, fungsi mengembalikan `{}` yang diperlakukan sebagai baseline pertama, lalu state disimpan ulang.
- Dampak: Antrian perubahan yang belum diproses hilang permanen.
- Rekomendasi: Rename file lama ke `.corrupt-<timestamp>`, beri peringatan, dan jangan menimpa otomatis.
- Status Evaluasi:

### BLOK-48 — Export delta gagal total jika satu tabel hilang
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/delta_update.py` `export_changed_master_translation_entries`
- Deskripsi: Mengembalikan `(0, None)` jika tabel satu record tidak ada.
- Dampak: Seluruh export batal hanya karena satu record.
- Rekomendasi: Lewati record tersebut dan laporkan jumlahnya.
- Status Evaluasi:

### BLOK-49 — Ukuran state dan performa delta
- Kategori: Performa
- Severity: Sedang
- Lokasi: `src/delta_update.py`
- Deskripsi: Snapshot penuh (hingga 250k baris × ~35 tabel) disimpan di JSON. Key `row:` memicu full table scan per record (O(N·M)). Lock hanya in-process.
- Dampak: File state sangat besar, memori tinggi, export lambat, dan race antar proses.
- Rekomendasi: Simpan hash per baris di SQLite, buat index lookup, dan gunakan file lock lintas proses.
- Status Evaluasi:

### BLOK-50 — Trimming `recent_master_values` membuang perubahan terbaru
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/delta_update.py`
- Deskripsi: `list(dict.values())[-MAX:]` mengikuti urutan insert awal, dan update pada key lama tidak memindahkan posisinya.
- Dampak: Record yang baru saja berubah bisa terbuang.
- Rekomendasi: `pop` lalu insert ulang saat update, atau gunakan `OrderedDict.move_to_end`.
- Status Evaluasi:

### BLOK-51 — Pencocokan token numerik terlalu longgar
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/delta_update.py`
- Deskripsi: ID kecil (misalnya `1`, `10`) cocok dengan banyak record yang tidak terkait.
- Rekomendasi: Cocokkan per kolom ID dengan batas kata atau nilai eksak.
- Status Evaluasi:

### BLOK-52 — Identifier SQL dari DB pihak ketiga tidak di-escape di `master_db_translation.py`
- Kategori: Celah Keamanan
- Severity: Rendah
- Lokasi: `src/master_db_translation.py` ~53, ~68, ~102, ~150, ~204
- Deskripsi: Nama kolom dibungkus `f'"{name}"'` tanpa escape `"`, padahal `metadata_catalog._quote_identifier` sudah melakukan escape. Modul ini juga mengakses method privat `catalog._columns/_table_names`.
- Dampak: Nama kolom yang mengandung `"` merusak query (risiko rendah karena read-only, tetapi tidak konsisten).
- Rekomendasi: Gunakan `_quote_identifier` yang sama dan jadikan API tersebut publik.
- Status Evaluasi:

### BLOK-53 — Cache Japanese field per MDB menahan koneksi tertutup
- Kategori: Performa
- Severity: Rendah
- Lokasi: `src/metadata_catalog.py` ~437–549
- Deskripsi: `ClassVar` dict dengan key objek `MDB` menahan referensi meskipun koneksi sudah ditutup. Discovery awal menjalankan `COUNT(*) ... GLOB` untuk setiap kolom teks di semua tabel (full scan).
- Rekomendasi: Gunakan `WeakKeyDictionary`, dan pertimbangkan `EXISTS`/`LIMIT 1` sebagai ganti `COUNT(*)`.
- Status Evaluasi:

### BLOK-54 — Rentang karakter Jepang tidak konsisten antara regex dan GLOB
- Kategori: Potensi Bug
- Severity: Rendah
- Lokasi: `src/translation_export.py` ~13–17
- Deskripsi: Regex memakai `\uff66-\uff9d`, sedangkan GLOB memakai `ｦ-ﾟ` (`\uff66-\uff9f`).
- Dampak: Hasil discovery SQL dan filter Python bisa berbeda.
- Rekomendasi: Turunkan kedua pola dari satu definisi rentang.
- Status Evaluasi:

### BLOK-55 — CSV/TSV export rentan formula injection
- Kategori: Celah Keamanan
- Severity: Rendah
- Lokasi: `src/translation_export.py` `write_translation_entries_table`
- Deskripsi: Nilai yang diawali `=`, `+`, `-`, `@` dieksekusi sebagai formula saat dibuka di Excel/Sheets.
- Rekomendasi: Prefix `'` untuk sel berisiko (opsional, dengan flag), atau dokumentasikan.
- Status Evaluasi:

### BLOK-56 — `UNIQUE(bundle_id, path_id, object_type)` bisa gagal untuk bundle multi-file
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/asset_inventory.py` ~102–113, ~343–355
- Deskripsi: `path_id` unik per SerializedFile, bukan per bundle. Bundle dengan beberapa CAB, atau objek dengan fallback `path_id` sama, memicu `IntegrityError`.
- Dampak: Seluruh indexing bundle gagal.
- Rekomendasi: Tambahkan kolom nama serialized file ke key unik, atau gunakan `INSERT OR REPLACE`.
- Status Evaluasi:

### BLOK-57 — Koneksi SQLite baru per panggilan inventory
- Kategori: Performa
- Severity: Rendah
- Lokasi: `src/asset_inventory.py` `_connection`, `contains_bundle`, `has_current_text_scan`
- Deskripsi: Puluhan ribu bundle menghasilkan puluhan ribu open/close. Tidak memakai WAL, sehingga pembacaan GUI bisa diblokir oleh penulisan.
- Rekomendasi: Gunakan koneksi per thread dan `PRAGMA journal_mode=WAL`, atau query batch.
- Status Evaluasi:

---

## F. Konfigurasi, CLI, Version Finder

### BLOK-58 — Config rusak di-reset diam-diam lalu ditimpa
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/config.py` `RuntimeSettings.load` / `save`
- Deskripsi: Error parsing apa pun mengembalikan default, dan save berikutnya menimpa file pengguna. Tidak ada validasi tipe (string `"false"` dianggap truthy; `output_dir` non-string menyebabkan `.strip()` AttributeError). Migrasi `worker_policy` menimpa pilihan pengguna. Nilai worker di-clamp ke jumlah CPU saat load sehingga nilai tersimpan berkurang diam-diam. Nama `.tmp` tetap tidak aman untuk konkurensi.
- Rekomendasi: Backup file rusak, validasi tipe per field, clamp hanya saat runtime (bukan saat persist), dan gunakan tmp unik.
- Status Evaluasi:

### BLOK-59 — State global mutable lewat atribut kelas `Config`
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `src/config.py`, `src/cli.py`, `src/__init__.py`
- Deskripsi: `Config.image_format`, `host`, dan `disable_multiprocessing` diubah saat runtime. `HAS_UNITYPY` di `__init__` adalah snapshot yang basi setelah `configure_unitypy`.
- Dampak: Efek samping antar task/test, dan worker proses tidak selalu mewarisi nilai terbaru (spawn di Windows).
- Rekomendasi: Teruskan objek settings secara eksplisit, dan ekspos `HAS_UNITYPY` lewat fungsi.
- Status Evaluasi:

### BLOK-60 — Masalah validasi argumen dan exit code CLI
- Kategori: Bug
- Severity: Sedang
- Lokasi: `src/cli.py`
- Deskripsi: Exit code mode non-interaktif mengabaikan `failed_converts`/cancel. `--content-profile` atau `--skip-unindexed...` tanpa `--manifest` masuk mode non-interaktif tanpa melakukan apa pun lalu exit 0. `--convert`/`--no-convert` tidak mutually exclusive. `--workers 0`/`--version 0` diabaikan diam-diam. Format gambar tidak divalidasi. Prompt `[0-12]` di-hardcode. Kembali ke versi "auto" di menu interaktif tetap memakai versi lama. `KeyboardInterrupt` di submenu tidak ditangkap. `cdn_path_filter` tidak diekspos. `--version` dipakai untuk TruthVersion (tidak lazim, karena biasanya untuk versi aplikasi).
- Dampak: Skrip otomasi/CI menganggap run sukses padahal gagal, dan perilaku membingungkan.
- Rekomendasi: Gunakan `add_mutually_exclusive_group`, `choices=`, validator `type=` positif, exit code non-nol untuk kegagalan, dan rename menjadi `--truth-version` (alias lama tetap dipertahankan).
- Status Evaluasi:

### BLOK-61 — Version finder: fallback pihak ketiga, error ditelan, tulis non-atomik
- Kategori: Potensi Bug
- Severity: Sedang
- Lokasi: `src/version_finder.py`
- Deskripsi: Fallback ke `redive.estertion.win` (pihak ketiga). `find_version_fallback` memakai `except Exception: pass`. `versions.json` ditulis non-atomik. Default `10068510` di-hardcode. Cache non-dict menyebabkan `TypeError` yang tidak ditangkap.
- Rekomendasi: Log error fallback, tulis atomik, validasi tipe cache, dan dokumentasikan sumber pihak ketiga.
- Status Evaluasi:

---

## G. Tes, CI, dan Repositori

### BLOK-62 — Dua tes gagal di luar CI (bergantung lingkungan)
- Kategori: Tes/CI
- Severity: Sedang
- Lokasi: `tests/test_worker_policy.py` ~73, `tests/test_gui_settings_and_presets.py` ~230, `src/config.py` ~56–72
- Deskripsi:
  1. Di Python ≥3.13, tes mem-patch `os.sched_getaffinity=None`, padahal `os.process_cpu_count` memanggilnya secara internal sehingga terjadi `TypeError`. `available_cpu_count` hanya menangkap `OSError`.
  2. Tes mengharapkan `max_convert_workers == 4`, tetapi `load()` melakukan clamp ke jumlah CPU, sehingga tes gagal di host 2-core.
  CI hanya memakai Python 3.12 di runner dengan core cukup, sehingga masalah ini tersembunyi.
- Rekomendasi: Tangkap `(OSError, TypeError, AttributeError)`, mock `available_cpu_count` di tes, dan tambahkan matrix Python 3.13/3.14.
- Status Evaluasi:

### BLOK-63 — Workflow backup ke Google Drive bersifat destruktif dan supply-chain
- Kategori: Celah Keamanan
- Severity: Sedang
- Lokasi: `.github/workflows/backup-to-gdrive.yml`
- Deskripsi: `rclone sync --delete-excluded` mencerminkan repo dan menghapus file di Drive yang tidak ada di repo (termasuk file yang diubah manual). Ada fallback instalasi `curl | sudo bash`. Workflow tidak memiliki blok `permissions:` (token default bisa write). Actions tidak di-pin ke SHA. Berjalan di setiap push ke main.
- Dampak: Kehilangan data di Drive jika filter salah, dan risiko jika skrip instalasi disusupi.
- Rekomendasi: Gunakan `rclone copy` atau `--backup-dir`, instal rclone dari paket berversi + checksum, tambahkan `permissions: contents: read`, dan pin action ke SHA.
- Status Evaluasi:

### BLOK-64 — Dependensi dan cek dependensi
- Kategori: Coding Tidak Lazim
- Severity: Rendah
- Lokasi: `requirements.txt`, `pae_gui.py` `_check_core_dependencies` ~38
- Deskripsi: Hanya batas bawah versi (`>=`), sehingga build tidak reproducible dan UnityPy sering membawa perubahan besar. Cek dependensi startup hanya untuk `requests`, padahal UnityPy/Pillow wajib untuk fitur inti. `messagebox` fallback menelan semua exception.
- Rekomendasi: Tambahkan batas atas atau lock file, cek semua dependensi inti dengan pesan yang jelas.
- Status Evaluasi:

---

## Prioritas Perbaikan yang Disarankan

1. BLOK-01, BLOK-02 (UI bisa macet permanen)
2. BLOK-19 (path traversal)
3. BLOK-31, BLOK-32, BLOK-36 (output audio/skel salah atau hilang)
4. BLOK-11, BLOK-47 (integritas retry dan kehilangan state delta)
5. BLOK-41, BLOK-63 (keamanan unduhan DB dan workflow)
6. BLOK-62 (perbaiki tes agar CI menangkap regresi di Python baru)
