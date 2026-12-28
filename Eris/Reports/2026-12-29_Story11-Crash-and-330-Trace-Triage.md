# Eris Phase 4A-1 — Live MuMu Android 15 (`330`) Story 11 Crash & Trace Triage

- **Date:** 2026-12-29 (WIB)
- **Target Repo / Build:** `ImaterialC/Eris` `main` @ `5625fc81955f377174022a98d423d3fb176b5c16` (runtime @ PR #13 `04b64d6b4b34abd67dbb4bafb352b495153c09b6`)
- **Device / Game:** MuMu Android 15 (`arm64-v8a`), *Princess Connect! Re:Dive JP* `12.10.0` (`330`), Unity `6000.0.75f1`
- **Status:** **P0 Crash Repro Confirmed** (needs `adb logcat` tombstone / native stack + Smart Agent root-cause fix before closing Phase 4A-1 or starting Phase 4A-2)

---

## 1. Confirmed Passes from the 2026-12-29 Live `330` Trace

1. **PR #13 `EnsureStoryListLayout()` Fixed Live:**
   - `field System.String Name +16`
   - `field System.Collections.Generic.List<System.String> Args +24`
   - `field Elements.CommandCategory Category +32`
   - `field Elements.CommandNumber Number +36`
   - `CommandStruct stride=24 alignment=8 enums=4/4`
2. **Story 11 (`0000011`) Loaded, Parsed, and Aligned Cleanly:**
   - `[Store] Lazily loaded story 11 (4 blocks).`
   - `[Story] session=2 id=11 list=0x7d502fdef510 aligned=1 pages=4 edits=26`
   - Proves `ReadStoryListHeader`, `ArrayData`, `CommandStruct` field offsets/stride, and `Aligned()` all matched live Story 11 commands against `stories/0000011.json`.
3. **Battle Transition & Sync Loaders Confirmed:**
   - `ViewManager::ChangeView -> VIEW_BATTLE` preserved native combat timing.
   - `storydata_0000013.unity3d` and `storydata_0000011.unity3d` both loaded synchronously via `LoadFromFile/1` -> `LoadFromFile_Internal` (`cache` + `sync read` hits verified).

---

## 2. P0 Defect — Crash Immediately After Story 11 `Apply()` (`edits=26`)

### Exact Tail of `eris.log` at Crash (`2026-12-29 00:13:05`)
```text
[2026-12-29 00:13:05] [INFO] [330] #22579 observed loadStoryAndLipsyncDataMain count=2 owner=0x7d50278e7e00
[2026-12-29 00:13:05] [INFO] [330] #22580 observed loadStoryDataImmidately count=5 owner=0x7d50278e7e00
[2026-12-29 00:13:05] [INFO] [330] cache storydata_0000011.unity3d -> /data/data/jp.co.cygames.princessconnectredive/files/a/92e13ae461b178bc6fcdd2d08a6b194458208145
[2026-12-29 00:13:05] [INFO] [330] sync read storydata_0000011.unity3d -> /data/data/jp.co.cygames.princessconnectredive/files/a/92e13ae461b178bc6fcdd2d08a6b194458208145
[2026-12-29 00:13:05] [INFO] [330] #22586 observed ConvertBinaryToCommandList count=5 owner=0x7d50279c2d00
[2026-12-29 00:13:05] [INFO] [330] parsed list=0x7d502fa0afc0 script=ebe2129ee90dafeb0b8a02c83eba95b042257e61291f939f7cf21f096f823d25
[2026-12-29 00:13:05] [INFO] [330] loaded manager=0x7d50278e7e00 id=11 list=0x7d502fdef540
[2026-12-29 00:13:05] [INFO] [330] loaded manager=0x7d50278e7e00 id=11 list=0x7d502fdef510
[2026-12-29 00:13:05] [INFO] [330] #22607 observed Tutorial.StartStory count=1 owner=0x7d50278e7e00
[2026-12-29 00:13:05] [INFO] [Store] Lazily loaded story 11 (4 blocks).
[2026-12-29 00:13:05] [INFO] [Story] session=2 id=11 list=0x7d502fdef510 aligned=1 pages=4 edits=26
```

### Static Forensic Observations (Exact Code @ `04b64d6b`)
1. **First-ever live execution of `Apply()`:** Story 13 (`StartStory` at `00:12:27`) did not produce a `[Story]` log (likely 0 `PRINT` commands or `ReadId() == 0` on `StoryManager`), so Story 11 (`Tutorial.StartStory`) was the **first time** `Apply()` actually pinned GC handles, wrote `Generation::Store(...)` (`il2cpp_gc_wbarrier_set_field`), and returned to `start[1](self, m)`.
2. **Crash happened AFTER `Apply()` logged `edits=26`, BEFORE `SetCommandParam` or `setPrintText` logged (assuming synchronous flush):**
   - Immediately after `Ready()` returns, `Start<1>` invokes `start[1](self, m)` (`TutorialStoryManager.StartStory`).
   - Note that `TutorialExec` (`StoryCommandPrint.TutorialExecCommand`) does **not** call `api::Observed(...)` before calling `PreparePrint(self)`.
3. **Top Candidate Root Causes to Verify (Require `adb logcat` Crash Stack / Tombstone + Source Inspection):**
   - **Candidate A — `PreparePrint(self)` on `TutorialExecCommand` / `SetCommandParam`:** Check `printArgs` (`System.String[]`), `printIndex`, `print_tutorialStoryManager`, `print_textLabel`, `print_nameLabel`, `ui::SetStoryLabels(...)`, and whether `args->klass` can be null or `printArgs` is actually `List<string>` / different type or uninitialized during `TutorialExecCommand`.
   - **Candidate B — `SplitContinuationChunks` / Mutated `PRINT` Args on 4-Page / 26-Edit Story 11:** 4 pages produced **26 edits** (~13 `PRINT` commands × 2 slots). Inspect what `SplitContinuationChunks(line, p.lines.size())` writes into continuation `PRINT` slots (e.g., empty string `""` triggering Unity/Cygames null/empty-text/index error inside `StoryCommandPrint`, or malformed tag split).
   - **Candidate C — `Generation::Store` (`il2cpp_gc_wbarrier_set_field`) / Pinned `il2cpp_gchandle_new(p, true)` on Unity 6 (`6000.0.75f1`) ARM64:** Verify exact Unity 6 IL2CPP export behavior for `il2cpp_gc_wbarrier_set_field` on `System.String[]` elements and pinned GC handles (`true` vs `false`) under Boehm GC.
   - **Candidate D — Native Trampoline / `TutorialStoryManager.StartStory` or `TutorialExecCommand` Detour ABI:** Verify with `adb logcat` whether SIGSEGV / SIGABRT / managed exception occurs in `liberis.so`, `libil2cpp.so`, or Dobby trampoline.

---

## 3. P1 Defect — Three-List `StoryLoad` Inheritance Gap (`bundle_hook.cpp`)

Observed directly in the Story 11 trace above:
1. `ConvertBinaryToCommandList` returned `list=0x7d502fa0afc0` (`script=ebe2129e...`).
2. `loadStoryDataImmidately` returned a **different** list `list=0x7d502fdef540`.
3. `loadStoryAndLipsyncDataMain` returned a **third** list `list=0x7d502fdef510` (which `TutorialStoryManager.storyCommandList` actually holds).

In `runtime/src/hooks/bundle_hook.cpp` (`04b64d6b`), `StoryLoad::Finish` requires:
```cpp
if (immediate) {
    if (parent && !parent->immediate && parent->owner == owner && parent->id == id &&
        !children && parses == 1 && known && *known == digest)
        parent->digest = digest;
    return;
}
```
Because `loadStoryDataImmidately` returned `0x7d502fdef540 != 0x7d502fa0afc0`, `known` is `nullptr`, so `parent->digest` is **never populated** and `[330] inherited script` **never fires**.
- With swaps OFF (`swapped` empty), `Classify()` fell back to `Source::Original`.
- **With `enable_story_bundle_swap = true` (`full_stories: true`), `swapped` will contain `id`, and `Classify(id, 0x7d502fdef510)` will return `Source::Unknown` instead of `Source::Replacement`!**
- Fix needed alongside the Story 11 crash fix: when `immediate` has `!children && parses == 1 && !digest.empty()` (and `list != nullptr`), propagate `digest` (and record `list` if clean) without requiring pointer identity between the raw parser list and `loadStoryDataImmidately`'s wrapped/copied output list.

---

## 4. Minor Diagnostic Improvement (Story 13 Observation)

At `00:12:27`, `StartStory` fired for `id=13` (`0x7d50269fd640`), `EnsureStoryListLayout()` succeeded (`stride=24`), yet no `[Story]` line logged. Adding a concise rejection log in `Ready()` when `id <= 0` or `ReadPages()` returns `false` (e.g., 0 `PRINT` commands) will make future traces unambiguous.

---

## 5. Immediate Next Verification Evidence Needed

- **Capture native crash / managed exception from MuMu:**
  `adb logcat -d -b crash` or `adb logcat -d | findstr /i "FATAL DEBUG SIGSEGV SIGABRT liberis libil2cpp Eris Unity Exception"` immediately after the Story 11 crash.
- **Keep `UNVERIFIED` until re-tested after fix:**
  - Story 11 (`Tutorial.StartStory`) & Story `2000003` clean playback (JSON fallback + `full_stories: true` sync bundle swap).
  - Phase 4B PR #15 UI polish on MuMu Android 15.
