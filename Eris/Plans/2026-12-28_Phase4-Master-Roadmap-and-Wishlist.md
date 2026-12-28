# Project Eris — Phase 4 Master Roadmap, Wishlist & Cross-Platform Direction

- **Date:** 2026-12-28
- **Status:** Active Roadmap & Handoff Anchor (self-contained for any AI collaborator)
- **Target Repo Baseline:** `ImaterialC/Eris` (`main` @ `53433f508a29478b8635e51a9522b0ac50b341d6`)
- **Prior Handover:** `ImaterialC/A@8b743313` (`Eris/Handovers/2026-12-28_Phase4-Testing-Ready_Handover.md`)
- **Owner / Maintainer:** ImaterialC (Cornelia)
- **Target Rebrand (Android):** **Eris: Priconne Re:TL Localify Android** (`applicationId` remains `dev.imaterial.cornelia.eris` to preserve signing/upgrade continuity)

---

## 1. Empirical Phase 4 Baseline (MuMu Android 15, Priconne JP `12.10.0`)

Verified from live MuMu Android 15 run (`eris.log` + in-game screenshots, `2026-12-28`):

### Confirmed Working
- 1-tap on-device Senbei unpack (`libsenbei_jni.so`), `ErisApplication` -> `liberis.so` cold-boot, `libsigner.so` / server check bypass, non-root `Android/media/jp.co.cygames.princessconnectredive/Eris/` storage.
- `46` Dobby hooks installed (`27/28` `Il2CppApi` symbols, `53/55` metadata fields).
- Pack load: `176,170` MasterDB entries (`1,744` table hash mappings = `1,000` baseline + `744` Track A overlays), `70,408` UI path entries, `192,290` story dict entries, `2,363` indexed stories, `437` text settings, `3,817` bundle keys (`347` bundles).
- In-game visual confirmation: `AtlasTitle` EN swap works on Title Screen; static UI dialogs (`Download Settings`, `Cancel`, `OK`) translate.

### Confirmed Defects & Gaps Observed
1. **`storydata_*.unity3d` Asset Swap Not Active:**
   - `compiler/eris_compiler/builders/assets.py` defaults `passthrough_story_bundles = False`, so ~2,496 `storydata_<id>.unity3d` files are excluded from `bundles/`.
   - `runtime/src/hooks/bundle_hook.cpp` hooks only 1 of 4 `Cute.AssetManager` cache-path overloads, lacks `isSaveForDl` / `isNameOnly` & `DeleteFile` protection, lacks `AssetNameToCryptAtRelease`, and `AssetBundle.LoadFromFileAsync_Internal` resolved to `0x0` (skipped).
2. **JSON Story Timeline Path Degraded:**
   - `StoryManager.storyScene` unresolved (`storyCmd_stride=0, valid=0`), so `2,363` indexed `stories/*.json` never load; story lines fall back partially to `story.json` (producing mixed EN/JP dialogue boxes).
3. **`const_text=0` & Dynamic UI Strings Untranslated:**
   - `Pack CI` does not yet pass `--fetch-const-text`, so `ConstText.Format` templates (`約12081MB...`) stay Japanese.
   - Non-`ConstText` dynamic strings (`高画質版（約1748MB）`, `ダウンロード中 10.35%`) need curated runtime regex support (`r:`/`sr:`).
4. **Custom Font Bundles Return Null on Android:**
   - `AssetBundle.LoadFromFile` returned `null` for `font_base.unity3d` and `font_nunitoextrabold.unity3d` (likely built for `StandaloneWindows64` rather than Android `TargetPlatform = 13`).
   - `Runtime Unity version: '(unknown)'` because `Application::get_unityVersion()` is queried too early during `il2cpp_init`.
5. **Additional Hook Gaps:**
   - `CustomUILabel.mDynamicFont` unresolved; `CriMana.Player.SetFile` skipped (`0x0`); `Material.SetTexture(string/int)` & `_AlphaTex` not yet hooked in `texture_hook.cpp`.
   - `Recommendation` label overlaps on `Download Settings` dialog.

---

## 2. Owner Wishlist & Architectural Decisions

### W1. First-Class `storydata_*.unity3d` Asset Swap
- Primary priority for asset swap: allow clean replacement of `storydata_*.unity3d` bundles (which carry `Elements.LipSyncRecord` and native command timing alongside translated story data).
- Compiler side: normalize `TargetPlatform` offline where needed (4 modern `storydata_1419001..1419004` + `lipsyncothers_*` are `StandaloneWindows64 = 19` while 2,492 legacy story bundles are already `Android = 13`), and evaluate optional tiering/config so `core.zip` stays lean during testing.
- Runtime side: hook all active `Cute.AssetManager` cache-path builders with `!isSaveForDl && !isNameOnly` guards, protect `DeleteFile`, hook `AssetNameToCryptAtRelease`, and fix async `AssetBundle.LoadFromFileAsync*` (`crc = 0`).

### W2. Isolated Built-in Modular Architecture (`runtime/src/modules/`)
- Do **not** blindly port monolithic `PriconneTLFixup.dll`, and avoid Android SELinux-blocked external `.so` loading from shared storage.
- Instead, structure optional runtime features as small, isolated **built-in C++ modules** under `runtime/src/modules/` with a uniform interface (`id`, `Install()`, `ApplyConfig()`), independent `config.json` blocks under `"modules": { ... }`, and safe per-module graceful degradation if a future game update breaks an IL2CPP symbol:
  1. **`mod_bundle_swap`** — `storydata` / `lipsyncothers` / `movie` sync+async redirection + `DeleteFile` guard.
  2. **`mod_story_instant_auto`** — **Remove VN typewriter effect (instant show-all)** because Japanese character-paced typing is mismatched with translated EN/ID text; **fix Auto Story Mode** to prevent freezes and 0 ms skips via configurable per-module timing (`instant_text_reveal`, `auto_base_wait_ms`, `auto_ms_per_char`, `auto_min_wait_ms`, `auto_max_wait_ms`, `auto_post_voice_pad_ms`, voice-aware max wait). Use visible character count (tag-stripped), not language-specific syllable heuristics, for multi-language accuracy.
  3. **`mod_unit_search_alias`** — EN/alias character search (`UnitSort.MatchSearchFilter` + `Other/unit_names.txt`).
  4. **`mod_battle_skill_bubble`** — Battle skill-name bubble width expansion (`LifeGaugeController.IndicateSkillName`).
  5. **`mod_skill_boss_layout`** — Overflow/scroll fixes for skill & boss detail dialogs (`PartsDialogUnitSkillDetail` / `PartsMonsterDetailTextPlate`), preferring MasterDB 1:1 translation over legacy `_detailTextList` concatenation hacks.
  6. **`mod_ui_regex`** — Curated linear-time regex matcher (`ui_regex.json`, RE2 or safe non-backtracking engine + literal pre-filter + LRU cache), invoked only after `ConstText` and exact lookup miss on JP text.

### W3. Rebrand & Gakumas-Localify-Inspired Android UI Overhaul (`patcher/app/`)
- **App Name:** `Eris: Priconne Re:TL Localify Android`
- **Visual Theme:** **Purple dominant** (Eris astral violet/magenta palette) with **Dark Mode as default** (optional Light Mode switch).
- **Design Assets Already Committed in `ImaterialC/Eris` (`main` @ `53433f50`):**
  - App icon source: `fav_push_notif_129001.png`
  - Opening splash artwork: `Potrait.png` (note exact filename spelling at repo root)
  - Additional Eris artwork: `still_unit_129031.png`, `still_unit_129031.psd`, `thumb_chara_story_top_129031.png`
  - UI inspiration reference (`chinosk6/gakuen-imas-localify` `v3.5.0`, 5 screenshots at repo root):
    - `Screenshot_2026-12-28-16-04-03-296_io.github.chinosk.gakumas.localify.webp` (About / Warning / GitHub / Project Contribution)
    - `Screenshot_2026-12-28-16-04-05-381_io.github.chinosk.gakumas.localify.webp` (Contributors avatars)
    - `Screenshot_2026-12-28-16-04-12-414_io.github.chinosk.gakumas.localify.webp` (Home: Basic Settings, Resource Settings + API Check, Graphic Settings, Launch FAB `>`)
    - `Screenshot_2026-12-28-16-04-17-930_io.github.chinosk.gakumas.localify.webp` (Advanced: Debug Settings, MasterDB toggle, Clear/Export/Dump toggles, collapsible cards)
    - `Screenshot_2026-12-28-15-51-32-990_io.github.chinosk.gakumas.localify.webp` (Translation Update confirmation modal)
  - *Housekeeping note:* Move these root-level design/reference images into a tidy `docs/design/` (and processed Android drawables/mipmaps inside `patcher/app/src/main/res/`) during the UI overhaul PR so the repository root stays clean.
- **Required UI Features:**
  - Opening splash screen using `Potrait.png` + purple dark aesthetic.
  - Prominent **About / Home landing** featuring WARNING/disclaimer, GitHub repository button, **Sponsor button for ImaterialC (Cornelia)**, Project Contribution credits, and Contributors section (code + translation repo).
  - Clean version header (App version, installed Pack/Assets version, Texture version) and **Translation Update modal** (`old -> new` diff summary, Cancel / OK).
  - Gradient-header collapsible cards in purple dark theme: **Basic Settings**, **Resource / Pack Settings**, **Module Settings** (per-module toggles & `story_instant_auto` ms sliders writing `config.json`), **Graphic Settings** (FPS cap), **Advanced / Debug Settings** (MasterDB toggle, clear data, dump missing strings/textures, `eris.log` viewer), **Patcher Studio** (preserving all Phase 3B 1-tap Senbei / Shizuku / Session / XAPK / Keystore / Storage capabilities), and a persistent **Launch Game FAB (`>`)**.

### W4. Cross-Platform Vision (Android + Windows + iOS Compatibility)
- **Strategic Goal:** Keep one unified **Project Eris** architecture (shared C++17 `eris_core` + Schema v1 translation packs + shared `config.json` module schema) compatible across **Android**, **Windows (DMM/PC)**, and **iOS** — eliminating cross-project fragmentation and eventually **retiring 3rd-party Windows stacks (`BepInEx` + `XUnity.AutoTranslator`)**.
- **Clean Layering Boundary (enforce starting Phase 4A):**
  - `runtime/src/core/`, `runtime/src/data/`, `runtime/src/il2cpp/`, `runtime/src/hooks/`, `runtime/src/modules/` MUST stay **platform-neutral C++17** (zero direct JNI / Win32 / Obj-C calls inside shared hooks or modules).
  - Isolate OS-specific bootstrap, filesystem paths, hook backend, and UI/overlay glue inside `runtime/src/platform/{android,windows,ios}/`.
- **Platform Feasibility Notes (Honest Engineering Constraints):**
  - **Windows (Phase 5 — High Priority):** Native proxy DLL (`version.dll` / `dxgi.dll`) + Dobby/MinHook + identical `eris_core` hooks/modules + shared pack format (platform-neutral or per-platform font bundle / direct TTF). Cleanly replaces BepInEx + XUAT with zero .NET/Harmony overhead.
  - **iOS (Phase 6 — Longer Term):** Shares `eris_core`, `data/`, and IL2CPP metadata logic; requires an iOS `.dylib` loader/tweak adapter and careful hook-strategy planning for non-jailbroken iOS `W^X` / code-signing constraints (TrollStore / sideloaded IPA / GOT or static patching where inline RWX trampolines are restricted).

---

## 3. Execution Waves (Ordered for Immediate Impact)

| Wave | Focus | Key Deliverables |
| :--- | :--- | :--- |
| **Phase 4A (Next — Start Now)** | **Story Asset Swap + Modular Runtime Core + `story_instant_auto` + `const_text`** | 1. Inspect live `Apk/` `330` (`12.10.0`) IL2CPP signatures (read-only `/plan`).<br>2. Fix `bundle_hook` (all `Cute.AssetManager` overloads, `isSaveForDl`/`isNameOnly`/`DeleteFile` guards, `AssetNameToCryptAtRelease`, async `LoadFromFileAsync*` `crc=0`) + compiler `storydata` passthrough/platform normalization.<br>3. Fix `StoryManager.storyScene` / `storyCmd_stride` + deferred Unity version query.<br>4. Introduce `runtime/src/modules/` isolated module framework + `config.json` `"modules"` schema.<br>5. Implement `mod_story_instant_auto` (instant show-all + anti-freeze/anti-skip voice-aware `ms_per_char` Auto timer).<br>6. Enable `--fetch-const-text` in `Pack CI` + diagnose Android font bundle loading. |
| **Phase 4B** | **Android App Rebrand & Gakumas-Inspired Purple Dark UI (`patcher/app/`)** | Rename to `Eris: Priconne Re:TL Localify Android`, apply `fav_push_notif_129001.png` icon & `Potrait.png` splash, purple dark default theme, About/Contributors/Sponsor front section, collapsible section cards, Update modal, Module settings editor (`config.json` sync), Launch FAB, and tidy repo root assets. |
| **Phase 4C** | **Curated Runtime Regex + Remaining Isolated Fixup Modules + Texture Hooks** | `mod_ui_regex` (`ui_regex.json` linear-time + cache), `mod_unit_search_alias`, `mod_battle_skill_bubble`, `mod_skill_boss_layout`, `Material.SetTexture(string/int)` + `_AlphaTex` hooks, Android-native font solution, and physical ARM64 phone sign-off. |
| **Phase 5** | **Windows Native Runtime (`eris.dll` / proxy) — Retire BepInEx + XUAT** | `runtime/src/platform/windows/` adapter + Windows CI build sharing 100% of `runtime/src/{core,data,il2cpp,hooks,modules}` and Schema v1 packs. |
| **Phase 6** | **iOS Compatibility Exploration & Adapter** | `runtime/src/platform/ios/` adapter, `W^X`/hooking feasibility spike, and IPA/TrollStore packaging contract. |

---

## 4. Open Items to Confirm Before Phase 4B UI Implementation

1. **Sponsor URL:** Exact sponsor link(s) to wire to the Sponsor button on the About / landing screen (e.g., GitHub Sponsors, Ko-fi, Trakteer, Saweria, Patreon).
2. **Contributors List:** Exact names/roles/links to highlight under Project Contribution (e.g., ImaterialC / Cornelia, PriconneRe-TL translators, upstream inspirations/credits).
