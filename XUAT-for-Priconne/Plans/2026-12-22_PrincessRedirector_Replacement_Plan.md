# Implementation Plan: Open-Source `PrincessRedirector` Replacement (P0-C)

- **Date:** 2026-12-22
- **Target Repo / Branch:** `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `c5cf916d8f5fdd07d031cb6fac364b2cb2a237ae`)
- **Reference Distribution Repo:** `ImaterialC/PriconneRe-TL` (`master` @ `37d0859cdc187ec70a6c05fd9f91eb1e00d3bd93`)
- **Status:** `PROPOSED — AWAITING USER APPROVAL (PLAN MODE)`

---

## Goal Description

Design and build a clean, maintainable, open-source replacement for the closed-source legacy `PrincessRedirector.dll` (`12,800 B`, `.NET 6` / BepInEx 6 IL2CPP) inside `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`).

The replacement must:
1. **Reliably swap `lipsyncothers2_assetmanifest` bundles** (e.g., `a/lipsyncothers_lipsync_love_1413.unity3d` and sibling `lipsyncothers_lipsync_*.unity3d` bundles containing `Elements.LipSyncOthersData` dialogue text) as well as any future `.unity3d` asset bundles.
2. **Preserve 100% drop-in compatibility** with all 2,496 existing flat `RedirectedResources/storydata_*.unity3d` bundles, `Elements.Parser.ConvertBinaryToCommandList` story sanitization (`SanitizeStory`), and `Elements.PartsDialogStorySkip.InitializeParam` font sizing (`ForceStorySkipFontSize`).
3. **Eliminate all verified bugs and hazards** in legacy `PrincessRedirector.dll` (unnecessary rewriting of Unity 6 Win64 bundles, in-place disk mutation, null-fallthrough on invalid bundles, unguarded `_isSaveForDownload`/`_isAssetNameOnly`/`DeleteFile` paths, `System.Windows.Forms` dependency, `Time.timeScale` pause hack, and false-positive hook logs).
4. **Provide observability-first diagnostics**: a structured Startup Health Report and an opt-in, filterable runtime asset tracer to verify exact live `_directory`, `_filename`, overload, and `AssetBundle.LoadFromFile*` paths/CRCs in the Priconne JP client.

---

## Verified Empirical Baseline (Static & Local Inspection)

Before finalizing the architecture, the pinned interop assemblies, real Priconne PC local cache, and full `PriconneRe-TL` `RedirectedResources` corpus were inspected read-only:

| Finding | Verified Evidence | Architectural Impact |
| :--- | :--- | :--- |
| **Game local cache hashing** | In `%USERPROFILE%\AppData\LocalLow\Cygames\PrincessConnectReDive\a\`, `a/lipsyncothers_lipsync_love_1413.unity3d` is stored as `a/76033c59a2f164bd4ca4fcc358c9bde54270dbb5` = `SHA1("lipsyncothers_lipsync_love_1413.unity3d")` (same for `font_*`, `consttext_*`, and sampled `lipsyncothers_*`). `manifest.db` stores `a/<name> -> XXHash64`; manifest col 2 (`2d70dfe64181d8d4af8dcbe783b0a314`) is the CDN download MD5. | `Cute.AssetManager.BuildAssetLocalCachePath*` sees the **logical name** before SHA-1 hashing; `UnityEngine.AssetBundle.LoadFromFile*` sees the **SHA-1 path** `a/<sha1>`. |
| **Full `RedirectedResources` platform census (2,496 `.unity3d`)** | **2,492** legacy `storydata_*.unity3d` have `TargetPlatform = 13` (`Android`), `UnityVersion = "2018.4.36f1"`. **4** modern `storydata_1419001..1419004.unity3d` and all real PC cache / `lipsyncothers_lipsync_love_1413.unity3d` bundles have `TargetPlatform = 19` (`StandaloneWindows64`), `UnityVersion = "0.0.0"`. | Legacy `if (TargetPlatform != 5)` **wrongly triggers `AssetsTools.NET` rewrite + `classdata.tpk` lookup for `"0.0.0"` on every modern Win64 Unity 6 bundle** (including `lipsyncothers` and Kururu stories). Accepting **both `5` and `19`** as native Windows platforms avoids touching modern bundles completely. |
| **Exclusive `AssetsTools.NET.dll` consumer** | Static assembly-reference scan of every DLL in `PriconneRe-TL/src/BepInEx/plugins/` confirms **only** `PrincessRedirector.dll` references `AssetsTools.NET.dll` (`v2.0.0.0` AssemblyVersion, v3-style PascalCase API). | We own the `AssetsTools.NET.dll` upgrade/deployment boundary cleanly with zero cross-plugin breakage. |
| **`XUnity.ResourceRedirector` is dormant in Priconne** | `AutoTranslatorConfig.ini` sets `EnableTextAssetRedirector=False` and `LogAllLoadedResources=False`. `ResourceRedirection.Initialize()` lazily installs **21 Harmony hooks** across `AssetBundle.*` and `Resources.*` that are untested on Priconne's Unity 6 (`6000.0.58f2`) IL2CPP `_Injected` wrappers. | Using `XUnity.ResourceRedirector` as the primary hook surface introduces an unnecessary 21-hook blast radius on Unity 6 IL2CPP. |
| **`Cute.AssetManager` dangerous callers** | `Cute.AssetManager` exposes 4 cache-path builders (`BuildAssetLocalCachePath` 5-arg & 4-arg, `BuildAssetLocalCachePathPreinSupported` 2-arg & 1-arg) plus `DeleteFile(string _path)` and download-save paths (`_isSaveForDownload == true`). | Must gate on `!_isSaveForDownload && !_isAssetNameOnly` and protect `Cute.AssetManager.DeleteFile` so game cleanup can never delete redirected files. |
| **`lipsyncothers` bundle payload (Kyouka Stage 1 census)** | Sampled `lipsyncothers_lipsync_*.unity3d` contain 3 objects: `AssetBundle`, `MonoScript`, and one `Elements.LipSyncOthersData` `MonoBehaviour` (embedded TypeTree, `recordList` with `voice_id`, `lines`, `time`, `is_enable`, `face`) — **not** an embedded `UnityEngine.TextMesh` asset. | Bundle swap works generically for `lipsyncothers` right now, AND opens an optional Phase 2 enhancement: patching `LipSyncOthersData` directly from `.lipsync.json`/`.txt` without maintaining 700+ repacked binary `.unity3d` files. |
| **Public XUAT API availability** | `XUnity.AutoTranslator.Plugin.Core` exposes `public static string AutoTranslatorSettings.DefaultRedirectedResourcePath`. Only `AutoTranslationPlugin._isInTranslatedMode` is private (cleanly readable via cached `FieldInfo`, compatible across XUAT `5.6.1.0` and `5.6.4`). | Zero compiler/publicizer hacks and zero `Assembly-CSharp.dll` compile-time dependency needed. |

---

## Engineering Critique, Recommendations & Alternatives

### 1. Hook Surface: Hardened `Cute.AssetManager` vs. `XUnity.ResourceRedirector`

| Aspect | Hardened `Cute.AssetManager` (Recommended Primary) | `XUnity.ResourceRedirector` (`AssetBundle.LoadFromFile*`) |
| :--- | :--- | :--- |
| **Identifier received** | Human-readable logical `_directory` + `_filename` / `_assetName` | Hashed `a/<sha1>` path (requires reverse-mapping) |
| **Coverage of loading paths** | Works for `LoadFromFile`, `LoadFromFileAsync`, `LoadFromMemory(File.ReadAllBytes(...))`, `CriFs`, and raw `LoadFileToBytes` | Misses `LoadFromMemory` (path is null) and raw file loads |
| **Unity 6 IL2CPP blast radius** | Tiny (4 cache-path methods + 1 `DeleteFile` guard), already live-proven on `0604B0A2` | High (`ResourceRedirection.Initialize()` patches 21 hooks including `Resources.Load` and `AssetBundle.LoadAsset_Internal`) |
| **Download / Delete safety** | Safe once `_isSaveForDownload`, `_isAssetNameOnly`, and `DeleteFile` are guarded | Inherently read-only |
| **CRC check (`crc != 0`)** | Cannot clear Unity `crc` alone | Can zero `crc` on redirected bundles |

**Recommendation:** Use **hardened `Cute.AssetManager` hooks** as the primary redirection surface, paired with an **opt-in, minimal 2-hook `UnityEngine.AssetBundle.LoadFromFile_Internal` / `LoadFromFileAsync_Internal` diagnostic & CRC-guard module** (NOT `XUnity.ResourceRedirector`'s 21 hooks). During the first live test run with tracing enabled, this immediately confirms:
- Which exact `Cute.AssetManager` overload `lipsyncothers_lipsync_love_1413.unity3d` hits (and its exact `_directory`/`_filename` arguments).
- Whether Unity receives `crc == 0` or a non-zero `crc` for `lipsyncothers` (if non-zero, enabling `ZeroCrcForRedirectedBundles` handles it cleanly in 5 lines).

### 2. `AssetsTools.NET` Rewrite Strategy (Criticisms & Fix)

- **Criticism of legacy behavior:** Legacy `PrincessRedirector` (a) rewrote every bundle where `TargetPlatform != 5`, unnecessarily touching modern `TargetPlatform == 19` Win64 Unity 6 bundles; (b) loaded `classdata.tpk` on every hit even though `TargetPlatform` is a raw `SerializedFile` metadata field; (c) mutated `RedirectedResources` files in place; and (d) fell through into `LoadAssetsFileFromBundle` after catching a bundle-load failure.
- **Recommended replacement (`IBundlePlatformNormalizer`):**
  1. **Native Win32/Win64 pass-through:** Read only the bundle directory + `SerializedFile` header/metadata (`AssetsTools.NET` without `classdata.tpk`). If `TargetPlatform` is `5` (`StandaloneWindows`) **or** `19` (`StandaloneWindows64`), return the original file path immediately — **zero rewrite, zero disk I/O, zero risk to Unity 6 `0.0.0` `MonoBehaviour` bundles**.
  2. **Sidecar converted cache for legacy Android (`13`) / non-Windows bundles:** When `TargetPlatform` is neither `5` nor `19`, rewrite `TargetPlatform = 5` (proven across 2,492 legacy `2018.4.36f1` story bundles) with LZ4 compression into an **isolated sidecar cache** (`BepInEx/cache/PrincessRedirector/`), written atomically (`*.tmp.<pid>.<tid>` -> `File.Move(overwrite: true)`) and keyed by `(relativePath, fileLength, lastWriteTimeUtcTicks)`. Never mutate `RedirectedResources/` in place.
  3. **Fail-safe recovery:** Any corrupt/truncated/unreadable bundle logs one rate-limited error and cleanly returns `FallbackToOriginal` (the prefix returns `true` so the game loads its original unpatched bundle instead of crashing).
  4. **In-memory header verdict cache:** Cache `(fullPath, fileLength, lastWriteTimeUtcTicks) -> (TargetPlatform, ResolvedPath)` in memory so repeat loads of the same bundle skip `AssetsTools.NET` completely (`O(1)` stat check).

### 3. Zero `Assembly-CSharp.dll` Compile-Time Dependency

- **Criticism of legacy build:** Compiling directly against Cygames' 77 MB `Assembly-CSharp.dll` prevents `ImaterialC/XUAT-for-Priconne` from building in public CI and risks whole-plugin `TypeLoadException` crashes after game updates.
- **Recommended design:** Use late-bound Harmony (`AccessTools.TypeByName` + exact parameter-type lookup) with cached `PropertyInfo`/`MethodInfo`/`FieldInfo` delegates initialized once at `Load()`, isolated into independent hook modules. Every `Cute.AssetManager` parameter/return type we hook is plain `string`/`bool`, and `Elements.Parser` / `Elements.PartsDialogStorySkip` only need 4 cached member accessors.

### 4. Strategic Critique on `lipsyncothers` Workflow (Short-Term vs. Long-Term)

- **Now (P0-C):** Shipping a rock-solid, generic `PrincessRedirector` immediately unblocks `lipsyncothers_lipsync_*.unity3d` swaps, replaces the closed-source legacy DLL for all 2,496 `storydata` bundles, and supports future `.unity3d` swaps (`consttext`, `font`, etc.).
- **Later (Phase 2 — `PriconneTL.GameAdapter`):** Because `lipsyncothers_lipsync_*.unity3d` only carries an `Elements.LipSyncOthersData` `MonoBehaviour` (`recordList[i].voice_id` -> `recordList[i].lines`), patching `record.lines` at runtime directly from Kyouka `.lipsync.json` or XUAT `.txt` files would avoid maintaining 356–2,519 binary `.unity3d` files in `PriconneRe-TL` and survive Cygames lip-sync/face updates automatically.
- **Repacker checklist:** Note that Kyouka's currently merged `feat/lipsyncothers-dialogue-export` extracts `.lipsync.json`; whichever repacker (Kyouka/UnityPy) produces `lipsyncothers_lipsync_*.unity3d` should preserve `TargetPlatform = 19` (or `5`), original `AssetBundle` container paths, and `MonoScript` PPtrs.

---

## User Review Required

Please review and confirm the following 4 design choices before implementation begins:

1. **`AssetsTools.NET` Packaging (ABI Compatibility):**
   - **Option A (Recommended):** Reference MIT NuGet `AssetsTools.NET` (`3.0.0`) in `Priconne.Redirector.Core.csproj` and ship the matching `AssetsTools.NET.dll` alongside `PrincessRedirector.dll` in `BepInEx/plugins/` (replacing the old `2.0.0.0` DLL; static audit confirmed no other plugin uses it, and `classdata.tpk` is no longer needed).
   - **Option B:** Vendor the existing `AssetsTools.NET.dll` (`2.0.0.0`) into `libs/` so initial testing only swaps `PrincessRedirector.dll`.
2. **Legacy Android `storydata` Conversion Storage:**
   - **Sidecar cache (`BepInEx/cache/PrincessRedirector/`) (Recommended):** Never modifies files inside `RedirectedResources/`, keeping `PriconneRe-TL` Git trees clean and crash-safe.
   - *(Alternative: add an opt-in config flag `RewriteInPlace = false` if you ever want legacy in-place mutation.)*
3. **Recursive Subfolder Index Default:**
   - **`EnableRecursiveSubfolderIndex = false` by default (Recommended, matches `docs/PRICONNE_FRAMEWORK_SPEC.md` §7):** Flat `<root>/<filename>` AND explicit relative paths `<root>/<dir>/<filename>` (e.g., `RedirectedResources/a/lipsyncothers_lipsync_love_1413.unity3d`) work out of the box; enabling `EnableRecursiveSubfolderIndex = true` additionally indexes arbitrary subfolders (e.g., `RedirectedResources/lipsyncothers/...`) with hard duplicate-basename collision rejection.
4. **Standalone `.sln` Before Phase 1 Trimming:**
   - Add a clean `PrincessRedirector.sln` in `priconne/sandbox` covering the 3 new `.NET 6` projects so `dotnet build` and `dotnet test` pass immediately without being blocked by legacy `net35`/`net471` projects in `XUnity.AutoTranslator.sln`.

---

## Architecture Overview

```mermaid
flowchart TD
    Game["Game Client (Cute.AssetManager)"] -->|"BuildAssetLocalCachePath* (4 Overloads)"| Reentry{"Re-entrancy Depth > 0?"}
    Reentry -->|"Yes"| Orig["Original Cute.AssetManager"]
    Reentry -->|"No"| Guard{"TranslationActive &&\n!_isSaveForDownload &&\n!_isAssetNameOnly?"}
    Guard -->|"No"| TraceSkip["Opt-In Tracer (SKIP)"] --> Orig
    Guard -->|"Yes"| Norm["AssetPathNormalizer\n(Split dir/file, reject traversal, SHA-1)"]
    Norm --> Idx["RedirectedResourceIndex\n1. Relative (root/dir/file)\n2. Flat (root/file)\n3. Opt-in Recursive Basename\n4. SHA-1 Reverse Map"]
    Idx -->|"Miss"| TraceMiss["Opt-In Tracer (MISS)"] --> Orig
    Idx -->|"Hit"| Plat{"IBundlePlatformNormalizer\nTargetPlatform in {5, 19}?"}
    Plat -->|"Yes (Win32/Win64)\ne.g. lipsyncothers, Win64 storydata"| Pass["Return Redirected Path Untouched\n(Zero Rewrite, Zero classdata.tpk)"]
    Plat -->|"No (Android 13 / Legacy)"| Cache{"Sidecar Cache Fresh?\n(size + mtime match)"}
    Cache -->|"Yes"| CacheHit["Return Cached Path"]
    Cache -->|"No"| Convert["Atomic Convert -> TargetPlatform=5 + LZ4\n(BepInEx/cache/PrincessRedirector/)"]
    Convert -->|"Success"| CacheHit
    Convert -->|"Error (Corrupt/Truncated)"| Fallback["Log Rate-Limited Error\nFallback to Original"] --> Orig

    Del["Cute.AssetManager.DeleteFile(_path)"] --> DelGuard{"Inside RedirectedResources\nor Sidecar Cache?"}
    DelGuard -->|"Yes"| BlockDel["Block Delete + Warn"]
    DelGuard -->|"No"| AllowDel["Original DeleteFile"]

    AB["UnityEngine.AssetBundle\nLoadFromFile(_Internal) / Async"] -.->|"Opt-In Diagnostic / CRC Guard"| ABTrace["Trace Path, SHA-1 Match, CRC\n(Optional: Zero CRC on Redirected)"]
```

---

## Proposed Changes

All source changes target branch `priconne/sandbox` in `ImaterialC/XUAT-for-Priconne` (no edits to `ImaterialC/PriconneRe-TL` until live client verification passes).

### Component 1: Pure `.NET 6` Core Library (`src/Priconne.Redirector.Core`)

Decoupled from BepInEx, IL2CPP, Harmony, and Unity so 100% of business logic is unit-testable via `dotnet test`.

- `[NEW] src/Priconne.Redirector.Core/Priconne.Redirector.Core.csproj` (`net6.0`, nullable enabled, `AssetsTools.NET` reference).
- `[NEW] src/Priconne.Redirector.Core/PathResolution/AssetPathNormalizer.cs`: parses `(_directory, _filename)` or `_assetName`, rejects traversal/rooted paths/control chars, computes lowercase UTF-8 `SHA1(fileName)` matching `a/<sha1>`.
- `[NEW] src/Priconne.Redirector.Core/PathResolution/RedirectedResourceIndex.cs`: immutable startup snapshot with deterministic lookup order (exact relative -> flat root -> opt-in recursive basename with hard duplicate collision exclusion -> SHA-1 reverse map -> optional dynamic `File.Exists` fallback for flat/relative paths).
- `[NEW] src/Priconne.Redirector.Core/Bundles/IBundlePlatformNormalizer.cs` & `AssetsToolsBundleNormalizer.cs`: inspects `TargetPlatform` without `classdata.tpk`, passes `5` and `19` through untouched, atomically writes legacy Android (`13`) conversions (`TargetPlatform = 5` + LZ4) into sidecar cache keyed by `(path, size, mtime)`, caches verdicts in memory, and fails safe back to original game cache on any error.
- `[NEW] src/Priconne.Redirector.Core/Story/StoryCommandSanitizer.cs`: pure logic for `191511 -> 118011`, `191811 -> 118111`, and `\" -> "` on arg 0 (`1, 6, 11, 32`) + arg 1 (`6`) with full null/bounds safety.
- `[NEW] src/Priconne.Redirector.Core/Diagnostics/RedirectorHealthReport.cs` & `AssetTraceFormatter.cs`: structured per-module startup health report and regex-filtered single-line runtime trace formatting.

### Component 2: BepInEx 6 IL2CPP Plugin (`src/PrincessRedirector`)

- `[NEW] src/PrincessRedirector/PrincessRedirector.csproj` (`net6.0`, `AssemblyName = PrincessRedirector`, zero `Assembly-CSharp.dll`, zero `System.Windows.Forms`, zero `XUnity.ResourceRedirector`).
- `[NEW] src/PrincessRedirector/Configuration/RedirectorConfig.cs`: binds `[Redirection]`, `[BundleCompatibility]`, `[StoryCompat]`, and `[Diagnostics]` in `BepInEx/config/PrincessRedirector.cfg`.
- `[NEW] src/PrincessRedirector/Hooks/DefensivePatchRunner.cs`: per-module Harmony registration with `OK` / `DISABLED` / `MISSING_TYPE` / `SIGNATURE_MISMATCH` / `PATCH_FAILED` reporting.
- `[NEW] src/PrincessRedirector/Hooks/AutoTranslatorBridge.cs`: uses public `AutoTranslatorSettings.DefaultRedirectedResourcePath` + cached `FieldInfo` for `_isInTranslatedMode`.
- `[NEW] src/PrincessRedirector/Hooks/AssetManagerHooks.cs`: Harmony prefixes on all 4 `Cute.AssetManager.BuildAssetLocalCachePath*` overloads with `[ThreadStatic]` re-entrancy guard and `!_isSaveForDownload && !_isAssetNameOnly` safety gates.
- `[NEW] src/PrincessRedirector/Hooks/DeleteProtectionHooks.cs`: prefix on `Cute.AssetManager.DeleteFile(string _path)` blocking deletion inside `RedirectedResources` or sidecar cache.
- `[NEW] src/PrincessRedirector/Hooks/StorySanitizerHooks.cs`: late-bound postfix on `Elements.Parser.ConvertBinaryToCommandList`.
- `[NEW] src/PrincessRedirector/Hooks/StorySkipFontHooks.cs`: late-bound prefix on `Elements.PartsDialogStorySkip.InitializeParam` (`storyDetailLabel.fontSize = 17` while translation active, with Unity native-null check).
- `[NEW] src/PrincessRedirector/Hooks/AssetBundleTraceHooks.cs`: opt-in 2-hook prefix on `AssetBundle.LoadFromFile_Internal` & `LoadFromFileAsync_Internal` for live path/CRC tracing and optional CRC zeroing on redirected paths.
- `[NEW] src/PrincessRedirector/Plugin.cs`: `[BepInPlugin("PrincessRedirector", "PrincessRedirector", "2.0.0")]` orchestrator without `Time.timeScale` pause hack or MessageBox.

### Component 3: Automated Tests & Build Entry Point

- `[NEW] test/Priconne.Redirector.Tests/Priconne.Redirector.Tests.csproj` (`net6.0`, xUnit) + test suites covering `AssetPathNormalizer`, `RedirectedResourceIndex`, `StoryCommandSanitizer`, `AssetsToolsBundleNormalizer`, delete protection, and diagnostics.
- `[NEW] PrincessRedirector.sln`: standalone `.NET 6` solution for instant green `dotnet build` & `dotnet test`.

---

## Verification Plan

### Automated Verification
- `dotnet build PrincessRedirector.sln -c Release`
- `dotnet test PrincessRedirector.sln -c Release --verbosity normal`
- Isolated temp-directory real-bundle smoke test against copies of a legacy Android `storydata` (`13`), modern Win64 `storydata_1419001.unity3d` (`19`), `lipsyncothers_lipsync_love_1413.unity3d` (`19`), and a truncated bundle.

### Manual Live Client Verification
1. **Phase A (Trace & Regression):** Deploy to live Priconne JP client with `TraceAssetPaths = true`, `TraceAssetBundleLoads = true`, `TraceFilterRegex = lipsync|storydata`; verify Startup Health Report, existing `storydata` + `SanitizeStory` + Skip dialog `fontSize = 17`, and capture exact live overload/`_directory`/`_filename`/`crc` traces for `lipsyncothers_lipsync_*`.
2. **Phase B (End-to-End Swap):** Place a repacked `lipsyncothers_lipsync_love_1413.unity3d` in `RedirectedResources/`, verify translated bond dialogue renders in-game with zero errors, verify zero disk mutation inside `RedirectedResources/`, and verify `Alt+T` toggle parity.
