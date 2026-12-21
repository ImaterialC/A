# PrincessRedirector Replacement (P0-C Rev 2) — Testing & Chores Verification Report

- **Date:** 2026-12-22
- **Repo / Branch / Commit:** `ImaterialC/XUAT-for-Priconne` (`priconne/sandbox` @ `9c83055a9ce2ab30115f5b14ba29c01731f03a8d`)
- **Status:** Automated tests, real-bundle smoke tests, packaging fix, and sandbox push **PASS**. Ready for manual live Priconne JP client Phase A/B verification.

## Changes

- **`src/PrincessRedirector/PrincessRedirector.csproj`**: Enabled `<CopyLocalLockFileAssemblies>true</CopyLocalLockFileAssemblies>` so `AssetsTools.NET.dll` (`3.0.0`) deploys alongside `PrincessRedirector.dll` and `Priconne.Redirector.Core.dll`.
- **`src/Priconne.Redirector.Core/Bundles/AssetsToolsBundleNormalizer.cs`**: Fixed real-bundle truncation gap caught by smoke testing — added `Header.FileStreamHeader.TotalFileSize` vs. `sourceStream.Length` check and `loadedAssets.Count == 0` guard so truncated UnityFS bundles never pass through or generate partial sidecar caches.
- **`test/Priconne.Redirector.Tests/` + `PrincessRedirector.sln`**: Added lean 5-file xUnit suite (25 tests): `AssetPathNormalizerTests.cs`, `RedirectedResourceIndexTests.cs`, `StoryCommandSanitizerTests.cs`, `AssetsToolsBundleNormalizerTests.cs`, `DeleteProtectionAndLoggingTests.cs`.

## Verification Results

1. **Unit Tests (`dotnet test PrincessRedirector.sln -c Release --nologo`):** **25/25 Passed**, 0 Failed, 0 Skipped (`292 ms`).
2. **Release Build (`dotnet build src/PrincessRedirector/PrincessRedirector.csproj -c Release --nologo`):** **0 Warning(s), 0 Error(s)**. Verified `src/PrincessRedirector/bin/Release/net6.0/` contains `AssetsTools.NET.dll` (`196,096 B`), `Priconne.Redirector.Core.dll` (`35,328 B`), `PrincessRedirector.dll` (`41,984 B`), `PrincessRedirector.deps.json` (`1,539 B`).
3. **Isolated Real-Bundle Smoke Test:**
   - `storydata_0000011.unity3d` (`TargetPlatform = 13`, `2018.4.36f1`): `ConvertedFresh` -> fresh instance reopen `ConvertedFromCache`; UnityPy confirmed `('CAB-140baf797231d23ae6c76900e7137db0', 5, '2018.4.36f1', 4)`; source SHA-256 unchanged.
   - `storydata_1419001.unity3d` (`TargetPlatform = 19`, `0.0.0`): `PassThroughNative` (`samePath=True`), source SHA-256 unchanged.
   - `lipsyncothers_lipsync_love_1413.unity3d` (`TargetPlatform = 19`, `0.0.0`): `PassThroughNative` (`samePath=True`), source SHA-256 unchanged.
   - `trunc_32` / `trunc_64` / `trunc_128` / `trunc_256` / `trunc_1024`: **All 5** returned `FailedFallback` with explicit causes and zero leftover temp/cache files (`CACHE_COUNT=1`).

## Remaining Manual Verification

- Deploy `PrincessRedirector.dll`, `Priconne.Redirector.Core.dll`, and `AssetsTools.NET.dll` to local Priconne JP `BepInEx/plugins/` (replacing legacy `PrincessRedirector.dll`).
- Run Phase A (Startup Health Report, `TraceAssetPaths`/`TraceAssetBundleLoads` with `lipsync|storydata`, existing `storydata` + `SanitizeStory` + Skip dialog `fontSize = 17`, `Manual/` vs `Auto/` duplicate `USED`/`IGNORED` warning).
- Run Phase B (repacked `lipsyncothers_lipsync_love_1413.unity3d` swap in custom subfolder, `Alt+R` index reload, `Alt+T` toggle, confirm `RedirectedResources/` untouched).
