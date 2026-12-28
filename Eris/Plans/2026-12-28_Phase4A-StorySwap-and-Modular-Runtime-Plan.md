# Eris Phase 4A — Story swap and modular runtime (Rev 2)

Make translated bundles the primary story source on JP 12.10.0 (330). Preserve JSON fallback on original commands. Let an optional module control reveal and Auto independently of translation.

[Roadmap](https://github.com/ImaterialC/A/blob/2e366fc04d7b4e691f83e5dd08ffaea1011951f2/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md) · [Eris baseline](https://github.com/ImaterialC/Eris/tree/53433f508a29478b8635e51a9522b0ac50b341d6) · [PrincessRedirector audit](https://github.com/ImaterialC/PriconneRe-TL/blob/89f94f17f387b5aafa69801909caef812f49bd88/src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md)

## Recommended delivery

Use **two PRs**. A single PR would change command ownership, platform plumbing and Auto timing together. A skipped page would then have three plausible causes.

| Slice | Independent result | Boundary |
|---|---|---|
| **4A-1 · §§1–5** | Prove 330 call paths, repair JSON first, then enable guarded Android swaps. Verify ConstText and diagnose fonts. | Keep native reveal and Auto. Record their baseline trace. No platform migration or CAB writer. |
| **4A-2 · §6** | Move platform services, register built-ins and verify `mod_story_instant_auto` against the same pages. | Start from the accepted 4A-1 trace. Reproduce 4A-1 behavior with the module disabled before enabling it. |

Keep the 4A-1 probe, fallback, loader and pack changes separately reviewable. Keep new logic platform-neutral in 4A-1. Run the diagnostic build before enabling any new detour. A missing optional route leaves its feature unavailable. Report unverified routes explicitly.

## Evidence and limits

- **Android files.** The 330 base and arm64 APKs (SHA-256 prefixes `4aa22359d56c`, `98ae8ca8fda7`) identify Unity `6000.0.75f1`. `libunity.so` names `AssetBundle::LoadFromFile_Internal_Injected`, `LoadFromFileAsync_Internal_Injected`, `AssetBundleCreateRequest::get_assetBundle_Injected` and `Application::get_unityVersion_Injected`. Neither split exposed standalone `global-metadata.dat`. These strings establish names only.
- **MuMu Android 15.** The exported Dec 28 15:21 boot log reports 46 installed hooks, including cache builder /4, exists /1, sync internal /3 and `setPrintText`/1. Async internal /3 resolved to zero. Unity version was unknown, `storyScene` unresolved and startup stride zero. Installation alone establishes no call coverage. No fresh device trace was available.
- **Windows candidates.** Read-only Mono.Cecil inspection of [current interop](https://github.com/ImaterialC/PriconneRe-TL/tree/89f94f17f387b5aafa69801909caef812f49bd88/src/BepInEx/interop) (Assembly-CSharp MVID `c34009f0-9dec-4d75-810f-44be91ee77d2`, different from the audit) gives the signatures below. Treat `Archive/DaringTact-main` as historical corroboration only.

| Owner | Managed candidates to verify on 330 |
|---|---|
| `Cute.AssetManager` static | `string BuildAssetLocalCachePath(string name, bool prein, bool nameOnly, bool saveForDownload)` and /5 replacing name with `string directory, string filename`. `string AssetNameToCryptAtRelease(string)`, `void DeleteFile(string)` |
| Same, instance | `string BuildAssetLocalCachePathPreinSupported(string)` and `(string,string)`, `bool AssetFileExists(string)`, `bool PreinAssetFileExists(string)` |
| `AssetBundle` static | `LoadFromFile_Internal(string,uint32,uint64) → AssetBundle`, async `LoadFromFileAsync_Internal` with identical arguments → `AssetBundleCreateRequest`. Public `LoadFromFile[Async]` /1, /2, /3 take successive prefixes |
| Unity 6 boundary | Both managed injected loader wrappers take `(ref ManagedSpanWrapper,uint32,uint64) → IntPtr`. `Application.get_unityVersion() → string` differs from `void get_unityVersion_Injected(ref ManagedSpanWrapper)` |

## 1. Establish the 330 evidence before mutation

Limit `il2cpp_api` and `metadata_resolver` additions to these call paths. Enumerate inherited methods, static flags, parameter types, by-ref status, returns and field types. Record build, signature, pointer source, installation and observed call counts separately. The boot log reports `il2cpp_method_get_pointer` unavailable. Validate fallback addresses and distinguish managed receivers and hidden method arguments from native icalls. Never cast an injected span to a string.

Capture a MuMu trace for cold load, warm replay, preloading, cache maintenance, voiced/unvoiced Auto and manual advance. For every candidate in §§3, 4 and 6 record **absent**, **unresolved**, **resolved only** or **observed**. Include call order, ownership and completion. Never call a guessed signature to test it. Use original behavior until the ABI and role are proven. Carry this trace into 4A-2.

Move the version query out of initialization. Deferral alone may leave the old `get_unityVersion()` icall unresolved. Use the managed getter on the first main-thread `UIPanel.LateUpdate`, retry once per frame with a finite budget, then publish an owned immutable version or explicit unknown. Keep `font_manager` pending until then. Its current one-shot latch can consume an early failure. Verify against `6000.0.75f1` without hardcoding it.

## 2. Keep schema v1 and separate numeric stories

UnityPy 1.25 inspection and the exported `89f94f1` EN core reconcile the roadmap counts.

| Selected inputs | Android (target 13) | Win64 (target 19) |
|---|---:|---:|
| Numeric `storydata_` | 2,367 | 4 |
| `storydata_movie_` | 125 | 0 |
| `lipsyncothers_` | 222 | 0 |

**The full Android pack can use 2,714 of 2,718 candidates.** Keep the 347 movie/lip winners in `bundles/`. Deduplication excluded 48 Windows lip files. In `packager.py` share `builders/stories.py::_collect_story_bundles` with `assets.py`, including rerouted `Font/Manual/KururuX` inputs. Preserve priority and padded filenames. Select by serialized target, independent of Unity version. In full builds stage 2,367 Android stories byte-for-byte (+19,677,763 raw bytes) and omit those binaries in lean builds. Retain 2,363 JSON timelines in both. Report eight no-PRINT scripts separately from extraction failures. Seven legacy stories lack lip objects, so compare each against its source.

**Defer CAB conversion.** I re-extracted `1419001–1419004` and matched each decoded object to its exported JSON (EN archive SHA-256 prefix `2a20083e74b4`). The four contain 61/66/64/80 translated blocks and 7/8/14/21 choices. Exclude their Win64 binaries. Verify all four on original Android commands, including alignment, voice, choices and backlog. JSON cannot carry custom lip records. If that matters, first compare an untouched target-19 story against a known-good target-13 control on 330. Require actual parse and playback. Revisit a native rebuild or audited offline conversion only for a demonstrated gap. Never infer data compatibility from the font result.

### Compatibility and rollout

Keep `min_runtime_version=0.1.0`. Put optional numeric overrides in checksummed `story_bundles/android/storydata_<digits>.unity3d` **beside** `bundles/` in the core ZIP. The baseline `BundleIndex` recursively aliases every basename under `bundles/`, `movies/` and `audio/`. Even a subfolder of `bundles/` would expose stories to its unguarded cache hook. This lets old clients retain their existing JSON/dictionary behavior, including its known limitations. No third tier or mandatory manifest field.

- Route `--passthrough-story-bundles` through the target filter. Never duplicate numeric files in legacy roots. Document the additive layout, count all staged bundles in `counts.bundles` and only timelines in `counts.stories`. Keep target breakdowns in the build report. Index only contained, matching-target files verified against the active `pack-checksums.core.json`. Reject stale, conflicting or legacy numeric aliases.
- Keep scheduled output lean through validation. Use a manual full Pack CI artifact first. Verify the 0.1.0 installer extracts and checksums the sibling and the baseline runtime ignores it. Test the guarded runtime with both packs, full → lean pruning, direct-copy leftovers and actual ZIP delta. Promote full only after these checks and §4 playback. Otherwise retain lean.
- A version bump alone cannot protect manual installs. The baseline runtime warns and the app supplies a build constant to `PackInstaller`. If a future pack **requires** new behavior, coordinate `runtime/CMakeLists.txt`, `.github/workflows/runtime-ci.yml` manifest, `patcher/app/build.gradle.kts` (`ERIS_RUNTIME_VERSION`), CLI default/help, `.github/workflows/patcher-ci.yml` (`three-way-pack-contract --runtime-version 0.1.0`), `compiler/profiles/priconne-retl-en.json`, compiler defaults, fixtures and both pack manifests. Test old-version rejection and matching-version install. The current contract creates its own `PackProfile`.

## 3. Repair JSON on original commands first

- In `story_hook.cpp`, prefer `StoryManager.get_StoryScene()` then `StoryScene.get_PlayStoryId() → int`. Verify `<StoryScene>k__BackingField` and `<PlayStoryId>k__BackingField` as alternatives. Resolve tutorial separately. Retry at list readiness even if ID was available before `StartStory`. Zero boot stride alone cannot diagnose the late resolver.
- Walk the generic parent for `storyCommandList`. Derive stride from the actual `_items` element, expected `Elements.CommandStruct`. The current resolver guesses `StoryCommandData`. Validate inline value size, alignment, boxed offset adjustment, `Name:string`, `Args:List<string>`, enum widths for `Category/Number` and both lists’ size/capacity. Interop passes `SetupLogData(StoryLogInfo,int,Action,Action<int>,bool,int)` a value type. Gate the existing pointer detour on proven ARM64 argument layout. Otherwise omit that detour and preserve native backlog.
- In `translation_store` reject mismatched IDs and malformed slots without compacting indices. Mirror `story_binary.py` PRINT 6 continuation, TAG 7, TOUCH 10/104 and CHOICE 11 after flush. Require matching page and choice structure plus source text where available. Reject partial matches before any write. Stage and validate all edits before writing with GC barriers. Preserve tags, names, unchanged text and choice positions.
- Replace `g_preprocessedStories` with per-generation, per-field outcomes. On original commands use aligned timeline → `story.json` for uncovered fields → original. Apply once across print, choice, backlog and UI. Honor `enable_story_translation` for every story route and additionally `enable_bundle_redirection` for swaps. Release handles and state on exit, reentry or list replacement.

## 4. Enable swaps per verified route

**Protect deletion before redirection.** Inventory the actual 330 delete paths. Hook `DeleteFile(string)` where present and trace by-name/list variants to their final deletion point. Guard the common sink once if they converge. Block canonical pack paths and aliases even when swaps are off. Forward normal cache deletion unchanged.

| 330 finding | Effect on the route |
|---|---|
| Complete enumeration confirms a Windows-only helper is absent | No veto. Check the actual sink. |
| Reachable sink guarded, or route demonstrably cannot expose a pack path to deletion | Eligible after read and fallback checks. |
| Enumeration incomplete, reachable sink ambiguous or hook failed | Withhold affected routes. A shared unsafe sink blocks every route that reaches it. Zero hits alone never prove absence. |

Observe all four builders and the crypt function. Preserve native results and associate logical names with actual cache paths across threads per pack generation. Verify the PC `a/<sha1>` convention empirically. Propagate nested save/name-only vetoes. Require `!saveForDownload && !nameOnly` and proven read context for flagless Prein and exists calls. Preserve download and preinstalled behavior. Never advertise a replacement that cannot fall back to an original. Reject collisions, traversal, stale paths and substring-only matches.

Redirect only at the final verified loader. Prefer managed internals, then observed public overloads, then separately validated injected adapters. Deduplicate nested calls and shared addresses. For an indexed standalone replacement at offset zero, change path and zero CRC together. Otherwise preserve every argument. On immediate replacement failure retry the original once under a bypass guard.

Track async requests through completion and `get_assetBundle`. A [Unity request](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/AssetBundle.LoadFromFileAsync.html) can complete with a null bundle. Never replace an escaped request. Require a proven owner-level original retry for late failure before enabling that route. Quarantine failures for the session.

Correlate request, bundle, story ID and parsed list generation. Probe `StoryManagerBase<T>.loadStoryAndLipsyncDataMain(int)`, `loadStoryDataImmidately(int)` and `Parser.ConvertBinaryToCommandList(byte[])` returning `List<CommandStruct>`. Prefer one observed point linking the loaded asset to the active list. If needed compare parser bytes with the selected TextAsset digest to distinguish preloads. Avoid hooking every candidate. Only confirmed replacement commands suppress JSON. If the source is uncertain, skip all text writes for that generation. A rejected swap that returns original commands remains eligible for JSON. JSON requires a playable original command list.

## 5. Verify Pack CI and diagnose fonts

**ConstText.** Update `.github/workflows/pack-ci.yml`. The exported core already contains `const_text.json`, but `sources.const_text=none` and the count is zero. Add `--fetch-const-text` beside `--fetch-master-db` in scheduled/manual `build-en-pack`, including `skip_textures`. Pin resolved `--truth-version` and Windows manifest/bundle digest, check Android ID parity and scope the cache accordingly. `_ensure_const_text_dump` tolerates failure. Gate upload on fresh provenance, nonzero `counts.const_text` matching core `const_text.json`, kana/collation exclusions and placeholder parity. Exercise `ConstText.Name` and `Format` with real arguments. `ui_hook.cpp` currently marks original output translated on an ID hit. Verify the Name path or format the translated template once before marking success.

**Fonts.** Both `AssetBundle.LoadFromFile` calls returned null before enumeration. The exported core contains Windows target 19, Unity `6000.0.62f1` Font/Material/Texture2D bundles. `font_base.unity3d` (SHA-256 prefix `4c539a3d9158`) internally names `font_nunitobold.unity3d`. `font_nunitoextrabold.unity3d` starts `1b2f37c36f29`. A [build-target mismatch](https://docs.unity3d.com/6000.0/Documentation/Manual/AssetBundlesIntro.html) is the leading hypothesis. The log gives no rejection reason.

Capture Unity logcat and compare an Android-target control on the same build, path and main-thread loader with redirection bypassed. Check installed hashes, access, compression, duplicate CABs and dependencies. Separate `mDynamicFont` binding from load rejection. Skip incompatible fonts, retain stock UI and the legacy guard. Defer native font delivery to 4C.

**4A-1 exit.** Require host checks for selection, path vetoes and command alignment. On MuMu 330 prove at least one full swap through playback. Report sync and async separately. Keep unproven routes off and mark coverage partial. Exercise original retry, concurrent preloads, forced fallback, the four JSON-only stories, repeat entry, native timing, protected deletes and normal downloads. Require unchanged pack hashes, working MasterDB, atlas and movies. Capture ConstText output and font evidence. Roll back with swaps off or the lean core.

## 6. Isolate and verify the first module

Use the 4A-1 trace to select reveal, voice and feed hooks. Enable instant reveal only with proven completion and safe Auto ownership. Otherwise instant completion could trigger stock Auto immediately. Preserve native behavior if either capability is missing.

Build shared C++17 hooks and `runtime/src/modules/` in host CMake with fake platform services. Move JNI bootstrap, Android paths, logcat, dynamic symbol lookup and Dobby behind `platform/android/` interfaces. Windows and iOS can supply adapters later. Keep JNI, Win32 and Objective-C out of shared code. Core owns each hook once, including cache safety. A future `mod_bundle_swap` can select policy. A static registry validates unique IDs and installs once. Expose `ApplyConfig`, `OnPrintReady`, `OnPageRevealed`, `OnTick` and `Reset` with per-module health. Keep platform handles and raw hook addresses out of modules.

Proposed `mod_story_instant_auto` defaults in `config.json` preserve stock behavior.

```json
{
  "modules": {
    "mod_story_instant_auto": {
      "enabled": false, "instant_text_reveal": true,
      "auto_base_wait_ms": 450, "auto_ms_per_char": 40,
      "auto_min_wait_ms": 1000, "auto_max_wait_ms": 12000,
      "auto_post_voice_pad_ms": 300, "auto_voice_timeout_ms": 60000
    }
  }
}
```

In `core/config`, preserve existing toggles and unknown blocks on save. Reject invalid types, negative durations, zero rate/minimum/timeout, inverted limits and overflow. Disable only the invalid module. Apply immutable snapshots at page boundaries.

1. Run the original `StoryCommandPrint.setPrintText(EventDelegate.Callback)` once after translation. If `instant_text_reveal` is on and `IsTypeWriting()` remains true, call `FinishTypeWrite(true)` once under reentry protection. Verify `OnCompleteTypewrite` fires exactly once. Also observe `IsTypeWriting()` clearing so a missed event cannot stall the timer. Preserve voice and lips. Leave tutorials native until separately validated.
2. Start at reveal completion. Count visible graphemes in final substituted, tag-stripped dialogue across the page. Use monotonic active time and `read = clamp(base + count × ms_per_char, min, max)`. Even empty pages wait a positive minimum and a later frame. For voiced pages wait until both read time and voice end plus pad have elapsed. Use `get_IsVoicePage()` and `get_NoVoice()` to allow 1 s for expected audio to start. Recheck playback before advancing. Track `IsVoicePlay()` and `StoryCommandVo.OnPlayEnd()` with a page token and independent watchdog from reveal. Ignore stale callbacks. Keep the voice timeout separate from the reading cap. On timeout release only the voice wait. For example, 50 characters take 2,450 ms, or 4,300 ms if voice ends at 4 s.
3. Trace `StoryScene.updateAutoPlayStory()` and `onClickNextCommand(bool)`. Suppress only the verified native Auto feed. Drive its original once from a main-thread tick when due, even if the native timer stalls. Recheck `get_IsAutoPlay()`, `IsWaitTouchFeedPage()`, `IsEnableFeedPage()` and page generation. Freeze during pause/backlog. Never force choices or blocked commands. Cancel on manual advance, skip, Auto off, disable or exit. Re-arm on Auto enable. If ownership is uncertain, retain native timing.

### MuMu verification before the Phase 4B UI

1. Use the active `[Config]` path in `eris.log`. The recorded path was `/storage/emulated/0/Android/media/jp.co.cygames.princessconnectredive/Eris/config.json`. Back it up. Cold-start with the block absent or disabled and compare the same pages against 4A-1.
2. Stop the game. Set `modules.mod_story_instant_auto` to the settings above with `"enabled": true`. Preserve other settings. Cold-start after every edit because bootstrap loads config once. Require a log of effective settings, enabled capabilities and any fallback reason. No UI or hot reload dependency.
3. Verify host simulated-clock cases and device traces for EN/ID, empty and tagged text, delayed/missing/stuck voice, pause, manual advance, choices and Auto toggles. Compare bundle and JSON pages. Require one reveal completion, no same-frame feed and one advance per eligible page. On a silent 50-character page, changing 40 → 60 ms/character should move the deadline from 2,450 to 3,450 ms.
4. Restore the backup, restart and confirm stock behavior and intact translations. Leave Windows/iOS adapters, sliders and native font delivery to their roadmap phases.
