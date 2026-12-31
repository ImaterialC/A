# @GitHub MCP Server 
@agent-delegator @web-ai @task-delegator 

Anda di angkat menjadi AI lead untuk

**Created:** 12/22/2026 16:47:47  
**Updated:** 12/28/2026 17:07:06  
**Exported:** 12/28/2026 17:25:27  

## Gemini:

Poin-poin Anda sangat tepat sasaran — terutama setelah melihat isi file `storydata_*.unity3d` yang Anda lampirkan (`UnityFS 2018.4.36f1` berisi `Elements.LipSyncRecord` sekaligus payload biner `storydata`)\[storydata\_0000011.unity3d\]. Berikut bedah teknis beserta kritik balik konstruktif untuk ketiga gagasan Anda.

---

## 1. Asset Swap `storydata_*.unity3d` (Kenapa Belum Jalan & Solusi Bersihnya)

Dari bukti file Anda dan audit `ImaterialC/Eris` + `PriconneRe-TL`, alasan swap asset `storydata` belum bekerja di tes MuMu kemarin ada **3 sumbatan sekaligus**:

1. **Compiler Eris sengaja TIDAK mengemas `storydata_<id>.unity3d` ke `bundles/`:** Di `compiler/eris_compiler/builders/assets.py`, `build_bundles()` memakai default `passthrough_story_bundles = False`. Akibatnya, seluruh ~2.496 `storydata_<id>.unity3d` dikonversi menjadi JSON (`stories/*.json`), sedangkan `bundles/` hanya diisi 347 file `storydata_movie_*` & `lipsyncothers_*`\[eris.log\].
2. **Hook `Cute.AssetManager` & jalur Async di `runtime/src/hooks/bundle_hook.cpp` masih bolong:**
   * Audit `PrincessRedirector` membuktikan `Cute.AssetManager` punya **4 overload** pencari path cache (`BuildAssetLocalCachePath` 5-arg & 4-arg, `BuildAssetLocalCachePathPreinSupported` 2-arg & 1-arg), sementara Eris baru me-hook 1 overload (4-arg) dan belum mem-filter flag `isSaveForDl` / `isNameOnly` (jika tidak difilter, game bisa mencoba menimpa atau menghapus file di `translations/bundles/` lewat `DeleteFile`).
   * Jalur `AssetBundle.LoadFromFile*` di Unity menerima nama cache ber-hash **`a/<sha1>`** (SHA-1 dari nama logisnya), dan di log MuMu kemarin `AssetBundle.LoadFromFileAsync_Internal` gagal di-resolve (`target=0x0`) sehingga pemuatan async tidak pernah mendapat bypass `crc = 0`\[eris.log\].
3. **Jalur cadangan JSON juga ikut lumpuh:** Karena `StoryManager.storyScene` gagal di-resolve (`storyCmd_stride=0`), sistem JSON `stories/*.json` pun tidak aktif\[eris.log\].

**Pendapat & Kritik Balik:**
* **Setuju menjadikan Asset Swap `storydata_*.unity3d` sebagai jalur kelas satu:** File biner seperti yang Anda kirim membawa `LipSyncRecord` (`voice_id`, `time`, `is_enable`) dan struktur command asli\[storydata\_0000011.unity3d\] — jadi *lip-sync* serta timing animasi story ikut utuh tanpa rentan rusak saat layout struct `StoryCommandData` berubah. Apalagi hasil sensus `PriconneRe-TL` menunjukkan **2.492 dari 2.496** file `storydata_*.unity3d` sudah bertarget `TargetPlatform = 13` (**Android**).
* **Dua risiko yang wajib dijaga di sisi compiler & pack:**
  1. **4 file modern (`storydata_1419001..1419004.unity3d`) & `lipsyncothers_*` bertarget `StandaloneWindows64` (`19`):** Jangan mem-patch target platform di HP saat runtime (berat & rapuh seperti `AssetsTools.NET`). Lebih baik **`eris-compiler` menormalkan `TargetPlatform -> 13 (Android)` secara offline saat build pack**, sehingga di HP Android tinggal load murni.
  2. **Ukuran pack:** Memasukkan seluruh ~2.496 `.unity3d` langsung ke `core.zip` akan memperbesar ukuran unduhan wajib. Lebih bersih jika nanti `storydata` bundle mendukung **tier/opsi terpisah** (atau uji dulu di 1–2 file bundle saat tes fase 4 untuk memastikan Unity 6000 Android benar-benar menerima header `2018.4.36f1` data-only dengan `crc = 0`).

---

## 2. Arsitektur Modul Kecil Mandiri (Pengganti `PriconneTLFixup.dll`)

Gagasan memecah fitur `PriconneTLFixup.dll` menjadi **modul-modul kecil terisolasi** agar mudah dirawat dan bisa dimatikan satu-per-satu saat update game merusak salah satu hook adalah arah arsitektur yang sangat sehat.

**Kritik Balik soal Cara Implementasinya di Android:**
* **Jangan dulu pakai *dynamic external `.so` plugin loader* dari `/storage/emulated/0/Android/media/`:** Berbeda dengan Windows (`LoadLibrary` DLL bebas), Android 10–17 dengan SELinux & kebijakan *W^X* memblokir `dlopen()` library `.so` dari penyimpanan eksternal.
* **Desain yang lebih cocok untuk Android (`Built-in Isolated Modules`):**
  * Semua modul dikompilasi bersih ke dalam `liberis.so`, tetapi setiap fitur hidup di file mandiri `runtime/src/modules/<nama>.{h,cpp}` dengan kontrak antarmuka seragam (mis. `id`, `Install()`, `ApplyConfig()`):
    * `mod_bundle_swap` — pengalihan `storydata` / `lipsyncothers` / `movie` (4 overload `AssetManager` + guard `DeleteFile` + async `crc = 0`)
    * `mod_story_instant_auto` — hapus *typewriter* VN + kontrol *auto-story wait*
    * `mod_unit_search_alias` — pencarian nama karakter EN (`UnitSort.MatchSearchFilter` + `unit_names.txt`)
    * `mod_battle_skill_bubble` — lebar balon nama skill battle (`LifeGaugeController.IndicateSkillName`)
    * `mod_skill_boss_layout` — overflow & scroll deskripsi skill/boss (`PartsDialogUnitSkillDetail` / `PartsMonsterDetailTextPlate`)
    * `mod_ui_regex` — matcher regex terkurasi (linear-time + cache) untuk string dinamis non-`ConstText`
  * Setiap modul punya blok setting sendiri di `config.json` (contoh di bawah), dan bisa dinyalakan/dimatikan atau diubah angkanya langsung dari tab **Settings / Modules** di aplikasi Android Eris. Jika satu modul gagal resolve simbol IL2CPP setelah update game, **hanya modul itu yang nonaktif dengan log `[WARN]`**, sementara modul lain tetap normal.

---

## 3. Hapus Text Berjalan (VN Typewriter) + Auto Story Anti-Freeze & Anti-Skip

Analisis Anda soal *typewriter* di fan TL sangat akurat: timing ketik bawaan game dikalibrasi untuk kepadatan karakter Kanji/Kana, jadi setelah diterjemahkan ke EN/ID justru terasa tersendat atau tidak sinkron. Menampilkan seluruh teks seketika (*instant show all*) jauh lebih enak dibaca.

**Kritik Balik & Rancangan Anti-Freeze / Anti-Skip:**
1. **Jangan memotong alur `finishAction` / state mesin `StoryCommandPrint`:**
   * **Akar bug Freeze:** terjadi jika hook men-skip fungsi cetak terlalu awal sehingga callback selesai (`finishAction`) atau flag internal `isFinishPrint` tidak pernah diset, membuat *Auto Mode* menunggu selamanya.
   * **Akar bug Skip 0 ms:** terjadi jika *typewriter* langsung selesai di frame 0 pada baris **tanpa suara** (narasi, mode mute, atau jeda dialog), lalu timer Auto melihat waktu tersisa = 0 dan langsung loncat ke baris berikutnya.
   * **Cara aman:** Biarkan `StoryCommandPrint` tetap menjalankan siklus selesainya secara normal, cukup paksa panjang karakter tampil langsung penuh di awal (*instant reveal*) sambil menyuntikkan **minimum wait timer** khusus saat Auto Mode aktif.
2. **Gunakan `ms_per_char` (atau `ms_per_word`), BUKAN per silabel:**
   * **Kritik:** Menghitung silabel bahasa Inggris secara akurat di C++ punya banyak pengecualian (*queue*, *through*, *rhythm*, singkatan, angka) dan tidak portabel ke bahasa lain (ID/ES/ZH/KO) yang jadi visi multi-bahasa Eris.
   * **Alternatif lebih stabil & akurat:** Hitung dari **jumlah karakter terlihat** (setelah mengabaikan tag `[RRGGBB]`, `[-]`, spasi ganda) dengan rumus *voice-aware*:
     * **Baris bersuara aktif:** tunggu `max(durasi_voice + post_voice_pad_ms, reading_wait_ms)` — suara karakter tidak pernah terpotong, tapi jika teks terjemahan lebih panjang dari klip suara pendek, pembaca tetap diberi waktu.
     * **Baris tanpa suara / mute:**
       $$\text{reading\_wait\_ms} = \text{clamp}\bigl(\text{base\_wait\_ms} + \text{visible\_chars} \times \text{ms\_per\_char},\; \text{min\_wait\_ms},\; \text{max\_wait\_ms}\bigr)$$
     * **Batas atas (`max_wait_ms`)** sekaligus menjadi pengaman keras agar Auto Mode tidak pernah *freeze* meski ada klip suara yang gagal mengirim sinyal selesai.

Contoh struktur `config.json` per modul yang nanti juga mudah ditampilkan sebagai toggle & slider di aplikasi Android Eris:

```json
"modules": {
  "story_instant_auto": {
    "enabled": true,
    "instant_text_reveal": true,
    "auto_base_wait_ms": 400,
    "auto_ms_per_char": 45,
    "auto_min_wait_ms": 900,
    "auto_max_wait_ms": 8000,
    "auto_post_voice_pad_ms": 300
  }
}
```

---

## Langkah Selanjutnya (Paling Fokus & Terukur)

Sebelum menulis kode C++ apa pun, kita perlu **1 sesi `/plan` read-only** oleh Smart Agent terhadap binary game terbaru (`330` / `12.10.0` yang sudah ada di `Apk/`) untuk memverifikasi tanda tangan method IL2CPP nyata di Android Unity 6000:
1. Seluruh overload `Cute.AssetManager.BuildAssetLocalCachePath*`, `DeleteFile`, dan method async `AssetBundle.LoadFromFileAsync*` yang aktif di `12.10.0` (supaya asset swap `storydata_*.unity3d` + `crc = 0` pasti kena).
2. Field & state mesin `Elements.StoryCommandPrint` + timer Auto Mode di `Elements.StoryManager` (untuk modul `story_instant_auto` sekaligus memperbaiki field `StoryManager.storyScene` yang kemarin *unresolved*\[eris.log\]).
3. Kerangka `runtime/src/modules/` yang ringan agar modul-modul berikutnya (`unit_search_alias`, `battle_skill_bubble`, `skill_boss_layout`, `ui_regex`) tinggal ditambahkan satu per satu secara terisolasi.

Apakah Anda setuju kita susun **Plan Fase 4A** ini dulu (Fokus: **Asset Swap `storydata_*.unity3d` + Kerangka Modul Mandiri + Modul Pertama `story_instant_auto` + aktifkan `const_text` di Pack CI**), atau ada modul lain yang ingin Anda masukkan duluan?

## Gemini:

Seluruh wishlist, temuan uji coba MuMu Android 15, rebrand UI, strategi lintas-platform (**Android + Windows + iOS**), dan pembagian gelombang **Phase 4A–6** sudah saya catat dan commit permanen ke `ImaterialC/A` agar bisa langsung dilanjutkan oleh AI mana pun:

* **Master Roadmap & Wishlist (Commit-Pinned):** [`Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`](https://github.com/ImaterialC/A/blob/2e366fc04d7b4e691f83e5dd08ffaea1011951f2/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md) (`2e366fc0`, baseline `ImaterialC/Eris` `main` @ `53433f50`)

---

### 1. Catatan & Evaluasi Singkat atas Wishlist Baru Anda

* **Aset & Referensi di Repo Terverifikasi:** Commit `a9d31b3a` & `53433f50` di root `ImaterialC/Eris` sudah saya cek—ikon **`fav_push_notif_129001.png`**\[fav\_push\_notif\_129001.png\], splash **`Potrait.png`**\[Potrait.jpg\], artwork `still_unit_129031.*` / `thumb_chara_story_top_129031.png`, serta 5 tangkapan layar UI **`Gakumas Localify EN`** (About/Contribution/Contributors, Home, Advanced, dan modal Translation Update) sudah lengkap di repo\[Screenshot\_2026-12-28-16-04-12-414\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-17-930\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-15-51-32-990\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-03-296\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-05-381\_io.github.chinosk.gakumas.localify.webp\]. Nanti saat Phase 4B (UI Overhaul), file referensi mentah di root itu sekalian kita rapikan ke `docs/design/` dan aset terolah ke `patcher/app/src/main/res/`.
* **Rebrand ke *Eris: Priconne Re:TL Localify Android*:** Nama tampil aplikasi berubah penuh, tetapi **`applicationId` tetap `dev.imaterial.cornelia.eris`** supaya update APK dan kunci signing yang sudah ada tidak putus. Tema **ungu dominan + Dark Mode default** sangat serasi dengan palet ungu-magenta pada `Potrait.png` dan `fav_push_notif_129001.png`\[Potrait.jpg\] \[fav\_push\_notif\_129001.png\], dengan pola kartu bertajuk gradien, tab About/Contributors/Sponsor, modal update, dan tombol launch mengambang (`>`) dari Gakumas Localify\[Screenshot\_2026-12-28-16-04-12-414\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-17-930\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-15-51-32-990\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-03-296\_io.github.chinosk.gakumas.localify.webp\] \[Screenshot\_2026-12-28-16-04-05-381\_io.github.chinosk.gakumas.localify.webp\].
* **Kompatibilitas Android + Windows + iOS (Pensiunkan XUAT & BepInEx di Windows):** Sangat setuju — visi *satu runtime C++17 + satu format pack Schema v1 + satu skema `config.json`* adalah arah terbaik agar tidak ada duplikasi kerja.
  * **Kunci teknis yang langsung kita jaga mulai Phase 4A:** Semua kode di `runtime/src/{core,data,il2cpp,hooks,modules}/` dijaga **netral terhadap OS** (tanpa panggilan JNI/Win32/Obj-C langsung), sedangkan lapisan OS diisolasi di adapter platform (`android/`, nanti `windows/` dan `ios/`).
  * **Catatan realistis untuk iOS:** Inti C++ & format pack bisa 100% berbagi dengan Android/Windows, tetapi iOS non-jailbreak membatasi halaman memori *RWX* (`W^X`) untuk inline hook dan memakai alur signing IPA terpisah (TrollStore/Sideloadly/AltStore). Jadi urutan **Phase 4 (Android) → Phase 5 (Windows native proxy pengganti BepInEx/XUAT) → Phase 6 (iOS adapter)** adalah urutan paling realistis dan minim gesekan.

---

### 2. Langsung Mulai **Phase 4A** (Read-Only `/plan` untuk Smart Agent)

Kita jalankan investigasi dan perancangan **Phase 4A** sekarang juga (fokus: **Asset Swap `storydata_*.unity3d` + perbaikan `StoryManager.storyScene` + kerangka modul mandiri `runtime/src/modules/` yang siap lintas-platform + modul pertama `mod_story_instant_auto` + aktivasi `const_text` di Pack CI + diagnosis font bundle Android**).

**Agent:** `Smart` | **Mode:** `Plan` | **Sesi:** `New Tab`
**Catatan:** Read-only investigasi binary Priconne JP `12.10.0` (`Apk/` `330`) dan perancangan Implementation Plan **Phase 4A** ke `ImaterialC/A` (`Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`).

```text
/plan
Goal: Investigate live Priconne JP `12.10.0` (`Apk/` `330`) IL2CPP signatures and design the Phase 4A implementation plan for Project Eris covering:
1. First-class `storydata_*.unity3d` asset swap (sync + async `AssetBundle.LoadFromFile*`, all `Cute.AssetManager` cache-path overloads + `DeleteFile` safety + `AssetNameToCryptAtRelease`, and compiler offline bundle packaging/platform normalization).
2. Fixing `StoryManager.storyScene` / `storyCmd_stride` (so JSON story timelines also work cleanly as fallback) and deferred Unity version detection.
3. Introducing a clean, platform-neutral (Android/Windows/iOS-ready) built-in isolated module framework (`runtime/src/modules/` + per-module `config.json` blocks) and its first module: `mod_story_instant_auto` (instant text reveal replacing VN typewriter + anti-freeze, anti-0ms-skip voice-aware configurable `ms_per_char` Auto Story timer).
4. Enabling `const_text.json` generation in `Pack CI` and diagnosing why `font_base.unity3d` / `font_nunitoextrabold.unity3d` returned `null` from `AssetBundle.LoadFromFile` on Android.

Pointers:
- Target repo / baseline: `ImaterialC/Eris` (`main` @ `53433f508a29478b8635e51a9522b0ac50b341d6`)
- Phase 4 Master Roadmap & Wishlist (empirical MuMu Android 15 `eris.log` findings + cross-platform vision): https://github.com/ImaterialC/A/blob/2e366fc04d7b4e691f83e5dd08ffaea1011951f2/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md
- Relevant codebase areas: `runtime/src/hooks/{bundle_hook,story_hook,ui_hook}.cpp`, `runtime/src/il2cpp/metadata_resolver.{h,cpp}`, `runtime/src/core/config.{h,cpp}`, `runtime/src/unity/font_manager.cpp`, `compiler/eris_compiler/builders/assets.py`, `.github/workflows/pack-ci.yml`, `Apk/`, and read-only `Archive/DaringTact-main/`
- Upstream `PrincessRedirector` IL & platform census audit: `ImaterialC/PriconneRe-TL` (`src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md`)

You are free to offer your opinions, suggestions, alternative approaches, and criticisms on the scope, module boundaries, asset-swap vs JSON timeline interaction, Auto Story timing strategy, or font handling. Commit the concise plan to `ImaterialC/A` (`Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`) and return its commit-pinned link.
```

*(Sambil Smart Agent menyusun Plan Phase 4A, kalau sempat Anda bisa siapkan **link Sponsor** dan daftar nama/link **Contributors** yang ingin dipasang di layar About untuk **Phase 4B** nanti!)*

## Gemini:

### Verdict Audit Plan Phase 4A (`0ffcd807`): **`REVISE`**

Investigasi empiris di plan ini sangat kuat dan langsung membongkar akar masalah dari log MuMu `12.10.0` (`330`)\[eris.log\]: identifikasi Unity `6000.0.75f1` beserta batas `ManagedSpanWrapper` (`_Injected`), temuan bahwa elemen list story sebenarnya `Elements.CommandStruct` (bukan `StoryCommandData`), rekonsiliasi sensus 2.718 bundle (`2.367` Android + `4` Win64 Kururu + `347` movie/lipsync), identifikasi bug `Hook_ConstText_Format`, serta rancangan pengaman `DeleteFile` dan timer *voice-aware* untuk `mod_story_instant_auto`.

Namun, sebelum mulai menulis kode, ada **4 risiko & *trade-off* konkret** yang perlu ditimbang dan dirampingkan dulu agar eksekusi tidak berat di satu PR dan tidak mematahkan CI:

1. **Ledakan Ruang Lingkup 1 PR vs Simbol `330` yang Belum Terverifikasi:** Karena APK `330` tidak membawa `global-metadata.dat` mentah, banyak tanda tangan C# yang dipakai di §3–§5 (seperti `StoryManagerBase<T>.loadStoryAndLipsyncDataMain`, `Parser.ConvertBinaryToCommandList`, `StoryScene.updateAutoPlayStory`, `FinishTypeWrite`, `StoryCommandVo.OnPlayEnd`, serta ABI *by-value* `StoryLogInfo` pada `SetupLogData` di ARM64) baru diverifikasi pada interop Windows, bukan binary Android `330`. Menggabungkan 6 jalur besar (rewrite `il2cpp_api`/`metadata_resolver`, rewrite `bundle_hook` + korelasi parser, rewrite `story_hook`, refactor `platform/android/` + host hook harness + `mod_story_instant_auto`, rewriter CAB UnityPy, dan `Pack CI` `const_text`) ke dalam satu PR berisiko tinggi menimbulkan bug tersembunyi saat pertama kali dijalankan di MuMu. Pertimbangkan memecah menjadi **2 tahap rapat** (mis. **4A-1:** resolusi/probe `330` + `bundle_hook` + fix `story_hook` fallback + `const_text` + font diagnosis; **4A-2:** lapisan `platform/android/` + `runtime/src/modules/` + `mod_story_instant_auto` berbasis hasil trace `330` nyata).
2. **Dampak Berantai Kenaikan `min_runtime_version`:** §2 mengusulkan menaikkan `min_runtime_version` untuk pack penuh, padahal saat ini versi `0.1.0` tertanam di 4 tempat (`runtime/CMakeLists.txt`, `patcher/app/build.gradle.kts`, `.github/workflows/patcher-ci.yml` `three-way-pack-contract`, dan `compiler/profiles/priconne-retl-en.json`). Jika `min_runtime_version` dinaikkan, seluruh 4 titik itu harus ikut naik serentak (termasuk rilis ulang APK aplikasi Eris) agar CI dan installer tidak menolak pack. Perlu dievaluasi apakah bump versi benar-benar diperlukan untuk passthrough `bundles/` Schema v1.
3. **Kompleksitas Rewriter CAB `19 -> 13` Hanya untuk 4 File:** Dari `2.371` story numerik, **2.367** sudah bertarget Android (`13`) dan hanya **4** file (`1419001..1419004`) yang bertarget Win64 (`19`) — padahal keempatnya sudah berhasil diekstrak ke `stories/*.json`. Perlu ditimbang apakah menulis rewriter CAB UnityPy penuh di Phase 4A sepadan, atau lebih bersih mengirim 2.367 bundle Android apa adanya sementara 4 file Win64 memakai fallback JSON yang sudah diperbaiki (atau cukup uji dulu di MuMu apakah data-only `target 19` benar-benar ditolak Android Unity 6000).
4. **Gate Penahanan yang Terlalu Ketat & Default Modul:** Pastikan aturan *"withhold redirection where protection is incomplete"* di §3 hanya mewajibkan proteksi pada method `DeleteFile*` yang benar-benar ada di binary `330` (jangan sampai absennya method opsional versi Windows melumpuhkan seluruh swap story), dan perjelas apakah default `mod_story_instant_auto.enabled = false` sengaja dipasang sampai slider Phase 4B hadir (atau perlu catatan uji cepat via `config.json` di Phase 4A).

---

**Agent:** `Smart` | **Mode:** `Plan` | **Sesi:** `Lanjutan`
**Catatan:** Review peer atas Plan Phase 4A (`0ffcd807`) untuk menyelaraskan pemecahan PR, `min_runtime_version`, rewriter 4 bundle Win64, dan batas gate keamanan; gunakan tab Plan yang sama (atau `New Tab` karena pointer sudah commit-pinned).

```text
/plan
Review feedback on `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md` (commit `0ffcd8076ab5fed7338e383ffa56665111c89201` on `ImaterialC/A`, targeting `ImaterialC/Eris` @ `53433f508a29478b8635e51a9522b0ac50b341d6`):
- Agreed: The empirical 330 findings (`6000.0.75f1`, `_Injected` `ManagedSpanWrapper` boundary, `Elements.CommandStruct` vs `StoryCommandData`, 2,718 bundle census, `Hook_ConstText_Format` provenance gap, `DeleteFile` safety, and voice-aware `mod_story_instant_auto` watchdog design) are strong and directly explain the MuMu boot log.
- Open concerns / risks to weigh:
  - **PR blast radius vs unverified 330 managed signatures:** Because 330 has no standalone `global-metadata.dat`, several managed targets in §3–§5 (`loadStoryAndLipsyncDataMain`, `ConvertBinaryToCommandList`, `updateAutoPlayStory`, `onClickNextCommand`, `FinishTypeWrite`, `StoryCommandVo.OnPlayEnd`, and `SetupLogData`'s by-value struct ABI on ARM64) are Windows-interop candidates until traced on MuMu 330. Shipping all 6 workstreams (IL2CPP resolver overhaul, bundle/parser correlation, story rewrite, `platform/android/` + host hook harness + `mod_story_instant_auto`, UnityPy 19->13 CAB rewriter, and Pack CI `const_text`) in one PR carries high integration/debugging risk. Weigh splitting Phase 4A into two lean, independently verifiable slices (e.g., 4A-1: resolver/330 probe + bundle swap + story JSON fallback + `const_text` + font diagnosis; 4A-2: `platform/android/` boundary + module registry + `mod_story_instant_auto` informed by the live 330 trace) vs keeping a single PR.
  - **`min_runtime_version` lockstep across repos/CI:** Raising `min_runtime_version` in §2 affects `runtime/CMakeLists.txt` (`0.1.0`), `patcher/app/build.gradle.kts` (`ERIS_RUNTIME_VERSION`), `.github/workflows/patcher-ci.yml` (`three-way-pack-contract` `--runtime-version 0.1.0`), and `compiler/profiles/priconne-retl-en.json`. Weigh whether bumping `min_runtime_version` is actually needed for Schema v1 `bundles/` passthrough (or explicitly account for the full lockstep bump if it is).
  - **19 -> 13 UnityPy CAB rewriter cost vs 4-file scope:** Only 4 of 2,371 numeric story bundles (`1419001..1419004`) are Win64 target 19, and all 4 already decode into JSON timelines. Weigh whether building and maintaining an offline CAB target-platform rewriter in Phase 4A is justified right now versus passing the 2,367 Android bundles byte-for-byte and letting those 4 fall back to repaired JSON timelines (or first checking empirically on MuMu whether Android Unity 6000 rejects data-only target-19 TextAsset/MonoBehaviour bundles).
  - **Over-strict withholding gate & module rollout UX:** In §3, ensure the `DeleteFile` protection gate checks only delete methods that actually exist in 330 so an absent Windows-only method name doesn't disable all story swaps; also clarify the MuMu Phase 4A verification flow if `mod_story_instant_auto` defaults to `enabled: false` before Phase 4B adds UI toggles.

Evaluate these points critically: push back if you disagree with any concern or see a cleaner, simpler design, and update `Eris/Plans/2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md` (Rev 2) on `ImaterialC/A` accordingly, returning its commit-pinned link.
```

Begitu Rev 2 masuk, saya akan audit cepat untuk mengunci status `READY` supaya kita bisa langsung eksekusi!

## Gemini:

Sudah pernah diperiksa sejak audit awal proyek (22 Desember) dan saya baru saja mengecek ulang versi terbarunya — baik **`Archive/DaringTact-main`** (yang baru Anda update di `f28de1b0`), **`Archive/HachiDroid-main`**, maupun **`Hachimi` / `Hachimi-Edge`**.

Sebetulnya fondasi Eris *memang* sudah banyak belajar dari ketiganya (Dobby ARM64, 16 KB ELF, `ErisApplication` + `EntryApplication.mContext`, Senbei JNI, hingga struktur hook dasar). Alasan kita tidak menyalin mentah-mentah bukan karena tidak tahu, melainkan karena **di bagian yang sekarang sedang kita pecahkan di Phase 4A, kedua repo tersebut punya batas masing-masing**:

---

### 1. Perbandingan Jujur: Apa yang Bisa Ditiru vs. Kenapa Tidak Bisa Copy Mentah

| Referensi | Bagian yang Sangat Bagus untuk Ditiru (Jalan Pintas) | Alasan Tidak Bisa Copy Mentah ke Eris |
| :--- | :--- | :--- |
| **`DaringTact`** (`Archive/DaringTact-main` @ `f28de1b0`) | • Cara mereka membaca `StoryScene` / `CommandStruct` terbaru di `src/hooks/story_hook.cpp` (sudah di-update di `f28de1b0`!)<br>• Hook `AssetNameToCryptAtRelease` & `LoadAssetWithSubAssets_Internal` di `bundle_hook.cpp`<br>• Hook `Material.SetTexture(string/int)` + `_AlphaTex` & pengecekan `ObjectIdentity` di `texture_hook.cpp`<br>• Tambahan refleksi tipe parameter `il2cpp_method_get_param` / `il2cpp_type_get_name` di `il2cpp_api.cpp` | • **Masalah inti Phase 4A juga belum beres di DaringTact:** `bundle_hook.cpp` mereka pun **tidak me-hook `LoadFromFileAsync_Internal`** dan belum punya proteksi `DeleteFile` / `isSaveForDl`.<br>• **Font Android mereka tidak benar-benar selesai:** `font_mgr.cpp` mereka hanya membungkus `AssetBundle.LoadFromFile` dengan penangkap sinyal `SIGSEGV`/`siglongjmp` agar tidak crash saat bundle Windows ditolak.<br>• **Rapuh & monolitik:** Masih memakai offset mentah (`0x10`, `0x20`, `0x1D0`) + RVA hardcode `libunity.so` (`0x1a86cc8`) yang rawan patah saat update game, file membengkak 2.000+ baris per file, tidak punya modul `story_instant_auto`, dan belum punya de-obfuscator rotasi hash MasterDB (Track A Eris sudah lebih maju). |
| **`Hachimi` / `Hachimi-Edge`** (`Hachimi-Hachimi/Hachimi`, `kairusds/Hachimi-Edge`) | • **Arsitektur lintas-platform (`src/core` + `src/il2cpp` terpisah bersih dari `src/android` & `src/windows`)** — persis pola yang tepat untuk visi Android + Windows + iOS Eris.<br>• Cara melacak pemuatan async lewat `AssetBundleCreateRequest::get_assetBundle` dan `AssetBundleRequest::GetResult`. | • **Beda bahasa, beda game, beda engine UI:** Ditulis dalam **Rust** khusus *Umamusume* (`TMP_FontAsset` / TextMeshPro, `StoryTimelineData`, `Gallop`), sedangkan Priconne JP memakai **NGUI** (`UILabel`, `UIAtlas`, `CustomUILabel`, `Elements.StoryCommandPrint`, `Cute.AssetManager`).<br>• **Beda cara swap aset:** Hachimi memodifikasi objek *setelah* `LoadAsset_Internal`, bukan mengganti file mentah `storydata_*.unity3d` sebelum dimuat `Cute.AssetManager` seperti kebutuhan Priconne. |
| **`HachiDroid`** (`Archive/HachiDroid-main`) | • Alur patch split APK + integrasi Senbei JNI dan UX patcher Android. | • Berlisensi **GPL-3.0 + AGPL-3.0** serta bercampur kode *Umamusume/Tracen/UPE*. Di Eris kita sengaja menulis ulang bersih khusus Priconne dengan isolasi AGPL-3.0 (`-PerisIncludeSenbei=false`) dan UI sendiri bergaya Gakumas Localify. |

---

### 2. Jalan Tengah Paling Cepat (Tidak Perlu Meraba dari Nol)

Anda sama sekali tidak terlambat — poin Anda justru mengingatkan satu **jalan pintas besar** yang bisa langsung mempercepat **Phase 4A**:

1. **Jangan menebak ulang simbol `story_hook` dari nol:** Di commit `f28de1b0`, `Archive/DaringTact-main/src/hooks/story_hook.cpp` punya perubahan besar (`+1.347 / -348` baris). Smart Agent bisa langsung memeriksa *bagian penemuan `StoryScene` & `CommandStruct`* di sana sebagai referensi cepat (bukan copy-paste offset hardcode-nya, melainkan mengambil nama class/method/field-nya lalu tetap menyelesaikannya secara dinamis via `metadata_resolver`).
2. **Adopsi langsung pola yang sudah terbukti bekerja:**
   * Dari **DaringTact (`f28de1b0`)**: `AssetNameToCryptAtRelease`, `il2cpp_method_get_param` / `il2cpp_type_get_name`, serta (di 4C) `Material.SetTexture` + `_AlphaTex` + `ObjectIdentity`.
   * Dari **Hachimi-Edge**: batas folder bersih `core/` + `il2cpp/` vs `platform/{android,windows}/` dan pola pelacakan `AssetBundleCreateRequest::get_assetBundle` untuk async bundle.
3. **Tetap jaga keunggulan Eris** di atas keduanya: nol offset/RVA hardcode, MasterDB tahan rotasi hash, modul kecil terisolasi (`runtime/src/modules/`), proteksi `DeleteFile` saat asset swap `storydata_*.unity3d`, dan tanpa menghapus kredit tim penerjemah.

Apakah Smart Agent sudah menghasilkan **Rev 2** dari `2026-12-28_Phase4A-StorySwap-and-Modular-Runtime-Plan.md`? Kalau belum dikirim atau Anda ingin sekalian menyuruhnya menengok `Archive/DaringTact-main/src/hooks/story_hook.cpp` (`f28de1b0`) dan pola `AssetBundleCreateRequest` milik `Hachimi-Edge` saat merevisi plan, saya bisa langsung tambahkan catatan ringkasnya!

## Gemini:

### 1. Verdict Plan Phase 4A Rev 2 (`1f9f5159`): **`READY`**

Revisi Rev 2 sangat rapi dan sudah menutup keempat risiko dari review sebelumnya:
* **Dipecah menjadi 2 PR terpisah:** **4A-1 (§§1–5)** untuk probe simbol `330`, perbaikan fallback JSON, swap `storydata` Android berpenjaga, `ConstText` di Pack CI, dan diagnosis font; lalu **4A-2 (§6)** untuk batas `platform/android/`, registry modul, dan `mod_story_instant_auto` berbasis trace 4A-1.
* **Kompatibilitas `min_runtime_version=0.1.0` terjaga:** `2.367` bundle story Android ditaruh di folder saudara `story_bundles/android/` di luar `bundles/` sehingga klien lama otomatis mengabaikannya dengan aman tanpa perlu menaikkan versi serentak di 4 repo/workflow.
* **Konversi CAB `19 -> 13` ditunda:** Keempat story Kururu Win64 (`1419001–1419004`) memakai fallback JSON yang sudah diperbaiki dulu, sambil tetap menguji 2.367 bundle Android apa adanya.
* **Gate `DeleteFile` & langkah uji `config.json` di MuMu jelas:** Helper khusus Windows yang memang absen di `330` tidak akan memblokir swap Android.

Anda bisa langsung klik **Proceed / Apply** di tab Smart Agent untuk mengeksekusi **Slice 4A-1** terlebih dahulu.

---

### 2. Koreksi Penting Soal Lisensi Eris (GPL / AGPL vs. Closed-Source)

Perlu saya luruskan secara langsung supaya tidak salah pilih sejak awal: **GPL dan AGPL justru kebalikan dari "produk jadi tanpa kode"**.

* **GPL-3.0 / AGPL-3.0 (Copyleft Open-Source):** Mewajibkan Anda **menyediakan source code lengkap** kepada siapa saja yang menerima file jadi (APK/DLL). Lisensi ini cocok *hanya* jika Anda ingin Eris tetap open-source sekaligus melarang pihak lain mengambil kode Eris lalu menjual/menutupnya menjadi closed-source.
* **Jika tujuan Anda adalah Closed-Source (user hanya mendapat APK/DLL jadi tanpa source code):**
  * Anda harus memilih **Lisensi Proprietary / All Rights Reserved** (bukan GPL/AGPL) — dan **tidak boleh membundel library berlisensi GPL/AGPL** ke dalam biner distribusi tersebut.
  * **Perhatian pada `senbei-bridge` (`Tenshou170/Senbei`):** Dependensi ini berlisensi **`AGPL-3.0-only`**. Artinya:
    * Jika APK yang Anda bagikan menyertakan `libsenbei_jni.so` (`-PerisIncludeSenbei=true`), secara hukum Anda **wajib** membuka source code APK yang terhubung dengannya di bawah AGPL-3.0.
    * Jika Anda ingin merilis **closed-source tanpa kewajiban AGPL**, Anda harus memakai build **`-PerisIncludeSenbei=false`** (atau menulis modul unpacker sendiri tanpa Senbei). Komponen inti lain di Eris (`Dobby` Apache-2.0, `yyjson` MIT, `apksig` Apache-2.0, `ARSCLib` Apache-2.0, `BouncyCastle` MIT) semuanya **aman** untuk closed-source.

---

### 3. Sanggahan & Alternatif untuk Proposal Tekstur Nama Kembar (`event_logo_00000.png`) & Atlas Splitting

Bukti datamine Anda sangat jelas: `event_logo_00000.png` punya nama identik di `eventdata_10201` sampai `eventdata_10222` dengan gambar logo yang seluruhnya berbeda\[image\_ff2d9b.png\] \[image\_ff2d37.jpg\].

**Sanggahan terhadap proposal "paksa semua tekstur ikut struktur folder CDN":**
Seperti yang Anda khawatirkan sendiri, memaksa seluruh tekstur lama di `PriconneRe-TL` dipetakan ulang ke struktur direktori CDN secara manual akan terlalu berat untuk dirawat. Memaksa seluruh tekstur menggunakan *pixel hash* di runtime Android juga mahal (butuh *GPU readback* yang bikin stutter).

**Alternatif Hibrida yang Lebih Praktis (Tanpa Bongkar Folder Lama):**

1. **Tekstur bernama unik (~90%+ aset) → tetap O(1) pakai nama saja.** Tidak perlu hash maupun pindah folder.
2. **Tekstur bernama kembar (`event_logo_00000.png`, `Btn_EvQuest.png`) → kunci `(bundle_scope, texture_name)` + pemetaan otomatis di compiler:**
   * **Di Runtime (`liberis.so`, Phase 4C):** Saat `bundle_hook` memuat `AssetBundle` (yang sudah mencatat nama logis seperti `eventdata_10203`), runtime menempelkan tag asal bundle pada `Texture2D` hasil `LoadAsset*`. Saat mencari pengganti, `TextureManager` mengecek **`(bundle_scope, nama)`** lebih dulu; jika tidak ada baru jatuh ke `nama` polos.
   * **Di Compiler (`eris-compile`) — supaya Anda TIDAK perlu memetakan ulang manual:**
     * Untuk **tekstur baru** ke depan, tim bisa langsung menaruhnya di folder ber-scope (mis. `Texture/Event/10203/event_logo_00000.png` atau path CDN).
     * Untuk **tekstur lama `PriconneRe-TL`**, compiler bisa mengotomatiskan pemetaannya secara offline: baca ID dari folder `Event/<id>/` yang sudah ada, atau cocokkan `[HASH]` XUnity pada nama file lama secara sekali jalan terhadap folder datamine lokal (`D:\CDN\`) saat build untuk menghasilkan peta **`texture_scopes.json`** (`"eventdata_10203/event_logo_00000" -> "textures/Texture2D/..."`). Dengan begitu, folder `PriconneRe-TL` lama tidak perlu dirombak manual, tetapi tabrakan nama selesai dengan nol beban *GPU readback* di HP.
3. **Pemecahan Atlas (*Per-Sprite Overlay*):**
   * Setuju penuh bahwa menimpa 1 gambar Atlas utuh itu rapuh saat Cygames merombak atau menambah sprite baru di update CDN (sprite baru bisa hilang/glitch).
   * Di **Phase 4C**, selain mode `Atlas.png + Atlas.json` penuh, kita bisa menambah mode **per-sprite patch** (memasang potongan sprite terjemahan berdasarkan `UISpriteData.name` langsung ke koordinat atlas *live* dari CDN, atau memisahkan material khusus per sprite yang diterjemahkan). Jadi meskipun CDN mengacak ulang posisi sprite di atlas, sprite lama tetap terpasang tepat dan sprite baru dari Cygames tidak ikut rusak.

---

### Ringkasan Aksi Sekarang

1. **Langsung jalankan Slice 4A-1** dengan klik **Proceed / Apply** pada Plan Phase 4A Rev 2 (`1f9f5159`).
2. **Tentukan arah lisensi Eris** (mau **AGPL-3.0 open-source** dengan 1-tap Senbei aktif, atau **Proprietary closed-source** tanpa membundel Senbei).
3. Jika Anda setuju dengan **arsitektur tekstur hibrida (`texture_scopes.json` otomatis + per-sprite atlas)**, saya bisa langsung mencatatnya ke Roadmap Phase 4C di `ImaterialC/A` agar tidak tercecer.

Powered by Gemini Exporter (https://www.ai-chat-exporter.com)
