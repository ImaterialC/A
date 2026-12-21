# XUAT-for-Priconne — Framework Charter & Urgent P0 (`PrincessRedirector.dll`)

- **Date:** 2026-12-21
- **Owner / Coordinator:** Lead Web AI (Tier 1)
- **Status:** `ACTIVE — P0-A COMPLETE (2c6fe8a3); AWAITING P0-B TARGET ASSET LIST FOR P0-C`
- **Canonical Sandbox Spec:**
  - `ImaterialC/XUAT-for-Priconne` (`master` & `priconne/sandbox`): `docs/PRICONNE_FRAMEWORK_SPEC.md`
- **Completed P0-A Audit Report:**
  - `ImaterialC/A` (`main` @ `2c6fe8a394abecf16857e0ec0d568c2b717611a4`): `XUAT-for-Priconne/Reports/2026-12-21_PrincessRedirector_IL_Audit.md`
- **Pinned Source Baselines (Verified via GitHub MCP):**
  - `ImaterialC/PriconneRe-TL` (`master` @ `a0c905458c3fd58ac8f047494e950ef563ea257b`):
    - `src/BepInEx/plugins/PrincessRedirector.dll` (`12,800 B`, git blob `d2cc0b59266649f904600301ef55e297a2d5902a`, SHA-256 `c58bcd8828ffead9a318693b2bfedcaeefdaba1a758b5718e0be14d719b266a1`)
    - `src/BepInEx/plugins/XUnity.ResourceRedirector/XUnity.ResourceRedirector.dll` (`65,536 B`, v`2.1.0.0`)
    - `src/BepInEx/interop/Assembly-CSharp.dll` (`76,891,136 B`, MVID `9ca7b5b4-7d85-4576-846e-b66009e34977`)
    - `src/BepInEx/interop/UnityEngine.AssetBundleModule.dll` (`31,232 B`)
  - `ImaterialC/XUAT-for-Priconne`:
    - Upstream base: `bf294dcb991dbad8b6ca69165be2ffc5f32483d2` (XUAT `5.6.4`)
    - Active sandbox branch: `priconne/sandbox` (`26e600be0f499a4efe2413b653f386d809d74afb`)

---

## 1. Framework Summary (Synced Scope)

- **Target runtime:** Princess Connect! Re:Dive JP (64-bit Unity IL2CPP), BepInEx 6 IL2CPP (`.NET 6`).
- **Active `[TextFrameworks]`:** `NGUI=True`, `TextMesh=True`; `UGUI`, `TextMeshPro`, `FairyGUI`, `IMGUI` all `False` (verify whether `IMGUIModule.Il2Cpp.CoreCLR.Patcher.dll` is still needed for XUAT overlay UI).
- **Retained:** `Core`, `BepInEx-IL2CPP`, `ResourceRedirector`, `XUnity.Common`, `ExtProtocol`, **all `src/Translators/*` (MTL support)**, Font/Resizer, Atlas per-sprite replacement.
- **Trimmed (non-Priconne):** Non-IL2CPP loaders (Mono BepInEx, IPA, MelonMod, UnityInjector), Koikatsu projects, legacy installers (`Setup*`, `AutoTranslator.Patcher`), unused UI text framework hooks.
- **Known Image Swap Issues Recorded:**
  - `FromImageData` GPU-vendor hash drift verified in `ComponentExtensions.cs` (`ReadPixels` + `EncodeToPNGEx` after GPU decompression).
  - Target: CPU-raw / CDN-reproducible GPU-independent hashing + complete texture capture + safe large-texture loader to eventually retire `AlphaSwap.dll`.
- **Architecture:** 3 layers (`PriconneTL.Core`, `PriconneTL.GameAdapter`, `PriconneTL.Diagnostics` with Startup Health Report and opt-in runtime tracer).

---

## 2. Urgent Priority 0: `PrincessRedirector.dll` Audit & Replacement

### P0-A Verified Findings (`2c6fe8a3`)

Static IL audit (`ilspycmd` + .NET `MetadataReader`) overturned three major assumptions:

1. **No `storydata`-only filter & no `XUnity.ResourceRedirector` dependency:**
   - `PrincessRedirector.dll` (`1.0.0.0`, `net6.0-windows7.0`) does **not** reference `XUnity.ResourceRedirector.dll` or `UnityEngine.AssetBundleModule.dll`, and has zero `storydata`/`Font`/`.unity3d` string literals.
   - Instead, it Harmony-prefixes `Cute.AssetManager.BuildAssetLocalCachePath(string _directory, string _filename, bool _isPreinAssetBundle, bool _isAssetNameOnly, bool _isSaveForDownload)` (`0604B0A2`).
   - It computes `Path.Combine(Settings.RedirectedResourcesPath, _filename)` and **discards `_directory` and the three booleans**. This is why the layout is flat and why non-`storydata` assets fail if they use hashed cache names, different subdirectories, or sibling `Cute.AssetManager` overloads (`0604B0A1`, `0604B09B/0604B09C`, `0604B0A3`).
2. **`AssetsTools.NET.dll` + `classdata.tpk` caller identified (plus bug found):**
   - On every cache hit, `PrincessRedirector` loads `AssetsTools.NET` + `classdata.tpk`, decompresses the bundle, checks if `targetPlatform != 5` (StandaloneWindows), and if not, **rewrites the bundle file in place on disk** with `targetPlatform = 5` and LZ4 compression.
   - **Verified bug:** A catch on bundle load/decompression logs `Error: <basename> is not a valid bundle file` but **falls through** to assets-file loading on a possibly null/partial bundle with no outer recovery. `Plugin.Load()` also pulls in `System.Windows.Forms` just for a failure MessageBox and still logs `Hooks setup successfully` after catching hook errors.
3. **Three hidden non-redirection patches inside `PrincessRedirector.dll` (must not be lost!):**
   - `Elements.Parser.ConvertBinaryToCommandList(byte[])` postfix (`SanitizeStory`): remaps command arguments `191511 -> 118011` and `191811 -> 118111`; replaces `\"` with `"` in arg 0 for commands `1`, `6`, `11`, `32` (and arg 1 for command `6`).
   - `Elements.PartsDialogStorySkip.InitializeParam(ParamDialogCommonAbstract)` prefix (`ForceStorySkipFontSize`): sets `storyDetailLabel.fontSize = 17` when translation mode is active.
   - `AutoTranslationPlugin.Initialize()` postfix (`LoadAutoTL`): captures the XUAT instance to poll `_isInTranslatedMode`.

### Execution Plan & Tier Routing

| Step | Owner | Deliverable | Status / Gate |
| :--- | :--- | :--- | :--- |
| **P0-A: Static IL Audit** | **Tier 3 (Chores Agent)** | `ImaterialC/A/XUAT-for-Priconne/Reports/2026-12-21_PrincessRedirector_IL_Audit.md` | **DONE** (`2c6fe8a394abecf16857e0ec0d568c2b717611a4`). |
| **P0-B: Target Asset Scope** | **User + Lead Web AI** | Confirm non-`storydata` asset categories/paths & formats to swap | **ACTIVE / NEEDED:** Confirm exact non-`storydata` asset categories (`.unity3d` bundles vs raw files like audio/video/manifest) and example CDN/bundle names. |
| **P0-C: New `PrincessRedirector` Design & Build** | **Tier 4 (Smart Agent)** | `Plan` -> clean `.NET 6` BepInEx 6 IL2CPP replacement in `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`) | Preserve 100% compatibility with flat `storydata_*.unity3d` + `SanitizeStory` + `ForceStorySkipFontSize`; remove `System.Windows.Forms`; fix null-fallthrough bug; add opt-in subfolder index & runtime asset-path tracer to confirm exact runtime `_directory`/`_filename`/overload paths for non-`storydata` assets; verify in real client. |

---

## 3. Verified vs. Unverified Boundaries

- **VERIFIED (static IL/metadata):** Full type/method/literal/reference inventory of `PrincessRedirector.dll` (`2c6fe8a3`), exact target MethodDefs in `Assembly-CSharp.dll` (`0604B0A2`, `06003F4C`, `0601F964`) and sibling `Cute.AssetManager` overloads (`0604B0A1`, `0604B09B/0604B09C`, `0604B0A3`), plus `XUnity.ResourceRedirector.dll` (`2.1.0.0`) bundle hook surfaces.
- **UNVERIFIED (requires live client trace):** Exact runtime `_directory` and `_filename` values (and whether hashed cache filenames or sibling overloads are used) for non-`storydata` asset families in the live Priconne client. Note: `interop/Assembly-CSharp.dll` contains IL2CPP stub signatures only, not C# method bodies; runtime tracing from the new redirector is the cleanest way to capture exact live paths.
- **OPEN (Blocked on P0-B):** Exact list of non-`storydata` asset categories/paths the maintainer wants to swap.
