# Phase 4C Runtime & Text Fixes — Diagnosis & Implementation Plan

- **Date:** 2026-12-30 (WIB)
- **Target Repository & Baseline:** `ImaterialC/Eris` (`D:\Eris`, clean `main@c3a8a6fbd64dac07712b700c3c8fea3e2a97053f`)
- **Related QA Incident:** `ImaterialC/A@f31c7daa67136b82c8c42dec026bb4735bd25b07` (`Eris/Reports/2026-12-30_R8-Startup-Fix-QA-790bf39/report.md`, incident `05:18:49` Android 15 MuMu) + host forensic artifacts in `D:\Eris-Artifacts\a394c92\{game-crash.txt,game-first.log,game-retry.log}`
- **Proposed Branch / PR:** Single clean PR `fix/phase4c-boot-probe-and-text` structured as 3 atomic commits (Boot SIGSEGV, Monster Probe generalization, UI `{0}` + Story `\"` fixes)

---

## Goal Description

Deliver one clean, self-contained PR addressing three remaining Phase 4C runtime and text defects without touching protected paths (`Archive/`, `Apk/`) or breaking cross-platform layering (`runtime/src/platform/android/` vs platform-neutral `runtime/src/{core,data,hook,hooks,il2cpp,modules,unity}/`):

1. **Fix the first-boot native null-dereference `SIGSEGV`** observed after Priconne JP repatch (`05:18:49` Android 15 MuMu), whose exact root cause has been **proven offline** from the host crash dump, runtime logs, and `liberis.so` binary.
2. **Generalize `monster_probe.cpp`** so opt-in `monster_detail.trace` probing captures arbitrary bosses, shadows, and encounter overrides (with bounded budgets and optional filter IDs) instead of hardcoding `kBoss = 301803` and `kYui = 600201`.
3. **Fix UI `{0}` placeholder rendering leaks/overwrites and literal `\"` escaping in story text** across both runtime (`ui_hook.cpp`, `story_hook.cpp`, `text_utils.cpp`) and compiler (`story_binary.py`, `builders/stories.py`, `guards.py`), covering existing packs, newly compiled packs, Lean JSON timelines, and Full Stories binary swaps.

---

## Root-Cause Diagnosis & Architectural Assessment

### 1. First-Boot Native Null-Dereference `SIGSEGV` — Proven Root Cause

> [!IMPORTANT]
> **No separate diagnostic PR is needed.** Local crash evidence in `D:\Eris-Artifacts\a394c92\` (`game-crash.txt`, `game-first.log`, `game-retry.log`) + `eris-app-senbei-790bf39.apk`'s `liberis.so` proves the exact failure down to the faulting thread, instruction stream, and string argument in `x21`.

#### Forensic Evidence Chain
1. **`game-first.log` (`05:18:43`–`05:18:49`):**
   - `05:18:43`: `ErisApplication.attachBaseContext` loaded `liberis.so` via `JNI_OnLoad`.
   - `05:18:44`: `WaitWorkerLoop` detected `libil2cpp.so` (`dlopen(..., RTLD_NOLOAD)`) and installed `Hook_il2cpp_init @ 0x40002712a848`.
   - `05:18:45`: `PackThread` finished loading all translation dictionaries (`Pack ready`).
   - `05:18:49`: On the cold first boot after repatch, Unity had loaded `libil2cpp.so` but had **not yet called `il2cpp_init`** within 5 seconds. `WaitWorkerLoop`'s hardcoded `usleep(5000 * 1000)` expired and logged:
     ```text
     [WARN] [Boot] il2cpp_init hook did not fire within 5s; running fallback init.
     [INFO] [Il2CppApi] Summary: 45/46 resolved (required_missing=0).
     ```
   - Zero `[Meta]` lines followed — the process crashed immediately on the very next call (`metadata::ResolveAll()`).
2. **`game-crash.txt` (`05:18:49.961`) + `liberis.so` `.rodata` verification:**
   - Faulting thread: `tid: 3683, name: ssconnectredive` (the detached `std::thread(WaitWorkerLoop)` thread, **not** `UnityMain`).
   - Fault: `signal 11 (SIGSEGV), code 1 (SEGV_MAPERR) — Cause: null pointer dereference`.
   - Registers: `x0 = 0`, `x1 = 0`, `x19 = 0`, `x20 = 0x40002fe5d000` (`libil2cpp.so` `.bss`), **`x21 = 0x000040002086fdfc`**, `lr = 0x400027144ef0` (`libil2cpp.so` RVA `0x03f44ef0`), `pc = 0x40002716a280` (`libil2cpp.so` RVA `0x03f6a280`).
   - Inspecting `assets/runtime/arm64-v8a/liberis.so` inside `eris-app-senbei-790bf39.apk` shows `"UnityEngine.CoreModule.dll\0"` at `.rodata` file offset **`0x2fdfc`**. With `liberis.so` loaded at `0x400020840000`, `0x400020840000 + 0x2fdfc == 0x40002086fdfc == x21`!
   - That matches line 84 of `metadata_resolver.cpp` (`api::GetClass("UnityEngine.CoreModule.dll", "UnityEngine", "Application")`), which calls `il2cpp_domain_get()` before `il2cpp_init()` has initialized the IL2CPP VM. In Unity IL2CPP (`vm/Domain.cpp`), `Domain::GetCurrent()` attempts lazy `Object::New(il2cpp_defaults.domain_class)` when `S_domain == nullptr`, dereferencing null `il2cpp_defaults.domain_class` -> immediate `SIGSEGV`.
3. **`game-retry.log` (`05:19:30`–`05:19:31`):**
   - On the warm second launch, `Hook_il2cpp_init(IL2CPP Root Domain)` fired on `UnityMain` in ~1 second (beating the 5s timer), so `InitializeRuntime()` ran *after* `o_il2cpp_init` completed and booted cleanly to EN Home.

#### Compounding Flaws in `entry.cpp` to Fix Together
1. **Blind 5-second fallback timer** fires when cold startup exceeds 5s even though `il2cpp_init` has not executed yet.
2. **Missing `g_il2cppInitEntered` flag:** Even if `Hook_il2cpp_init` *has* started executing `o_il2cpp_init()`, a slow `o_il2cpp_init()` (>5s) leaves `g_hooksInitialized == false` and lets fallback race concurrently with `o_il2cpp_init()`.
3. **No safe VM-readiness probe:** `WaitWorkerLoop` never checks `il2cpp_get_corlib()` (a pure `.bss` pointer read returning `nullptr` until `il2cpp_init()` initializes corlib/metadata, with zero lazy allocation) before considering a late-attach fallback.
4. **Background-thread hazards when late-attach fallback *does* run:** `InitializeRuntime()` neither attaches/detaches the worker thread (`il2cpp_thread_attach` / `il2cpp_thread_detach`) before `metadata::ResolveAll()` nor defers Unity main-thread icalls (`graphics::Apply()` -> `Application::set_targetFrameRate`) to `UIPanel.LateUpdate`.

```mermaid
flowchart TD
    A["libil2cpp.so detected"] --> B{"Hook il2cpp_init\n(and il2cpp_init_utf16)"}
    B -- "Installed" --> C["Poll loop (250ms, bounded 60s)"]
    C --> D{"g_il2cppInitEntered\nor g_hooksInitialized?"}
    D -- "Yes" --> E["Exit WaitWorkerLoop\n(Hook_il2cpp_init owns init on UnityMain)"]
    D -- "No" --> F{"il2cpp_get_corlib() != nullptr?"}
    F -- "No (VM not initialized yet)" --> C
    F -- "Yes (late attach after il2cpp_init)" --> G["Settle 1500ms, re-check\n!g_il2cppInitEntered && !g_hooksInitialized"]
    G --> H["AttachCurrentThread -> InitializeRuntime(onUnityMain=false)\n(defer graphics::Apply to UIPanel.LateUpdate) -> ThreadDetach"]
    B -- "Unhookable" --> I["Poll il2cpp_get_corlib() != nullptr (60s cap)\nthen settle 1500ms -> safe fallback"]
```

---

### 2. `monster_probe.cpp` Generalization — Design Critique & Plan

**Critique of PR-1 design:**
- Hardcoding `kBoss = 301803` and `kYui = 600201` (plus 6 fixed skill IDs in `ObserveReturn`) caused QA on any save without immediate access to Sagittarius or Yui Shadow (e.g., Kokkoro (Princess)'s Shadow in Tower of Luna) to produce zero `[Monster]` detail traces.
- `ObserveReturn()` omitted `enemy_comment_override` col `1`, even though encounter overrides are an explicit Phase 4C target.
- Simply dropping the ID filter in `ObserveReturn()` while keeping `kDbLimit = 32` would exhaust the DB log budget on unrelated boot/menu `skill_data[46]` queries before the player even opens Monster Detail.

**Proposed generalized design (zero new hooks, zero default overhead):**
- Keep the existing triple opt-in gate in `entry.cpp`: `log_level=debug` + regular file `<modDir>/monster_detail.trace` + JP 330 Build ID `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`.
- **Optional filter syntax inside `monster_detail.trace` (backward-compatible with empty file):**
  - **Empty file (default wildcard mode):** Captures **any** boss or shadow opened in `PartsDialogMonsterDetail`! Bounded by `kMaxOpensPerUnit = 2`, `kMaxTrackedUnits = 16` (max 32 opens total per run; logs `[Monster] budget truncated=1` once when capped).
  - **Non-empty file (optional targeted filter):** Lines with `#` comments ignored; supports `unit=<id>`, `enemy=<id>`, `skill=<id>`, or bare integer `<unit_id>` (e.g. `301803`, `600201`, `skill=1002002`) so QA can still isolate specific targets on demand.
- **Zero-spam DB correlation (`ObserveReturn` + `db_hook.cpp`):**
  - Extend `ObserveReturn()` to cover `unit_enemy_data[12]`, `enemy_comment_override[1]`, and `skill_data[46]`.
  - When explicit filter IDs are configured: log matching returns directly up to `kDbLimit = 64`.
  - In wildcard mode:
    1. Record every observed `unit_enemy_data[12]`, `enemy_comment_override[1]`, and `skill_data[46]` return into a fixed-size, lock-guarded **256-entry ring buffer** (`Sample{hash, len, breaks}`, table kind, id, col, outcome — ~8 KB, zero heap alloc, zero raw text stored).
    2. While `building > 0` (active `createDetailStringList` / `createShadowSkillDescription` call on UI thread), log matching DB returns immediately (capped at `kScopedDbLimit = 64`).
    3. When `Initialize(list, enemy, unit, tags)` fires for an opened boss/shadow, flush matching ring-buffer records for `unit_enemy_data[unit][12]`, `enemy_comment_override[enemy][1]`, and any `skill_data[46]` whose fingerprint hash matches a captured block or was observed during `building` (deduplicated per open), so even **warm-loaded** pre-dialog DB reads are attributed cleanly without boot spam!

---

### 3. UI `{0}` Placeholder & Story Literal `\"` Defects — Root Causes & Fixes

#### 3A. UI `{0}` Placeholder Rendering Defect
Code audit uncovered **four concrete defects** across runtime and compiler:

1. **`ui_hook.cpp:EvaluateLabelText()` overwrites already-formatted text with raw `{0}` `ConstText` templates:**
   - Line 551 runs `else if (constTextId != 0 && store.TranslateConstText(constTextId, targetText))` without checking either `hasJp` or whether `targetText` introduces format placeholders (`{0}`, `{1}`, `{0:F2}`, `%d`, `%s`) absent from `currentStr`.
   - Whenever a `CustomUILabel` has a format-template `curTextId` (from prefab serialization or cached on `TrackedLabelInfo`) and displays an already-formatted value (`"Lv.50"`, `"Stage 3"`, `"あと3日"`, `"3/5"`) that does not hit `t_lastConstText` pointer identity or `provenanceSet_`, `EvaluateLabelText` overwrites the rendered value with literal `"Lv.{0}"` / `"Stage {0}"`!
2. **`ui_hook.cpp:Hook_ConstText_Format()` poisons `TrackedLabelInfo.constTextId`:**
   - `t_lastConstText = {result, "", success ? textId : 0, success}` causes `EvaluateLabelText` to copy that format-template `textId` onto `info.constTextId`. Any subsequent update/re-evaluation of that label then falls back to `TranslateConstText(info.constTextId)` and renders literal `{0}`.
3. **`ui_hook.cpp:Hook_CustomUILabel_SetText(str, args)` drops provenance on formatted output:**
   - When `args != nullptr`, `o_CustomUILabel_SetText` allocates a new formatted `Il2CppString*` and calls `set_text(formatted)`. Without tracking a `thread_local` formatted-set scope, `EvaluateLabelText` treats the formatted string as unverified and can clobber it with `curTextId` (and also loses translated font/layout styling).
4. **`compiler/eris_compiler/builders/stories.py` omits placeholder checks when emitting `story.json`:**
   - `story.json` (`home_guild_map` + `story_event_map`) is queried by `ui_hook.cpp`'s `TranslateStoryFallback` on Home Screen / GuildHouse / UI.
   - `parse_translation_corpus` converts `{playername}` -> `{0}`, and `build_stories()` copies `home_guild_map`/`story_event_map` into `story.json` without checking whether `v` introduces `{0}` absent from `k` (verified live in `PriconneRe-TL`: `Home Screen/Nephi_HS.txt:3` maps a JP string with no `{playername}` to `"Is Monet being rude? If it’s to {0}, ..."`).
   - **Important nuance:** In `PriconneRe-TL`, ~690 story lines legitimately translate `{playername}くん` -> `"Knight-kun"` (dropping `{0}` in EN, which is harmless in C# `String.Format`). Therefore `story.json` must use an **asymmetric guard** (`has_introduced_placeholders(k, v)`): reject entries where `v` introduces a placeholder not in `k`, while allowing `v` to omit `{0}` when `k` had `{0}`.

#### 3B. Literal `\"` Escaping Defect in Story Text
Verified directly in QA screenshots (`tutorial-story21.png`: `we will fight for you as \"characters.\"`, `tutorial-story22.png`: `give the \"OK\" sign`) and audited across all `2,367` `storydata_*.unity3d` bundles in `PriconneRe-TL`:
- **912 out of 2,367** story bundles contain **3,400** literal `\"` command arguments (`cmd 6 PRINT`: 3,239; `cmd 1 OUTLINE`: 89; `cmd 11 CHOICE`: 71; `cmd 32`: 1), plus `Text/Story/Character/WakanaOG/WakanaOG.txt:9`.
- The only 2 `\\` occurrences across all 2,367 bundles (`storydata_1031004.unity3d`: `\\ I AM A CYBORG.`) are intentional stylized dialogue — so we must **ONLY** unescape `\"` -> `"` and **NEVER** collapse `\\` -> `\`.
- **Must fix ALL 3 story delivery paths:**
  1. **`runtime/src/core/text_utils.cpp` (`FixLiteralEscapes`):** Unescape `\"` -> `"` (fixes Lean/JSON timelines and existing installed packs immediately).
  2. **`runtime/src/hooks/story_hook.cpp` (`Ready()` on `bundle::Source::Replacement`):** When Full Stories binary swap selects a passthrough `.unity3d` bundle, `Ready()` currently returns early (`selected script, no writes`) — leaving `\"` untouched in all 912 swapped bundles! Add a fast, zero-allocation UTF-16 scan over `PRINT`/`CHOICE`/`TITLE`/`OUTLINE` string args that stages GC-barrier-protected edits **only** for slots containing `\"` (0 writes when none exist; avoids risky UnityPy re-serialization of 2,367 UnityFS bundles and works immediately on the already-published `2026.12.29+2622d35` Full Stories pack!).
  3. **`compiler/eris_compiler/story_binary.py` & `guards.py`:** Unescape `\"` -> `"` in `decode_story_blocks()` so newly compiled `stories/**/*.json` timelines emit clean `"`.

---

## User Review Required

> [!IMPORTANT]
> **PR Structure Recommendation (1 PR vs Split PRs):**
> I recommend keeping all 3 fixes in **one clean PR (`fix/phase4c-boot-probe-and-text`) with 3 atomic commits** (Commit 1: boot SIGSEGV, Commit 2: `monster_probe` generalization, Commit 3: UI `{0}` + story `\"`). Because the SIGSEGV root cause is already proven offline, there is no need for a separate diagnostic PR; bundling into one PR avoids double `Patcher CI` / double MuMu repatch / double Nightly version bumps while keeping diffs completely orthogonal. If you prefer shipping the P0 boot fix to Nightly independently before Pack CI rebuilds, we can split Commit 1 out cleanly.

> [!WARNING]
> **Pack CI / `Patcher CI` Workflow Note:**
> - `runtime/**` changes on PRs do not automatically trigger `.github/workflows/patcher-ci.yml` (only `main` pushes do), so pre-merge MuMu testing requires one manual `Patcher CI` dispatch on the PR branch SHA (or verifying CI on PR, merging, and QA-ing the automatic `main` Nightly build).
> - Because the runtime fixes (`FixLiteralEscapes`, `story_hook.cpp` `Replacement` sanitizer, `ui_hook.cpp` placeholder guard) fix **existing installed packs immediately**, users benefit on runtime update even before the next `Pack CI` run publishes cleaned JSON timelines.

---

## Open Questions

> [!NOTE]
> 1. **Specific UI screen for `{0}`:** While we identified 4 concrete runtime/compiler `{0}` bugs (`ui_hook.cpp` `curTextId` overwrite, `ConstText.Format` ID caching, `CustomUILabel.SetText` provenance gap, and `story.json` `{playername}` leaks), do you recall the exact UI screen/dialog where `{0}` was observed during QA? Knowing the specific screen will let us add a targeted regression case and confirm it isn't a separate MasterDB-side unformatted string (e.g., Sagittarius `【スキル{0}】`, which is deferred to Phase 4C heading repair).
> 2. **Monster probe Build ID gate:** Should `monster_detail.trace` remain gated on JP 330 Build ID `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703` in `entry.cpp` (recommended for safety against future JP 331+ signature drift), or do you want a relaxed gate relying solely on typed IL2CPP signatures + `FunctionSpan >= 16`?
> 3. **PR grouping:** Confirm whether you want **1 single PR** (3 atomic commits, recommended) or **2 separate PRs** (Boot SIGSEGV first, then Probe + Text).

---

## Proposed Changes

### Component 1: Startup / IL2CPP Fallback Safety (Fixes First-Boot `SIGSEGV`)

#### [NEW] `runtime/src/core/boot_policy.h`
Pure, platform-neutral startup fallback state machine (header-only, ~40 lines) testable on Host CTest (`ASan/UBSan`):
- Tracks `hookInstalled`, `initEntered`, `initialized`, `corlibReady`, and settling duration.
- Enforces invariants:
  - Never triggers fallback while `initEntered == true` or `initialized == true`.
  - Never triggers fallback while `corlibReady == false` (prevents calling `il2cpp_domain_get()` before `il2cpp_init()` initializes `il2cpp_defaults`).
  - Requires a settling window (e.g., `1500 ms` of sustained `corlibReady == true && !initEntered`) before permitting late-attach fallback.
  - Never fires a blind fallback if `il2cpp_get_corlib` is unavailable and `Hook_il2cpp_init` is installed.

#### [MODIFY] `runtime/src/il2cpp/il2cpp_api.h` & `runtime/src/il2cpp/il2cpp_api.cpp`
- Add optional symbol declarations & resolution (`required = false`):
  - `const Il2CppImage* (*il2cpp_get_corlib)()`
  - `void (*il2cpp_thread_detach)(Il2CppThread* thread)`
- Add `Il2CppThread* AttachCurrentThread()` (returning the handle so a background worker thread can cleanly detach via `DetachCurrentThread(Il2CppThread*)` before exiting).

#### [MODIFY] `runtime/src/hooks/graphics_hook.h` & `runtime/src/hooks/graphics_hook.cpp`
- Change `bool Install(bool applyImmediately = true);` so when fallback runs off `UnityMain`, `graphics::Install(false)` skips calling `Application::set_targetFrameRate` from the background thread and sets an atomic `g_pendingInitialApply = true` flag.
- In `MaintainMenuFps()` (invoked on `UnityMain` via `UIPanel.LateUpdate`), consume `g_pendingInitialApply.exchange(false)` and call `Apply()` on the first rendered frame (even when `fps_unlock == false`, ensuring consistent initial state on UnityMain).

#### [MODIFY] `runtime/src/platform/android/entry.cpp`
- Add `std::atomic<bool> g_il2cppInitEntered{false};`.
- In `Hook_il2cpp_init` (and optionally `Hook_il2cpp_init_utf16` if exported with safe span):
  ```cpp
  void* Hook_il2cpp_init(const char* domainName) {
      g_il2cppInitEntered.store(true, std::memory_order_release);
      eris::log::Info("[Boot] Hook_il2cpp_init(%s)", domainName ? domainName : "(null)");
      void* domain = o_il2cpp_init ? o_il2cpp_init(domainName) : nullptr;
      InitializeRuntime(/*onUnityMain=*/true);
      return domain;
  }
  ```
- In `InitializeRuntime(bool onUnityMain)`:
  - When `!onUnityMain`, attach current thread via `il2cpp_thread_attach` **before** `metadata::ResolveAll()` and detach via `il2cpp_thread_detach` in an RAII guard on return.
  - Pass `onUnityMain` to `eris::hooks::graphics::Install(onUnityMain)`.
- In `WaitWorkerLoop()`:
  - Replace the blind `usleep(5000 * 1000)` fallback with a `BootFallbackPolicy` poll loop (`250 ms` ticks, `60 s` cap) querying `il2cpp_get_corlib` (resolved via `platform::FindSymbol(handle, "il2cpp_get_corlib")`):
    - If `g_il2cppInitEntered` or `g_hooksInitialized` becomes true -> return immediately (`Hook_il2cpp_init` owns init).
    - While `il2cpp_get_corlib() == nullptr` -> log once at 5s (`[Boot] il2cpp_init not yet invoked at 5s; continuing to wait for hook.`) and keep waiting without crashing!
    - Only if `il2cpp_get_corlib() != nullptr` while `!g_il2cppInitEntered` for the 1500 ms settling window -> log `[Boot] Detected already-initialized IL2CPP VM (late attach); running safe fallback init.` and run `InitializeRuntime(/*onUnityMain=*/false)`.

---

### Component 2: Generalized Opt-In `monster_probe`

#### [MODIFY] `runtime/src/hooks/monster_probe.h` & `runtime/src/hooks/monster_probe.cpp`
- Remove hardcoded `kBoss = 301803`, `kYui = 600201`, `bossOpens`, `yuiOpens`, and the hardcoded 6-skill ID predicate in `ObserveReturn`.
- Add pure, host-testable filter & budget helpers (exposed in `monster_probe.h` namespace):
  - `struct ProbeFilter`:
    - `bool wildcard = true;` (default when `monster_detail.trace` is empty)
    - Fixed-capacity arrays (`std::array<int32_t, 32>`) for optional `units`, `enemies`, `skills` parsed from `monster_detail.trace` (`#` comments, `unit=<id>`, `enemy=<id>`, `skill=<id>`, or bare `<id>` -> `unit`).
    - `ParseFilterText(std::string_view text)` pure function.
  - `struct OpenBudget`:
    - Tracks up to `kMaxTrackedUnits = 16` distinct unit IDs, `kMaxOpensPerUnit = 2` opens per unit, `kMaxTotalOpens = 32` opens total.
    - `TryAcquireOpen(int32_t unitId, int& outOpenNumber, bool& outNewlyTruncated)` pure function.
- Update `InstallProbe(std::string_view traceFileContent = {})`:
  - Parse optional filter text and log mode (`wildcard` vs `filtered units=N enemies=M skills=K`).
- Update `ObserveReturn(table, id, column, value, outcome)`:
  - Accept `("unit_enemy_data", col 12)`, `("enemy_comment_override", col 1)`, and `("skill_data", col 46)`.
  - In filtered mode: log matches against configured IDs (capped at `kDbLimit = 64`).
  - In wildcard mode:
    - Always append `{tableKind, id, column, outcome, Describe(value), seq}` into a mutex-protected 256-entry ring buffer (no raw text, no heap alloc).
    - If `uiThread && building > 0`, also log immediately (capped at `kScopedDbLimit = 64`).
- Update `Initialize(...)`:
  - Check `filter.AllowsDialog(unit, enemy)` and `budget.TryAcquireOpen(unit, open, newlyTruncated)`.
  - After matching blocks in `Initialize()`, emit correlated ring-buffer DB entries for `unit_enemy_data[unit][12]`, `enemy_comment_override[enemy][1]`, and any `skill_data[46]` matching a captured block hash or captured `shadowUnit` prefix (deduplicated per open, bounded by `trace.emit()`).

#### [MODIFY] `runtime/src/platform/android/entry.cpp`
- Read up to 4 KB from `<modDir>/monster_detail.trace` when the file exists and pass its contents to `eris::hooks::monster::InstallProbe(traceText)`.

---

### Component 3: UI `{0}` Placeholder & Story Literal `\"` Fixes

#### [MODIFY] `runtime/src/core/text_utils.h` & `runtime/src/core/text_utils.cpp`
1. In `FixLiteralEscapes(std::string_view input)`:
   - Add `if (next == '"') { out.push_back('"'); ++i; continue; }` (explicitly leaving `\\` untouched so stylized dialogue like `\\ I AM A CYBORG.` is preserved).
2. Add `std::string UnescapeLiteralQuotes(std::string_view input)` (targeted `\"` -> `"` helper for swapped binary story commands without altering `\n`/`\r`/`\t` or `{playername}`).
3. Add pure placeholder inspection helpers (zero `<regex>` dependency, fast linear scan):
   - `bool HasIntroducedPlaceholder(std::string_view src, std::string_view dst)` — extracts C# `{0}`, `{1:F2}`, `{name}` tokens and printf `%d`/`%s`/`%.2f` specifiers; returns `true` if `dst` contains any placeholder token not present in `src`.
   - `bool HasBalancedFormatBraces(std::string_view text)` — validates `{{`/`}}` escapes and matching `{...}` before passing any template to `String.Format`.

#### [MODIFY] `runtime/src/hooks/ui_hook.cpp`
1. Add `bool isFormatted = false;` to `LastConstTextEval`:
   - `Hook_ConstText_Name`: sets `isFormatted = false`.
   - `Hook_ConstText_Format`: sets `isFormatted = true`.
   - In `EvaluateLabelText`: when `matchedLastConstText && t_lastConstText.isFormatted`, mark `info.hasCustomTextId = true` and `provenByConstText = true`, but **do NOT assign `info.constTextId = t_lastConstText.textId`**.
2. Guard all translation outputs in `EvaluateLabelText()` and `Hook_UIText_set_text()`:
   - Require `hasJp` before falling back to `constTextId != 0 && store.TranslateConstText(constTextId, targetText)` (all compiled `const_text.json` sources contain Japanese; prevents clobbering already-formatted English/numeric labels like `"Lv.50"` or `"3/5"`).
   - Reject ANY `targetText` across `TranslateUIPath`, `TranslateConstText`, and `TranslateStoryFallback` if `text::HasIntroducedPlaceholder(currentStr, targetText)` is `true` — guaranteeing no `UILabel`, `CustomUILabel`, or `UnityEngine.UI.Text` can ever receive an unformatted `{0}`/`{1}` placeholder that wasn't already in `currentStr`.
   - When `currentStr` misses lookup and `isFromSetText` is true on a label whose `constTextId` was cached from an earlier `ConstText.Name` (not from live `ReadCustomLabelTextId`), clear stale `info.constTextId` if `currentStr != info.lastAppliedText`.
3. Track provenance in `Hook_CustomUILabel_SetText(self, str, args, method)`:
   - When `self && args && str`: detect if `str` is already translated (`store.WasTranslatedOutput` or `t_lastConstText` match) and maintain a `thread_local` RAII scope (`t_formattedSetTextTarget = self`, `t_formattedSetTextTranslated = true`).
   - Inside `EvaluateLabelText`, if `isFromSetText && self == t_formattedSetTextTarget && t_formattedSetTextTranslated`, record `currentStr` via `store.RecordTranslatedOutput(currentStr)` and apply translated styling directly without re-running `constTextId` lookup!
   - If `str` is untranslated JP containing a placeholder and matches `TranslateUIPath` or `constTextId` with exact placeholder parity AND `HasBalancedFormatBraces(candidate)`, substitute `str` with `candidate` before calling `o_CustomUILabel_SetText` so Unity formats the translated template cleanly.

#### [MODIFY] `runtime/src/hooks/story_hook.cpp`
- Add `SanitizeReplacementQuotes(void* array, int count)` for `source == bundle::Source::Replacement` when `cfg.enable_story_translation` is enabled:
  - Scans `PRINT` (cmd 6, args 0..1), `CHOICE` (cmd 11, arg 0), `TITLE` (cmd 0/40, arg 0), and `OUTLINE` (cmd 1, arg 0) `Il2CppString*` slots with a fast UTF-16 check (`chars[k] == u'\\' && chars[k+1] == u'"'`).
  - If 0 slots contain `\"`: returns immediately with 0 allocations / 0 writes (logs `selected script, no writes` unchanged).
  - If >= 1 slots contain `\"`: stages `UnescapeLiteralQuotes()` edits into `current.edits`, pins originals/arrays/replacements, writes via `Generation::Store()` (and re-applies to copied `StoryCommandPrint.args` via existing `PreparePrint()` / `Choice()`), restores on `Clear()`, and logs `selected script, sanitized %zu quote escapes`.

#### [MODIFY] `compiler/eris_compiler/guards.py`, `compiler/eris_compiler/story_binary.py`, `compiler/eris_compiler/builders/stories.py`
- **`guards.py`:**
  - Add `unescape_story_quotes(text: str) -> str` (`text.replace(r'\"', '"')`, preserving `\\`).
  - Add `has_introduced_placeholders(src_text: str, dst_text: str) -> bool` (returns `True` if `dst_cs - src_cs` is non-empty or `dst_pf` introduces specifiers absent from `src_pf`).
- **`story_binary.py`:**
  - Apply `unescape_story_quotes(...)` inside `decode_story_blocks()` for `title`, `cur_speaker`, `cur_text`, and `cur_choices`.
- **`builders/stories.py`:**
  - Apply `unescape_story_quotes(...)` in `_align_with_dumped_jp` / `_match_dumped_timeline` for consistency.
  - Guard `story_dict` (`story.json`) population from both `corpus.home_guild_map` and `corpus.story_event_map` with `not has_introduced_placeholders(k, v)` so entries like `Home Screen/Nephi_HS.txt:3` cannot leak literal `{0}` into UI fallback while preserving ~690 valid `{playername}くん` -> `"Knight-kun"` story translations.

---

## Verification Plan

### Automated Tests

1. **Compiler pytest suite (`compiler/`):**
   ```powershell
   python -m pytest -p no:cacheprovider -ra
   ```
   New unit tests to add in `compiler/tests/test_story_and_textures.py` and `compiler/tests/test_xunity_ui_and_credits.py`:
   - `decode_story_blocks` unescapes `\"characters.\"` -> `"characters."` and `\"OK\"` -> `"OK"` in `PRINT`, `TITLE`, and `CHOICE` while preserving `\\ I AM A CYBORG.`.
   - `build_stories` rejects `story.json` entries introducing `{0}` (from `{playername}`) when the JP source has no placeholder (e.g., `Home Screen/Nephi_HS.txt` pattern), while retaining valid `{playername}` -> `"Knight-kun"` entries and balanced `{playername}` -> `{playername}` entries.
2. **Host C++17 CTest suite (`Runtime CI` `ubuntu-latest` ASan/UBSan + local verification if toolchain present):**
   ```bash
   cmake -S runtime -B runtime/build -DERIS_BUILD_TESTS=ON -DCMAKE_CXX_FLAGS="-fsanitize=address,undefined -fno-omit-frame-pointer"
   cmake --build runtime/build --parallel
   ctest --test-dir runtime/build --output-on-failure
   ```
   New host unit tests:
   - `test_boot_policy` (or inside `test_config_and_manifest.cpp`): cold first boot >5s (`corlib == nullptr` -> no fallback), slow `o_il2cpp_init` (`initEntered == true` -> disarms fallback), genuine late-attach (`corlib != nullptr && !initEntered` -> settles 1500ms then runs once), missing `il2cpp_get_corlib` with hook installed -> never fires blind fallback.
   - `test_monster_probe` (or inside `test_story_modules.cpp`): empty filter -> wildcard mode; `unit=`/`enemy=`/`skill=`/bare IDs/comments parsing; per-unit cap (2) and total cap (16 units / 32 opens); ring-buffer correlation matching `unit_enemy_data[12]`, `enemy_comment_override[1]`, and `skill_data[46]`.
   - `test_utf_and_text.cpp`: `FixLiteralEscapes` and `UnescapeLiteralQuotes` (`\"` -> `"`, preserves `\\`, handles `\n`/`\r`/`\t`); `HasIntroducedPlaceholder` (`"Stage 5"` vs `"Stage {0}"` -> true; `"残り{0}回"` vs `"Remaining {0}"` -> false; `"{0}くん"` vs `"Knight-kun"` -> false; `"あと3日"` vs `"Remaining: {0}"` -> true); `HasBalancedFormatBraces`.
3. **Android NDK r27c CI (`Runtime CI`) + `Patcher CI`:**
   - Verify `arm64-v8a` and `x86_64` `liberis.so` compile cleanly with zero warnings, 16 KB ELF alignment, and strict symbol export whitelist (`liberis.map`).
   - Run `git diff --check` across all modified files.

### Manual Verification (MuMu `#0 Eris_Test`, Android 15, Priconne JP v330)

1. **First-Boot Cold Launch After Repatch (SIGSEGV regression):**
   - Repatch Priconne JP v330 with the PR's `liberis.so` and launch cold immediately after Android package update.
   - Verify zero `SIGSEGV`, zero `[WARN] ... running fallback init` crash, clean `Hook_il2cpp_init(IL2CPP Root Domain)` (even if startup exceeds 5s), and boot to localized EN Title and Home on the **first** launch.
2. **Generalized Monster Probe:**
   - Create an empty `monster_detail.trace` alongside `config.json` with `log_level=debug` and launch cold.
   - Open **any** readily accessible Boss and **any** Shadow (e.g., Tower of Luna Kokkoro (Princess)'s Shadow, Main Quest/Event boss) — verify `[Monster] unit=<id> open=1 ...` blocks, correlated DB rows (`unit_enemy_data[12]` / `enemy_comment_override[1]` / `skill_data[46]`), plate metrics, and `A=1 U25BA=...` font coverage appear in `eris.log` without hardcoding `301803`/`600201`.
   - Repeat with `monster_detail.trace` removed -> verify zero `[Monster]` hooks/logs.
3. **Story `\"` & UI `{0}` Verification:**
   - Replay a story with known `\"` escapes (e.g., Tutorial Story 21/22 or `storydata_1001003` / `storydata_2000007`) in **both** Lean JSON mode and Full Stories binary swap mode -> verify clean `"` with zero literal `\"`.
   - Navigate Home Screen, Character/Equipment/Quest/Stage dialogs containing formatted `ConstText` numbers (`Lv.`, `Stage`, `Remaining`, etc.) -> verify zero literal `{0}` regressions and proper EN font/styling preservation.
