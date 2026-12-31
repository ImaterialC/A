**Created:** 12/2/2026 23:04:50  
**Updated:** 12/2/2026 23:12:00  
**Exported:** 12/2/2026 23:19:41  

## Gemini:

> 4 Neon High

Audit menyeluruh telah dilakukan terhadap seluruh kode sumber **`ImaterialC/Kyouka-Asset-Explorer-Beta`** (branch `main`, commit `70476bd730`, v1.0.19)\[imaterialc/kyouka-asset-explorer-beta\]. Seluruh temuan di bawah diverifikasi langsung dari berkas sumber di `src/`, `assets/`, dan skrip root, lalu dikelompokkan dalam blok evaluasi independen agar mudah ditinjau satu per satu.

## Ringkasan Temuan

| ID | Kategori | Keparahan | Lokasi Utama | Ringkasan Singkat |
| :--- | :--- | :--- | :--- | :--- |
| **KAE-01** | Bug | **Kritis** | `src/gui.py`, `src/dataminer.py` | Crash `AttributeError` (`BundleContentProfile.TEXT_STORY`) saat Delta Update + filter konten tertimpa `ALL` |
| **KAE-02** | Bug | **Kritis** | `src/gui.py` | `_start_master_db_update()` lupa mengoper `on_error` & tidak melepas koneksi SQLite sebelum `os.replace` di Windows |
| **KAE-03** | Bug | **Tinggi** | `src/preset_store.py`, `src/gui.py` | `cdn_path_filter` terbuang diam-diam saat simpan preset user, selalu kembali ke `*` |
| **KAE-04** | Bug | **Tinggi** | `src/dataminer.py` | Upgrade index teks Unity (`text_scan_version`) tidak pernah disimpan, memicu re-scan UnityPy berulang |
| **KAE-05** | Celah Keamanan | **Tinggi** | `src/files/bundle_file.py`, `src/asset_bundle.py` | Path Traversal / Arbitrary File Write dari `container` Unity & path manifest tanpa containment check |
| **KAE-06** | Bug | **Tinggi** | `src/delta_update.py` | Satu tabel yang hilang/berubah membatalkan seluruh ekspor translasi Delta dan mengunci antrean pending permanen |
| **KAE-07** | Celah Keamanan | **Sedang–Tinggi** | `src/db_updater.py` | `urlopen()` mengizinkan redirect downgrade `HTTPS → HTTP` / SSRF host lokal & download tanpa batas ukuran |
| **KAE-08** | Potensi Bug / Performa | **Sedang–Tinggi** | `src/delta_update.py` | Kompleksitas $O(R \times M)$ pada matching ID Delta & pembengkakan JSON monolitik `.kyouka_delta_state.json` |
| **KAE-09** | Bug / Integritas Data | **Sedang–Tinggi** | `src/dataminer.py`, `src/manifests/*.py` | `content_md5` hilang di `failed_tasks.json`, dibuang di `SoundManifest`/`MovieManifest`, & tidak dicek di sub-manifest |
| **KAE-10** | Bug | **Sedang** | `src/story_deserializer.py` | Dialog 2 karakter tanpa `BUSTUP` tergabung ke 1 pembicara; payload korup tidak memicu fallback `.raw` |
| **KAE-11** | Bug | **Sedang** | `src/cysp2skel.py` | Cache class-level `_default_base` stale lintas `output_dir`; truncation `anim_count & 0xFF` merusak varint `.skel` |
| **KAE-12** | Potensi Bug | **Sedang** | `src/version_finder.py` | Satu `requests.Session` dishare ke 10 thread, `head()` tidak ditutup, & penulisan `versions.json` non-atomik |
| **KAE-13** | Potensi Bug | **Sedang** | `src/mdb.py` | `?mode=ro` tanpa `immutable=1`, properti `c` tanpa lock, & risiko deadlock `__del__()` pada `threading.Lock` |
| **KAE-14** | Potensi Bug / Performa | **Sedang** | `src/metadata_catalog.py` | Memory leak strong-ref `MDB`, N+1 `PRAGMA table_info` di loop skill, & `OverflowError` integer >64-bit |
| **KAE-15** | Potensi Bug / Memori | **Sedang** | `src/files/bundle_file.py` | `BundleFile.__init__` memanggil `obj.read()` secara eager untuk seluruh objek sebelum filter dijalankan |
| **KAE-16** | Coding Tidak Lazim | **Rendah–Sedang** | `src/gui.py`, `sound_file.py`, `requirements.txt`, dll. | Monolith 344 KB, double-escaped `\n`, dead code, baris duplikat, kebocoran teks ID, & pin `UnityPy` usang |

---

## Blok Evaluasi Temuan

`​`​`markdown
### [KAE-01] Crash AttributeError di Delta Update Download & Konflik Content Profile
- Kategori: Bug
- Tingkat Keparahan: Kritis
- Lokasi: `src/gui.py` (`KyoukaAssetExplorerApp._download_delta_selection`), `src/bundle_content_index.py` (`BundleContentProfile`), `src/dataminer.py` (`Dataminer.download_cdn_assets`)
- Analisis Masalah:
  1. Di `_download_delta_selection()`, `run_settings` mengatur `asset_content_profile=BundleContentProfile.TEXT_STORY.value`. Padahal di `src/bundle_content_index.py`, nama anggota enum adalah `BundleContentProfile.TEXT_AND_STORY = "text_story"` — atribut `TEXT_STORY` tidak ada.
  2. Setelah crash tersebut diperbaiki pun, `_download_delta_selection()` memanggil `dm.download_cdn_assets(..., settings=changed_settings)`, sementara `download_cdn_assets()` secara paksa menimpa `run_settings.asset_content_profile = BundleContentProfile.ALL.value` dan `content_profile=BundleContentProfile.ALL.value` setiap kali ada `bundles`.
- Dampak:
  - Alur Delta Update langsung crash (`AttributeError`) begitu user menekan "Yes" pada dialog konfirmasi unduhan.
  - Secara desain, niat Delta Update untuk hanya memproses profil `text_story` tidak akan pernah aktif selama melewati `download_cdn_assets()`.
- Rekomendasi Perbaikan:
  - Ganti `BundleContentProfile.TEXT_STORY.value` menjadi `BundleContentProfile.TEXT_AND_STORY.value`.
  - Tambahkan parameter opsional `preserve_content_profile: bool = False` pada `download_cdn_assets()` agar panggilan Delta Update dapat mempertahankan profil `text_story`, sementara panggilan eksplisit dari Metadata UI tetap memaksa `ALL`.
`​`​`

`​`​`markdown
### [KAE-02] Dead Error Handler & Kegagalan File-Lock Windows pada Master DB Updater
- Kategori: Bug
- Tingkat Keparahan: Kritis
- Lokasi: `src/gui.py` (`KyoukaAssetExplorerApp._start_master_db_update`)
- Analisis Masalah:
  1. Fungsi lokal `_error(exc)` didefinisikan lengkap (termasuk reset cache, refresh status badge, dan penanganan `DatabaseUpdateCancelledError`), tetapi tidak dioper ke pemanggilan `self._run_in_background(_task, on_done=_done, show_log=True)` (hilang `on_error=_error`).
  2. Berbeda dengan `_start_delta_update()`, `_task()` di `_start_master_db_update()` tidak memanggil `Dataminer.reset_database_cache()` sebelum menjalankan `updater.ensure_latest(...)`.
- Dampak:
  - Di Windows, jika user sudah sempat membuka tab Metadata atau Spine (sehingga `Dataminer._mdb` menahan handle terbuka ke `master.db`), mengklik badge `Master DB:` untuk update akan gagal pada `os.replace(temporary, self.db_path)` dengan `PermissionError` (`WinError 5`/`32`).
  - Saat terjadi kegagalan atau pembatalan, `_error()` tidak pernah terpanggil: badge header tetap macet di `"Master DB: Checking… ⓘ"` dan pembatalan menampilkan popup error generik.
- Rekomendasi Perbaikan:
  - Panggil `Dataminer.reset_database_cache()` (dan kosongkan `self._dm` di bawah `self._dm_lock`) di awal `_task()` sebelum `updater.ensure_latest(...)`.
  - Perbaiki pemanggilan menjadi `self._run_in_background(_task, on_done=_done, on_error=_error, show_log=True)`.
`​`​`

`​`​`markdown
### [KAE-03] Field `cdn_path_filter` Hilang Diam-Diam Saat Menyimpan User Preset
- Kategori: Bug
- Tingkat Keparahan: Tinggi
- Lokasi: `src/preset_store.py` (`_normalize_preset`), `src/gui.py` (`_save_current_preset`, `_apply_saved_preset`)
- Analisis Masalah:
  `_save_current_preset()` memasukkan `"cdn_path_filter": self._cdn_path_filter_value()` ke payload `recipe`, dan `_apply_saved_preset()` membacanya kembali lewat `preset.get("cdn_path_filter", "*")`. Namun `_normalize_preset()` di `src/preset_store.py` membangun dictionary baru dengan daftar key tetap yang tidak menyertakan `"cdn_path_filter"`.
- Dampak:
  Setiap user preset yang disimpan selalu kehilangan filter root CDN (`a/`, `v/`, `b/`, `s/`, `m/`). Ketika preset dipakai ulang, filter CDN Path diam-diam berubah menjadi `*` (semua path CDN), berisiko mengunduh target di luar cakupan yang diinginkan user.
- Rekomendasi Perbaikan:
  - Tambahkan `"cdn_path_filter"` di `_normalize_preset()` dengan validasi terhadap daftar nilai sah `{"a/", "v/", "b/", "s/", "m/", "*"}` (default `"*"`).
  - Tambahkan unit test round-trip `save_user_preset` -> `load_user_presets` untuk memastikan `cdn_path_filter` tersimpan utuh.
`​`​`

`​`​`markdown
### [KAE-04] Upgrade `AssetInventory` Text Scan Tidak Pernah Tersimpan (Infinite Re-Scan)
- Kategori: Bug
- Tingkat Keparahan: Tinggi
- Lokasi: `src/dataminer.py` (`Dataminer.preview_targets` & `Dataminer._run_pipeline`)
- Analisis Masalah:
  Di kedua fungsi tersebut, kode dengan benar mendeteksi bahwa bundle perlu di-scan ulang saat skema text-scanner meningkat (`not inventory_contains or not text_scan_current` / `not contains_bundle(...) or not has_current_text_scan(...)`). Namun tepat sebelum menulis hasil inspeksi ke SQLite, kedua fungsi menjaga penulisan dengan `if not inventory_contains:` / `if not already_indexed:` (yang hanya mengecek keberadaan baris di tabel `bundles`, bukan `text_scan_version`).
- Dampak:
  Bundle yang sudah ada di inventory skema lama (`text_scan_version < UNITY_TEXT_SCAN_VERSION`) akan terus-menerus dibuka dan diparse ulang oleh UnityPy pada setiap Preview dan setiap Download tanpa pernah memperbarui tabel `unity_object_texts` maupun `text_scan_version`.
- Rekomendasi Perbaikan:
  - Ganti guard penulisan di `preview_targets()` dan `_run_pipeline()` menjadi `if not inventory_contains or not text_scan_current:` (karena `AssetInventory.index_bundle()` sudah bersifat upsert/replace atomik untuk satu `bundle_id`).
`​`​`

`​`​`markdown
### [KAE-05] Celah Path Traversal / Arbitrary File Write pada Unity Container & Manifest Path
- Kategori: Celah Keamanan
- Tingkat Keparahan: Tinggi
- Lokasi: `src/files/bundle_file.py` (`BundleFile.path`), `src/asset_bundle.py` (`AssetBundle.path`), `src/files/sound_file.py`, `src/files/movie_file.py`
- Analisis Masalah:
  1. `BundleFile.path` hanya men-sanitize nama file (`_sanitize_filename`), tetapi langsung menggabungkan `rel_parent = Path(str_path).parent` yang berasal dari `self.container` milik `.unity3d` ke `self._base_dir / rel_parent / self.name`. Jika `container` mengandung segmen `..` atau path absolut (mis. `C:/...` pada Windows), `pathlib` akan keluar dari `self._base_dir` (atau membuang `self._base_dir` sepenuhnya).
  2. `AssetBundle`, `SoundFile`, dan `MovieFile` juga menggabungkan `path` mentah dari manifest CSV (serta `raw_path` dari `failed_tasks.json`) ke `self._base_dir` tanpa verifikasi containment.
- Dampak:
  Saat mengekstrak `.unity3d` lokal pihak ketiga (melalui Local Converter) atau jika manifest/file terkorupsi atau dimodifikasi, program dapat membuat direktori dan menimpa file sembarang di luar folder output.
- Rekomendasi Perbaikan:
  - Buat helper terpusat `safe_resolve_under(base_dir: Path, relative_path: Path | str) -> Path` yang menolak path absolut, drive letter, dan komponen `..`, lalu memverifikasi `candidate.resolve().is_relative_to(base_dir.resolve())`.
  - Terapkan helper tersebut di `BundleFile.path`, `AssetBundle.path`, `SoundFile.path`, `MovieFile.path`, serta saat memuat `raw_path` dari `failed_tasks.json`.
`​`​`

`​`​`markdown
### [KAE-06] Satu Tabel Hilang di `master.db` Menggagalkan Seluruh Delta Translation Export Secara Permanen
- Kategori: Bug
- Tingkat Keparahan: Tinggi
- Lokasi: `src/delta_update.py` (`export_changed_master_translation_entries`)
- Analisis Masalah:
  Di dalam loop `for record in records:`, terdapat pengecekan:
  `if record.table not in tables: return 0, None`
  (serta `return 0, None` jika `rowid:` gagal di-parse atau `row is None` pada cabang tanpa primary key).
- Dampak:
  Jika `master.db` versi baru menghapus atau mengganti nama satu tabel sementara masih ada record pending untuk tabel itu di `.kyouka_delta_state.json`, seluruh ekspor JSON translasi langsung dibatalkan. Karena ekspor mengembalikan `None`, `resolve_master_translation_records()` tidak pernah dijalankan, sehingga record usang tersebut tetap bertahan di antrean dan mematahkan semua Delta export berikutnya secara permanen.
- Rekomendasi Perbaikan:
  - Ubah `return 0, None` saat `record.table not in tables` menjadi `continue` (dan catat peringatan/daftar skipped records) agar tabel valid lainnya tetap terekspor dan record tabel yang sudah tidak eksis bisa dibersihkan dari antrean pending.
`​`​`

`​`​`markdown
### [KAE-07] Celah Redirect Downgrade, SSRF, & Unbounded Download pada Custom Master DB URL
- Kategori: Celah Keamanan / Potensi Bug
- Tingkat Keparahan: Sedang–Tinggi
- Lokasi: `src/db_updater.py` (`master_db_source_details`, `DatabaseUpdater.__init__`, `inspect_remote`, `download_and_install`)
- Analisis Masalah:
  1. Validasi `scheme == "https"` hanya dilakukan di `master_db_source_details()`, bukan di `DatabaseUpdater.__init__()`.
  2. `inspect_remote()` dan `download_and_install()` memakai `urllib.request.urlopen()` default yang mengikuti HTTP 3xx redirect secara otomatis tanpa memvalidasi ulang target redirect — memungkinkan downgrade `HTTPS → HTTP` atau SSRF ke host lokal (`localhost`, `127.0.0.1`, `169.254.x.x`).
  3. Tidak ada batas maksimum ukuran unduhan saat `Content-Length` tidak dikirim, dan `urlopen()` memblokir thread sampai socket timeout tanpa merespons `cancel_event`.
- Dampak:
  Custom URL yang tidak tepercaya atau terkompromi dapat menurunkan keamanan koneksi ke plaintext HTTP, mengakses layanan jaringan lokal, atau memenuhi disk user dengan stream tak terbatas.
- Rekomendasi Perbaikan:
  - Gunakan `requests` (konsisten dengan `downloader.py`) dengan `allow_redirects=False` atau custom redirect validator yang memastikan setiap hop tetap `https://` dan bukan IP loopback/link-local/private.
  - Terapkan batas ukuran maksimal yang masuk akal (mis. 512 MiB) saat membaca chunk dan lakukan validasi skema di dalam `DatabaseUpdater.__init__()`.
`​`​`

`​`​`markdown
### [KAE-08] Bottleneck Performa $O(R \times M)$ & Pembengkakan `.kyouka_delta_state.json`
- Kategori: Potensi Bug / Performa
- Tingkat Keparahan: Sedang–Tinggi
- Lokasi: `src/delta_update.py` (`prepare_delta_plan`, `_load_state`, `_save_state`)
- Analisis Masalah:
  1. Blok penghitungan `matched_master_ids` melakukan loop bersarang: untuk setiap record di `active_master_changes` dan setiap kolom ID, kode melakukan scan linear terhadap seluruh `db_candidates` (yang berisi seluruh `current_list`, ~100.000+ entri manifest) dengan `any(evidence.startswith(expected) ...)`.
  2. `.kyouka_delta_state.json` menyimpan seluruh daftar `manifest_targets` (~100.000+ objek) dan seluruh hash baris `master_records` (hingga 250.000 baris/tabel untuk 30+ tabel) dalam satu berkas JSON pretty-printed (`indent=2`), yang dibaca dan ditulis ulang sepenuhnya setiap operasi Delta.
- Dampak:
  Pada pembaruan patch besar (ribuan baris DB berubah), loop $O(R \times M)$ dapat mencapai ratusan juta iterasi Python (membuat proses Delta tampak hang), dan berkas JSON puluhan hingga ratusan MB berisiko memicu lonjakan RAM tinggi serta I/O lambat.
- Rekomendasi Perbaikan:
  - Pra-indeks semua prefix bukti yang benar-benar muncul dari `db_candidates` (hanya yang memiliki `target.evidence`) ke dalam satu `set[str]` dalam satu pass $O(M)$, sehingga pengecekan `matched_master_ids` turun menjadi $O(1)$ per ID.
  - Pertimbangkan memindahkan penyimpanan state Delta ke SQLite (mirip `AssetInventory`) atau minimal gunakan JSON kompak tanpa `indent=2` dengan struktur kolom ringkas.
`​`​`

`​`​`markdown
### [KAE-09] Integritas `content_md5` Tidak Konsisten di Retry, Sound/Movie Manifest, & Sub-Manifest
- Kategori: Bug / Celah Integritas Data
- Tingkat Keparahan: Sedang–Tinggi
- Lokasi: `src/dataminer.py` (`_failed_record_for_target`, `_handle_download_result`, `retry_failed`), `src/manifests/sound_manifest.py`, `src/manifests/movie_manifest.py`, `src/manifests/abstract_manifest.py`
- Analisis Masalah:
  1. `failed_tasks.json` hanya menyimpan `hash` (token pool CDN 16-hex) dan tidak menyimpan `content_md5` (digest 32-hex). Saat `retry_failed()` membuat ulang `AssetBundle`, `content_md5` kosong sehingga pengecekan MD5 saat unduh ulang dan verifikasi `raw_is_current` untuk retry konversi terlewati sepenuhnya.
  2. `SoundManifest._read()` dan `MovieManifest._read()` membuang kolom ke-2 (`_old_hash` yang merupakan MD5 32-hex) alih-alih menyimpannya sebagai `content_md5`, padahal `AbstractManifestFile.download()` sudah siap memverifikasinya.
  3. `AssetManifest._read()` menyimpan `hash_` sub-manifest ke `Manifest._hash`, tetapi `AbstractManifest.download()` tidak meneruskan `expected_md5` ke `dl.download(...)`.
- Dampak:
  File hasil retry atau unduhan audio/video/sub-manifest yang korup namun berukuran sama (byte-length match) tidak akan terdeteksi dan tetap dianggap valid.
- Rekomendasi Perbaikan:
  - Simpan `"content_md5": getattr(item, "content_md5", "")` di record `failed_tasks.json` dan teruskan kembali saat rekonstruksi di `retry_failed()`.
  - Simpan kolom MD5 32-hex dari `soundmanifest` dan `movie2manifest` sebagai `content_md5` di `SoundFile` dan `MovieFile`, serta teruskan `expected_md5` yang valid (jika 32-hex) pada `AbstractManifest.download()`.
`​`​`

`​`​`markdown
### [KAE-10] Penggabungan Dialog Lintas Karakter & Silent Corruption di `story_deserializer.py`
- Kategori: Bug
- Tingkat Keparahan: Sedang
- Lokasi: `src/story_deserializer.py` (`CommandId`, `deserialize_story_raw`, `deserialize_story`)
- Analisis Masalah:
  1. Di `deserialize_story()`, blok dialog baru (`num += 1`) hanya dibuat saat bertemu `CommandId.BUSTUP`. Jika ada dua perintah `CommandId.PRINT` berurutan dari pembicara berbeda tanpa `BUSTUP` di antaranya (mis. narasi, suara off-screen, atau perubahan ekspresi `FACE`), `cmd.setdefault("name", args[0])` mempertahankan nama karakter pertama lalu menggabungkan teks karakter kedua ke `cmd["text"]`.
  2. Di `deserialize_story_raw()`, perintah tanpa argumen (`len(raw_command) <= 1`) dibuang, dan kondisi `length < 0` atau `fs + length > total_len` hanya `break` diam-diam tanpa melempar exception. Karena `BundleFile._extract_text()` hanya menulis fallback `.raw` saat exception dilempar, file korup/terpotong malah tersimpan sebagai `.json` rusak tanpa backup `.raw`.
  3. `CommandId.UNKNOWN = 112` memakai nilai numerik positif yang dapat bertabrakan dengan Command ID baru dari update game.
- Dampak:
  Hasil ekstraksi `.json` untuk beberapa skenario cerita dapat mencampur dialog dua karakter berbeda di bawah satu nama pembicara, atau menghasilkan JSON terpotong tanpa peringatan/fallback `.raw`.
- Rekomendasi Perbaikan:
  - Mulai blok baru (atau simpan daftar list event dialog berurutan) setiap kali nama pembicara pada `CommandId.PRINT` berubah atau setiap kali `CommandId.PRINT` dipanggil.
  - Lempar `ValueError` saat `length < 0` atau `fs + length > total_len` agar fallback `.raw` di `BundleFile._extract_text()` aktif secara andal.
  - Gunakan sentinel negatif (mis. `-2`) untuk `CommandId.UNKNOWN` dan simpan ID mentahnya bila diperlukan.
`​`​`

`​`​`markdown
### [KAE-11] Stale Class-Level Cache & 1-Byte Overflow di `Cysp2Skel`
- Kategori: Bug
- Tingkat Keparahan: Sedang
- Lokasi: `src/cysp2skel.py` (`Cysp2Skel._default_base`, `get_default_base`, `get_skeleton_buffer`)
- Analisis Masalah:
  1. `Cysp2Skel._default_base` adalah atribut class berupa `BufferedReader` stateful yang tidak pernah di-reset saat `output_dir` berubah atau saat `Dataminer.reset_database_cache()` dipanggil, dan tidak aman untuk akses konkuren.
  2. Baris `skel.write(bytes([anim_count & 0xFF]))` memotong `anim_count` menjadi 1 byte. Dalam format biner Spine `.skel`, jumlah animasi memakai encoding unsigned varint (nilai >= 128 membutuhkan 2 byte, bukan 1 byte).
  3. Lookup `base_unit_id = str(unit_id // 100) + "01"` selalu memaksa akhiran `"01"` sebelum mengecek `str(unit_id)` langsung, yang dapat gagal pada ID enemy di `unit_enemy_data` (sering berakhiran `00` atau `02`).
- Dampak:
  - Setelah mengganti folder output di Settings atau memperbarui file `.cysp` base, builder masih memakai buffer base lama dari memori.
  - Unit dengan total animasi >= 128 akan menghasilkan file `.skel` korup secara diam-diam.
- Rekomendasi Perbaikan:
  - Simpan cache base sebagai `bytes` immutable per `self._cysp_dir` (instance-level), bukan `BufferedReader` class-level.
  - Cek `str(unit_id)` terlebih dahulu sebelum fallback ke `base_unit_id`.
  - Tulis `anim_count` memakai encoder varint (sisipkan sebelum bagian animasi atau bangun buffer bagian header + varint(anim_count) + payload animasi agar tidak dibatasi 1 byte).
`​`​`

`​`​`markdown
### [KAE-12] `requests.Session` Shared Lintas Thread & Penulisan Non-Atomik `versions.json`
- Kategori: Potensi Bug / Concurrency
- Tingkat Keparahan: Sedang
- Lokasi: `src/version_finder.py` (`find_version`, `_probe_url`, `get_latest_version`)
- Analisis Masalah:
  1. `find_version()` membagikan satu objek `requests.Session` ke `ThreadPoolExecutor(max_workers=10)`, padahal `requests.Session` tidak thread-safe (berlawanan dengan `src/downloader.py` yang secara eksplisit memakai `threading.local()`).
  2. `_probe_url()` tidak memakai `with session.head(...) as resp:` dan tidak memeriksa `cancel_event`, sehingga permintaan cancel dapat tertahan hingga 1 batch (30 URL) selesai.
  3. `versions.json` ditulis langsung via `path.write_text(...)` tanpa pola file sementara + `os.replace`.
- Dampak:
  Berisiko memicu race condition internal `urllib3`/cookie jar saat deteksi versi paralel, respons cancel lambat, dan risiko `versions.json` terpotong jika aplikasi ditutup mendadak.
- Rekomendasi Perbaikan:
  - Gunakan `threading.local()` untuk `requests.Session` per thread pekerja di `find_version()`, tutup respons dengan `with`, cek `cancel_event` sebelum tiap request, dan simpan `versions.json` secara atomik (`.tmp` + `os.replace`).
`​`​`

`​`​`markdown
### [KAE-13] Risiko Concurrency, Lock Deadlock, & WAL Sidecar pada Wrapper `MDB`
- Kategori: Potensi Bug / Concurrency
- Tingkat Keparahan: Sedang
- Lokasi: `src/mdb.py` (`MDB.__init__`, `MDB.c`, `MDB.iter_batches`, `MDB.__del__`)
- Analisis Masalah:
  1. Koneksi SQLite dibuka dengan `file:{uri_path}?mode=ro` tanpa `&immutable=1`, sehingga tetap bisa mencoba menyentuh/membuat sidecar `-wal`/`-shm` atau gagal jika file berasal dari snapshot WAL di folder read-only.
  2. Properti publik `mdb.c` mengembalikan `self._c` (cursor mentah) tanpa perlindungan `self._lock` pada koneksi `check_same_thread=False`.
  3. `self._lock` memakai `threading.Lock()` (non-reentrant); jika GC menjalankan `__del__()` -> `self.close()` pada thread yang sedang memegang `self._lock`, terjadi deadlock.
  4. `iter_batches()` melepaskan `self._lock` di sela `yield`, sehingga cursor aktif tetap berada pada koneksi yang sama saat thread lain dapat mengeksekusi query atau menutup koneksi.
- Dampak:
  Potensi sidecar `-wal`/`-shm` yang tidak diinginkan, crash SQLite jika properti `c` dipakai lintas thread, atau deadlock langka saat GC.
- Rekomendasi Perbaikan:
  - Gunakan `?mode=ro&immutable=1` untuk pembacaan snapshot `master.db` statis (dengan fallback `?mode=ro` hanya bila diperlukan).
  - Ganti `threading.Lock()` menjadi `threading.RLock()`, dan pertimbangkan menghapus/mendeprekasi eksposur langsung `self._c` tanpa lock.
`​`​`

`​`​`markdown
### [KAE-14] Memory Leak, N+1 Query PRAGMA, & `OverflowError` Integer SQLite di `MetadataCatalog`
- Kategori: Potensi Bug / Performa
- Tingkat Keparahan: Sedang
- Lokasi: `src/metadata_catalog.py` (`_japanese_fields_cache_by_database`, `search`, `_search_unit_skills`, `_TITLE_COLUMNS`)
- Analisis Masalah:
  1. `_japanese_fields_cache_by_database: dict[MDB, ...]` memegang strong reference ke setiap instance `MDB`. Jika pemanggil (CLI/skrip/test) membuat `MDB` baru tanpa memanggil `clear_japanese_text_cache()`, objek `MDB` dan koneksi SQLite tidak pernah di-GC.
  2. Di dalam loop `for mapping, slot, base_skill_id in matched_slots:` pada `_search_unit_skills()`, kode memanggil `self._columns("skill_data", tables)` (menjalankan `PRAGMA table_info("skill_data")`) berulang kali meskipun `skill_schema` sudah diambil sebelum loop. Selain itu, mode `browse=True` pada `"Unit skills"` langsung masuk ke query `LIKE '%%'` dengan fetch `unit_skill_data` hingga 10.000 baris dan N+1 query per slot/action.
  3. Di `search()` dan `_search_unit_skills()`, jika user mengetik string angka sangat panjang (>19 digit, melewati batas signed 64-bit SQLite), `int(needle)` yang dilewatkan ke parameter SQLite akan melempar `OverflowError`.
  4. `"skill_name"` terduplikasi dua kali di `_TITLE_COLUMNS`.
- Dampak:
  Kebocoran memori/handle file pada penggunaan berulang, latensi pencarian skill tinggi saat browsing, dan crash `OverflowError` pada input angka panjang.
- Rekomendasi Perbaikan:
  - Gunakan `weakref.WeakKeyDictionary` untuk `_japanese_fields_cache_by_database`.
  - Pindahkan perhitungan `ref_columns` dari `skill_schema` ke luar loop di `_search_unit_skills()`.
  - Batasi konversi `int(needle)` untuk parameter SQLite hanya jika `-(2**63) <= val < 2**63`.
`​`​`

`​`​`markdown
### [KAE-15] Pembacaan Eager `obj.read()` di `BundleFile.__init__` Memboroskan RAM & CPU
- Kategori: Potensi Bug / Performa & Memori
- Tingkat Keparahan: Sedang
- Lokasi: `src/files/bundle_file.py` (`BundleFile.__init__`, `BundleFile.extract`), `src/asset_bundle.py` (`AssetBundle._read`, `extract_matching`)
- Analisis Masalah:
  Di akhir `BundleFile.__init__()`, terdapat:
  `self._name = self.name`
  `self._path = self.path`
  Karena `self.name` dan `self.path` mengakses `self.data`, pemanggilan ini memaksa `self._object.read()` berjalan langsung pada saat pembuatan daftar objek di `AssetBundle._read()` untuk **semua** `Texture2D`, `Sprite`, dan `TextAsset` dalam bundle — bahkan sebelum `matches_content_profile()` atau `file_filter` menyaring objek yang diinginkan. Selain itu, saat `extract()` mengubah `self._image_format = settings.image_format`, atribut `self._name`/`self._path` yang terlanjur diisi di `__init__` menjadi usang (meski properti tetap membaca secara dinamis).
- Dampak:
  Saat mengekstrak bundle besar yang berisi banyak tekstur tetapi user hanya memfilter teks atau satu aset tertentu, seluruh objek tetap didekode dan ditahan di RAM secara bersamaan sampai `extract_matching()` selesai.
- Rekomendasi Perbaikan:
  - Hapus penugasan eager `self._name = self.name` dan `self._path = self.path` di `BundleFile.__init__()` (properti `name` dan `path` sudah memenuhi kontrak `Protocol`).
  - Lakukan pengecekan `self.type` / profil terlebih dahulu sebelum memanggil `obj.read()` pada objek tekstur yang akan di-skip.
`​`​`

`​`​`markdown
### [KAE-16] Coding Tidak Lazim, Dead Code, & Inkonsistensi Kualitas Kode
- Kategori: Coding Tidak Lazim / Maintainability
- Tingkat Keparahan: Rendah–Sedang
- Lokasi: `src/gui.py`, `src/files/sound_file.py`, `src/files/bundle_file.py`, `src/glossary.py`, `pae_gui.py`, `src/dataminer.py`, `requirements.txt`
- Analisis Masalah:
  1. Monolith GUI (`src/gui.py` ~344 KB): seluruh tab, tooltip, dialog, dan orkestrasi background berada dalam satu file/kelas raksasa, menyulitkan pengujian dan memicu regresi seperti KAE-01 & KAE-02.
  2. Double-escaped newline literal & dead code di `src/gui.py`: dialog `"Confirm Quick Download"` di `_start_preview()` menulis `\\n` (menampilkan karakter `\n` literal di UI); method `_set_preview_text()` merujuk `self.preview_text` yang sudah tidak ada; `_show_help()` menomori dua bagian sebagai `"3."` (`"3. CDN Manifest Browser"` dan `"3. Local Converter"`, melompati `"4."`); `_save_log()` tidak membungkus `write_text()` dalam `try/except OSError`.
  3. Kebocoran bahasa Indonesia pada codebase yang ditargetkan English-only: `"=== RINGKASAN ({status_txt}) ==="` (`src/gui.py`), `"Badge / title profil pemain"` (`src/glossary.py`), dan `"lalu klik dua kali 'run_gui.bat'"` (`pae_gui.py`).
  4. Baris duplikat identik & glob tanpa escape di `src/files/sound_file.py`: list comprehension `matched_files = [file for file in matched_files if file.is_file() and file.stat().st_size > 0]` tertulis dua kali berturut-turut, dan `extract_dir.glob(f"{self.path.stem};*.wav")` tidak memakai `glob.escape(self.path.stem)`.
  5. Typo properti publik & import inkonsisten di `src/files/bundle_file.py`: nama properti `extention` (seharusnya `extension`), serta mencampur import absolut `from src.story_deserializer import deserialize_story` dengan relative import `from ..config import ...`.
  6. Mutasi global state: `Config.image_format`, `Config.disable_multiprocessing`, dan `Dataminer._mdb` / `_cysp2skel` disimpan sebagai state global/class-level yang dimutasi langsung dari GUI/CLI.
  7. Versi minimum `UnityPy` usang di `requirements.txt`: tertulis `UnityPy>=1.10.18`, padahal `src/config.py` menetapkan `FALLBACK_UNITY_VERSION = "6000.0.58f2"` (Unity 6) yang membutuhkan `UnityPy>=1.25.0`.
- Dampak:
  Meningkatkan risiko regresi saat refactoring, pesan UI/log tidak konsisten, potensi salah cocok file WAV bila nama file mengandung karakter `[`/`]`, dan instalasi bersih dari `requirements.txt` bisa memasang `UnityPy` yang tidak kompatibel dengan aset Unity 6.
- Rekomendasi Perbaikan:
  - Perbaiki bug minor teks/dead code/duplikasi baris dan naikkan pin `UnityPy>=1.25.0` di `requirements.txt`.
  - Pecah `src/gui.py` secara bertahap per tab/domain (Download, Metadata, Delta, Settings, Dialogs) dan pindahkan state mutable `Config`/`Dataminer` ke instance-level.
`​`​`

---

### Catatan Prioritas Evaluasi
Jika ingin langsung dieksekusi sebagai batch perbaikan pertama, **KAE-01**, **KAE-02**, **KAE-03**, **KAE-04**, dan **KAE-06** adalah bug fungsional nyata dengan perbaikan paling cepat dan dampak paling besar bagi pengguna harian, diikuti **KAE-05** dan **KAE-07** untuk pengerasan keamanan I/O dan jaringan.

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
