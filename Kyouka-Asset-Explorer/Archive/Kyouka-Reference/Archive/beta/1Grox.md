**Created:** 12/2/2026 23:09:19  
**Updated:** 12/2/2026 23:17:16  
**Exported:** 12/2/2026 23:18:16  

## Response:
Saya akan meninjau repositori itu secara menyeluruh—struktur, alur datamine, dan pola kode yang rawan bug atau celah.

Repo sudah ter-clone. Saya memindai pola berbahaya dulu, lalu menelusuri modul inti (download, path, SQL, deserialisasi).

Tinjauan statis pada default branch [ImaterialC/Kyouka-Asset-Explorer-Beta](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta) (`70476bd`). Tidak ada `eval`/`exec`/`pickle`/`shell=True`. SQL katalog memakai parameter dan identifier di-quote. Celah yang nyata ada di batas path, unduhan, dan data pihak ketiga.

## Tinggi

**H1 — Path manifest tidak dikurung di folder output**  
`src/asset_bundle.py:104-118`, `src/files/sound_file.py:41-44`, `src/files/movie_file.py:41-44`, `src/manifests/sound_manifest.py:38-46`, `src/manifests/movie_manifest.py:38-46`

Path CSV digabung mentah dengan `base_dir`. Di `pathlib`, operand absolut menggantikan base (`base / Path("/tmp/x")` → `/tmp/x`), dan `..` lolos dari `resolve()`. Nama `.._evil.unity3d` juga lolos: prefix sebelum `_` dipakai sebagai folder, jadi tujuan menjadi `<output>/../assetbundle/`.

Berlaku untuk AssetBundle, `.awb`, dan `.usm`. Manifest resmi biasanya bersih, tetapi file lokal yang di-skip (`SKIP_ANY`) atau manifest yang sudah diubah ikut dipercaya. Dampaknya: tulis file di luar folder output.

**H2 — Container Unity menulis di luar output**  
`src/files/bundle_file.py:26-28`, `src/files/bundle_file.py:151-157`

`_sanitize_filename()` hanya membersihkan nama file. `container` tidak. Prefix `assets/_elementsresources/resources` diganti `a`, lalu `..` tetap dipakai:

- `assets/_elementsresources/resources/../../../../tmp/pwn` → `/tmp/<asset>`
- `../../etc/cron.d/evil` → `/etc/cron.d/<asset>`

GUI memang membuka `.unity3d` lokal. Bundle yang dibuat khusus bisa menimpa file di luar folder output saat ekstraksi gambar/teks.

**H3 — Unduhan tidak dibatasi ukurannya**  
`src/downloader.py:192-210`, `src/db_updater.py:486-510`

Body HTTP dibaca sampai habis. `expected_size` / `Content-Length` dicek setelah semua byte tertulis, bukan saat streaming. Tidak ada plafon ukuran. Satu respons besar (CDN, redirect, atau URL Master DB kustom) dapat memenuhi disk sebelum MD5/ukuran gagal.

## Sedang

**M1 — Master DB pihak ketiga tanpa autentikasi**  
`src/db_updater.py:20-37`, `src/db_updater.py:231-259`, `src/db_updater.py:335-363`, `src/db_updater.py:536-547`

URL kustom hanya dicek skemanya `https` plus ada hostname. Bukan allowlist. `urlopen` mengikuti redirect (termasuk turun ke `http://`) dan mengizinkan IP privat/`localhost`. Tidak ada plafon ukuran, tidak ada pin SHA-256. SHA-256 dihitung lalu hanya disimpan.

Validasi struktural (`quick_check`, ≥50 tabel, dua tabel Spine) mudah dipenuhi DB palsu. ETag atau ukuran yang berubah memaksa unduh ulang walaupun versi sama (`src/db_updater.py:356-361`), jadi ETag tidak stabil menyebabkan unduh penuh setiap cek. Jika penulisan `meta.json` gagal setelah `os.replace`, DB sudah terganti tetapi pemanggil menerima error.

**M2 — `master.db` di CWD diadopsi otomatis**  
`src/dataminer.py:505-524`, `src/dataminer.py:537-548`, `src/gui.py:3264-3270`

Kalau `master.db` kanonis tidak valid, kandidat `Path.cwd()/master.db` disalin dan diaktifkan tanpa konfirmasi. `Dataminer.download_mdb()` selalu memakai Robo Ninon dan mengabaikan provider kustom; properti `.mdb` memakai `for_settings()`. Dua jalur ini tidak sama.

**M3 — TruthVersion mudah keliru dan kemudian di-cache**  
`src/version_finder.py:39-56`, `src/version_finder.py:59-68`, `src/version_finder.py:111-140`

`requests.Session` yang sama dipakai 10 thread (`pool.map`). Session tidak thread-safe, jadi status 200/404 bisa tertukar. Probe naik per +10 dari basis; versi di antara langkah itu tidak terlihat jika `redive.estertion.win` gagal. JSON fallback tidak ditandatangani. Nilai apa pun yang menang ditulis ke `versions.json` (bukan tulis atomik) dan menjadi lantai pencarian berikutnya. Cancel di tengah probe juga bisa menyimpan versi perantara sebagai “terbaru”.

**M4 — Integritas berkas tidak merata**  
`src/downloader.py:124-154`, `src/manifests/abstract_manifest.py:91-109`

`SKIP_ANY` menganggap setiap berkas non-kosong valid. Pada mode `SKIP`, jika `expected_size == 0` dan MD5 kosong, berkas lokal apa pun yang non-kosong di-skip. Unduhan manifest tidak mengirim `expected_md5`. MD5 konten hanya untuk AssetBundle, dan MD5 tidak tahan collision. Parser CSV (`split(",")`) di `src/manifests/manifest.py:59-72` (juga sound/movie/asset manifest) melempar `int(size)` tanpa isolasi baris: satu baris rusak menggagalkan seluruh manifest.

**M5 — `image_format` bisa menjadi traversal**  
`src/cli.py:238-245`, `src/config.py:365-366`, `src/files/bundle_file.py:131-133`, `src/files/bundle_file.py:192-193`

GUI membatasi `.png/.webp/.jpg` hanya saat simpan dari Settings. CLI dan `RuntimeSettings.load()` tidak. Nilai `.png/../../../tmp/x` digabung ke nama aset dan diperlakukan `pathlib` sebagai beberapa komponen path. `load()` juga membuang seluruh konfigurasi dan kembali ke default jika satu field gagal di-cast, tanpa pesan.

**M6 — Spine: path, cache, dan parser rapuh**  
`src/cysp2skel.py:80-93`, `src/cysp2skel.py:145-182`, `src/cysp2skel.py:198-218`, `src/dataminer.py:494-502`

`motion_type` / `prefab_id` dari DB masuk ke path (`dir / f"{prefab}_BATTLE.cysp"`). `../` keluar dari folder spine; akhiran `_BATTLE.cysp` membatasi nama file yang terbuka, tetapi ini tetap path traversal baca. `_default_base` dan buffer-nya cache tingkat kelas dan tidak dihapus `reset_database_cache()`, jadi `.cysp` yang baru diekstrak tidak dipakai. Pembaca varint tidak menangani EOF (`struct.unpack` pada `b""`). Jumlah animasi ditulis satu byte (`& 0xFF`); nilai ≥128 merusak varint, nilai ≥256 terpotong.

**M7 — Race koneksi SQLite**  
`src/mdb.py:40-67`

`iter_batches()` membuat cursor, melepas lock, lalu `fetchmany` di lock terpisah. `fetchall()` thread lain bisa `execute` pada koneksi yang sama dan membatalkan cursor. Katalog metadata melakukan ini dari worker GUI.

**M8 — Cancel konversi tidak menghentikan proses**  
`src/dataminer.py:360-393`

`future.cancel()` tidak membunuh proses yang sudah jalan. `threading.Event` tidak terlihat di child `spawn`. Cancel menunggu job yang sudah masuk pool selesai.

**M9 — ReDoS pada filter regex**  
`src/files/file_container.py:69-76`

Filter GUI/CLI/preset dikompilasi sebagai regex tanpa timeout. Pola katastrofik di banyak nama manifest/bundle menggantung proses. Mode literal aman karena memakai `re.escape`.

## Rendah / tidak lazim

| ID | Lokasi | Temuan |
|---|---|---|
| L1 | `src/files/bundle_file.py:11` | Import absolut `from src.story_deserializer`, bukan relatif. Rapuh di luar root repo. |
| L2 | `src/story_deserializer.py:141-165` | Dua kursor (`fs` dan `i`) tidak sejajar. Loop dalam menelan byte sampai length ≤ 0. Perintah story bisa terpotong atau tertukar. Tidak ada fixture biner di tes. |
| L3 | `src/files/sound_file.py:91-97`, `127-142` | `glob(f"{stem};*.wav")` memakai stem mentah (metakarakter glob). Filter non-kosong diduplikasi dua kali. |
| L4 | `src/cysp2skel.py:16-125` | `_unit_class_data` global; sudah di-reset saat ganti DB, tetapi `_default_base` tidak. |
| L5 | `src/downloader.py:84-86` | Adapter `http://` terpasang dan redirect diikuti. Host CDN tetap HTTPS, jadi dampaknya kecil. |
| L6 | `.github/workflows/backup-to-gdrive.yml:81-88` | `rclone sync --delete-excluded` bisa menghapus objek Drive yang tidak lolos filter. Secret tidak ikut tercetak. |
| L7 | `run_gui.bat:87`, `run_gui.sh:41` | `pip install UnityPy` tanpa hash/pin atas. `requirements.txt` hanya batas bawah. |
| L8 | `src/asset_bundle.py:121-123` | Pool token manifest tidak dipaksa hex sebelum masuk URL. |
| L9 | `src/files/sound_file.py:113`, `src/files/movie_file.py:107` | Subprocess berbentuk argv (bukan shell). Aman dari injeksi; proses anak tidak di-kill sebagai grup saat timeout. |

## Yang sudah benar

Query pencarian inventory meng-escape `%`/`_` dan memakai parameter (`src/asset_inventory.py:463-501`). Identifier SQLite di-quote dengan `"` ganda (`src/metadata_catalog.py:364-366`). Unduhan bundle menulis `.part` lalu `os.replace`, dengan MD5 opsional. SQLite dibuka `mode=ro` lewat URI yang di-quote. Tool eksternal dipanggil tanpa shell. Tidak ada deserialisasi pickle dari jaringan.

## Perbaikan yang paling mengurangi risiko

1. Tolak path absolut dan `..` setelah `resolve()`, dan wajibkan `is_relative_to(output_dir)` sebelum menulis unduhan maupun hasil ekstrak. Sanitasi juga `container` dan prefix nama.
2. Batasi ukuran saat streaming; jangan menulis lebih dari `expected_size` atau plafon keras.
3. Pin HTTPS + host untuk Master DB, tolak redirect lintas host/skema, dan verifikasi SHA-256. Jangan mengadopsi `master.db` dari CWD tanpa konfirmasi.
4. Jangan berbagi `requests.Session` antar thread. Naikkan TruthVersion per +1 (atau percaya satu sumber yang ditandatangani), dan tulis cache secara atomik.
5. Allowlist `image_format` di `RuntimeSettings.load()` dan CLI, sama seperti GUI.



---
Powered by [Grok Exporter](https://www.grokexporter.com)