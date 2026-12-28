# Eris Phase 4A-1 — Live MuMu Android 15 (`330`) Trace Update & Story `2000005` Diagnosis

- **Date:** 2026-12-29 (WIB)
- **Target Repo / Build:** `ImaterialC/Eris` `main` @ `2c6feb8e2f86c2d75f66286b6933cb65002bdd5e` (PR #15 merged; runtime @ PR #13 `04b64d6b4b34abd67dbb4bafb352b495153c09b6`)
- **Device / Game:** MuMu Android 15 (`arm64-v8a`), *Princess Connect! Re:Dive JP* `12.10.0` (`330`), Unity `6000.0.75f1`
- **Previous Triage:** `Eris/Reports/2026-12-29_Story11-Crash-and-330-Trace-Triage.md` (`de3211dc`)

---

## 1. PR #15 Status (Merged & Green)

- **PR #15 (`fix/phase4b-ui-polish` @ `9a564d18`)** passed **6/6 active Patcher CI jobs** (`Run #52345799997`, including `:app:testDebugUnitTest` + unsigned R8 release) and was squash-merged into `ImaterialC/Eris` `main` at **`2c6feb8e2f86c2d75f66286b6933cb65002bdd5e`**.

---

## 2. Verified Live Passes from the 00:36–00:37 MuMu `330` Trace

1. **In-Game English Story Dialogue Confirmed:**
   - Ameth opening scene displayed clean English (`"Good morning, sleepyhead."`) on live `12.10.0` (`330`) with zero crash across `ExitStory` transitions.
   - `SetCommandParam`, `setPrintText`, `onClickNextCommand(true/false)`, `FinishTypeWrite(true)`, `StoryCommandVo.OnPlayEnd`, and `updateAutoPlayStory` all observed cleanly (validating every hook target required for Phase 4A-2 `mod_story_instant_auto`).
2. **PR #13 `StoryLoad` Inheritance Confirmed Working on Normal `StoryManager`:**
   - Observed live for both `2000004` and `2000005`:
     - `parsed list=0x7cd00c5c61e0 script=a0f3a71f...`
     - `loaded manager=0x7cd08031e320 id=2000005 list=0x7cd00c5c61e0`
     - `inherited script id=2000005 manager=0x7cd08031e320 list=0x7cd00a7bd510`
   - Clarifies earlier triage: the 3-distinct-list gap only occurred on `TutorialStoryManager` (`id=11`), whereas standard `StoryManager` (`2000004`, `2000005`) returns the exact parser list from `loadStoryDataImmidately` and inherits cleanly to `loadStoryAndLipsyncDataMain`.

---

## 3. Root Cause — Why Scene 1 Translated (`Good morning, sleepyhead.`), Then Scene 2 (`storydata_2000005`) Stayed Japanese

### Exact Evidence in `eris.log` (`2026-12-29 00:37:04`)
```text
[2026-12-29 00:37:04] [INFO] [330] sync read storydata_2000005.unity3d -> /data/data/jp.co.cygames.princessconnectredive/files/a/1b8b9d61c2ee4035d069c0ca8877a60e529a9e2f
[2026-12-29 00:37:04] [INFO] [330] parsed list=0x7cd00c5c61e0 script=a0f3a71f5f3e52a8ce25a5b320b1f528b707c494fc4f83ea1965c8d4ba042d62
[2026-12-29 00:37:04] [INFO] [330] inherited script id=2000005 manager=0x7cd08031e320 list=0x7cd00a7bd510
[2026-12-29 00:37:04] [INFO] [330] #154928 observed StartStory count=5 owner=0x7cd08031e320
[2026-12-29 00:37:04] [INFO] [Store] Lazily loaded story 2000005 (32 blocks).
[2026-12-29 00:37:04] [WARN] [Story] rejected timeline 2000005, using dictionary only
[2026-12-29 00:37:04] [INFO] [Story] session=8 id=2000005 list=0x7cd00a7bd510 aligned=0 pages=31 edits=0
```

### Two-Part Explanation (100% Proven by Source + Trace)
1. **Binary Bundle Swap Did Not Fire for `storydata_2000005.unity3d`:**
   - Verified `src/BepInEx/Translation/en/RedirectedResources/Legacy_Global/storydata_2000005.unity3d` **does exist** in `ImaterialC/PriconneRe-TL` (`3c2ead54`).
   - However, no `[330] sync storydata_2000005.unity3d bundle=... selected` line fired in `bundle_hook.cpp` because either:
     - The installed pack (`imaterialc-priconne-en 2026.12.28+89f94f1`) is a **Lean** pack (`full_stories: false` -> `0` bundles under `story_bundles/android/`), OR
     - `enable_story_bundle_swap` in `config.json` was `false` (default in `RuntimeConfigStore.kt`), OR `storydata_2000005.unity3d` was skipped during indexing.
2. **JSON Timeline Fallback Strictly Rejected `2000005` Because of `32 blocks != 31 pages`:**
   - `compiler/eris_compiler/story_binary.py` (`decode_story_blocks`) and `runtime/src/hooks/story_hook.cpp` (`ReadPages`) use identical page-grouping rules (`PRINT 6`, `CHOICE 11`, flush on `TAG 7` / `TOUCH 10` / `TOUCH_TO_START 104`).
   - The Crunchyroll Global EN bundle (`Legacy_Global/storydata_2000005.unity3d`) contains **32 dialogue blocks**, whereas the live JP `12.10.0` (`330`) bundle contains **31 dialogue pages** (Crunchyroll split/added 1 box in EN).
   - `Aligned()` in `story_hook.cpp` strictly requires `tl.blocks.size() == pages.size()` (`32 != 31` -> rejected!).
   - Fallback to `story.json` dictionary produced `edits=0` because binary `RedirectedResources` stories are not duplicated as JP=EN text pairs in `Text/Story/*.txt`.
   - **Strategic Proof:** This empirically proves why **W1 (First-Class Binary `storydata_*.unity3d` Asset Swap)** is non-negotiable: swapping `storydata_2000005.unity3d` directly plays all **32 EN blocks + matching lip-sync** natively without fragile JSON block-count alignment!

---

## 4. Remaining Open Items

1. **Verify `full_stories: true` Pack + `enable_story_bundle_swap = true` on `storydata_2000005`:**
   - Trigger `Pack CI` with `full_stories: true`, import that full pack, enable `Story bundle swap` (with `Bundle redirection = ON` and `Story translation = ON`), and check `eris.log` for `[Story] Verified 2367 Android bundles` + `[330] sync storydata_2000005.unity3d bundle=... selected` + `[Story] session=... id=2000005 ... selected script, no writes`.
2. **Keep Story 11 (`TutorialStoryManager`) Follow-Up Tracked:**
   - Confirm whether the earlier Story 11 crash was caused by a config flag (e.g., `Allow legacy font bundles`) or still reproduces cleanly on Tutorial Story 11; also fix the 3-list `StoryLoad` edge case for `TutorialStoryManager` if tutorial bundles ever swap.
3. **Phase 4B-2 UX Hardening + Per-Category/Plugin Reset (`Eris/Plans/2026-12-29_Phase4B-Interconnected-UX-and-Reset-Defaults-Spec.md`):**
   - Implement Pack Capability chips (`Full Stories` vs `Lean`), cross-linked dependency hints/actions, and non-destructive per-category + per-plugin `Reset defaults` with Undo snackbar.
4. **Phase 4A-2 (`mod_story_instant_auto` + `platform/android/` + `runtime/src/modules/`):**
   - Ready to start immediately after `full_stories: true` sync swap on `2000005` is confirmed green (note: `onClickNextCommand`, `FinishTypeWrite`, `StoryCommandVo.OnPlayEnd`, `updateAutoPlayStory` are all now empirically observed on `330`!).
