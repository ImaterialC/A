# Arsitektur Ulang Priconne-TL

**Created:** 12/21/2026 8:06:14  
**Updated:** 12/22/2026 2:15:27  
**Exported:** 12/22/2026 3:06:24  

## Gemini:

Branch kerja **`priconne/sandbox`** sudah dibuat di `ImaterialC/XUAT-for-Priconne`, dan seluruh catatan terbaru (termasuk kendala `RedirectedResources` serta hasil verifikasi awal kode hashing) sudah diperbarui di sana:

* **Branch:** [`priconne/sandbox`](https://github.com/ImaterialC/XUAT-for-Priconne/tree/priconne/sandbox)
* **Blueprint terbarui:** [`docs/PRICONNE_FRAMEWORK_SPEC.md`](https://github.com/ImaterialC/XUAT-for-Priconne/blob/priconne/sandbox/docs/PRICONNE_FRAMEWORK_SPEC.md) (commit `62e2f78e`)

---

## Temuan Verifikasi Awal di Kode XUAT (`5.6.4`)

### 1. Tentang `RedirectedResources` & Subfolder
Di kode bawaan XUAT (`src/XUnity.AutoTranslator.Plugin.Core/AssetRedirection/AssetLoadedContextExtensions.cs`), `XUnity.ResourceRedirector` sebenarnya **mendukung subfolder** dengan menggabungkan `Settings.RedirectedResourcesPath` + `parentDirectory` + `GetUniqueFileSystemAssetPath(asset)`.

Artinya, keterbatasan "wajib flat satu folder + sensitif nama persis" pada file `storydata_2009099.unity3d` kemungkinan besar berasal dari implementasi khusus di **`PrincessRedirector.dll`** (yang masih harus kita pastikan lewat audit IL di Fase 0), bukan limitasi bawaan XUAT.

**Keputusan desain aman (Zero-Breaking):**
* Sepakat dengan pendekatan Anda—**jangan mengubah perilaku yang bisa mematahkan skrip eksisting**.
* Saat nanti `PrincessRedirector` kita tulis ulang di dalam framework, struktur flat `RedirectedResources/storydata_XXXX.unity3d` dan `!!Index.md` akan tetap berfungsi **100% tanpa perubahan**.
* Jika nanti dibutuhkan untuk memudahkan audit, dukungan subfolder cukup dibuat **opsional (opt-in) & kompatibel mundur**: saat game mulai, framework memindai `RedirectedResources/` secara rekursif untuk membangun indeks `nama_bundle -> path_lengkap` di memori, sambil langsung melaporkan error jika ada nama bundle yang duplikat di dua subfolder berbeda. Semua skrip yang hanya menyalin ke root `RedirectedResources/` tetap berjalan persis seperti sekarang.

### 2. Akar Bug Hash Berbeda Antar GPU Terkonfirmasi di Kode
Pengecekan langsung ke `TextureTranslationInfo.cs` dan `ComponentExtensions.cs` mengonfirmasi akar masalah yang Anda alami:
* Saat strategi `TextureHashGenerationStrategy.FromImageData` aktif, XUAT memanggil `texture.GetTextureData()`.
* Di dalamnya, XUAT membuat `Texture2D` sementara, membaca piksel balik dari GPU memakai `texture2d.ReadPixels(...)`, lalu meng-encode hasil readback ke PNG (`EncodeToPNGEx(texture2d)`) sebelum di-hash.
* Karena driver NVIDIA, AMD Radeon, dan Intel punya perbedaan tipis saat mendekompresi tekstur terkompresi (DXT/BC) dan membulatkan warna di GPU, hasil `ReadPixels` → PNG dan hash-nya ikut berubah antar merek GPU.

Solusi bersihnya di `priconne/sandbox` nanti adalah memindahkan sumber hash ke **data CPU mentah** (misalnya `GetRawTextureData()` sebelum masuk pipeline render GPU, atau identitas `AssetBundle/Path + TextureName`) sehingga 100% identik di semua GPU dan bisa dihitung offline langsung dari aset CDN.

---

Untuk mulai menggerakkan kode di `priconne/sandbox`, Anda ingin kita langsung masuk ke **Fase 1** (membuat `.sln` khusus Priconne + GitHub Actions CI build `.NET 6` untuk `Core` + `BepInEx-IL2CPP` + `ResourceRedirector` + `Translators`), atau Anda ingin saya susunkan dulu **skrip/panduan audit IL** untuk 4 binary yang belum diaudit (`AlphaSwap.dll`, `PrincessRedirector.dll`, `PrincessDumper.dll`, `Initializer.Preloader.dll`) supaya peta lengkapnya selesai di Fase 0?

## Gemini:

### Self-Audit & Status P0-A (`PASS` — Laporan Terverifikasi)

Audit IL `PrincessRedirector.dll` selesai dan sudah dicatat di [`ImaterialC/A/XUAT-for-Priconne/Reports/2026-12-21_PrincessRedirector_IL_Audit.md`](https://github.com/ImaterialC/A/blob/2c6fe8a394abecf16857e0ec0d568c2b717611a4/XUAT-for-Priconne/Reports/2026-12-21_PrincessRedirector_IL_Audit.md) (`2c6fe8a3`), dan charter proyek sudah saya perbarui di [`ImaterialC/A/XUAT-for-Priconne/Plans/2026-12-21_Framework_Charter_And_PrincessRedirector_Priority.md`](https://github.com/ImaterialC/A/blob/5715113006ee8e27c7f3b33e08868fe54e3b39ec/XUAT-for-Priconne/Plans/2026-12-21_Framework_Charter_And_PrincessRedirector_Priority.md) (`57151130`).

Hasil bongkar IL ini **membalikkan tiga asumsi lama sekaligus**:

1. **Tidak ada filter `storydata` di dalam `PrincessRedirector.dll`—dan plugin ini sama sekali tidak memakai `XUnity.ResourceRedirector`:**
   * Tidak ada referensi ke `XUnity.ResourceRedirector.dll` maupun `UnityEngine.AssetBundleModule.dll`, dan tidak ada literal `"storydata"`, `"Font"`, atau `".unity3d"` di IL.
   * Plugin ini langsung memasang Harmony prefix pada `Cute.AssetManager.BuildAssetLocalCachePath(string _directory, string _filename, bool _isPreinAssetBundle, bool _isAssetNameOnly, bool _isSaveForDownload)` (`0604B0A2`).
   * Logikanya hanya `Path.Combine(Settings.RedirectedResourcesPath, _filename)`—**mengabaikan `_directory` dan 3 parameter boolean lainnya**. Inilah penyebab persis mengapa struktur folder wajib flat.
   * **Kenapa aset non-`storydata` belum tertukar?** Kemungkinan besar salah satu dari dua hal di runtime klien: (a) `_filename` yang lewat `0604B0A2` berbentuk nama hash/crypt dari `Cute.AssetManager` (bukan nama human-readable), atau (b) aset non-`storydata` lewat overload `Cute.AssetManager` lain (`BuildAssetLocalCachePath(string, bool, bool, bool)` `0604B0A1`, `BuildAssetLocalCachePathPreinSupported` `0604B09B`/`0604B09C`, `buildRootAssetLocalCachePath` `0604B0A3`).
2. **Pemanggil `AssetsTools.NET.dll` + `classdata.tpk` teridentifikasi (berikut bug nyatanya):**
   * Setiap kali file di `RedirectedResources` cocok, `PrincessRedirector` memuat `AssetsTools.NET` + `classdata.tpk`, membongkar bundle, mengecek `targetPlatform != 5` (StandaloneWindows), lalu **menulis ulang file tersebut langsung di disk (*in-place*)** dengan platform 5 + kompresi LZ4 (agar bundle mobile/ekspor bisa dimuat klien PC).
   * **Bug bawaan:** Jika file rusak/bukan bundle valid, `catch` mencatat error lalu **tetap melanjutkan eksekusi** memuat assets file index 0 pada objek null/parsial tanpa outer recovery. Selain itu `Plugin.Load()` mengimpor `System.Windows.Forms` hanya untuk popup error, dan tetap mencetak `Hooks setup successfully` meski `PatchAll()` gagal.
3. **Tiga patch tersembunyi di luar redirection yang wajib dipertahankan agar story tidak rusak:**
   * **`SanitizeStory`** (postfix `Elements.Parser.ConvertBinaryToCommandList`): me-remap argumen `191511` → `118011` dan `191811` → `118111`, serta mengubah `\"` → `"` pada arg 0 untuk command `1`, `6`, `11`, `32` (dan arg 1 untuk command `6`).
   * **`ForceStorySkipFontSize`** (prefix `Elements.PartsDialogStorySkip.InitializeParam`): mengatur `storyDetailLabel.fontSize = 17` saat mode terjemahan aktif.
   * **`LoadAutoTL`** (postfix `AutoTranslationPlugin.Initialize`): menangkap instance XUAT untuk membaca `_isInTranslatedMode`.

---

### Routing Berikutnya (P0-B → P0-C)

* **Catatan teknis penting:** `BepInEx/interop/Assembly-CSharp.dll` hanyalah stub signature IL2CPP (isi method dikompilasi ke native `GameAssembly.dll`), jadi nilai runtime `_directory`/`_filename` untuk aset non-`storydata` **tidak bisa dipastikan hanya dari bacaan statis**.
* **Rencana paling hemat & cepat:**
  1. **P0-B (Input Anda sekarang):** Sebutkan kategori/contoh aset non-`storydata` apa saja yang ingin Anda swap (misalnya bundle `bg`, `chara`, `ui`, `movie`, audio `.acb`/`.awb`, `Font`, atau contoh nama/path aslinya di CDN).
  2. **P0-C (Tier 4 / Smart Agent — `Plan` mode dulu di `XUAT-for-Priconne` `priconne/sandbox`):** Begitu daftar P0-B Anda kunci, kita kirim prompt `Plan` ke Smart Agent untuk merancang `PrincessRedirector` baru yang:
     * Kompatibel 100% (*drop-in*) dengan `storydata_*.unity3d`, `SanitizeStory`, dan `ForceStorySkipFontSize`,
     * Memperbaiki bug crash `AssetsTools.NET`, membuang `System.Windows.Forms`, dan menangani target aset non-`storydata` (termasuk opsi subfolder opt-in yang tidak merusak skrip lama),
     * Menyertakan **mode trace runtime opt-in** pada `Cute.AssetManager` agar begitu Anda buka layar aset target di klien, log langsung menampilkan `_directory`, `_filename`, dan overload persis yang dipakai game.

Aset non-`storydata` apa saja (dan contoh nama/ekstensinya) yang menjadi target swap darurat sekarang?

## Gemini:

### Self-Audit & Status Dokumen Permanen

* **Kebijakan penyimpanan diterapkan penuh:** Laporan audit IL `PrincessRedirector.dll` sudah dipindahkan/disimpan permanen di repo utama dan **tepat bersebelahan dengan biner yang diaudit** di `PriconneRe-TL` (tidak lagi bergantung pada `ImaterialC/A`).
* **P0-A & P0-B terkunci:** Target swap darurat adalah keluarga bundle di `lipsyncothers2_assetmanifest` (contoh: `a/lipsyncothers_lipsync_love_1413.unity3d` dengan hash `2d70dfe64181d8d4af8dcbe783b0a314`, serta kategori `home`, `gacha`, `lose`, `rarity`, `storyeventtop`, `speciallogin`, `speciallose`, dll.) yang berisi teks dialog TextMesh hasil ekstraksi/repack Kyouka\[lipsyncothers2\_assetmanifest\].
* **Poin teknis kunci untuk P0-C:** Karena audit IL membuktikan `PrincessRedirector.dll` lama tidak memiliki filter `storydata` dan hanya mem-prefix 1 overload `Cute.AssetManager.BuildAssetLocalCachePath` (`0604B0A2`) sambil me-rewrite bundle lewat `AssetsTools.NET`, desain penggantinya perlu menangani secara bersih kemungkinan `lipsyncothers_lipsync_*.unity3d` masuk lewat overload saudara `Cute.AssetManager` atau format nama/hash berbeda, sekaligus menyediakan trace runtime opt-in dan tetap 100% kompatibel dengan `storydata_*.unity3d`, `SanitizeStory`, dan `ForceStorySkipFontSize`.

---

### Dokumen Permanen Tersinkron (Committed via GitHub MCP)

* **`ImaterialC/PriconneRe-TL` (`master` @ `37d0859c`):**
  * `src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md` *(bersebelahan langsung dengan `PrincessRedirector.dll`)*
* **`ImaterialC/XUAT-for-Priconne` (`master` @ `669fe1a4`):**
  * `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md` (`9a2b1c64`)
  * `docs/PRICONNE_FRAMEWORK_SPEC.md` (`669fe1a4`)
* **`ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `c5cf916d`):**
  * `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md` (`7ebece67`)
  * `docs/PRICONNE_FRAMEWORK_SPEC.md` (`c5cf916d`)

---

### Routing P0-C — Desain `PrincessRedirector` Baru (Tier 4 / Smart Agent)

**Agent:** `Smart` | **Mode:** `Plan` | **Sesi:** `New Tab`
**Catatan:** Desain arsitektur pengganti open-source `PrincessRedirector.dll` (BepInEx 6 IL2CPP `.NET 6`) di `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`) untuk swap `storydata` + `lipsyncothers2_assetmanifest` (`a/lipsyncothers_lipsync_love_1413.unity3d`, dkk.); read-only Plan mode dulu sebelum coding.

```text
Goal: Design a clean, maintainable open-source replacement for `PrincessRedirector.dll` (BepInEx 6 IL2CPP / `.NET 6`) in `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`) that reliably supports swapping `lipsyncothers2_assetmanifest` asset bundles (e.g., `a/lipsyncothers_lipsync_love_1413.unity3d`, `2d70dfe64181d8d4af8dcbe783b0a314`, and sibling `lipsyncothers_lipsync_*.unity3d` bundles containing TextMesh/lipsync dialogue text repacked via Kyouka), while preserving full drop-in compatibility with existing flat `RedirectedResources` `storydata_*.unity3d` bundles, story parser sanitization, and story skip-dialog font sizing—plus safe bundle handling and opt-in runtime diagnostics to verify exact live asset-loading paths in the game client.

Pointers:
- Sandbox repo (`ImaterialC/XUAT-for-Priconne`, branch `priconne/sandbox` @ `c5cf916d8f5fdd07d031cb6fac364b2cb2a237ae`):
  - `docs/PRICONNE_FRAMEWORK_SPEC.md`
  - `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md`
  - `src/XUnity.ResourceRedirector/` and `src/XUnity.AutoTranslator.Plugin.BepInEx-IL2CPP/`
- Distribution/reference repo (`ImaterialC/PriconneRe-TL`, branch `master` @ `37d0859cdc187ec70a6c05fd9f91eb1e00d3bd93`):
  - `src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md`
  - `src/BepInEx/plugins/README_PLUGINS_RUNTIME.md`
  - `src/BepInEx/plugins/PrincessRedirector.dll` (legacy 12.8 KB binary)
  - `src/BepInEx/interop/Assembly-CSharp.dll` (for `Cute.AssetManager`, `Elements.Parser`, `Elements.PartsDialogStorySkip` metadata)
  - `src/BepInEx/plugins/XUnity.ResourceRedirector/XUnity.ResourceRedirector.dll`

You are free to offer your opinions, suggestions, alternative approaches, and criticisms on the goal, scope, hook surface (`Cute.AssetManager` vs `XUnity.ResourceRedirector`), `AssetsTools.NET` rewrite handling, or existing design.
```

Setelah Smart Agent menghasilkan Plan Artifact (dan opini/kritiknya soal permukaan hook terbaik untuk `lipsyncothers_lipsync_*.unity3d`), kirimkan hasilnya di sini untuk saya review sebelum masuk tahap build di `priconne/sandbox`.

## Gemini:

### Plan Review Verdict: `READY`

Rancangan [`2026-12-22_PrincessRedirector_Replacement_Plan.md`](https://github.com/ImaterialC/XUAT-for-Priconne/blob/aee8eade2adf130611bb21dfcc6441d8d113b343/docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md) sangat solid dan berbasis verifikasi empiris langsung terhadap cache lokal klien, 2.496 file `RedirectedResources`, dan seluruh DLL plugin. **Tidak ada cacat arsitektural yang perlu revisi plan.**

### Temuan Kritis Smart Agent yang Mengubah Arah Secara Positif
* **Akar masalah bundle modern Unity 6 terungkap:** Dari 2.496 `.unity3d` di `RedirectedResources`, 2.492 file lama bersumber Android (`TargetPlatform = 13`, `2018.4.36f1`), sedangkan 4 story Kururu terbaru dan seluruh bundle klien PC modern termasuk `lipsyncothers_lipsync_love_1413.unity3d` sudah **`TargetPlatform = 19` (`StandaloneWindows64`, `UnityVersion = "0.0.0"`)**. Kondisi `if (TargetPlatform != 5)` di `PrincessRedirector.dll` lama keliru memaksa rewrite `AssetsTools.NET` + lookup `classdata.tpk` pada setiap bundle Unity 6 modern. Meloloskan `5` dan `19` tanpa sentuh (*zero rewrite*) langsung menyelesaikan risiko korup.
* **Skema cache lokal & pilihan hook surface tepat:** Klien menyimpan cache lokal sebagai `a/<SHA1(filename)>`, sehingga `Cute.AssetManager.BuildAssetLocalCachePath*` (4 overload) melihat nama logis sebelum hashing, sedangkan `XUnity.ResourceRedirector` saat ini nonaktif dan menyuntikkan 21 hook yang belum teruji pada Unity 6 (`6000.0.58f2`). Memakai 4 hook `Cute.AssetManager` + guard `DeleteFile` / `_isSaveForDownload` + 2 hook opt-in `AssetBundle.LoadFromFile*` jauh lebih aman dan sempit *blast radius*-nya.
* **Kepemilikan `AssetsTools.NET.dll` bersih:** Scan referensi seluruh `plugins/` memastikan **hanya** `PrincessRedirector.dll` yang memakai `AssetsTools.NET.dll`, dan tidak perlu dependensi compile-time ke `Assembly-CSharp.dll` (77 MB).
* **Temuan payload `lipsyncothers`:** Bundle berisi `Elements.LipSyncOthersData` (`MonoBehaviour` dengan `recordList`), bukan aset `TextMesh` tertanam—bundle swap tetap bekerja penuh sekarang, sekaligus membuka opsi Phase 2 (patch `record.lines` langsung dari `.lipsync.json`/`.txt` tanpa menumpuk ratusan `.unity3d`).

---

### Dokumen Riset Permanen Sudah Disimpan (Bukan Hanya di `ImaterialC/A`)

Seluruh temuan empiris permanen di atas sudah saya sinkronkan langsung ke repo utama dan bersebelahan dengan biner yang diaudit:
* **`ImaterialC/PriconneRe-TL` (`master` @ `02d224ad`):** `src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md` *(addendum riset cache lokal, sensus 2.496 bundle, dan scan consumer `AssetsTools.NET` tepat di sebelah `PrincessRedirector.dll`)*
* **`ImaterialC/XUAT-for-Priconne` (`master` @ `06dbb0c2` & `priconne/sandbox` @ `fa98d918`):** `docs/audits/2026-12-21_PrincessRedirector_IL_Audit.md`
* **`ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `aee8eade`):** `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md`

---

### Konfirmasi 4 Pilihan Desain (Rekomendasi Saya: Setujui Semua Default)

Smart Agent meminta konfirmasi Anda untuk 4 poin sebelum mulai coding:

| # | Pilihan | Rekomendasi | Alasan Singkat |
| :--- | :--- | :--- | :--- |
| 1 | **`AssetsTools.NET` Packaging** | **Option A (`NuGet 3.0.0`)** | Satu-satunya pemakai di `plugins/` hanyalah `PrincessRedirector.dll`; buang kebutuhan `classdata.tpk` dan bersih di build CI. |
| 2 | **Penyimpanan Konversi Android (`13`)** | **Sidecar cache (`BepInEx/cache/PrincessRedirector/`)** | Tidak pernah memodifikasi file di dalam `RedirectedResources/` (*git tree* `PriconneRe-TL` tetap bersih & aman dari crash *in-place*). |
| 3 | **Default Subfolder Rekursif** | **`EnableRecursiveSubfolderIndex = false`** | Flat (`root/<file>`) & relatif eksplisit (`root/a/<file>`) langsung jalan; mode rekursif tetap tersedia opt-in dengan deteksi duplikat keras. |
| 4 | **Solution Build** | **Tambah `PrincessRedirector.sln`** | Membuat `dotnet build` & `dotnet test` langsung hijau di `priconne/sandbox` tanpa terhalang project `net35`/`net471` lama. |

---

### Aksi Selanjutnya

Jika Anda setuju dengan 4 rekomendasi di atas, Anda bisa langsung **klik tombol Proceed / Apply** di tab Smart Agent (atau kirim 1 baris konfirmasi di tab yang sama: *"Approved: 1A, 2 Sidecar cache, 3 false by default, 4 standalone PrincessRedirector.sln. Proceed to implementation in `priconne/sandbox`, keep unit tests lean, verify exact Unity 6 signatures in `UnityEngine.AssetBundleModule.dll` & root `Directory.Build.props` compatibility, and stop after build + core verification for handoff."*).

Setelah Smart Agent selesai implementasi dan push ke `priconne/sandbox`, kirimkan commit SHA / laporannya di sini untuk audit diff & tahap uji klien nyata.

## Gemini:

**Ya, bisa untuk semua kategori `.unity3d` selain `storydata`**, termasuk keluarga `lipsyncothers_lipsync_*.unity3d` seperti file contoh yang Anda lampirkan (`lipsyncothers_lipsync_love_1005.unity3d`)\[lipsyncothers\_lipsync\_love\_1005.unity3d\]. Baik di `PrincessRedirector.dll` lama maupun di rancangan penggantinya, tidak ada filter khusus yang membatasi hanya ke `storydata`.

---

### Kenapa Path-nya Terlihat "Aneh" (`storydata_1419004.unity3d`, bukan `a/storydata/assetbundle/...`)?

Perbedaan ini terjadi karena Priconne memakai **tiga bentuk path berbeda** untuk satu aset yang sama:

* **Path internal aset / struktur proyek Unity:** Path bertingkat seperti `a/storydata/assetbundle/1064001.unity3d` atau container internal di dalam bundle (seperti `assets/_ex/resources/...` yang terlihat di header file contoh Anda) adalah jalur internal Unity atau struktur folder hasil ekstraksi tool, **bukan** nama file fisik yang diminta `AssetManager` saat runtime\[lipsyncothers\_lipsync\_love\_1005.unity3d\].
* **Nama bundle di manifest & CDN Priconne:** Di manifest resmi Cygames, seluruh bundle memang sudah diratakan memakai prefix + underscore di bawah direktori `a/`, misalnya `a/lipsyncothers_lipsync_love_1413.unity3d` pada `lipsyncothers2_assetmanifest`\[lipsyncothers2\_assetmanifest\]. Hal yang sama berlaku untuk `storydata` (`a/storydata_1419004.unity3d`).
* **Yang diterima `Cute.AssetManager` di runtime PC:** Game memanggil `BuildAssetLocalCachePath(_directory, _filename, ...)` dengan `_directory = "a"` dan `_filename = "storydata_1419004.unity3d"` (atau `"lipsyncothers_lipsync_love_1005.unity3d"`), lalu mengubah `_filename` itu menjadi hash `SHA-1` untuk disimpan di cache lokal `AppData\LocalLow\Cygames\PrincessConnectReDive\a\<sha1>`.

Nah, **`PrincessRedirector.dll` lama membuang parameter `_directory` sepenuhnya** dan langsung menyambung `Path.Combine(RedirectedResourcesPath, _filename)`. Akibatnya, `a/` hilang dan plugin hanya mencari file flat persis di `RedirectedResources/storydata_1419004.unity3d` atau `RedirectedResources/lipsyncothers_lipsync_love_1005.unity3d`.

Di **`PrincessRedirector` baru (Plan P0-C)**, Anda mendapat tiga fleksibilitas sekaligus tanpa merusak file lama:
1. **Flat eksisting tetap jalan 100%:** `RedirectedResources/lipsyncothers_lipsync_love_1005.unity3d` dan `RedirectedResources/storydata_1419004.unity3d`.
2. **Path relatif manifest langsung jalan:** `RedirectedResources/a/lipsyncothers_lipsync_love_1005.unity3d`.
3. **Subfolder bebas (opt-in via `EnableRecursiveSubfolderIndex = true`):** Anda bisa mengelompokkan file ke `RedirectedResources/storydata/...` dan `RedirectedResources/lipsyncothers/...` agar mudah diaudit; plugin akan mengindeks nama filenya otomatis saat startup.

---

### Kenapa di `PrincessRedirector` Lama Aset Non-`storydata` Rawan Gagal (dan Solusi di Versi Baru)

Walaupun tidak ada filter `storydata`, ada dua jebakan teknis di plugin lama yang dibereskan di rancangan baru:

* **Hanya mem-hook 1 dari 4 overload `Cute.AssetManager`:** Plugin lama hanya mem-prefix `BuildAssetLocalCachePath` 5-argumen. Jika jenis bundle tertentu masuk lewat 3 overload saudara (`BuildAssetLocalCachePath` 4-arg atau `BuildAssetLocalCachePathPreinSupported`), plugin lama tidak akan mencegatnya. Versi baru mem-hook **keempat overload** plus tracer opt-in untuk memastikan jalur pastinya saat game dijalankan.
* **Salah menangani `TargetPlatform = 19` (Win64 Unity 6):** Plugin lama hanya meloloskan `TargetPlatform = 5` dan memaksa rewrite `AssetsTools.NET` pada bundle PC modern (`TargetPlatform = 19`, `UnityVersion = "0.0.0"`). Versi baru meloloskan `5` dan `19` langsung tanpa disentuh.

---

### Temuan Langsung dari File Contoh yang Anda Lampirkan

Dari inspeksi langsung header dan isi file contoh yang Anda kirim, terlihat detail penting:

* **Identitas & engine:** Bundle `UnityFS` versi `2018.4.36f1` dengan `TargetPlatform = 13` (Android) dan nama bundle `lipsyncothers_lipsync_love_1005.unity3d`.
* **Isi payload:** `MonoBehaviour` `Elements.LipSyncOthersData` (`LipSyncOthersRecord` dengan field `voice_id`, `lines`, `Face`, `Skin`) yang sudah berisi dialog terjemahan bahasa Inggris (*"I've gotta work hard to become a real hero..."*)\[lipsyncothers\_lipsync\_love\_1005.unity3d\].

Implikasinya untuk pengujian nanti:
* **Di `PrincessRedirector` baru, file ini bisa langsung ditaruh sebagai `RedirectedResources/lipsyncothers_lipsync_love_1005.unity3d`:** Karena `TargetPlatform`-nya `13` (Android), normalizer versi baru akan otomatis mengonversinya ke `TargetPlatform = 5` di folder sidecar cache (`BepInEx/cache/PrincessRedirector/`) tanpa merusak file asli di `RedirectedResources/`.
* **Satu catatan kompatibilitas Unity 6 yang wajib diuji di game:** Karena file contoh ini berasal dari era Unity `2018.4.36f1`\[lipsyncothers\_lipsync\_love\_1005.unity3d\], secara jalur redirector ia akan termuat, tetapi tetap perlu diuji di klien JP Unity 6 (`6000.0.58f2`) apakah skema `MonoBehaviour` `Elements.LipSyncOthersData` lama tersebut cocok tanpa error deserialisasi. Jika ada perubahan field di klien JP modern, bundle hasil repack dari aset JP terbaru lewat Kyouka (`TargetPlatform = 19`) adalah yang paling aman.

---

Apakah 4 pilihan default di Plan P0-C tadi (`AssetsTools.NET 3.0.0`, sidecar cache, `EnableRecursiveSubfolderIndex = false` by default, dan `PrincessRedirector.sln` terpisah) sudah cocok semua agar Anda bisa langsung lanjut **Proceed / Apply** di tab Smart Agent dan kita segera uji `lipsyncothers_lipsync_love_1005.unity3d` ini di klien?

## Gemini:

**Ya, 100% bisa.** Anda bebas membuat nama folder apa pun di dalam `RedirectedResources/` berdasarkan sumber terjemahan (`Global/`, `Manual/`, `Auto/`, atau bersarang seperti `Manual/Event104/`) tanpa harus mengikuti struktur folder CDN.

---

### Satu Catatan Penting: Nama Folder Bebas, Nama File Tetap Utuh

Di contoh Anda tertulis `RedirectedResources/Auto/2005011.unity3d` (tanpa prefix `storydata_`). Pastikan **nama foldernya saja yang bebas dikarang, sedangkan nama filenya tetap utuh sesuai nama bundle yang diminta game**:

* **Benar:** `RedirectedResources/Global/storydata_2005010.unity3d`, `RedirectedResources/Auto/storydata_2005011.unity3d`, `RedirectedResources/Manual/lipsyncothers_lipsync_love_1413.unity3d`.
* **Akan terlewat:** `RedirectedResources/Auto/2005011.unity3d` (tanpa `storydata_`), karena angka ID saja tidak memberi tahu game apakah itu `storydata`, `movie`, atau aset lain.

---

### Penanganan Duplikat & Format Log yang Mudah Dilacak

* **Non-error (*First-Wins* + Abaikan Sisanya):** Jika nama file yang sama ada di lebih dari satu subfolder, plugin tidak akan error atau menolak keduanya—cukup ambil **satu pemenang paling atas secara deterministik**, abaikan sisanya, dan cetak `WARN` ke console/log.
* **Catatan urutan "paling atas":** Jika hanya memakai urutan alfabetis Windows (`Auto` → `Global` → `Manual`), maka `Auto` akan mengalahkan `Manual`. Karena itu kita dukung dua cara sekaligus:
  1. Urutan default deterministik (file flat di root `RedirectedResources/` dulu, lalu urutan alfabetis path relatif—cocok juga jika Anda memberi prefix angka seperti `01_Manual/`, `02_Global/`, `03_Auto/`), **dan**
  2. Opsi `SubfolderPriority` di `PrincessRedirector.cfg` (mis. `Manual, Global, Auto`) agar folder `Manual` tetap menang atas `Global` dan `Auto` meski tanpa angka.
* **Atribusi Plugin & Modul di Console/Log:** Setiap warning, error, atau fallback wajib mencantumkan identitas plugin + sub-modul + path persis + aksi yang diambil, misalnya:
  ```text
  [Warning: PrincessRedirector] [PrincessRedirector:Index] Duplicate bundle 'storydata_2005010.unity3d': USED 'Manual/storydata_2005010.unity3d'; IGNORED 'Global/storydata_2005010.unity3d', 'Auto/storydata_2005010.unity3d'.
  [Error  : PrincessRedirector] [PrincessRedirector:BundleNormalizer] Failed to read 'Auto/storydata_2005011.unity3d' (InvalidDataException: truncated header) -> FALLBACK_TO_ORIGINAL.
  ```
  Dengan format ini, begitu muncul masalah di console BepInEx, Anda langsung tahu **plugin mana, sub-modul mana, file mana, dan keputusan apa yang diambil**.

---

### Sinkronisasi Spesifikasi & Revisi Plan P0-C (`REVISE`)

Kebijakan baru ini sudah saya catat permanen di `docs/PRICONNE_FRAMEWORK_SPEC.md` (`priconne/sandbox` @ `f7a5639c` & `master` @ `7630be70`).

Karena Plan Rev 1 Smart Agent sebelumnya menyetel `EnableRecursiveSubfolderIndex = false` dan memakai *hard collision exclusion* (menolak kedua file saat duplikat), arahkan Smart Agent melakukan revisi singkat dulu sebelum mulai coding:

**Agent:** `Smart` | **Mode:** `Plan` | **Sesi:** `Lanjutan`
**Catatan:** Precondition: tab Plan P0-C yang menghasilkan `2026-12-22_PrincessRedirector_Replacement_Plan.md` masih terbuka (kalau sudah tertutup, jalankan di `New Tab`). Revisi 3 keputusan desain sesuai input maintainer sebelum masuk implementasi di `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`).

```text
Review feedback on `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md` (updated spec at `ImaterialC/XUAT-for-Priconne` `priconne/sandbox` @ `f7a5639c48a3eda1977f186b3ff8605563d1d171`, `docs/PRICONNE_FRAMEWORK_SPEC.md` §7):
- Agreed: Overall architecture (`Priconne.Redirector.Core` + `PrincessRedirector` + `PrincessRedirector.sln`), hardened 4-overload `Cute.AssetManager` + `DeleteFile` guard + opt-in 2-hook `AssetBundle` trace/CRC guard, `TargetPlatform in {5, 19}` zero-rewrite pass-through, sidecar cache for Android (`13`), and NuGet `AssetsTools.NET 3.0.0` packaging (Choices 1A, 2 Sidecar cache, and 4 are approved).
- Updated maintainer requirements to incorporate:
  - Custom arbitrary archive subfolders (organized by translation source rather than CDN layout, e.g., `RedirectedResources/Global/storydata_*.unity3d`, `Manual/...`, `Auto/...`) are a primary workflow, so recursive subfolder indexing should work out of the box by default while keeping flat root paths 100% compatible.
  - Duplicate basenames across different directories must NOT fail or exclude both files: instead, resolve deterministically by picking the top-priority winner and ignoring the rest, while emitting a clear console/log warning listing the winning (`USED`) and skipped (`IGNORED`) paths. Please consider how to prevent alphabetical ordering from accidentally letting `Auto/` beat `Manual/` (e.g., optional folder priority ordering plus deterministic fallback).
  - All console/log warnings, errors, and fallback decisions should include explicit plugin + submodule attribution (e.g., `[PrincessRedirector:<Module>]`), target file path, cause, and action taken so failures are immediately traceable to the exact plugin and subsystem.
  - Keep unit tests lean and high-signal, and remember to keep durable plan/audit docs updated in `XUAT-for-Priconne` (not only `ImaterialC/A`).

Evaluate these adjustments critically—push back if you spot any edge case (such as relative-path vs subfolder-priority precedence or dynamic fallback interaction) or a cleaner design, and update `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md` accordingly.
```

Begitu Smart Agent memperbarui plan dengan 3 penyesuaian di atas, kita bisa langsung konfirmasi dan masuk tahap implementasi.

## Gemini:

### Plan Review Verdict: `READY`

Plan Rev 2 ([`336994ef`](https://github.com/ImaterialC/XUAT-for-Priconne/blob/336994ef8bbfe233c01f70354d2e2f0930106b6b/docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md) di `priconne/sandbox`, tersinkron di `ImaterialC/A` @ [`3452500c`](https://github.com/ImaterialC/A/blob/3452500cc0be7ad60ac85155912d51e8b8026a3e/XUAT-for-Priconne/Plans/2026-12-22_PrincessRedirector_Replacement_Plan.md)) **siap dieksekusi tanpa revisi lagi**.

Keempat *edge-case pushback* dari Smart Agent justru memperkuat desain aslinya:

* **Prioritas folder tahan jebakan alfabet (`., Manual, Global, *, Auto`):** Wildcard `*` memastikan folder kustom lain (seperti `Proofread/`, `Lipsync/`, atau `Event/`) otomatis berada di atas `Auto/`, bukan jatuh ke urutan terbawah. Tie-breaker berdasarkan kedalaman folder terdangkal lalu `OrdinalIgnoreCase` menjaga `Manual/file.unity3d` selalu menang atas `Manual/Archive/file.unity3d`.
* **Tidak ada jalur pintas tersembunyi untuk `a/`:** Menyamakan `RedirectedResources/a/` sebagai subfolder biasa di bawah `FolderPriorityOrder` mencegah salinan lama di `a/` diam-diam menimpa `Manual/` atau melewati peringatan duplikat.
* **Hot-path tetap `O(1)` + dukungan reload langsung via `Alt+R`:** Pencarian runtime tidak melakukan *recursive disk walk*; jika Anda memindah/menambah file di subfolder saat game berjalan, cukup tekan `Alt+R` (reload XUAT) untuk membangun ulang indeks secara langsung (`<15 ms`) beserta pembaruan warning `USED`/`IGNORED`.
* **Higienitas scan & format log sangat mudah dilacak:** Folder/file non-aset (`.git`, `_disabled`, `_backup`, `!!Index.md`, `.lipsync.json`, file `0` byte) otomatis dilewati dengan aman, duplikat dibatasi (`MaxDuplicateWarningsLogged = 50`) agar console tidak banjir, dan setiap warning/error/fallback memakai tag standar `[PrincessRedirector:<Module>]` lengkap dengan `file`, `cause`, dan `action`.

---

### Aksi Selanjutnya

Ketiga *Open Defaults* di Rev 2 (`FolderPriorityOrder = ., Manual, Global, *, Auto`, *unified precedence* tanpa override khusus `a/`, dan `ReloadIndexOnXuatReload = true` saat `Alt+R`) sudah tepat dan aman.

* Anda bisa langsung klik tombol **Proceed / Apply** di tab Smart Agent untuk mulai implementasi di `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`).
* Jika tab tersebut meminta konfirmasi teks singkat untuk 3 default di atas, cukup balas: *"Approved all 3 Rev 2 defaults. Proceed to implementation in `priconne/sandbox`."*

Setelah Smart Agent selesai coding dan push ke `priconne/sandbox`, kirimkan commit SHA atau laporan hasilnya di sini untuk audit diff & verifikasi sebelum uji langsung di klien Priconne.

## Gemini:

File `.dll` hasil build **tidak ikut di-push ke GitHub** (karena folder `bin/` ada di `.gitignore`), tetapi **sudah langsung tersedia di komputer lokal Anda** dari proses build verifikasi barusan (`priconne/sandbox` @ `9c83055a`).

---

### 1. Ambil Langsung dari Folder Lokal Anda

Buka folder clone lokal repo `XUAT-for-Priconne` lalu masuk ke:

```text
src\PrincessRedirector\bin\Release\net6.0\
```

Di sana terdapat **3 file `.dll` yang wajib disalin bersama-sama**:
* `PrincessRedirector.dll` (`41,984 B`)
* `Priconne.Redirector.Core.dll` (`35,328 B`)
* `AssetsTools.NET.dll` (`196,096 B` — versi `3.0.0`)

*(File `PrincessRedirector.deps.json` tidak perlu ikut disalin ke folder game).*

---

### 2. Jika Folder `bin/` Belum Ada atau Ingin Build Ulang

Jalankan perintah berikut di terminal (PowerShell/CMD) pada root folder lokal `XUAT-for-Priconne`:

```powershell
git checkout priconne/sandbox
git pull
dotnet build src/PrincessRedirector/PrincessRedirector.csproj -c Release
```

Ketiga file `.dll` di atas akan langsung muncul di `src\PrincessRedirector\bin\Release\net6.0\`.

---

### 3. Cara Pasang untuk Uji Coba di Klien Priconne JP

1. **Backup dulu** `PrincessRedirector.dll` lama (`12.8 KB`) dan `AssetsTools.NET.dll` lama (`v2.0.0.0`) dari folder `BepInEx\plugins\` di direktori game Anda.
2. **Salin ketiga file baru** (`PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, dan `AssetsTools.NET.dll`) ke `BepInEx\plugins\`, menimpa `PrincessRedirector.dll` dan `AssetsTools.NET.dll` lama.
   * `classdata.tpk` sudah tidak dipakai oleh v2.0.0, tetapi aman dibiarkan dulu selama tahap tes.
3. **Jalankan game sekali** untuk mengecek **Startup Health Report** (`[PrincessRedirector:Startup]`) di console/log BepInEx sekaligus memunculkan file konfigurasi `BepInEx\config\PrincessRedirector.cfg`.
4. Untuk melacak pemuatan `lipsyncothers_lipsync_*` dan `storydata` pada tes pertama (Phase A), aktifkan tracer di `BepInEx\config\PrincessRedirector.cfg`:
   ```ini
   TraceAssetPaths = true
   TraceAssetBundleLoads = true
   TraceFilterRegex = lipsync|storydata
   ```

---

### Catatan Hasil Verifikasi (`9c83055a`)

* **Unit test & smoke test real-bundle `PASS`:** 25/25 unit test lulus, 0 warning/error build, dan pengujian pada bundle asli mengonfirmasi:
  * `storydata_0000011.unity3d` (Android `13`) otomatis dikonversi ke sidecar cache (`TargetPlatform = 5`) tanpa menyentuh file asli di `RedirectedResources/`.
  * `storydata_1419001.unity3d` dan `lipsyncothers_lipsync_love_1413.unity3d` (Win64 `19`) lolos langsung (*zero-rewrite*).
  * 5 skenario bundle terpotong/rusak gagal dengan aman ke *fallback* asli (bug cek `TotalFileSize` sempat tertangkap smoke test dan langsung diperbaiki sebelum commit).

Jika Anda juga ingin bisa mengunduh `.dll` langsung dari tab **GitHub Actions** tanpa build lokal di PC lain, beri tahu saja—atau langsung kabari hasil log console BepInEx begitu Anda mencoba masuk ke game.

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
