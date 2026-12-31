### USER
https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta
ini adalah program untuk melakukan datamine,

anda diminta untuk memeriksa menyeluruh untuk menemukan bug, potensi bug, coding yang tidak lazim atau celah dalam program ini, hasil berupa block yang nanti akan di evaluasi.

### ASSISTANT
Sandbox punya akses jaringan — saya akan unduh snapshot repo (commit terbaru `42a0b1f`, rilis 1.0.14) dan audit secara lokal agar menyeluruh.
Berhasil mengunduh repositori (branch `main`, commit terbaru 2 Des 2026, v1.0.14). Sekarang saya akan melakukan analisis statis menyeluruh dan membaca semua modul secara manual.
# Audit Menyeluruh — Kyouka-Asset-Explorer-Beta

**Blok 0 — Cakupan & Metode Audit**

```
OBJEK      : ImaterialC/Kyouka-Asset-Explorer-Beta @ main
COMMIT     : 70476bd7304d1393ac38a40ee9f61de09aba31ac (Merge PR #38, versi 1.0.19)
CATATAN    : Snapshot web GitHub pertama tersaji stale (42a0b1f / README 1.0.14);
             audit final dipatok ke SHA di atas via API + codeload.
CAKUPAN    : Seluruh 40 modul src/ (~15.500 baris), assets/*.py, launcher .bat/.sh,
             workflow CI, filter backup, dan kontras klaim LEDGER/README vs kode.
METODE     : (1) Baca statis penuh per modul; (2) pyflakes 4.0.3; (3) compileall;
             (4) pytest 241 tes non-GUI → 241 passed (4 modul GUI di-skip: sandbox
             tanpa _tkinter); (5) eksekusi targeted untuk membuktikan bug;
             (6) probe CDN live (manifest_assetmanifest @10071800, 47 manifest).
BATAS      : Perilaku Windows-only (sqlite file-lock, Tk modal) tidak bisa direproduksi
             di sandbox Linux; ditandai "statis, perlu konfirmasi Windows".
```

---

## A. BUG TERKONFIRMASI (dieksekusi / bukti kuat)

**Blok KAE-01 — Evidence "combined" tidak pernah terpicu di alur nyata (kontrak inti rusak)** `[HIGH]`

```
LOKASI   : src/metadata_unity_links.py:178-199 (_candidate_matches_bundle)
           src/metadata_asset_links.py:550-562 (iter_manifest_asset_matches → path LOKAL)
           src/dataminer.py:803-809, 1402-1411, 2737-2746 (inventory raw_path = CDN)
BUKTI    : Kandidat CDN memakai path layout lokal ("a/storydata/assetbundle/x.unity3d"),
           sedangkan inventory menyimpan raw_path CDN ("a/storydata_x.unity3d").
           Perbandingan identitas membandingkan dua domain path berbeda → tidak pernah equal.
           Dieksekusi: dengan path lokal → 2 baris terpisah (exact_text_match +
           identifier_candidate); dengan path CDN → "combined".
           Tests/test_metadata_unity_links.py memalsukan raw_path inventory dalam layout
           LOKAL sehingga bug tertutupi (test green ≠ integrasi benar).
DAMPAK   : Level evidence "combined" dan "identifier_and_object_match" yang diiklankan
           README/LEDGER §9 mustahil muncul di GUI. Kontradiksi langsung dengan LEDGER
           yang mewajibkan identitas manifest/path/hash sama.
FIX      : Normalisasi kedua sisi ke satu domain (simpan cdn_path di kandidat, atau
           bandingkan candidate.path terhadap bundle.local_path, bukan raw_path).
           Tambah tes integrasi yang memakai AssetBundle.raw_path asli.
VERIF    : DIEKSEKUSI (reproduksi dua-domain).
```

**Blok KAE-02 — Tombol update Master DB mengganti file saat koneksi SQLite masih terbuka** `[HIGH]`

```
LOKASI   : src/gui.py:3241-3316 (_start_master_db_update)
           src/db_updater.py:521-524 (copy2 backup → os.replace)
BUKTI    : _start_master_db_update TIDAK memanggil Dataminer.reset_database_cache()
           SEBELUM ensure_latest; reset baru terjadi di _done (3288) / _error (3306).
           Alur Delta (gui.py:5980, 5992) melakukan reset sebelum update — tombol manual tidak.
           Dataminer._mdb adalah cache class-level yang tetap terbuka setelah pencarian
           metadata apa pun.
DAMPAK   : Di Windows, sqlite3 membuka file tanpa FILE_SHARE_DELETE → os.replace ke
           master.db yang sedang terbuka gagal (PermissionError/WinError 5). Update DB
           gagal setiap sesi yang pernah membuka Metadata Explorer. Linux: inode tertukar,
           koneksi lama membaca data basi sampai reset.
FIX      : Panggil reset_database_cache() + tutup _dm sebelum ensure_latest pada alur
           manual, samakan dengan alur Delta.
VERIF    : STATIS (mekanisme file-lock Windows; perlu konfirmasi runtime Windows).
```

**Blok KAE-03 — CDN root preset hilang saat save→apply (data loss resep pengguna)** `[HIGH]`

```
LOKASI   : src/gui.py:5845 (recipe["cdn_path_filter"])
           src/preset_store.py:54-80 (_normalize_preset whitelist; hanya "cdn" dipertahankan)
           src/gui.py:5783 (_apply_saved_preset membaca "cdn_path_filter")
BUKTI    : Dieksekusi: save_user_preset({"cdn_path_filter":"v/",...}) → load menghasilkan
           preset TANPA key cdn_path_filter (cdn="custom"). Apply membaca
           preset.get("cdn_path_filter","*") → selalu "*".
DAMPAK   : Preset yang dibatasi root v/ (voice) kembali ke SEMUA root saat diterapkan;
           scope unduhan meluas diam-diam. Round-trip resep rusak.
FIX      : Tambahkan "cdn_path_filter" ke whitelist _normalize_preset (atau peta ke "cdn"),
           dan samakan key yang dibaca _apply_saved_preset. Tambah tes round-trip.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-04 — Konversi lokal salah base_dir → layout output bersarang/duplikat** `[HIGH]`

```
LOKASI   : src/dataminer.py:2040 (jobs base_dir=str(path.parent))
           src/files/bundle_file.py:151-157 (path = base_dir / container_parent / name)
BUKTI    : Dieksekusi dengan objek ber-container:
           local  → /out/a/storydata/assetbundle/a/storydata/storydata_1001011.json  (SALAH)
           CDN    → /out/a/storydata/storydata_1001011.json                          (BENAR)
           convert_local_files memakai parent file sebagai base_dir, bukan root output.
DAMPAK   : Semua konversi lokal (tab Local + retry kegagalan lokal) untuk bundle
           ber-container menulis hasil ke subpohon "assetbundle/a/..." yang salah;
           file tersebar/duplikat, tidak konsisten dengan layout CDN.
FIX      : Turunkan root output dari struktur kategori (mis. naik sampai root yang
           memuat "a/"), atau terima parameter output_root eksplisit di convert_local_files.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-05 — Path traversal via container Unity / path manifest (keluar folder output)** `[MEDIUM-HIGH]`

```
LOKASI   : src/files/bundle_file.py:151-157 (path), 26-28 (_sanitize_filename)
           src/asset_bundle.py:104-118 (path dari raw_path manifest)
BUKTI    : Dieksekusi: container "assets/_elementsresources/resources/../../outside/x"
           → BundleFile.path = /out/a/../../outside/evil.json (escape output dir).
           Nama objek disanitasi, tetapi PARENT container tidak; raw_path manifest juga
           tidak divalidasi terhadap "..".
DAMPAK   : Bundle lokal/CDN yang tidak terpercaya dapat menulis file di luar folder
           output (zip-slip-like). Relevan untuk alur "local conversion" file unduhan pihak lain.
FIX      : Tolak/normalisasi komponen ".." pada container & raw_path; pastikan hasil
           resolve() tetap di bawah base_dir (containment check) sebelum menulis.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-06 — Rename multi-subsong AWB saling menimpa (data loss audio)** `[MEDIUM-HIGH]`

```
LOKASI   : src/files/sound_file.py:160-164
BUKTI    : Dieksekusi: "voice;1.wav" dan "voice;2.wav" → keduanya di-rename ke
           "voice.wav"; isi akhir = bytes subsong terakhir. Subsong pertama hilang.
DAMPAK   : AWB multi-stream kehilangan semua subsong kecuali yang terakhir saat konversi.
FIX      : Pertahankan indeks subsong pada nama target (voice_1.wav, voice_2.wav) atau
           deteksi tabrakan dan beri sufiks unik.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-07 — RuntimeSettings.load crash pada config malformed (tipe salah)** `[MEDIUM]`

```
LOKASI   : src/config.py:335-369 (except hanya OSError/JSONDecodeError/TypeError/ValueError)
BUKTI    : Dieksekusi: {"image_format":123} → AttributeError ('int' has no 'startswith')
           TIDAK tertangkap → crash startup. {"output_dir":5} lolos load, lalu
           resolve_output_dir() → AttributeError ('int' has no 'strip') saat dipakai.
DAMPAK   : Satu field bertipe salah di kyouka_config.json mematikan GUI/CLI; validasi
           tipe tidak lengkap (output_dir, vgmstream_path, usmtoolkit_path, version,
           download_mode, image_format).
FIX      : Validasi tipe per-field dengan fallback default per-field (bukan reset total),
           dan tangkap AttributeError di load.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-08 — get_latest_version crash pada cache versi null/non-int** `[MEDIUM]`

```
LOKASI   : src/version_finder.py:101-108
BUKTI    : Dieksekusi: versions.json {"<host>": null} → int(None) TypeError;
           except (OSError, JSONDecodeError, ValueError) tidak menangkap TypeError.
           get_cached_version (72-81) menangkap TypeError — inkonsisten.
DAMPAK   : Cache versi korup/null menghentikan deteksi versi (CLI crash; GUI error dialog).
FIX      : Tambahkan TypeError ke except, atau pakai helper get_cached_version yang sama.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-09 — index_bundle gagal total pada path_id duplikat/0** `[MEDIUM]`

```
LOKASI   : src/asset_inventory.py:115 (UNIQUE bundle_id,path_id,object_type), 348-357 (INSERT biasa)
           src/asset_bundle.py:199-201 (path_id fallback 0 saat gagal baca)
BUKTI    : Dieksekusi: dua TextAsset dengan path_id=0 → IntegrityError UNIQUE constraint;
           seluruh index_bundle untuk bundle itu gagal.
DAMPAK   : Bundle dengan ≥2 objek gagal-baca path_id tidak terindex sama sekali;
           content preview/inventory kehilangan bundle tersebut.
FIX      : INSERT OR IGNORE + dedup key, atau beri path_id sintetis unik saat fallback 0.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-10 — Cache Spine base class-level tidak pernah diinvalidasi** `[MEDIUM]`

```
LOKASI   : src/cysp2skel.py:12-14, 80-93 (_default_base class attr)
           src/dataminer.py:493-502 (reset_database_cache hanya clear _unit_class_data)
BUKTI    : reset_database_cache() men-set Cysp2Skel._unit_class_data=None tetapi TIDAK
           menyentuh _default_base/_default_base_animation_count/_default_animation_count_index.
           Properti Dataminer.cysp2skel membuat instance baru saat output_dir berubah,
           namun get_default_base() tetap mengembalikan buffer class lama dari folder lama.
DAMPAK   : Setelah ganti output folder / update DB, .skel dibangun dari CHARA_BASE folder
           lama (stale) → hasil salah/korup tanpa peringatan. Buffer juga dishare antar
           instance/thead (posisi seek race).
FIX      : Invalidasi _default_base saat reset & saat base_dir berubah; jadikan state
           per-instance, bukan class-level.
VERIF    : STATIS + inspeksi kode reset.
```

---

## B. BUG / CELAH LOGIKA (statis, bukti kode kuat)

**Blok KAE-11 — Antrian UI bisa membuang event "done"/"error" → GUI macet permanen** `[MEDIUM]`

```
LOKASI   : src/gui.py:6606-6620 (_queue_ui_event), 6622-6690 (_drain_queue)
BUKTI    : Saat queue penuh (5000), produsen membuang event TERLAMA dari head tanpa
           memandang kind; drain hanya 80 event/60ms. Jika modal/native dialog menahan
           drain, event "done"/"error" bisa terbuang → _set_busy(False) tak pernah jalan.
DAMPAK   : GUI terkunci "Task in Progress" sampai restart; semua aksi baru ditolak.
FIX      : Prioritaskan event kontrol (done/error/version) di antrian terpisah yang
           tidak pernah di-drop; drop hanya event log/progress.
VERIF    : STATIS.
```

**Blok KAE-12 — Penutupan aplikasi saat task aktif: .part yatim & potensi hang exit** `[MEDIUM]`

```
LOKASI   : src/gui.py:7465-7473 (_on_close), 6603 (daemon worker)
           src/dataminer.py:360-363 (ProcessPoolExecutor spawn)
BUKTI    : _on_close set cancel lalu langsung root.destroy(); worker daemon dibunuh saat
           interpreter exit tanpa sempat membersihkan .part. ProcessPoolExecutor/
           ThreadPoolExecutor mendaftarkan atexit yang join worker → exit bisa menunggu
           konversi/unduhan aktif selesai.
DAMPAK   : File .part yatim menumpuk (tidak ada sweep startup); aplikasi tampak "tidak
           mau keluar" saat konversi besar berjalan.
FIX      : Shutdown terurut: cancel → join worker dengan timeout → executor.shutdown →
           sweep *.part saat startup; atau tunggu graceful sebelum destroy.
VERIF    : STATIS.
```

**Blok KAE-13 — File manifest tidak diverifikasi MD5 (hanya ukuran)** `[MEDIUM]`

```
LOKASI   : src/manifests/abstract_manifest.py:91-112 (download tanpa expected_md5)
           src/manifests/manifest.py:37 (self._hash disimpan tapi tak dipakai)
BUKTI    : AbstractManifest.download hanya mengirim expected_size; hash_ sub-manifest
           (field2 assetmanifest = content MD5) tersedia namun tidak diverifikasi.
           RESEARCH_NOTES merujuk verifier esterTion yang memakai MD5+size.
DAMPAK   : Manifest korup berukuran sama lolos → salah parse target tanpa deteksi.
           Inkonsisten dengan klaim integritas dan dengan verifikasi MD5 payload bundle.
FIX      : Teruskan expected_md5=self._hash pada AbstractManifest.download (Manifest).
VERIF    : STATIS.
```

**Blok KAE-14 — Ekspor translasi Delta batal total karena satu baris hilang** `[MEDIUM]`

```
LOKASI   : src/delta_update.py:437-438, 493-504 (return 0, None)
BUKTI    : Satu record yang tabelnya tidak ada / row_key tak cocok → SELURUH ekspor
           dibatalkan (0, None), bukan skip per-record.
DAMPAK   : Satu baris basi memblokir ekspor seluruh antrian translasi Delta secara
           permanen sampai DB berubah; pengguna hanya melihat warn generik.
FIX      : Skip per-record dengan counter dilewati; ekspor tetap untuk record valid.
VERIF    : STATIS.
```

**Blok KAE-15 — record_key Delta vs katalog berbeda separator → entry_id tidak stabil** `[MEDIUM]`

```
LOKASI   : src/delta_update.py:510-513 (";".join) vs src/metadata_catalog.py:2033 (", ".join)
BUKTI    : Baris DB sama menghasilkan record_key "id=1;unit_id=2" (Delta) vs
           "id=1, unit_id=2" (Category Corpus) → sha256 entry_id berbeda.
DAMPAK   : Korpus translasi terfragmentasi: baris sama muncul sebagai entri ganda lintas
           jalur ekspor; merusak klaim "stable entry IDs" dan memori terjemahan.
FIX      : Satu helper record_key bersama (separator & format nilai identik).
VERIF    : STATIS.
```

**Blok KAE-16 — Story JSON kehilangan perintah & dialog tersambung tanpa pemisah** `[MEDIUM]`

```
LOKASI   : src/story_deserializer.py:165-167 (filter len>1), 184 (concat PRINT)
BUKTI    : Dieksekusi: perintah tanpa argumen (TOUCH, VISIBLE, WAIT, dll.) dibuang
           (len(raw_command)>1). PRINT beruntun dalam satu blok digabung tanpa pemisah
           ("Hello"+"World" → "HelloWorld"). Hanya subset command yang diekspor.
DAMPAK   : JSON storydata kehilangan struktur/perintah non-teks dan batas antarbaris
           dialog; hasil terjemahan kehilangan konteks baris.
FIX      : Sertakan perintah zero-arg; gabungkan PRINT dengan "\n" atau simpan list
           per-baris; dokumentasikan subset command yang didukung.
VERIF    : DIEKSEKUSI (fixture sintetis).
```

**Blok KAE-17 — Anotasi My Page still tanpa guard prefix story (tabrakan namespace)** `[MEDIUM]`

```
LOKASI   : src/metadata_catalog.py:1890-1909 (_unit_asset_annotations)
BUKTI    : _related_rows("story_detail","requirement_id",(unit_id,)) tidak memfilter
           story_id prefix "1"/7 digit, padahal kebijakan evidence di modul lain
           (1007-1009, 1855-1860) mewajibkan guard tersebut.
DAMPAK   : requirement_id numerik yang kebetulan sama dengan unit_id dari keluarga
           story lain bisa menarik still yang salah → anotasi "My Page still assets"
           menyesatkan (melanggar kebijakan evidence sendiri).
FIX      : Tambah filter story_id 7-digit prefix "1" pada query related story_detail.
VERIF    : STATIS.
```

**Blok KAE-18 — failed_tasks: gagal baca diam-diam → merge destruktif** `[MEDIUM]`

```
LOKASI   : src/dataminer.py:3039-3050 (load_failed_records), 3002-3036 (_save_failed_records)
BUKTI    : OSError/JSONDecodeError saat baca → return []; merge lalu menulis ulang file
           hanya dengan record baru → semua kegagalan lama yang belum selesai HILANG.
DAMPAK   : File terkunci sementara (AV/Windows) atau korup sesaat menghapus antrian
           retry pengguna tanpa peringatan.
FIX      : Bedakan "file tidak ada" vs "gagal baca"; pada gagal baca, abort merge
           (jangan tulis) dan log warn.
VERIF    : STATIS.
```

**Blok KAE-19 — Crash query digit panjang & input numerik Tk** `[LOW-MEDIUM]`

```
LOKASI   : src/metadata_catalog.py:1208 (int(needle)); src/gui.py:5380-5388, 5401
BUKTI    : Dieksekusi: int("1"*5000) → ValueError (limit 4300 digit Python 3.12) tak
           tertangkap di search. GUI Settings: IntVar.get() pada teks non-numerik
           melempar TclError yang tidak termasuk except (OSError,TypeError,ValueError,...).
DAMPAK   : Query/tempel angka sangat panjang atau field workers kosong/berisi huruf
           memicu exception callback Tk (dialog error mentah), bukan validasi ramah.
FIX      : Batasi panjang digit sebelum int(); tangkap tk.TclError di _save_settings_from_tab.
VERIF    : DIEKSEKUSI (int limit); STATIS (TclError).
```

**Blok KAE-20 — Spine: truncation jumlah animasi & error parser tak tertangani** `[MEDIUM]`

```
LOKASI   : src/cysp2skel.py:76, 180-182 (bytes([count & 0xFF])), 198-218 (_read_byte/varint)
BUKTI    : Jumlah animasi ditulis 1 byte → >255 animasi terpotong diam-diam (skel korup).
           _read_byte pada EOF → struct.error; _read_varint >32bit → OverflowError;
           tidak ada validasi seek (count+1)*32 terhadap ukuran file.
DAMPAK   : .skel hasil bisa korup untuk unit dengan banyak animasi; file .cysp rusak
           melempar exception mentah ke GUI.
FIX      : Tulis varint sesuai format Spine; validasi bounds & tangani struct.error/
           OverflowError dengan pesan last_error yang jelas.
VERIF    : STATIS.
```

---

## C. KEAMANAN / HARDENING / KONTRAK

**Blok KAE-21 — Nama file reserved Windows tidak disanitasi** `[LOW-MEDIUM]`

```
LOKASI   : src/files/bundle_file.py:26-28
BUKTI    : Dieksekusi: _sanitize_filename("CON"/"NUL"/"COM1"/"aux") → tetap "CON"/...
DAMPAK   : Ekstraksi objek bernama CON/NUL/COM1 di Windows gagal atau menulis ke device.
FIX      : Deteksi reserved device names (case-insensitive, termasuk dengan ekstensi)
           dan beri sufiks aman.
VERIF    : DIEKSEKUSI.
```

**Blok KAE-22 — CSV ekspor rentan formula injection** `[LOW]`

```
LOKASI   : src/translation_export.py:244-266 (write_translation_entries_table)
BUKTI    : source_text/context ditulis apa adanya; sel berawalan =,+,-,@ dieksekusi
           sebagai formula saat dibuka di Excel (klaim "Excel-friendly").
FIX      : Prefix sel berisiko dengan apostrof/tab, atau dokumentasikan risiko.
VERIF    : STATIS.
```

**Blok KAE-23 — Race tulis file state (nama .tmp tetap / thread-id)** `[LOW]`

```
LOKASI   : src/config.py:309 (save .tmp tetap); src/bundle_content_index.py:188 (.tmp tetap)
           src/version_finder.py:137 (write_text non-atomik); src/preset_store.py:169,
           src/delta_update.py:727 (thread-id temp; race antar-proses)
DAMPAK   : Dua instance/proses menyimpan bersamaan → replace FileNotFoundError/lost update;
           versions.json bisa korup saat crash di tengah tulis.
FIX      : Nama temp uuid + replace atomik untuk semua state; pertimbangkan lock file
           antar-proses untuk preset/delta.
VERIF    : STATIS.
```

**Blok KAE-24 — HAS_UNITYPY basi (from-import) & gerbang filter konten bocor** `[LOW]`

```
LOKASI   : src/dataminer.py:19 (from .config import HAS_UNITYPY), 1244 (pemakaian)
BUKTI    : configure_unitypy() memutakhirkan config.HAS_UNITYPY, tetapi binding dataminer
           tetap nilai find_spec saat import. UnityPy terpasang tapi rusak → gerbang
           "requires UnityPy" lolos, lalu gagal per-bundle saat inspeksi.
FIX      : Akses via config.HAS_UNITYPY (module attribute) atau panggil configure_unitypy()
           sebelum gerbang.
VERIF    : STATIS.
```

**Blok KAE-25 — version_finder: Session dishare antar-thread & default tak diprobe** `[LOW]`

```
LOKASI   : src/version_finder.py:39-56
BUKTI    : Satu requests.Session dipakai 10 thread pool (tidak thread-safe secara resmi;
           downloader justru mengisolasi session per-thread). Jika semua probe gagal,
           default_version dikembalikan tanpa pernah diprobe keberadaannya.
DAMPAK   : Potensi race cookie jar; versi default/cache basi bisa dikembalikan sebagai
           "aktif" padahal tidak ada di CDN → manifest 404 belakangan.
FIX      : Session per-thread atau lock; probe versi default saat semua probe gagal.
VERIF    : STATIS.
```

**Blok KAE-26 — CLI: flag diabaikan tanpa --manifest; exit code retry menyesatkan** `[LOW]`

```
LOKASI   : src/cli.py:918-928 (main), 761 (retry return)
BUKTI    : --convert/--mode/--workers/--output/--version tanpa --manifest/--retry-failed
           jatuh ke run_interactive (flag diabaikan). Retry return 0 bila failed_downloads==0
           meski failed_converts>0.
FIX      : Perlakukan flag download sebagai pemicu non-interaktif; exit code memperhitungkan
           failed_converts.
VERIF    : STATIS.
```

**Blok KAE-27 — Workflow backup: curl|sudo bash & filter default-include** `[LOW]`

```
LOKASI   : .github/workflows/backup-to-gdrive.yml:53; .gdrive-sync-filter
BUKTI    : Fallback instalasi rclone `curl ... | sudo bash` (supply-chain). Filter
           default-include: jika dijalankan lokal (bukan CI), runtime state
           (kyouka_config.json, failed_tasks.json, master.db, *.sqlite3) ikut tersync.
FIX      : Pin instalasi rclone (apt/versioned); tambah exclude eksplisit untuk runtime
           state & *.db/*.sqlite3 bila filter dipakai lokal.
VERIF    : STATIS.
```

---

## D. CODING TIDAK LAZIM / KOSMETIK / DOKUMENTASI

**Blok KAE-28 — Sisa Bahasa Indonesia di UI berbahasa Inggris** `[LOW]`

```
LOKASI   : pae_gui.py:53  → "lalu klik dua kali 'run_gui.bat'."
           src/gui.py:6935 → "=== RINGKASAN (...) ==="
           src/glossary.py:217 → "Badge / title profil pemain"
DAMPAK   : Inkonsisten dengan klaim commit "English error messages"/localization.
FIX      : Ganti ke Inggris ("then double-click...", "SUMMARY", "player profile").
VERIF    : DIEKSEKUSI (grep seluruh repo).
```

**Blok KAE-29 — Duplikasi & artefak kode** `[LOW]`

```
LOKASI   : src/files/sound_file.py:135-142 → dua list comprehension filter IDENTIK berturut.
           src/parser_lab.py:720-733 → "Application version"/"UnityPy version" dicetak ganda.
           src/gui.py:3541-3543,3584-3586,3623-3625,3694-3696 → string "docstring"
             ditempatkan SETELAH statement pertama → bukan docstring (__doc__ None).
           src/files/bundle_file.py:11 → import absolut `from src.story_deserializer`
             di tengah import relatif (identitas modul ganda/kerapuhan sys.path).
           src/files/bundle_file.py:131 → typo API publik `extention`; size selalu 0;
             __init__ eager obj.read() (membatalkan desain lazy).
           src/manifests/abstract_manifest.py:24 → __slots__ tidak memuat _files
             (berfungsi hanya karena FileContainer tanpa __slots__ punya __dict__).
           src/mdb.py:27-29 → properti .c mengekspos cursor tanpa lock (API laten berbahaya).
FIX      : Bersihkan duplikasi; pindahkan docstring ke awal; pakai import relatif;
           perbaiki typo atau alias; lazy-read di __init__.
VERIF    : STATIS / pyflakes.
```

**Blok KAE-30 — Kontrak dokumentasi & versi drift** `[LOW]`

```
LOKASI   : LEDGER.md §26 → "Application 1.0.19 exists on this PR branch only; main
           remains 1.0.17 until an explicit merge" — padahal main SUDAH merge PR #38
           dan __version__=1.0.19.
           src/db_updater.py:43 USER_AGENT "1.1"; src/downloader.py:86 "PAE-Downloader/2.1";
           README header vs body versi tidak sinkron pada snapshot stale.
DAMPAK   : LEDGER sebagai acuan AI/reverse-engineering memuat klaim yang sudah salah;
           UA versi tidak mencerminkan versi aplikasi.
FIX      : Sinkronkan LEDGER §26 pasca-merge; satu sumber versi untuk UA.
VERIF    : STATIS + API commit.
```

**Blok KAE-31 — Minor lain (kompak)** `[LOW]`

```
- src/files/file_container.py:69-78 compile_filter: mode regex case-SENSITIVE,
  mode literal IGNORECASE → semantik tidak konsisten antar mode.
- src/files/file_container.py:89-93 & abstract_manifest.files: lazy cache tanpa lock
  (double-read saat akses konkuren; jinak karena GUI single-worker).
- src/asset_inventory.py:62-67: tanpa WAL; busy_timeout 30s; cache
  _japanese_fields_cache_by_database keyed MDB tak pernah dievict selain clear manual.
- src/downloader.py:96-105 close() tidak set cancel; download pada downloader closed
  me-retry RuntimeError sampai attempts habis; assert last_exc (246) hilang under -O.
- src/gui.py:3493-3495 _done unit-choice early-return saat generation mismatch tidak
  mereset _metadata_units_loading (celah defensif; risiko stuck kecil karena single-worker).
- src/cli.py:238-245 wizard image format tidak divalidasi (GUI membatasi .png/.webp/.jpg).
- src/preset_store.py & delta: regex user dikompilasi tanpa proteksi ReDoS (pola
  katastrofik bisa membekukan worker).
- .github/workflows/quality.yml: tanpa langkah lint (pyflakes/ruff) padahal kode bersih.
```

---

## E. HAL YANG SUDAH BAIK (untuk keseimbangan evaluasi)

**Blok KAE-32 — Kekatan arsitektur yang terverifikasi**

```
+ GUI: single worker thread + queue.Queue + after(60) drain → tidak ada panggilan Tk
  langsung dari worker; settings di-clone via dataclasses.replace (bukan mutasi in-place).
+ Downloader: session per-thread, timeout (connect,read) eksplisit, retry eksponensial
 Cancelable, tulis .part + os.replace atomik, verifikasi size+MD5 payload.
+ SQL: semua query berparameter; identifier di-quote + divalidasi terhadap sqlite_master;
  LIKE/GLOB di-escape; MDB read-only URI + lock.
+ Pipeline: bounded futures (download & proses), isolasi konversi per-file, pembersihan
  resource UnityPy, retry stage-aware (download vs conversion) dengan pairing key.
+ Delta: baseline-first, truncasi tabel ditandai, antrian pending persisten, resolusi
  hanya setelah sukses.
+ Kualitas: compileall bersih; pyflakes hanya 7 temuan minor; 241 tes non-GUI PASS.
+ CDN live memverifikasi nama manifest (spine2_assetmanifest ada → filter "spine" valid).
```

**Prioritas perbaikan yang saya rekomendasikan:** KAE-01, KAE-02, KAE-03, KAE-04 (kerusakan fitur inti / data loss pengguna) → KAE-05, KAE-06, KAE-07, KAE-08, KAE-09, KAE-10 → sisanya. Semua blok di atas siap dievaluasi satu per satu; sebutkan ID blok jika ingin saya buatkan patch atau bukti reproduksi tambahan.