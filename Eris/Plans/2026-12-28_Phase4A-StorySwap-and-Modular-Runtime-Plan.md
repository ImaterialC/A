# Eris Phase 4A — Story swap and modular runtime

Make translated story bundles the primary source on JP 12.10.0 (330). Keep original playback available with JSON translation, and let the first optional module control reveal and Auto independently of translation.

[Roadmap](https://github.com/ImaterialC/A/blob/2e366fc04d7b4e691f83e5dd08ffaea1011951f2/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md) · [Eris baseline](https://github.com/ImaterialC/Eris/tree/53433f508a29478b8635e51a9522b0ac50b341d6) · [PrincessRedirector audit](https://github.com/ImaterialC/PriconneRe-TL/blob/89f94f17f387b5aafa69801909caef812f49bd88/src/BepInEx/plugins/2026-12-21_PrincessRedirector_IL_Audit.md)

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

## 1. Resolve and observe first

Extend `il2cpp_api` and `metadata_resolver` to enumerate inherited methods, static flags, exact parameter types, by-ref status, returns and field types. Record matched signatures, pointer source, unique targets and per-route hit counts on 330. The boot log reports `il2cpp_method_get_pointer` unavailable. Validate fallback addresses and distinguish managed receiver/hidden method arguments from native icalls. Never cast an injected span to a string. Disable ambiguous routes individually.

Move the version query out of initialization. Deferral alone may leave the old `get_unityVersion()` icall unresolved. Use the managed getter on the first main-thread `UIPanel.LateUpdate`, retry once per frame with a finite budget, then publish an owned immutable version or explicit unknown. Keep `font_manager` pending until then. Its current one-shot latch can consume an early failure. Verify against `6000.0.75f1` without hardcoding it.

## 2. Package one deterministic Android set

UnityPy 1.25 inspection and the exported `89f94f1` EN core reconcile the roadmap counts.

| Selected inputs | Android (target 13) | Win64 (target 19) |
|---|---:|---:|
| Numeric `storydata_` | 2,367 | 4 |
| `storydata_movie_` | 125 | 0 |
| `lipsyncothers_` | 222 | 0 |

The exported core contains only the 347 movie and lip bundles. Deduplication excluded 48 additional Windows lip files. The four `storydata_1419001.unity3d` through `storydata_1419004.unity3d` stories live under `Font/Manual/KururuX`. Each has an embedded type tree, stripped version `0.0.0` and no external references. The 2,363 timelines exclude eight scripts without PRINT commands (`2000001`, `2000004`, `2000006`, `2000008`, `5025007`, `5033007`, `5050007`, `5052007`). Report these separately from decode failures. Seven legacy numeric bundles lack lip objects, so validate against each source.

- Share `builders/stories.py::_collect_story_bundles` between `packager.py`, `assets.py` staging and timeline extraction, including stories rerouted from `Font/`. The current `--passthrough-story-bundles` alone misses four. Preserve padded filenames and existing duplicate priorities. Keep JSON in both modes.
- Select target explicitly. Pass matching bundles byte-for-byte, including legacy `2018.4.36f1` data. For Android, trial offline 19 → 13 conversion on staged data-only copies with known TextAsset/lip types. Rewrite serialized target metadata in every CAB, repack and reopen. Compare node inventory, versions, IDs, raw object hashes, dependencies, decoded commands and lip records. Quarantine unknown or changed payloads. Require device playback before promoting conversions. Never retag fonts or edit inputs.
- After validation, default Android Pack CI to full schema-v1 core (2,718 candidates, +19,740,309 raw bytes). Keep a lean opt-out for diagnosis. Report actual ZIP delta, skips and hashes. Raise `min_runtime_version` for full packs. Verify installer rejection on old runtimes. Direct installs bypass that check, so enforce compatibility at indexing too. The baseline runtime only warns.

## 3. Protect the cache and prove story ownership

In `bundle_hook.cpp` and `BundleIndex`, install `DeleteFile` protection first. Block canonical pack-root descendants including aliases even when swaps are off. Forward ordinary cache deletion unchanged. Trace `DeleteFileByAssetName` and list deletion to verify coverage. Withhold redirection where protection is incomplete.

Observe all four builders and the crypt function. Preserve native results and associate logical names with actual cache paths across threads per pack generation. Verify the PC `a/<sha1>` convention empirically. Propagate nested save/name-only vetoes. Require `!saveForDownload && !nameOnly` and proven read context for flagless Prein and exists calls. Preserve download and preinstalled behavior. Never advertise a replacement that cannot fall back to an original. Reject collisions, traversal, stale paths and substring-only matches.

Redirect only at the final verified loader. Prefer managed internals, then observed public overloads, then separately validated injected adapters. Deduplicate nested calls and shared addresses. For an indexed standalone replacement at offset zero, change path and zero CRC together. Otherwise preserve every argument. On immediate null retry the original once under a bypass guard.

Track async requests through completion and `get_assetBundle`. A [Unity request](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/AssetBundle.LoadFromFileAsync.html) can complete with a null bundle. Never replace an escaped request. Require a proven owner-level original retry for late failure before enabling that route. Quarantine failures for the session.

Correlate request, bundle, story ID and parsed list generation. Probe `StoryManagerBase<T>.loadStoryAndLipsyncDataMain(int)`, `loadStoryDataImmidately(int)` and `Parser.ConvertBinaryToCommandList(byte[])` returning `List<CommandStruct>`. Compare parser bytes with the selected TextAsset digest to disambiguate preloads. Only confirmed replacement commands suppress JSON. If the source is uncertain, skip all text writes for that generation. A rejected swap that returns original commands remains eligible for JSON. JSON requires a playable original command list.

## 4. Repair original-story fallback

- In `story_hook.cpp`, prefer `StoryManager.get_StoryScene()` then `StoryScene.get_PlayStoryId() → int`. Verify `<StoryScene>k__BackingField` and `<PlayStoryId>k__BackingField` as alternatives. Resolve tutorial separately. Retry at list readiness even if ID was available before `StartStory`. Zero boot stride alone cannot diagnose the late resolver.
- Walk the generic parent for `storyCommandList`. Derive stride from the actual `_items` element, expected `Elements.CommandStruct`. The current resolver guesses `StoryCommandData`. Validate inline value size, alignment, boxed offset adjustment, `Name:string`, `Args:List<string>`, enum widths for `Category/Number` and both lists’ size/capacity. Verify `SetupLogData(StoryLogInfo,int,Action,Action<int>,bool,int)` separately. The first argument appears by value in interop.
- In `translation_store` reject mismatched IDs and malformed slots without compacting indices. Mirror `story_binary.py` PRINT 6 continuation, TAG 7, TOUCH 10/104 and CHOICE 11 after flush. Require matching page and choice structure plus source text where available. Reject partial matches before any write. Stage and validate all edits before writing with GC barriers. Preserve tags, names, unchanged text and choice positions.
- Replace `g_preprocessedStories` with per-generation, per-field outcomes. On original commands use aligned timeline → `story.json` for uncovered fields → original. Apply once across print, choice, backlog and UI. Honor `enable_story_translation` for every story route and additionally `enable_bundle_redirection` for swaps. Release handles and state on exit, reentry or list replacement.

## 5. Isolate the first module

Build shared C++17 hooks and `runtime/src/modules/` in host CMake with fake platform services. Move JNI bootstrap, Android paths, logcat, dynamic symbol lookup and Dobby behind `platform/android/` interfaces. Windows and iOS can supply adapters later. Keep JNI, Win32 and Objective-C out of shared code. Core owns each hook once, including cache safety. A future `mod_bundle_swap` can select policy. A static registry validates unique IDs and installs once. Expose `ApplyConfig`, `OnPageRevealed`, `OnTick` and `Reset` with per-module health. Keep platform handles and raw hook addresses out of modules.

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

1. Run the original `StoryCommandPrint.setPrintText(EventDelegate.Callback)` once after translation. If still `IsTypeWriting()`, call `FinishTypeWrite(true)` once under reentry protection. Verify `OnCompleteTypewrite` fires exactly once. Also observe `IsTypeWriting()` clearing so a missed event cannot stall the timer. Preserve voice and lips. Leave tutorials native until separately validated.
2. Start at reveal completion. Count visible graphemes in final substituted, tag-stripped dialogue across the page. Use monotonic active time and `read = clamp(base + count × ms_per_char, min, max)`. Even empty pages wait a positive minimum and a later frame. For voiced pages wait until both read time and voice end plus pad have elapsed. Use `get_IsVoicePage()` and `get_NoVoice()` to allow 1 s for expected audio to start. Recheck playback before advancing. Track `IsVoicePlay()` and `StoryCommandVo.OnPlayEnd()` with a page token and independent watchdog from reveal. Ignore stale callbacks. Keep the voice timeout separate from the reading cap. On timeout release only the voice wait. For example, 50 characters take 2,450 ms, or 4,300 ms if voice ends at 4 s.
3. Trace `StoryScene.updateAutoPlayStory()` and `onClickNextCommand(bool)`. Suppress only the verified native Auto feed. Drive its original once from a main-thread tick when due, even if the native timer stalls. Recheck `get_IsAutoPlay()`, `IsWaitTouchFeedPage()`, `IsEnableFeedPage()` and page generation. Freeze during pause/backlog. Never force choices or blocked commands. Cancel on manual advance, skip, Auto off, disable or exit. Re-arm on Auto enable. If ownership is uncertain, retain native timing.

## 6. Pack CI and font diagnosis

Run these investigations alongside steps 1–5.

**ConstText.** The exported core already contains `const_text.json`, but `sources.const_text=none` and the count is zero. Add `--fetch-const-text` beside `--fetch-master-db` in scheduled/manual `build-en-pack`, including `skip_textures`. Pin resolved `--truth-version` and Windows manifest/bundle digest, check Android ID parity and scope the cache accordingly. `_ensure_const_text_dump` tolerates failure. Gate upload on fresh provenance, nonzero `counts.const_text` matching core `const_text.json`, kana/collation exclusions and placeholder parity. Exercise `ConstText.Name` and `Format` with real arguments. `ui_hook.cpp` currently marks original output translated on an ID hit. Verify the Name path or format the translated template once before marking success.

**Fonts.** Both `AssetBundle.LoadFromFile` calls returned null before enumeration. The exported core contains Windows target 19, Unity `6000.0.62f1` Font/Material/Texture2D bundles. `font_base.unity3d` (SHA-256 prefix `4c539a3d9158`) internally names `font_nunitobold.unity3d`. `font_nunitoextrabold.unity3d` starts `1b2f37c36f29`. A [build-target mismatch](https://docs.unity3d.com/6000.0/Documentation/Manual/AssetBundlesIntro.html) is the leading hypothesis. The log gives no rejection reason.

Capture Unity logcat and compare an Android-target control on the same build, path and main-thread loader with redirection bypassed. Check installed hashes, access, compression, duplicate CABs and dependencies. Separate `mDynamicFont` binding from load rejection. Skip incompatible fonts, retain stock UI and the legacy guard. Defer native font delivery to 4C.

## Acceptance and rollback

Require host fixtures for pack selection, path vetoes, alignment, config round trips and simulated timer events. On MuMu 330 capture actual sync/async hits, original retry, legacy and converted playback with lip sync, forced JSON fallback, choices, backlog, concurrent preloads and repeat entry. Exercise EN/ID, no voice, delayed/stuck voice, pause and manual input. Require one advance per eligible page, unchanged pack hashes and normal game cache deletion. Recheck MasterDB, atlas and movies. Roll back independently via lean core, swaps off or module off. Phase 4B owns sliders. Windows/iOS ports remain separate.
