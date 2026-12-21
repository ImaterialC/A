# Implementation Plan: Open-Source `PrincessRedirector` Replacement (P0-C — Rev 2)

- **Date:** 2026-12-22
- **Target Repo / Branch:** `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `f7a5639c48a3eda1977f186b3ff8605563d1d171`)
- **Canonical Durable Plan:** `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`): `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md`
- **Reference Distribution Repo:** `ImaterialC/PriconneRe-TL` (`master` @ `37d0859cdc187ec70a6c05fd9f91eb1e00d3bd93`)
- **Synced Spec:** `docs/PRICONNE_FRAMEWORK_SPEC.md` §7 (`f7a5639`)
- **Status:** `REV 2 — UPDATED WITH MAINTAINER REQUIREMENTS & EDGE-CASE REVIEW (READY FOR FINAL APPROVAL)`

---

## Goal Description

Design and build a clean, maintainable, open-source replacement for the closed-source legacy `PrincessRedirector.dll` (`12,800 B`, `.NET 6` / BepInEx 6 IL2CPP) inside `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox`).

The replacement must:
1. **Reliably swap `lipsyncothers2_assetmanifest` bundles** (e.g., `a/lipsyncothers_lipsync_love_1413.unity3d` and sibling `lipsyncothers_lipsync_*.unity3d` bundles containing `Elements.LipSyncOthersData` dialogue text) as well as any future `.unity3d` asset bundles.
2. **Support custom archive subfolders out of the box** (organized by translation source such as `RedirectedResources/Manual/`, `Global/`, `Auto/`, or arbitrary nested folders) while keeping **100% drop-in compatibility** with all 2,496 existing flat `RedirectedResources/storydata_*.unity3d` bundles, `Elements.Parser.ConvertBinaryToCommandList` (`SanitizeStory`), and `Elements.PartsDialogStorySkip.InitializeParam` (`ForceStorySkipFontSize`).
3. **Resolve duplicate basenames deterministically and non-fatally** using configurable folder priority (`FolderPriorityOrder`) with clear `USED` / `IGNORED` console + log warnings.
4. **Eliminate all verified bugs and hazards** in legacy `PrincessRedirector.dll` (unnecessary rewriting of Unity 6 Win64 bundles, in-place disk mutation, null-fallthrough on invalid bundles, unguarded `_isSaveForDownload`/`_isAssetNameOnly`/`DeleteFile` paths, `System.Windows.Forms` dependency, `Time.timeScale` pause hack, and false-positive hook logs).
5. **Enforce structured, module-attributed diagnostics**: every warning, error, and fallback carries `[PrincessRedirector:<Module>]`, target file path, cause, and action taken, alongside a Startup Health Report and opt-in filterable runtime asset tracer.

---

## Locked Maintainer Decisions

| Decision | Status | Locked Choice |
| :--- | :--- | :--- |
| **1. `AssetsTools.NET` Packaging** | **LOCKED (1A)** | Reference MIT NuGet `AssetsTools.NET` (`3.0.0`) in `Priconne.Redirector.Core.csproj` and ship the matching `AssetsTools.NET.dll` alongside `PrincessRedirector.dll` (`classdata.tpk` no longer required; static scan verified no other plugin uses `AssetsTools.NET.dll`). |
| **2. Legacy Android Conversion Storage** | **LOCKED** | Atomic sidecar cache (`BepInEx/cache/PrincessRedirector/`); `RedirectedResources/` is never mutated in place. Native Win32/Win64 bundles (`TargetPlatform` `5` or `19`) pass through completely untouched. |
| **3. Subfolder Indexing & Duplicates** | **LOCKED (Updated)** | `EnableRecursiveSubfolderIndex = true` by default. Non-fatal **first-wins** duplicate resolution governed by configurable `FolderPriorityOrder` + deterministic tie-breakers, with loud `[PrincessRedirector:Index]` `USED`/`IGNORED` warnings. |
| **4. Build Entry Point** | **LOCKED** | Standalone `PrincessRedirector.sln` covering the 3 `.NET 6` projects so `dotnet build` & `dotnet test` run cleanly without touching legacy `net35`/`net471` projects in `XUnity.AutoTranslator.sln`. |
| **5. Log Attribution & Tests** | **LOCKED** | Mandatory `[PrincessRedirector:<Module>]` attribution with file path, cause, and action on every warn/error/fallback; lean, high-signal xUnit suite. |

---

## Critical Edge-Case Review & Design Pushbacks (Rev 2)

1. **Preventing `Auto/` from beating `Manual/` (and unlisted folders):** Default `FolderPriorityOrder = ., Manual, Global, *, Auto` (`.` = flat root, `*` = any unlisted custom folder like `Proofread/` or `Lipsync/`, `Auto` always last). Within the same priority bucket, tie-break by **shallowest directory depth first** (so `Manual/story.unity3d` always beats `Manual/Archive/story.unity3d`), then `StringComparer.OrdinalIgnoreCase` on normalized relative path.
2. **Unified precedence (drop special `a/<file>` override tier):** Treat `RedirectedResources/a/` as an ordinary subfolder under `FolderPriorityOrder` so an old copy in `a/` can never silently override `Manual/` or bypass duplicate `USED`/`IGNORED` warnings.
3. **Dynamic lookup vs. subfolders + live `Alt+R` reload:** Keep runtime hot-path `O(1)` in-memory; restrict `AllowDynamicFileLookup = true` to a single miss-only flat-root `File.Exists` check, add stale-file detection with `[PrincessRedirector:Index]` fallback on indexed hits, and hook XUAT's `Alt+R` (`AutoTranslationPlugin.LoadTranslations` when `reload == true`) via `ReloadIndexOnXuatReload = true` to rebuild the full recursive index live in <15 ms.
4. **Default-on recursive scan hygiene:** Skip dot-prefixed segments (`.git`, `.cache`), configurable `IgnoredFolderNames = _disabled, _backup`, doc/metadata/archive/temp extensions (`.md`, `.txt`, `.json`, etc., protecting `!!Index.md` and `.lipsync.json`), and 0-byte files (with warning); cap duplicate console blocks via `MaxDuplicateWarningsLogged = 50` (`0` = unlimited).

---

## Open Defaults for Final Sign-Off

1. Default `FolderPriorityOrder = ., Manual, Global, *, Auto`.
2. Unified precedence (no special `a/` override above `FolderPriorityOrder`).
3. Live subfolder index refresh on XUAT `Alt+R` (`ReloadIndexOnXuatReload = true`).

*(Full architecture diagram, `[PrincessRedirector:<Module>]` logging contract, component breakdown, lean 5-file test plan, and 2-phase verification protocol are synced verbatim in `ImaterialC/XUAT-for-Priconne` `priconne/sandbox`: `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md`.)*
