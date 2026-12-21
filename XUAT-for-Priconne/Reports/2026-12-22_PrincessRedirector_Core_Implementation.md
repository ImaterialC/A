# PrincessRedirector Replacement (P0-C Rev 2) — Core Implementation Report

- **Date:** 2026-12-22
- **Target Repo / Branch:** `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `336994ef8bbfe233c01f70354d2e2f0930106b6b`, uncommitted working tree ready for Testing & Chores)
- **Plan:** `docs/plans/2026-12-22_PrincessRedirector_Replacement_Plan.md` (Rev 2)
- **Status:** Core implementation complete; single Release build check passed (`0 Warning(s), 0 Error(s)`). Stopped before authoring/running unit tests, source-doc updates, packaging tweaks, and live client verification.

## Changes

- **`src/Priconne.Redirector.Core/`** (`net6.0`, nullable enabled, NuGet `AssetsTools.NET 3.0.0`, zero BepInEx/IL2CPP/Unity dependencies):
  - `Priconne.Redirector.Core.csproj`
  - `PathResolution/AssetPathNormalizer.cs` — `TryNormalize` (both 2-arg and 1-arg, rejecting null/control/rooted/drive/`..` paths), `ComputeCacheSha1`, `IsHexString`, `IsPathInsideDirectory` (canonical trailing-separator boundary check).
  - `PathResolution/FolderPriorityMatcher.cs` — `FolderPriorityOrder` parser (default `., Manual, Global, *, Auto`) ranking by `(priorityRank, directoryDepth, OrdinalIgnoreCase(relativePath))` with human-readable `rank=N:label` tags.
  - `PathResolution/RedirectedResourceIndex.cs` — immutable `Build(...)` recursive snapshot (default on, skips dot-dirs, `IgnoredFolderNames`, excluded doc/json/archive/temp extensions, and 0-byte files), unified non-fatal first-wins duplicate resolution producing `DuplicateResolution` (`Winner` + `Ignored[]`), `Basename -> Winner` + `SHA1 -> Winner` maps, `Resolve(...)` with miss-only flat-root dynamic stat, and `TryResolveLogicalNameFromSha1(...)`.
  - `Bundles/IBundlePlatformNormalizer.cs` & `Bundles/AssetsToolsBundleNormalizer.cs` — `AssetsTools.NET 3.0.0` `TargetPlatform` inspection without `classdata.tpk`, in-memory verdict cache keyed by `(fullPath, length, lastWriteTimeUtcTicks)`, untouched pass-through for `TargetPlatform` `5` (Win32) and `19` (Win64), atomic LZ4 sidecar conversion (`TargetPlatform = 5`) into `BepInEx/cache/PrincessRedirector/` via `ContentReplacerFromAssets` + unique `.tmp` + `File.Move(overwrite: true)`, temp cleanup and `FailedFallback` on error.
  - `Story/StoryCommandSanitizer.cs` — exact parity for `191511 -> 118011`, `191811 -> 118111`, and `\" -> "` on arg 0 (`1, 6, 11, 32`) + arg 1 (`6`), null/bounds safe.
  - `Diagnostics/RedirectorLogFormatter.cs` — `[PrincessRedirector:<Module>]` formatting with `file`/`cause`/`action` suffixes and `USED`/`IGNORED` duplicate blocks with `MaxDuplicateWarningsLogged` capping.
  - `Diagnostics/RedirectorHealthReport.cs` — per-module status report (`OK`, `DISABLED`, `MISSING_TYPE`, `SIGNATURE_MISMATCH`, `PATCH_FAILED`).
  - `Diagnostics/AssetTraceFormatter.cs` — compiled regex filtering (`TraceFilterRegex`) and single-line `AssetManager` / `AssetBundle` trace formatters.
- **`src/PrincessRedirector/`** (`net6.0`, zero `Assembly-CSharp.dll`, zero `System.Windows.Forms`, zero `XUnity.ResourceRedirector`, zero compile-time `XUnity.AutoTranslator.Plugin.Core` ABI lock):
  - `PrincessRedirector.csproj`
  - `Configuration/RedirectorConfig.cs` — `BepInEx/config/PrincessRedirector.cfg` bindings (`[Redirection]`, `[BundleCompatibility]`, `[StoryCompat]`, `[Diagnostics]`) matching Rev 2 defaults.
  - `Diagnostics/RedirectorLog.cs` — `ManualLogSource` wrapper enforcing `[PrincessRedirector:<Module>]` prefixes and per-key `WarnOnce`/`ErrorOnce` rate limiting.
  - `Runtime/RedirectedPathTracker.cs` — bounded thread-safe tracker for redirected canonical full paths.
  - `Hooks/DefensivePatchRunner.cs` — isolated per-module Harmony registration with truthful status classification.
  - `Hooks/AutoTranslatorBridge.cs` — late-bound integration using public `AutoTranslatorSettings.DefaultRedirectedResourcePath`, `AutoTranslationPlugin.Current` / `_isInTranslatedMode`, `Initialize` postfix, and `LoadTranslations(bool reload)` postfix for live `Alt+R` index reload.
  - `Hooks/AssetManagerHooks.cs` — 4 `Cute.AssetManager.BuildAssetLocalCachePath*` overloads with `[ThreadStatic]` re-entrancy depth guard + Harmony `Finalizer`, `!_isSaveForDownload && !_isAssetNameOnly` safety gates, stale-file fallback, `IBundlePlatformNormalizer`, and opt-in tracing.
  - `Hooks/DeleteProtectionHooks.cs` — `Cute.AssetManager.DeleteFile(string)` prefix blocking deletion under `RedirectedResources` or sidecar cache.
  - `Hooks/StorySanitizerHooks.cs` & `Hooks/StorySkipFontHooks.cs` — late-bound `Elements.Parser.ConvertBinaryToCommandList` postfix and `Elements.PartsDialogStorySkip.InitializeParam` prefix (`UnityEngine.Object` native-null check + `fontSize = 17` default).
  - `Hooks/AssetBundleTraceHooks.cs` — opt-in 2-hook `UnityEngine.AssetBundle.LoadFromFile_Internal` / `LoadFromFileAsync_Internal` prefix for live SHA-1/CRC tracing and optional CRC zeroing on redirected paths.
  - `Plugin.cs` — `[BepInPlugin("PrincessRedirector", "PrincessRedirector", "2.0.0")]` orchestrator with no `Time.timeScale` pause hack or MessageBox.
- **`PrincessRedirector.sln`** — standalone `.NET 6` solution containing `Priconne.Redirector.Core` and `PrincessRedirector`.

## Verification Performed & What Is Unverified

- **Verified:** Single build check `dotnet build PrincessRedirector.sln -c Release` succeeded with `0 Warning(s), 0 Error(s)`. Build outputs verified in `src/PrincessRedirector/bin/Release/net6.0/`: `PrincessRedirector.dll` (`41,984 B`), `Priconne.Redirector.Core.dll` (`35,328 B`), `PrincessRedirector.deps.json` (`1,539 B`).
- **Unverified (deferred):**
  - No unit test project (`test/Priconne.Redirector.Tests`) authored or executed yet.
  - No isolated real-bundle smoke test run against Android (`13`) `storydata`, Win64 (`19`) `storydata_1419001.unity3d`, `lipsyncothers_lipsync_love_1413.unity3d`, or a truncated bundle yet.
  - No live Priconne JP client trace or end-to-end `lipsyncothers` swap verification run yet.
  - Packaging note: `AssetsTools.NET.dll` (`3.0.0`) was not copied into `src/PrincessRedirector/bin/Release/net6.0/` because `CopyLocalLockFileAssemblies` is not enabled in `PrincessRedirector.csproj` — copy it explicitly when bundling for `BepInEx/plugins/` (or enable `CopyLocalLockFileAssemblies` / `Publish` during chores).

## Test Focus

- `AssetPathNormalizer`: 2-arg/1-arg parsing, backslash normalization, traversal/rooted/drive/control rejection, SHA-1 for `lipsyncothers_lipsync_love_1413.unity3d` (`76033c59a2f164bd4ca4fcc358c9bde54270dbb5`), sibling prefix boundary (`RedirectedResources2` vs `RedirectedResources`).
- `RedirectedResourceIndex`: flat + nested custom subfolders (`Manual/`, `Global/`, `Auto/`, `a/`), `FolderPriorityOrder` (`., Manual, Global, *, Auto`) ensuring `Auto/` never beats `Manual/` or `*`, shallowest-depth then `OrdinalIgnoreCase` tie-break, non-fatal `USED`/`IGNORED` duplicate lists, ignored folders/extensions/0-byte skips, SHA-1 reverse lookup, miss-only dynamic flat-root fallback, and stale-file fallback.
- `StoryCommandSanitizer`: `191511 -> 118011`, `191811 -> 118111`, `\" -> "` on arg 0 (`1, 6, 11, 32`) + arg 1 (`6`), untouched other commands, null/bounds resilience.
- `AssetsToolsBundleNormalizer`: Win64 (`19`) & Win32 (`5`) zero-rewrite pass-through, Android (`13`) atomic sidecar LZ4 conversion (`TargetPlatform = 5`) + cache hit + invalidation on size/mtime change, corrupt/truncated `FailedFallback` with zero `.tmp` leaks.
- `Diagnostics`: `[PrincessRedirector:<Module>]` formatting, `MaxDuplicateWarningsLogged` truncation summary, `AssetTraceFormatter` regex filtering and invalid regex handling.

## Remaining Chores

- Author and run the lean 5-file xUnit suite (`test/Priconne.Redirector.Tests/`) and add it to `PrincessRedirector.sln`.
- Decide deployment packaging for `AssetsTools.NET.dll` (`3.0.0`) (enable `<CopyLocalLockFileAssemblies>true</CopyLocalLockFileAssemblies>` or add release copy target) so `PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, and `AssetsTools.NET.dll` deploy together cleanly.
- Run isolated real-bundle smoke test (Android `13` `storydata`, Win64 `19` `storydata_1419001.unity3d`, `lipsyncothers_lipsync_love_1413.unity3d`, and truncated copy).
- Execute live Priconne JP client Phase A (trace + `storydata` + `SanitizeStory` + Skip dialog `fontSize = 17` + `Manual/` vs `Auto/` duplicate warning) and Phase B (repacked `lipsyncothers_lipsync_love_1413.unity3d` swap + `Alt+R` reload + `Alt+T` toggle).
- Commit and push `priconne/sandbox` once tests/packaging checks pass.
