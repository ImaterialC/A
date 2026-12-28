# Project Eris — Interconnected UX, Dependency Guardrails & Per-Category Reset Spec (Phase 4B+ / 4C)

- **Date:** 2026-12-29 (WIB)
- **Status:** Active UX Design Spec (Owner-requested after live MuMu `330` testing on PR #12–#15)
- **Target Repo Baseline:** `ImaterialC/Eris` `main` @ `2c6feb8e2f86c2d75f66286b6933cb65002bdd5e` (PR #15 merged, `Patcher CI` 6/6 PASS)
- **Related Roadmap:** `ImaterialC/A@2d41ed37` (`Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md`)

---

## 1. Problem Observed in Live Testing

Even with PR #15's Storage-Mode mismatch banner, independent toggles across `Home`, `Patcher`, and `Advanced` can still silently disagree with each other or with the installed pack/APK, causing confusing failures:

1. **Hidden cross-setting dependencies:**
   - Turning `Story bundle swap` ON in `Advanced -> Debug & runtime` silently does **nothing** if the installed pack is **Lean** (`0` files in `story_bundles/android/`), OR if `Story translation` (`Home`) or `Bundle redirection` (`Advanced`) is OFF.
   - Turning `Texture replacement` ON silently does nothing if the installed pack is `Core only` (`texturesEnabled == false`).
   - Turning `Allow legacy font bundles (risky)` ON can crash Unity 6 without clearly flagging its risky/active state on the main screen.
   - Turning `Story Instant & Auto` ON on a pre-4A-2 runtime has no live effect unless the user reads fine print.
2. **No safe per-category / per-module Reset to Default:**
   - Currently `Reset config.json` only appears when `config.json` is malformed, and it replaces the **entire** file.
   - Users tuning module sliders (`mod_story_instant_auto` timing ms) or experimenting with debug toggles need a 1-tap way to restore defaults for **that single category or plugin module** without wiping unrelated settings or unknown keys.
3. **Opaque pack payload & download progress:**
   - `Resources & translation packs` shows only `Installed · imaterialc-priconne-en 2026.12.28+89f94f1`, hiding whether the installed pack includes **Android Story Bundles (`Full` vs `Lean`)**, **Textures**, **Fonts**, or **ConstText**.
   - Pack download/extraction uses a single indeterminate progress line instead of Localify-style dual-bar progress (`W5`).

---

## 2. UX Design Principles (Mistake-Proof & Self-Explaining)

1. **Single Source of Live Truth (Status + Dependencies Evaluated Together):**
   - Compute a lightweight `SystemHealth` snapshot in `ErisAppViewModel` whenever `refresh()` or `edit()` completes, combining:
     - Installed APK inspection (`InstalledGame`: missing / stock / patched-AndroidMedia / patched-InternalProvider, signing key match)
     - Storage access (`hasStorage`, active `StorageMode`)
     - Installed pack capabilities (`PackCapabilities`: `coreVersion`, `hasStoryBundles` + count from `story_bundles/android/scripts.json`, `hasTextures`, `hasFonts`, `constTextCount`)
     - Active `config.json` values (`RuntimeConfigStore`)
     - Bundled vs runtime version capability (`ERIS_RUNTIME_VERSION`)
2. **Show Consequences Where the User Clicks (No Silent No-Ops):**
   - Every toggle that depends on another setting, pack tier, or runtime capability renders an **inline contextual dependency chip/note** *only when a conflict or unmet prerequisite exists* (keep the UI clean when everything is healthy!).
   - Where a conflict can be fixed safely in 1 tap (e.g., enabling a prerequisite flag, matching game storage, jumping to Pack import), provide an **inline 1-tap action pill** right next to the warning.
3. **Clear Visual Hierarchy of Risk:**
   - **Normal / Healthy:** Neutral/Astral Purple accents.
   - **Advisory / Inactive Prerequisite** (e.g., `Story bundle swap` ON with Lean pack, or `Texture replacement` ON with Core-only pack): Soft Amber/Secondary hint card with exact reason + action.
   - **Danger / Breaking Risk** (e.g., Storage mismatch, Key conflict, `Allow legacy font bundles` ON): Error-container warning badge visible without hunting through collapsed cards.

---

## 3. Concrete Interconnected Dependency Rules

| Control | Prerequisite(s) | Live UX Feedback When Unmet / Active | 1-Tap Recovery Action |
| :--- | :--- | :--- | :--- |
| **Setup Readiness Strip** *(top of Home when incomplete)* | Game patched + Storage matches + Access granted + Pack installed | Compact 4-step pill row (`Game` · `Storage` · `Pack` · `Launch`), auto-collapsing once all 4 are green. | Tapping any incomplete pill jumps directly to the matching tab/section (`Patcher`, `Advanced`, or `Resources`). |
| **Story bundle swap** (`enable_story_bundle_swap`) | `enable_story_translation == true` AND `enable_bundle_redirection == true` AND `pack.androidStoryBundles > 0` | • If parent flag OFF: *"Blocked: requires Story translation & Bundle redirection."*<br>• If Lean pack (`0` Android bundles): *"Pack is Lean (JSON-only). Story bundle swap needs a Full Story pack."*<br>• If active + Full pack: subtle green/purple chip *"Active · 2,367 Android story bundles"*. | `[Enable required]` (commits missing parent bools atomically) or `[Import Full Pack]`. |
| **Story translation** (`enable_story_translation`) | Master switch for story JSON + story bundle swap | When turned OFF, visually dims child story options (`Story bundle swap`) with subtitle *"Paused while Story translation is off."* | — |
| **Texture replacement** (`enable_texture_replacement`) | `installed.texturesEnabled == true` | When ON but pack is `Core only`: *"No texture tier installed — enable 'Include textures' and reinstall pack."* | `[Go to Packs]` |
| **Custom font** (`enable_custom_font`) & **Allow legacy font bundles** (`allow_legacy_font_bundles`) | `pack.fontCount > 0` (Android target-13) | • If `fontCount == 0` and legacy OFF: *"Current pack has 0 Android fonts (using game default font)."*<br>• If `allow_legacy_font_bundles == true`: persistent amber/red chip *"Risky: legacy font override enabled — disable if game crashes on startup."* | `[Disable risky mode]` |
| **Story Instant & Auto** (`mod_story_instant_auto`) | Runtime >= Phase 4A-2 + module `enabled == true` | • While `enabled == false`: child toggle (`Instant text reveal`) and 6 sliders remain visible/readable but dimmed (`enabled = false`) so users know the master switch controls them.<br>• On pre-4A-2 runtime: concise info badge *"Requires Phase 4A-2 runtime (saved now, active after runtime update)."* | — |
| **Pack Capability Pills** *(in `Resources & translation packs`)* | Read from installed `eris-pack.json` + `story_bundles/android/scripts.json` | Show compact chips under `Installed · <id> <version>`:<br>• `Core` · `Full Stories (2,367)` **or** `Lean Stories (JSON)` · `Textures` **or** `No Textures` · `ConstText (5,508)` | Instant clarity on why `storydata_2000005` uses JSON fallback vs binary bundle swap. |
| **Auto-Update Toggle** (`Check updates on app open`) | Selected GitHub repo has releases | Clarify subtitle: *"Checks GitHub Releases for the selected repo on launch (does not replace manually imported CI packs unless you confirm)."* | — |

---

## 4. Per-Category & Per-Plugin "Reset to Default" Specification

### Data Layer (`RuntimeConfigStore.kt` — Non-Destructive Partial Reset)
Add `RuntimeConfigStore.resetCategory(text: String?, keys: Collection<String>)` and `RuntimeConfigStore.resetModule(text: String?, moduleId: String)` (plus `isCategoryCustomized` / `isModuleCustomized`):
- Reads latest `config.json` via the exact existing atomic compare-and-swap (`expected = raw`) path.
- Restores **ONLY** the target category's keys (or the single target `modules.<moduleId>` object) back to `RuntimeConfigStore.defaults` / `storyDefaults`.
- **MUST preserve** all other categories, other modules under `"modules"`, and any unknown user/future keys untouched.
- Returns the previous snapshot (`previousJson`) so the ViewModel can offer an instant **1-tap Undo**!

### UI Placement & Interaction
- Inside each collapsible card (`Basic settings`, each individual plugin/module block inside `Story & runtime modules`, `Graphics`, `Debug & runtime`, and `Appearance & app`):
  - Show a compact **`Customized`** dot/label + **`Reset defaults`** text/icon button in the card footer (or module sub-header for plugins), **enabled only when at least one setting in that category/plugin differs from default**.
  - Clicking **`Reset defaults`** applies immediately (no disruptive confirmation modal for safe defaults) and shows a Snackbar:
    > `"Reset Story Instant & Auto to defaults."` **`[Undo]`**
  - Clicking **`Undo`** restores the exact prior category values atomically.
- **Per-Category Reset Scopes:**
  1. **Basic settings:** `enable_ui_translation`, `enable_master_translation`, `enable_story_translation`, `enable_texture_replacement`, `enable_custom_font`, `enable_text_settings`.
  2. **Plugin / Module (per-module granularity!):**
     - **`mod_story_instant_auto`:** `enabled = false`, `instant_text_reveal = true`, `auto_base_wait_ms = 450`, `auto_ms_per_char = 40`, `auto_min_wait_ms = 1000`, `auto_max_wait_ms = 12000`, `auto_post_voice_pad_ms = 300`, `auto_voice_timeout_ms = 60000`.
     - Future Phase 4C modules (`mod_ui_regex`, `mod_unit_search_alias`, `mod_battle_skill_bubble`, `mod_skill_boss_layout`) each get their own isolated `Reset` button inside their own module section.
  3. **Graphics:** `fps_unlock = true`, `target_fps = 60`.
  4. **Debug & runtime:** `enable_story_bundle_swap = false`, `enable_bundle_redirection = true`, `dump_missing_strings = false`, `allow_legacy_font_bundles = false`, `log_level = "info"`.
  5. **Appearance & app** *(Android SharedPreferences)*: `orientation = PORTRAIT`, `themeMode = DARK`, `useDynamicColor = false`, `showSplashIntro = true`, `startTab = HOME`.

---

## 5. Integration with W5 (Localify Dual-Bar Loading & Boot Toast)

- **Pack Install / Update Modal -> Dual-Bar Progress (`patcher/app/`):**
  - Top bar: Overall stage (`1/4 Downloading`, `2/4 Verifying SHA-256`, `3/4 Extracting core`, `4/4 Extracting textures`).
  - Bottom bar: Granular item/byte progress (`43/113 files` or `12.4 / 38.2 MB`) in Astral Purple (`#A855F7` -> `#C084FC`).
- **In-Game Boot Confirmation Toast (`patcher/game-bridge/`):**
  - Lightweight non-blocking dark pill on Priconne JP launch: Eris avatar + `liberis.so loaded.` (plus compact pack tag or error badge if `liberis.so` failed/storage unreadable).
- **Recommended Delivery Slot:** Implement Sections 2–4 (Interconnected UX + Per-Category/Plugin Reset + Pack Capability Chips) in a focused **Phase 4B-2 UX Hardening PR** (or alongside Phase 4A-2 once `mod_story_instant_auto` goes live), and W5 dual-bar + boot toast in Phase 4C (or early if prioritized by owner).
