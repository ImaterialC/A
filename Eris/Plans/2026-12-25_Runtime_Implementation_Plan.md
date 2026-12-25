# Implementation Plan — Project Eris Native Android Runtime (`runtime/` → `liberis.so`)

- **Revision:** Rev 2 (2026-12-25 — incorporates owner review of Rev 1 `9be0bb24c4fa5ddd36814c4e2a382c23b5a81041`)
- **Target Repository / Baseline:** `ImaterialC/Eris` (`main` @ `e45b33780f5140e349a31d0d6fa6628d7fa075e9`)
- **Governance Alignment:** `docs/architecture/adr-001-core-decisions.md`, `docs/architecture/adoption-roadmap.md`, `docs/research/archive-baseline-audit.md`
- **Target Game:** *Princess Connect! Re:Dive JP* (`jp.co.cygames.princessconnectredive`, verified stock ref `12.9.7` / versionCode `327`, Unity `6000.0.75f1`)
- **Output Artifact:** `liberis.so` (`arm64-v8a` primary, `x86_64` secondary), 16 KB ELF page-aligned, static C++ STL (`c++_static`), serving **Path 1** (pre-patched APK/XAPK export) and **Path 2** (on-device non-root patcher `dev.imaterial.cornelia.eris`), while remaining decoupled for deferred **Path 3** (Zygisk).

---

## 1. Goal Description

Build a clean-sheet, lightweight, Android-first C++17 localization runtime under `runtime/` that compiles to `liberis.so` via CMake + Android NDK r27 LTS in GitHub Actions CI.

Rather than porting `Archive/DaringTact-main/`, Eris replaces its structural defects with deterministic Android engineering:
1. **Zero Windows/desktop baggage:** No DX11, Dear ImGui, MinHook, `dxgi`/`version` proxies, `platform.h` Win32 shims, or no-op `__try`/`__except` macros.
2. **Metadata-first IL2CPP resolution:** Resolve struct field offsets, `List<T>` layouts, and struct array element strides dynamically via IL2CPP metadata at init—eliminating the ~50+ hardcoded offsets, 22 hardcoded `libunity.so` RVAs, positional vtable indices (`methods.size() == 56`), and obfuscated symbols (`BEEMCBAGCAE`, `FOLKHKIMOIO`).
3. **True Android fault & thread safety:** Eliminate the unsafe process-wide `SIGSEGV` / shared `sigjmp_buf` handler in font loading, validate UnityFS headers before calling `AssetBundle.LoadFromFile`, enforce explicit null/bounds/liveness checks, and protect all shared state and log I/O.
4. **Mobile performance & low RAM:** Replace naive hand-rolled JSON scanners with **`yyjson`** (MIT), load static dictionaries asynchronously during Unity boot to avoid ANRs, and switch story timelines from eager parse-all-at-boot to **lazy on-demand loading**.
5. **Honest scope & true multi-script (including CJK) support:** Ship only verified, implemented subsystems (no unimplemented JSON movie subtitle or native plugin claims) and drive custom font / `text_settings.json` styling strictly from **Eris translation provenance**, working cleanly for English, European, Cyrillic, Korean, Thai, and Simplified/Traditional Chinese packs alike without regressing untranslated Japanese UI.

---

## 2. Locked Design Decisions (Approved in Rev 1 Review)

| Decision | Locked Choice |
| :--- | :--- |
| **Q1 — Hooking Backend** | Pinned source-built **Dobby** via CMake `FetchContent` for both `arm64-v8a` and `x86_64`, isolated behind 1-file `HookEngine` facade (swappable to ShadowHook if ever needed). |
| **Q2 — Runtime Dumpers** | Lightweight `dump_missing_strings` kept behind runtime `config.json` toggle (default `false`). Heavy GPU `dump_textures` omitted from Phase 1. |
| **Q3 — Movie Subtitle JSON** | Explicitly deferred to post-MVP. Phase 1 supports binary `.usm` / `.acb` / `.awb` / AssetBundle redirection only (zero unimplemented claims). |
| **Q4 — `ErisApplication` ↔ `liberis.so` Bridge** | Optional `ErisBootstrap` JNI path injection + exported `eris_configure_paths(...)` C API with automatic POSIX fallback (`/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris/` → `Android/data/...` → `/data/data/...`). |
| **Q5 — CI NDK & API Baseline** | `ANDROID_PLATFORM=android-24` + NDK r27 LTS (`27.2.12479018`) on `ubuntu-latest`, `ANDROID_STL=c++_static`, verified 16 KB ELF `PT_LOAD` alignment. |

---

## 3. Critical Review Resolutions (Rev 2 Hardening)

### 3.1 Zero-Race Bootstrap Ordering (`JNI_OnLoad` vs `ErisBootstrap` vs Pure `dlopen`/Zygisk)
- **Problem identified:** `System.loadLibrary("eris")` runs `__attribute__((constructor))` and `JNI_OnLoad` *before* Java can execute a subsequent `ErisBootstrap.nativeConfigurePaths(...)` call. Opening `eris.log` or spawning `PackThread` inside the constructor/JNI_OnLoad using fallback POSIX paths would race with or ignore JNI-injected paths.
- **Clean-sheet solution — Two-Phase Bootstrap with Pre-Load Static Fields + `std::call_once` Gate:**
  1. **Phase A (Inside `__attribute__((constructor))`):**
     - **Never** opens `eris.log`, reads `config.json`, or spawns `PackThread`. Logs strictly to Android logcat (`__android_log_print`, tag `Eris`).
     - Spawns `WaitThread` immediately to poll `dlopen("libil2cpp.so", RTLD_NOLOAD)` and hook `il2cpp_init` (waiting for `libil2cpp.so` has **zero** dependency on storage paths!).
  2. **Phase B (Inside `JNI_OnLoad` — Path 1 & Path 2):**
     - Marks `g_jniOnLoadSeen = true` and registers `ErisBootstrap.nativeConfigurePaths(String primary, String fallback)` if `dev/imaterial/cornelia/eris/bridge/ErisBootstrap` exists (clearing `ClassNotFoundException` cleanly if absent).
     - **Preferred zero-race Java contract:** `ErisApplication.attachBaseContext()` populates `ErisBootstrap.sPrimaryDir` and `ErisBootstrap.sFallbackDir` (plain Java `static String` fields) **before** calling `System.loadLibrary("eris")`. `JNI_OnLoad` reads those static fields synchronously right inside `JNI_OnLoad`, commits the authoritative paths, and calls `EnsureStorageBootstrapped()` immediately (**0 ms delay, 0 race**!).
     - **Secondary post-load Java contract:** If `ErisBootstrap` class exists but `sPrimaryDir` is still `null`, `JNI_OnLoad` sets `g_awaitingJavaPaths = true` and returns without touching disk—expecting Java's next line (`nativeConfigurePaths(...)`) to commit paths and call `EnsureStorageBootstrapped()`.
     - **No-`ErisBootstrap` Java loader:** If `FindClass` returns `null`, `JNI_OnLoad` calls `EnsureStorageBootstrapped()` immediately with POSIX fallback.
  3. **Phase C (Pure `dlopen` / Future Path 3 Zygisk & Safety Net):**
     - If `g_jniOnLoadSeen == false` (no `JNI_OnLoad` ran), `WaitThread` waits a tiny `50 ms` grace window and calls `EnsureStorageBootstrapped()` with POSIX fallback.
     - If `g_awaitingJavaPaths == true` and Java fails to call `nativeConfigurePaths` within `250 ms` (or before `Hook_il2cpp_init` fires), `EnsureStorageBootstrapped()` commits POSIX fallback automatically.
  4. **Single-Execution Guarantee:** `EnsureStorageBootstrapped()` is guarded by `std::call_once` (opening `eris.log`, loading `config.json` + `eris-pack.json`, and launching `PackThread` **strictly once**). Any late `eris_configure_paths()` call after bootstrap logs a clear `[WARN]` rather than mutating active paths mid-load.

### 3.2 CJK-Safe Styling: Pure Eris Translation Provenance (Eliminating `!ContainsJapanese`)
- **Problem identified:** Using `!ContainsJapanese(text)` to decide whether a label holds translated text breaks Simplified/Traditional Chinese (`zh-CN`/`zh-TW`) packs whose Hanzi overlaps `U+4E00–U+9FFF` (causing both missed font/`text_settings.json` styling AND false re-translation/missing-string dumps).
- **Clean-sheet solution — Zero-Script-Heuristic Provenance Tracking:**
  - **Drop `!ContainsJapanese(text)` as a styling trigger completely.**
  - Maintain a lightweight, thread-safe **Translated-Output Hash Set** inside `TranslationStore` (`std::unordered_set<uint64_t>` of 64-bit FNV-1a hashes of UTF-8 outputs, bounded at 131,072 entries / ~2 MB max):
    - `DBHook::Hook_Query_GetText`: whenever a MasterDB cell is translated → `RecordTranslatedOutput(translated)`.
    - `UIHook::Hook_ConstText_Name(textId)`: whenever translated → `RecordTranslatedOutput(translated)` + set thread-local `t_lastConstText = { trStr, origJp, textId, /*wasTranslated=*/true }`.
    - `UIHook::Hook_ConstText_Format(textId, args)`: check `TranslationStore::HasConstText(textId)` *before* invoking original; if `true` and return string is non-empty → `RecordTranslatedOutput(formattedUtf8)` + mark `t_lastConstText.wasTranslated = true`. (Handles runtime-formatted CJK strings like `"获得了 {0} 个宝石！"` that aren't literally in `const_text.json`!)
    - `StoryHook`: registers translated dialogue/name/choice outputs.
    - `UIHook`: records `info.lastAppliedText` on the tracked label.
  - **`UIHook::EvaluateLabelText` decision order:**
    1. **Provenance check first:** If `inValue` matches `t_lastConstText` (`wasTranslated == true`), OR `currentStr == info.lastAppliedText`, OR `TranslationStore::WasTranslatedOutput(currentStr)` → treat label as **`isTranslated = true`** (apply `text_settings.json` + custom font; **skip** re-translation and missing-string dumping!).
    2. **Translation lookup second:** Otherwise attempt translation in order: `ui_paths` → `constTextId` (direct integer lookup, no script filter!) → `story` fallback. `ContainsJapanese(currentStr)` is demoted strictly to a fast pre-filter to skip pure ASCII/numeric HUD strings (`"123/456"`, `"LV.99"`) during string-keyed lookups and missing-string dumping.
    3. **Untranslated JP labels** fail both provenance and lookup → `isTranslated = false` → stock JP font and original layout remain 100% untouched.
  - **Font safety for CJK vs Latin packs:** `FontManager::CurrentFontSupportsJapanese()` (`Font.HasCharacter(0x3042)`) continues to guard global `UIFont::get_dynamicFont` replacement (safe when a CJK font includes kana; skipped for Latin-only fonts so untranslated JP never renders `□□□` tofu), while per-label font assignment in `ApplyTextSettingsToLabel` applies strictly when `isTranslated == true`.

### 3.3 `libil2cpp.so` Symbol Visibility & Dobby NDK r27 / 16 KB Build Hazards
1. **Declarative Required vs Optional `il2cpp_*` Symbol Resolution (`Il2CppApi`):**
   - Unpacked `libil2cpp.so` exports beyond `il2cpp_init` are **UNVERIFIED** on stock `12.9.7` until Phase 3 unpacking (and empirically `il2cpp_method_get_pointer` is known NOT to be exported by standard Unity Android builds—`DaringTact` already fell back to `*(void**)method`).
   - `Il2CppApi::Init()` uses a declarative table `{ symbolName, &fnPtr, isRequired }`:
     - Resolution order: (1) `dlsym(hIl2Cpp, name)` → (2) ELF `.dynsym` / `.symtab` scan of `libil2cpp.so` itself via `dl_iterate_phdr` (zero hardcoded `libunity.so` RVAs!).
     - Emits a concise diagnostic summary logging `resolved/total` and naming **every missing symbol explicitly** in `eris.log` & logcat.
     - **Required core symbols** (`il2cpp_domain_get`, `il2cpp_domain_assembly_open`, `il2cpp_assembly_get_image`, `il2cpp_class_from_name`, `il2cpp_class_get_method_from_name`, `il2cpp_string_new_utf16`): if any is missing, `Il2CppApi::Init()` returns `false`, logs `[ERROR]`, and cleanly aborts hook installation so the game runs unmodded without crashing.
     - **Optional / fallback-capable symbols:**
       - `il2cpp_method_get_pointer`: proven `*(void**)method` (`MethodInfo::methodPointer` at offset `0x00`) fallback.
       - `il2cpp_class_array_element_size`: falls back to `il2cpp_class_value_size` → `il2cpp_class_instance_size - sizeof(Il2CppObject)`; if all unavailable, degrades `PreprocessStoryScript` gracefully while keeping live `StoryCommandPrint::setPrintText` hook active.
       - `il2cpp_class_get_field_from_name` / `il2cpp_field_get_offset`: `MetadataResolver` marks unresolved fields invalid; each hook disables only the affected sub-feature with a `[WARN]`.
   - **Pre-device verification gate (Phase 3):** Once `libil2cpp.so` is unpacked from `Apk/...config.arm64_v8a.apk`, run `llvm-readelf --dyn-syms libil2cpp.so` against our symbol descriptor table before device testing.
2. **Dobby + NDK r27 (`c++_static` + 16 KB) CI Hazards & Guards:**
   - **Minimal core build:** Before `FetchContent_MakeAvailable(dobby)`, pin an exact commit SHA and force `DOBBY_GENERATE_SHARED=OFF`, `DOBBY_DEBUG=OFF`, `Plugin.SymbolResolver=OFF`, `Plugin.ImportTableReplace=OFF`, `Plugin.Android.BionicLinkerUtil=OFF`, and `NearBranch=OFF` (Priconne's `libil2cpp.so` is 309.8 MB, exceeding ARM64's ±128 MB direct branch range; full 64-bit absolute jumps avoid trampoline-cave allocation failures across 300+ MB `.text`, with option to revisit `NearBranch=ON` only if a `<16`-byte target function is ever encountered).
   - **CMake 3.31+/4.0 & Clang 18 compatibility:** Pass `-DCMAKE_POLICY_VERSION_MINIMUM=3.5` if Dobby's upstream `CMakeLists.txt` declares an older `cmake_minimum_required`, and keep `-Wno-unused-parameter` scoped appropriately so Clang 18 warnings in Dobby don't fail builds.
   - **16 KB page alignment & runtime `mprotect`:** Apply `-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384` to the final `liberis.so` link (verified by `verify_elf_16kb.py`), and verify the pinned Dobby commit queries runtime `sysconf(_SC_PAGESIZE)` (not hardcoded `4096`) for `mprotect`.
   - **Zero symbol leakage:** Apply `-Wl,--exclude-libs,ALL` + `runtime/cmake/liberis.map` version script and enforce the exact dynamic export whitelist in `verify_elf_16kb.py`.

### 3.4 Execution Scope & Testing Discipline
- **Lean Phase 1 Tests:** Strictly 3 compact host CTest files (core UTF/text/UnityFS, config/manifest, store/provenance/settings/bundle index) + `runtime/scripts/verify_elf_16kb.py` for the CI ELF/ABI gate. No mock-IL2CPP harness.
- **Stop-After-Coding Discipline:** During Phase 1 execution, complete the `runtime/` implementation and CI workflow cleanly without extraneous chores or verification retry loops, publish the concise handoff report to `ImaterialC/A`, and let GitHub Actions CI run the full NDK + CTest + ELF verification suite.

---

## 4. Architecture Overview

### 4.1 Layered Module Architecture

```mermaid
flowchart TD
    subgraph Entry["Android Entry & Zero-Race Bridge (android/)"]
        JNI["JNI_OnLoad (Reads ErisBootstrap static dirs / registers nativeConfigurePaths)"]
        CTOR["__attribute__((constructor)) (Starts WaitThread ONLY — zero disk I/O)"]
        BOOT["EnsureStorageBootstrapped (std::call_once -> eris.log, config, PackThread)"]
    end

    subgraph Core["Pure C++17 Core — Host-Testable (core/ & data/)"]
        CFG["Config + Storage Resolver (config.json, eris-pack.json)"]
        LOG["Thread-Safe Logger (eris.log + eris.prev.log + logcat 'Eris')"]
        JSON["yyjson (MIT, vendored 2 files)"]
        TEXT["UTF Codec, Ruby/BBCode Stripper, Story Chunk Splitter, UnityFS Validator"]
        STORE["TranslationStore (MasterDB, ConstText, UIPaths, Lazy Story Index, Provenance Set, TextSettings, BundleIndex)"]
    end

    subgraph Runtime["IL2CPP & Hook Infrastructure (il2cpp/ & hook/)"]
        API["Il2CppApi (Declarative Required/Optional Table: dlsym + ELF fallback)"]
        META["MetadataResolver (Dynamic Field Offsets & Struct Strides)"]
        HENG["HookEngine Interface (Pinned Source-Built Dobby Backend)"]
    end

    subgraph Hooks["6 Priconne Hook Subsystems (hooks/)"]
        H_DB["DBHook (Sqlite3Plugin.Query + Extensible v1_hash Map)"]
        H_UI["UIHook (ConstText, UILabel/CustomUILabel, Provenance Styling, AAPCS64 Vector3, UIFont)"]
        H_ST["StoryHook (Lazy Pre-Translate, Continuations, Choices, Backlog)"]
        H_TX["TextureHook + TextureManager (UIAtlas + Texture2D + HideFlags)"]
        H_BN["BundleHook (Cute.AssetManager, CRC=0, CRIWARE .usm/.acb/.awb)"]
        H_GR["GraphicsHook (ViewManager::ChangeView -> VIEW_BATTLE, Native 4x Safety)"]
    end

    JNI --> BOOT
    CTOR --> API
    BOOT --> CFG
    BOOT --> LOG
    BOOT --> STORE
    API --> META
    META --> Hooks
    HENG --> Hooks
    STORE --> Hooks
    JSON --> CFG
    JSON --> STORE
    TEXT --> STORE
    TEXT --> H_ST
    TEXT --> H_UI
```

### 4.2 Zero-Race Boot & Async Initialization Sequence

```mermaid
sequenceDiagram
    participant App as ErisApplication (Path 1/2)
    participant Lib as liberis.so (ctor / JNI_OnLoad)
    participant PackThread as Pack Loader Thread
    participant WaitThread as IL2CPP Wait Thread
    participant Unity as UnityPlayer / libil2cpp.so

    App->>App: ErisBootstrap.setPendingPaths(primary, fallback)
    App->>Lib: System.loadLibrary("eris")
    Note over Lib: ctor spawns WaitThread ONLY (logcat only, zero disk I/O)
    Lib-->>WaitThread: Poll libil2cpp.so (5ms->20ms backoff, 60s cap)
    Lib->>Lib: JNI_OnLoad reads ErisBootstrap static paths -> EnsureStorageBootstrapped() [once]
    Lib->>Lib: Open eris.log + load config.json + eris-pack.json
    Lib-->>PackThread: Spawn async pack loader (master, const_text, ui_paths, story, text_settings, indexes)
    App<<--Lib: System.loadLibrary("eris") returns (0ms delay, zero race)
    Unity->>Unity: dlopen("libil2cpp.so")
    WaitThread->>Unity: dlopen("libil2cpp.so", RTLD_NOLOAD) succeeds
    WaitThread->>Unity: dlsym("il2cpp_init") -> HookEngine::Install(il2cpp_init)
    Unity->>Lib: Hook_il2cpp_init(domain_name)
    Lib->>Unity: Call original il2cpp_init(domain_name)
    Lib->>Lib: EnsureStorageBootstrapped() [no-op if done] + Il2CppApi::Init() + MetadataResolver::ResolveAll()
    Lib->>Unity: Install 6 Hook Subsystems (DB, UI, Story, Texture, Bundle, Graphics)
```

---

## 5. Proposed Changes

All new files live under `runtime/` and `.github/workflows/` (zero modifications to `Archive/` or `Apk/`).

### 5.1 Build System & Third-Party Dependencies
- `[NEW] runtime/CMakeLists.txt`:
  - `eris_core` (`STATIC` library): pure C++17 + `yyjson` (builds on both host Linux and Android NDK).
  - `eris` (`SHARED` library → `liberis.so`, Android-only): links `eris_core`, pinned source-built `dobby` (`FetchContent`, `DOBBY_GENERATE_SHARED=OFF`, `DOBBY_DEBUG=OFF`, `NearBranch=OFF`, plugins disabled), and `log`, `dl`, `z` (`c++_static`).
  - Strict linker flags: `-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384 -Wl,--gc-sections -Wl,--exclude-libs,ALL -Wl,--version-script=${CMAKE_CURRENT_SOURCE_DIR}/cmake/liberis.map`.
  - Produces unstripped `liberis.sym.so` alongside stripped `liberis.so` in CI.
- `[NEW] runtime/cmake/liberis.map`: Whitelists **only** `JNI_OnLoad`, `eris_configure_paths`, `eris_get_version`, `eris_get_status_json`.
- `[NEW] runtime/third_party/yyjson/`: Vendored official MIT `yyjson.h` + `yyjson.c` + `LICENSE` + `runtime/third_party/README.md`.

### 5.2 Pure C++17 Core Layer (`runtime/src/core/` & `runtime/src/data/`)
- `[NEW] runtime/src/core/logger.{h,cpp}`: Mutex-protected persistent `FILE*` (`eris.log`, rotating previous session to `eris.prev.log`) + Android logcat tag `Eris`; supports pre-bootstrap logcat-only mode before `EnsureStorageBootstrapped()`; severity levels (`debug`/`info`/`warn`/`error`).
- `[NEW] runtime/src/core/config.{h,cpp}`: Android-only storage resolver (JNI/C-injected paths → `/sdcard/Android/media/jp.co.cygames.princessconnectredive/Eris` → `Android/data/...` → `/data/data/...`) and `yyjson`-backed `config.json` (`fps_unlock`, `target_fps` clamped `[30, 60]`, subsystem toggles, `dump_missing_strings` default `false`, `allow_legacy_font_bundles` default `false`, `log_level` default `"info"`).
- `[NEW] runtime/src/core/utf.{h,cpp}`: Strict UTF-8 ↔ UTF-16 codec + `ContainsJapanese()`.
- `[NEW] runtime/src/core/text_utils.{h,cpp}`: Ruby/BBCode stripper, newline normalizer, `{playername}` → `{0}`, color tag inheritance, continuation-`PRINT` chunk splitter, hierarchy node normalizer, and 64-byte `UnityFS` header validator (magic, format version, Unity generator version string).
- `[NEW] runtime/src/data/pack_manifest.{h,cpp}`: Parses optional `eris-pack.json`, logs pack metadata, verifies `min_runtime_version`.
- `[NEW] runtime/src/data/translation_store.{h,cpp}`:
  - Async background loading behind `std::shared_mutex`.
  - MasterDB (`master.json` + `master/*.json` + extensible `master_tables.json`), ConstText (`const_text.json`, excluding the 6 `CHARACTER_KANA_*` collation IDs), UIPaths (`ui_paths.json`), fallback `story.json`, and **lazy per-story timeline index & single-story loader** (`stories/index.json` or filename scan; parse only active `storyId` on `StartStory`, release on `ExitStory`).
  - Bounded 64-bit FNV-1a **Translated-Output Provenance Set** (`RecordTranslatedOutput` / `WasTranslatedOutput`) enabling CJK-safe styling across all scripts.
  - Optional background `dump_missing_strings` JSON writer (active only when `config.dump_missing_strings == true`).
- `[NEW] runtime/src/data/text_settings.{h,cpp}`: `yyjson`-backed `text_settings.json` parser (`global`/`*`, `story_dialogue`, `story_name`, exact paths, wildcard `*` segments).
- `[NEW] runtime/src/data/bundle_index.{h,cpp}`: `std::filesystem` recursive indexer for `bundles/`, `movies/`, `audio/` with Cygames logical prefixes (`a/`, `b/`, `m/`, `s/`).

### 5.3 IL2CPP & Hooking Layer (`runtime/src/il2cpp/` & `runtime/src/hook/`)
- `[NEW] runtime/src/il2cpp/il2cpp_api.{h,cpp}`: Declarative required/optional `il2cpp_*` descriptor table resolved via `dlsym(hIl2Cpp, ...)` + ELF `.dynsym`/`.symtab` fallback on `libil2cpp.so` via `dl_iterate_phdr`; per-symbol missing diagnostics; proven `MethodInfo->methodPointer` (`*(void**)method`) fallback; zero `libunity.so` RVAs.
- `[NEW] runtime/src/il2cpp/metadata_resolver.{h,cpp}`: Walk-up-inheritance field/method resolver producing a single typed `GameLayout` struct at init (`UnityEngine.Object::m_CachedPtr`, `List<T>`, `UILabel`, `UIWidget`, `UIFont`, `CustomUILabel`, `PartsEquipmentDetail`, `StoryManager`, `StoryScene`, `StoryCommandPrint`, `StoryCommandData` stride & fields, `StoryLogInfo`, `UISprite`, `UIAtlas`, `UISpriteData`). Graceful per-feature degradation with `[WARN]` logs if any field is unresolved.
- `[NEW] runtime/src/il2cpp/master_tables.inl`: Compiled-in 1,000-table `v1_<sha256>` baseline (extensible via `translations/master_tables.json`).
- `[NEW] runtime/src/hook/hook_engine.h` & `hook_engine_dobby.cpp`: Swappable inline-hook facade backed by pinned source-built Dobby.

### 5.4 Android Hook Subsystems (`runtime/src/hooks/` & `runtime/src/unity/`)
- `[NEW] runtime/src/unity/font_manager.{h,cpp}`: Pure-C++ `UnityFS` header pre-validation (compares against `Application.get_unityVersion()`, skips incompatible Unity 2018 bundles on Unity 6000 unless `allow_legacy_font_bundles = true`), main-thread lazy `AssetBundle.LoadFromFile`, `HideFlags.HideAndDontSave` (`61`) + `DontDestroyOnLoad` + pinned GC handle, `HasCharacter(0x3042)` guard, zero `SIGSEGV` hacks.
- `[NEW] runtime/src/unity/texture_manager.{h,cpp}`: `UIAtlas` (PNG + `yyjson` UV overrides via metadata-resolved `UISpriteData`) & `Texture2D` replacement with `HideFlags` + GC handle safety; GPU texture dumper omitted.
- `[NEW] runtime/src/hooks/db_hook.{h,cpp}`: `Sqlite3Plugin.Query`/`PreparedQuery`/`Connection` hooks; never inline-hooks `GetInt`; skips `unit_data` col `2` kana sort key; records translated outputs in provenance set; zero `ObscuredString` hooks.
- `[NEW] runtime/src/hooks/ui_hook.{h,cpp}`: `ConstText::Name/Format`, `UILabel`/`CustomUILabel`/`UnityEngine.UI.Text`, `UIFont::get_dynamicFont`, `UIPanel::LateUpdate` (rate-limited FPS check), `PartsEquipmentDetail` anti-flicker; strict ARM64 AAPCS64 HFA `Vector3` by-value register signatures; pure provenance-driven styling (CJK-safe); bounded per-label cache evicted on `OnDisable`.
- `[NEW] runtime/src/hooks/story_hook.{h,cpp}`: `StoryManager`/`TutorialStoryManager`, `StoryCommandPrint`, `StoryChoiceController`, `StoryLogContainer::SetupLogData`; lazy per-story JSON parse, in-memory `storyCommandList` pre-translation, GC handle cleanup on `ExitStory`, `AllTextLogDictionary` rebuild, non-obfuscated `StoryUtility::GetStoryChaptionTitle`.
- `[NEW] runtime/src/hooks/texture_hook.{h,cpp}`: `UISprite`, `UITexture`, `Material` hooks with recursion guard and liveness checks.
- `[NEW] runtime/src/hooks/bundle_hook.{h,cpp}`: `Cute.AssetManager`, `AssetBundle.LoadFromFile_Internal` (`crc = 0`), `CriManaMovieMaterial::set_moviePath`, `CriMana.Player::SetFile` (binary `.usm`/`.acb`/`.awb`/bundle redirection only).
- `[NEW] runtime/src/hooks/graphics_hook.{h,cpp}`: Direct `Application::set_targetFrameRate`/`get_targetFrameRate` icalls (never inline-hooked), `ViewManager::ChangeView -> VIEW_BATTLE (29)` detection preserving 100% native 4x battle timing, monotonic-clock (`>= 500 ms`) rate-limited menu FPS maintenance.

### 5.5 Android Entry Point & Zero-Race Bridge (`runtime/src/android/`)
- `[NEW] runtime/src/android/entry.cpp`: Implements the 3-phase zero-race bootstrap (§3.1): constructor spawns `WaitThread` only; `JNI_OnLoad` reads `ErisBootstrap` static dirs / registers `nativeConfigurePaths` and calls `EnsureStorageBootstrapped()` (`std::call_once`); pure-`dlopen` Zygisk grace window + `Hook_il2cpp_init` fallback; exports `eris_configure_paths`, `eris_get_version`, `eris_get_status_json`.

### 5.6 Lean Host Unit Tests & GitHub Actions NDK CI
- `[NEW] runtime/tests/` (3 lean host C++17 CTest files):
  - `test_utf_and_text.cpp`: UTF-8/UTF-16, `ContainsJapanese`, `StripRubyAndTags`, color inheritance, `SplitContinuationChunks`, `NormalizeHierarchyNodeName`, `ValidateUnityFsHeader` (Unity 6000 vs 2018 fixtures).
  - `test_config_and_manifest.cpp`: `config.json` defaults/clamping/round-trip, `eris-pack.json` parsing & min-version check.
  - `test_translation_store.cpp`: `master.json` + `master_tables.json`, `const_text.json` (kana exclusion), `ui_paths.json`, lazy story index & single-story parse, **CJK/Chinese + Cyrillic + Latin provenance tracking**, `text_settings.json` exact/wildcard matching, `bundle_index` prefix lookup.
- `[NEW] runtime/scripts/verify_elf_16kb.py`: Verifies ELF machine (`AArch64`/`x86-64`), all `PT_LOAD` `p_align >= 0x4000`, `DT_NEEDED` whitelist (no `libc++_shared.so`), and exact dynamic export whitelist (`JNI_OnLoad`, `eris_*`, zero leaked Dobby/internal symbols).
- `[NEW] .github/workflows/runtime-ci.yml`:
  - `host-unit-tests` (`ubuntu-latest`): builds `eris_core` + 3 tests with `-fsanitize=address,undefined` and runs `ctest --output-on-failure`.
  - `android-ndk-build` (`ubuntu-latest`, matrix `[arm64-v8a, x86_64]`, NDK `27.2.12479018`, `android-24`, `c++_static`, `Release`): builds `liberis.so`, runs `verify_elf_16kb.py`, uploads stripped `liberis-<abi>.so`, unstripped `liberis-<abi>.sym.so`, and `eris-runtime-manifest.json`.

---

## 6. Verification Plan

### Automated Verification (GitHub Actions CI)
1. **Host Core Unit Tests + ASan/UBSan:**
   ```bash
   cmake -S runtime -B build-host -DERIS_BUILD_TESTS=ON -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"
   cmake --build build-host --parallel
   ctest --test-dir build-host --output-on-failure
   ```
2. **Android NDK r27 Cross-Build + 16 KB ELF Gate (`arm64-v8a` & `x86_64`):**
   ```bash
   cmake -S runtime -B build-arm64 \
     -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK_HOME/build/cmake/android.toolchain.cmake" \
     -DANDROID_ABI=arm64-v8a \
     -DANDROID_PLATFORM=android-24 \
     -DANDROID_STL=c++_static \
     -DCMAKE_BUILD_TYPE=Release
   cmake --build build-arm64 --parallel
   python3 runtime/scripts/verify_elf_16kb.py --abi arm64-v8a build-arm64/liberis.so
   ```

### Pre-Device & Hardware Verification (Phases 3–4)
1. **Phase 3 Pre-Device Gate:** Once `libil2cpp.so` is unpacked from stock `Apk/...config.arm64_v8a.apk`, verify `llvm-readelf --dyn-syms libil2cpp.so` covers all required entries in `Il2CppApi`'s descriptor table.
2. **Phase 4 On-Device Validation:** Package `liberis-arm64-v8a.so` via Paths 1 & 2 onto a physical non-rooted `arm64-v8a` Android device; verify `adb logcat -s Eris` and `eris.log` (clean zero-race bootstrap, `eris-pack.json`, async pack load without ANR, per-symbol `Il2CppApi` + `MetadataResolver` summaries), menus/MasterDB/stories/backlog/textures/Unity-6000 fonts/`text_settings.json`, and 4x battle speed native timing (`ViewManager::ChangeView -> VIEW_BATTLE`).
