# Misora Editor — `v1.6.1` Full Marathon Detailed Implementation Plan (Rev 3 — Live-Source + Screenshot Verified)

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Status:** DETAILED IMPLEMENTATION PLAN (Rev 3 — Verified against `main@34f65219` + Owner `v1.6.0` Light/Dark screenshots)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main@34f6521945f2398203b51a0d2f1e9a69b9cc3597` (`__version__ = "1.6.0"`, post-PR #81 `56a83618`, `ai-slices@3843fb90`, 46 registered CI suites)
- **Isolated Worktree & Branch:** `D:\Misora-Editor-v161` on branch `release/v161-marathon` branched off `origin/main` (`34f6521945f2398203b51a0d2f1e9a69b9cc3597`). Never mutate `D:\Misora-Editor` destructively.
- **Versioning (`DEC-31`):** Single 3-segment bump `1.6.0` -> `1.6.1` in Batch 1 (one consolidated release PR to `main`).

---

## 0. Critical Live-Source & Screenshot Audit Catches (Read Before Touching Code)

1. **Official `85 CHANGE_WINDOW` Mapping (`core/adv_commands.py:155`):**
   - Verified authoritative enum from `Assembly-CSharp.dll` (`53a366fd...`) locked in `core/adv_commands.py`:
     - **`1 = "Normal"`** (rounded cream/white box with thin gold border & corner ornaments)
     - **`2 = "Feeling"`** (wavy/scalloped cloud-like thought bubble with callout dots/tail)
     - **`3 = "Emphasis"`** (spiky/jagged shout burst bar with sharp angular tail)
   - All UI dropdowns, tooltips, `core/adv_edits.py` values, and `assets/preview_frames.py` renderers MUST obey `WINDOW_NAMES = {1: "Normal", 2: "Feeling", 3: "Emphasis"}`.
2. **Dark -> Daylight Theme-Switch Bug (Observed on `v1.6.0` Live Screenshots):**
   - Switching from **Dark Mode** back to **Daylight (`Misora Purple & White`)** currently leaves **4 concrete dark artifacts** on screen:
     1. **`Search Results` inactive left-dock tab (`btn_tab_search`)** stays pitch black with white text (`_apply_theme_and_fonts_live()` does not re-style both active and inactive dock tabs via `_switch_dock_tab` / explicit re-theme).
     2. **Lock Box button (`btn_lock_box` on Row 1 left)** stays pitch black (`tk.Button` without `_tag_role`; `refresh_pa01_theme_icons()` misses resetting `bg`/`activebackground` and fresh light-mode icon compositing).
     3. **Pin Speaker button (`btn_pin_speaker` on Row 2)** stays pitch black (`tk.Button` without `_tag_role`; `refresh_pa01_theme_icons()` swaps icon only without resetting `bg`/`fg`/`activebackground`).
     4. **Disabled `Next >` / `< Prev` arrow icon (`btn_next`, `btn_prev` in Row 1 nav capsule)** shows a dark gray/black square box around the chevron icon (stale dark-theme `PhotoImage` / `disabledforeground` / background bleed on disabled state).
   - **Inverse Light -> Dark Glare Artifacts (Observed on `v1.6.0` Dark Screenshot):**
     1. **Main Menu Bar (`File  Edit  View  Tools  Options  Help`)** remains bright white because Win32 native `tk.Menu` menubars ignore Tk background colors.
     2. **`XUAT Cache` `No match` pill (`ui/xuat_cache.py`)** renders as a bright white `#F1F5F9` rectangle in Dark Mode.
     3. **Over-saturated bright lavender/neon purple accents** on `Opened Files`, `MTL`, `Dialogue`, `Refresh All`, `Raw Commands`, `←` Apply buttons, and `Inject / Export...` clash harshly against the dark background.
     4. **Bright blue `ADV unlocked` button** & wasted full-width ADV strip above the ruler.
3. **Pure Pillow Preview Guard (`NO-02`, `tests/test_v15_s03_all_script_preview_paste.py`):**
   - `Guard 2` scans `misora.py` and `assets/preview_frames.py` for `AtlasAdv.(png|jpg|unity3d|asset)` or `Image.open(...AtlasAdv)`.
   - Render all 3 adaptive frames (`Normal` / `Feeling` / `Emphasis`) using **pure Pillow 4× supersampled anti-aliased drawing** inside `assets/preview_frames.py`. **NEVER delete, move, or reject any user local research/datamine files.**
4. **Preview Mode Suppresses `_current_adv_state()`:**
   - `_current_adv_state()` returns `None` whenever `var_preview_compiled.get()` is `True`. Add a dedicated read-only `_effective_preview_window_type()` helper so Preview reads `85 CHANGE_WINDOW` (`1 | 2 | 3`) without re-enabling clean-Dialogue calibrated ruler overlays in Preview.
5. **Post-`v1.6.0` Modular Kernel, Options-Tab & Mixin AST Locks:**
   - `misora.py` (~3,140 L facade) delegates to 13 kernels in `ui/kernels/` and 5 tabs in `ui/dialogs/options_tabs/` (exact 5 `CATEGORIES` locked, zero `"Offline Plugins"` label).
   - Preserve exact 9-mixin MRO and `MOD-01..13` callable-count / `tk.*Var` locks on `ui/mixins/*` (`ChromeMixin` 16/16, `PanelsMixin` 13/2, `AllScriptViewMixin` 55, `MtlDrawerMixin` 26/3/1, `ShellIntegrationMixin` 27/5). Host all new widgets/helpers in dedicated `ui/` or `ui/kernels/` modules (`ui/dark_menubar.py`, `ui/preview_ruby.py`, `ui/replace_prescan_dialog.py`, `ui/tier2_restore_dialog.py`).
   - Zero runtime module-scope `import misora` inside `ui/**`; preserve Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), 0 `core.*` imports in `core/story_worker.py`, `PYTHONDONTWRITEBYTECODE=1`, and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc`).
6. **Exact Tier-2 Golden Vectors (`docs/specs/TIER2_BACKUP_CONTRACT.md`):**
   - `source_group_sha256`, `committed_group_sha256`, and `original_payload_sha256` MUST match the 3 exact SHA-256 golden vectors pinned by `tests/test_pa05a_headless_contract.py::test_tier2_golden_vectors`.

---

## 1. Marathon Execution Architecture (Code-First Batches -> Single Final Gate)

- **Batches 1–5** run sequentially via **Smart Agent** (`Tidak perlu Plan`, `New Tab`) on `D:\Misora-Editor-v161` (`release/v161-marathon`).
- **Per-Batch Fast Gate ONLY (No full unittest matrix between batches):**
  1. BOM-safe UTF-8-SIG in-memory compile across all modified/added `.py` files (`py -3.12 -B -W error::SyntaxWarning`)
  2. AST check: zero runtime module-scope `import misora` inside `ui/**`
  3. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`; `core/story_worker.py` has 0 `core.*` imports)
  4. `0` new `.pyc` files
  5. **ONE local checkpoint commit per batch** (no push, no N-4 regen, no changelog/ledger edits between batches)
- **Single Consolidated Final Gate (Chores Agent — ONE pass after Batch 5):** Reconcile intentionally updated tests + add lean real-behavior tests for Batches 1–5 (including `Light -> Dark -> Light -> Dark` bidirectional theme-switch sweep!) -> run all 46+ headless CI suites + isolated Live Windows Tk suites (1 process per suite!) -> sync docs & roadmap ledger -> regenerate N-4 (`CHECK PASS`) -> push -> Hosted CI 3/3 GREEN -> PR & merge.

---

## 2. Batch 1 — `v1.6.1` Desktop UI/UX Overhaul + Bidirectional Dark/Light Bugfix (Highest Priority)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 1 — dark main menubar, Dark->Light theme fix, inline ADV controls, adaptive preview frames, ruler tooltips & Ctrl+wheel nav`

### 2.1 Version Bump (`DEC-31`)
- `__init__.py`: bump `__version__ = "1.6.0"` -> `"1.6.1"`.

### 2.2 Custom Dark Main Menubar (`File | Edit | View | Tools | Options | Help`) & Complete Dark Mode Polish
- **Files:** `ui/dark_menubar.py` (NEW, zero `import misora`), `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`, `ui/xuat_cache.py`, `assets/icon.py`, `misora.py`.
- **Main Menu Bar Fix (`ui/dark_menubar.py`):**
  - Build `DarkMenuBar(tk.Frame)` wrapping the exact 6 top-level `tk.Menu` cascade objects created by `ChromeMixin._build_menu()` (`File`, `Edit`, `View`, `Tools`, `Options`, `Help`) — keeping `ChromeMixin`'s 16-callable / 16-`tk.*Var` AST lock 100% untouched!
  - **In Dark Mode (`not app._is_light_theme()`):**
    - Detach the bright white native Win32 menubar (`app.configure(menu="")`) and pack `app._dark_menubar` at the very top of `app` (`side="top", fill="x"`, above `h_paned` / search bar) so it sits seamlessly below the Win32 DWM dark title bar.
    - Bar styling: `bg=t["bg_dark"]`, `fg=t["fg_text"]`, 1 px subtle bottom border `t["border"]`, calm hover/open highlight `t["highlight_bg"]` (never neon).
    - Recursively theme every attached `tk.Menu` and sub-cascade (`bg=t["bg_panel"]`, `fg=t["fg_text"]`, `activebackground=t["highlight_bg"]`, `activeforeground=best_contrast_fg(...)`, `disabledforeground=t["fg_muted"]`, `selectcolor=t["misora_pink"]`, `bd=1`, `relief="solid"`).
    - Full keyboard & pointer ergonomics: click to post dropdown aligned cleanly under the menu item, glide-hover across `File -> Edit -> View -> Tools -> Options -> Help` while open, `<Alt-f/e/v/t/o/h>` mnemonics, `<Escape>` & outside-click dismissal, zero stuck grabs.
  - **In Daylight / Light Mode (`app._is_light_theme()`):**
    - Hide `app._dark_menubar` (`pack_forget()`) and restore native `app.configure(menu=app.menubar)` cleanly, resetting popup `tk.Menu` colors to Light theme values.
- **Calm Dark Mode Palette & XUAT Pill Fix (`assets/icon.py`, `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`, `ui/xuat_cache.py`):**
  - Replace garish neon lavender/violet active fills in Dark Mode (`Opened Files`, `MTL`, `Dialogue`, `Refresh All`, `Raw Commands`, `←` Apply buttons, `Inject / Export...`) with calm, cohesive desaturated plum/amethyst tones (e.g., resting accent fill `#4C3563` / `#5B3E78`, hover `#6A498B`, pressed `#3E2B52`, text `#F3EEF9`, WCAG AA >= 6.5:1) while keeping `THEME_PRESETS` count == 4 and WCAG AA >= 4.5:1 everywhere.
  - Update `ui/xuat_cache.py` provenance pills so Dark Mode uses low-glare dark-tinted badges (`No match`: `#2A2738` bg / `#B4AFC4` fg; `Active Game`: `#173326` / `#86EFAC`; `BackUp Translation`: `#182942` / `#93C5FD`; `XUAT Archive`: `#3B2C16` / `#FCD34D`) instead of a bright white `#F1F5F9` rectangle!

### 2.3 Fix Dark -> Daylight (`Misora Purple & White`) Leftover Dark-Color Bug
- **Files:** `ui/kernels/theme_style_kernel.py`, `ui/pa01_layout.py`, `ui/mixins/panels.py` (minimal/zero callable additions), `ui/mixins/bottom_dock.py`, `ui/mixins/side_drawer.py`, `ui/xuat_cache.py`.
- **Root-Cause Remediation (Every Single Widget Re-Themed Bidirectionally on Live Theme Switch):**
  1. **Left Dock Tabs (`btn_tab_search`, `btn_tab_files`, `btn_dock_pin`, `btn_reopen_left`, `btn_open_more`):** Explicitly re-apply active AND inactive tab colors (`bg`, `fg`, `activebackground`, `activeforeground`, `highlightbackground`) in `_apply_theme_and_fonts_live()` by invoking `_sync_dock_tab_styles()` / `_switch_dock_tab(active_tab)` so inactive `Search Results` NEVER stays pitch black when switching Dark -> Light.
  2. **Row 1 Lock Button (`btn_lock_box`):** Explicitly update `bg`, `fg`, `activebackground`, `activeforeground`, `highlightbackground`, and reload transparent/theme-matched `lock_open` / `lock_closed` icon with the new `bg_panel` (or locked accent bg) inside `refresh_pa01_theme_icons()` AND `_apply_theme_and_fonts_live()`.
  3. **Row 2 Speaker Pin Button (`btn_pin_speaker`):** Explicitly update `bg`, `fg`, `activebackground`, `activeforeground`, `relief`, and refreshed icon for both pinned and unpinned states inside `refresh_pa01_theme_icons()` and `_apply_theme_and_fonts_live()`.
  4. **Row 1 Navigation Capsule (`btn_prev`, `btn_next`, `lbl_box_counter`, `nav_capsule`):** Explicitly update `bg`, `fg`, `activebackground`, `activeforeground`, `disabledforeground`, and regenerate both normal AND disabled chevron icons cleanly on the new `bg_panel` (avoiding Tk's dark-box disabled image artifact on `Next >` / `< Prev`!).
  5. **Comprehensive Widget Walk Audit:** Verify `walk(self)` and post-walk refresh hooks also cover `btn_drawer_pin`, `btn_close_drawer`, `btn_edit_raw`, `btn_revert`, `btn_save`, `lbl_voice_cue`, `lbl_segs_badge`, `AdvInspector` inline controls, Bottom Dock tabs, Side Drawer tabs, and `XUAT Cache` card buttons/pills (`Open File`, `Config`, `Refresh`, `←`, globe, refresh) in both Light -> Dark and Dark -> Light transitions.

### 2.4 Remove Cluttered ADV Chrome & Relocate Inline Beside `Actor:` (Compact Metadata Row)
- **Files:** `ui/adv_inspector.py`, `ui/mixins/panels.py` (respect 13/2 AST lock), `ui/dual_view.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `ui/dialogs/options_tabs/appearance_tab.py`, `misora.py`.
- **Removed from Workspace:**
  1. Full-width ADV strip (`Size Default (~23) | Window Default (~Normal)`) above `ruler_clean`.
  2. Loud blue `ADV unlocked` / `ADV locked ▾` button.
  3. Full-width Details panel (`Segment 1 · UID ...` + `Close`) & full-width inline editor frame.
- **New Row 2 (`speaker_view_row`) Layout (Left -> Right):**
  - `Actor:` `[ Kokkoro ]` `[ ▼ ]` `[ 📌 ]` · `|` · `Size` `[ 23 ▼ ]` · `Type:` `[ Normal ▼ ]` · `|` · `🔊 vo_adv_0000260_000 (5 segs)`
  - `AdvInspector` mounts directly inside `app.speaker_view_row` (placed right after `btn_pin_speaker` and before `lbl_voice_cue`, with graceful fallback if a headless stub lacks `speaker_view_row`), keeping `PanelsMixin` within its 13/2 AST lock.
  - **`Size [ 23 ▼ ]`:** MS Word-style narrow inline control (`width=5`); shows current effective integer (`23` muted when Default, bold/normal when Script/Inherited, `*` suffix when Unsaved). Double-click activates narrow editable `ttk.Combobox` (`values=("18","20","23","28","30","32","38","40","45","50","60")`, accepts typed integer `4..100`) and immediately opens its narrow dropdown.
  - **`Type: [ Normal ▼ ]`:** Narrow inline control (`width=9`); shows `Normal` / `Feeling` / `Emphasis` (`WINDOW_NAMES = {1: "Normal", 2: "Feeling", 3: "Emphasis"}`). Double-click activates narrow `readonly` `ttk.Combobox` and immediately opens its narrow dropdown.
  - **Calm Non-Aggressive Editing:** No lock banner, no single-click accidental trigger, plain `<MouseWheel>` ignored (while `Ctrl+MouseWheel` navigates boxes). Hovering `Size` or `Type` shows a rich 350 ms tooltip containing:
    - Plain explanation (`"Dialogue message-box frame type (Normal / Feeling / Emphasis)"` for `Type:`),
    - Effective status (`Default (~23)` / `38 · Script` / `38 · Inherited` / `Invalid` / `Mixed` / `Unknown` + `Unsaved` diff),
    - Technical provenance (`describe_sources(state, command)`: Segment, UID, `[row] UID args`, projected box reach),
    - Active edit scope (`This box only` / `Shared`) and `"Double-click to edit"` (or eligibility note).
  - **Settings & Scope (`Options -> Appearance & Customize`):** Persisted `adv_command_editing` (enable editing) + `adv_default_edit_scope` (`"local"` = `This box only` default, or `"shared"` = `Shared setter`). Commits directly for single-box/local edits; shows a clean focused confirmation dialog only when modifying a shared setter across multiple boxes (`Apply to All` / `This Box Only` / `Cancel`). Preserves atomic `DocumentRecordsDelta` undo and command-only XUAT suppression.
  - **Dual View Alignment Cleanup (`ui/dual_view.py`):** In `_sync_source_ruler_alignment()`, only count `inspector` when `inspector.master is app.dual_target_frame` and packed.

### 2.5 Adaptive Dialogue Preview Frames (`Normal` / `Feeling` / `Emphasis`)
- **Files:** `assets/preview_frames.py`, `assets/__init__.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/theme_style_kernel.py` / `box_edit_kernel.py`, `misora.py`.
- Pure Pillow 4× supersampled `get_dialogue_frame_image(width, height, window_type=1, master=None)` (zero `AtlasAdv` references per `NO-02`):
  - `1 = Normal`: rounded warm cream-white capsule (`#F8F6F0`), champagne-gold border (`#C8A86B`), crisp white inner rim & subtle gold corner ornaments.
  - `2 = Feeling`: wavy/scalloped cloud-white thought bubble (`#F7F8FC`) with soft gold-silver scalloped outline and trailing cloud callout dots.
  - `3 = Emphasis`: jagged/spiky white shout burst (`#FFFFFF`) with radiating angular spikes, gold-amber outline (`#C8A86B`), sharp diagonal tail, and clean unobstructed inner text safe area.
- `_effective_preview_window_type()` resolves effective `85 CHANGE_WINDOW` (`1 | 2 | 3`) even while `var_preview_compiled == True` (defaulting to `1` on Box 0/Default/Unknown/Mixed).

### 2.6 Dynamic Hover Tooltips on Tier Ruler (`ui/dialogue_ruler.py`)
- Attach 350 ms `ToolTip` to `ruler_clean` and `ruler_cont` with `<Motion>` zone detection (throttled per zone, clean `<Destroy>` teardown):
  - Shows hovered zone (`Tier 1 <=57d · 3L safe` .. `Tier 5 116–144d · 6L` / `>144d`), full step table (`57d / 60 / 67 / 72 / 96 / 115 / 144`, `3L–6L`), and color meaning (`Amber >57d` mild shrink, `Red >60d` heavy shrink/overflow risk, `Underline Line 4+` vertical shrink).

### 2.7 `Ctrl + MouseWheel` Box Navigation (Including Box 0)
- Bind `<Control-MouseWheel>` (plus X11 `<Control-Button-4/5>`) across `MisoraShortcuts` and all editor/preview/Box 0/All Script/Dual View surfaces to step `on_prev_box()` / `on_next_box()`, including cleanly stepping `Box #1 <-> Box 0` when `doc.has_metadata()` is True, returning `"break"`.

---

## 3. Batch 2 — `MECAB-02` & `Q-18` (Independent Wakati, Full-JP Romaji Ruby & Dialogue Preview Ruby)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 2 — MECAB-02 independent Wakati/full-JP Romaji Ruby and Q-18 Dialogue Preview Ruby`

- **Independent `Wakati` (`core/mecab/{config,formatter,runtime}.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/dual_view.py`, `ui/mixins/bottom_dock.py`, `ui/dialogs/options_tabs/mecab_glossary_tab.py`):**
  - `READING_TARGETS = ("none", "hiragana", "katakana", "romaji")` + `wakati: bool = False` + `ruby_scope: str = "kanji_only"` (`"kanji_only"` | `"all_japanese"`), with automatic legacy migration (`reading_target="wakati"` -> `reading_target="none", wakati=True`).
  - `MecabToken.word_break_after: bool = False` renders visual `word_gap_px` in `RubyCanvasView` and single space in inline text while preserving `"".join(t.surface for t in tokens) == original == clean_text`.
  - `ruby_scope == "all_japanese"` attaches Romaji/kana readings above Kanji + Hiragana + Katakana while keeping `kanji_only` Furigana intact.
- **`Q-18` Dialogue Preview Ruby (`ui/preview_ruby.py` NEW, `ui/kernels/theme_style_kernel.py` / `box_edit_kernel.py`):**
  - Render NGUI `[rub:ruby]base[/rub]` (and optional render-only MeCab Ruby in Preview) directly onto `dialogue_preview_canvas` inside the adaptive `Normal`/`Feeling`/`Emphasis` frame, preserving `wrap="none"` bleed, `_sweep_cstyle_tags`, and synced `txt_dialogue_preview`.

---

## 4. Batch 3 — `PA-06` (`T-17`/`T-18`/`T-19`) & Desktop Ergonomics (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`, Issue E/G)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 3 — PA-06 4-scope Find & Replace, T-17/T-18/T-19 and T-05/T-06b/T-07/T-08/T-22 ergonomics`

- Symmetric 4 scopes (`Current File` default, `Opened Files`, `Selected Folder`, `Whole Game`) shared by Find & Replace; closing Search bar clears transient `"search_hit"` editor tags without clearing results + `Clear Highlights` button + WCAG-safe amber hit palette (Issue G).
- 4-stage pre-scan broad Replace All flow (`ui/replace_prescan_dialog.py` NEW): enumerate -> warn/narrow to Current File -> cancellable snapshot scan (`test_bugfix_w2a`) -> confirm & atomic write (`DEC-18`/`DEC-21`).
- `T-19` Select All includes Box 0 (`-1`) by default while preserving `BUGFIX-W1B` Box 0 Replace protection.
- `T-05` path validation cues, `T-06b` last-file/exit Save Project prompt, `T-07` 350 ms tooltip audit (`DEC-03`), `T-08` narrow-screen polish + compact `"ATLAS V14"` card header (Issue E, keeping internal engine ID unchanged), and `T-22` `Project` vs `Game Folder` terminology.

---

## 5. Batch 4 — `PA-05c` (`T-11` / `T-13`) & `PA-05b2` (Open Issue #40)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 4 — PA-05c Tier-2 backup/Original Data (T-11/T-13) and PA-05b2 custom offline CLI plugin`

- `core/tier2_backup.py` (NEW, Rule 22): full `docs/specs/TIER2_BACKUP_CONTRACT.md` implementation matching all 3 golden SHA-256 vectors (`f536a5c9...`, `14f0857c...`, `8a8752a5...`), strict JSON v1 + `misora.pristine` manifest verification, 1:1 reconciliation excluding `_pa04_continuation`, crash-isolated atomic sidecar commit post-primary-save, and human-readable XUAT backup/revert (`T-13`).
- `ui/tier2_restore_dialog.py` (NEW, zero `import misora`): preview + confirmed Restore via `BoxSnapshotReplaceDelta` through `_apply_delta` in 1 Undo batch + Tier-2 provenance badge (`T-11`).
- `core/mtl_plugins/custom_cli_plugin.py` (NEW): optional `"Custom Offline CLI"` plugin reusing `core/win32_process.py` (`shell=False`, Win32 Job Object `KILL_ON_JOB_CLOSE`, S1 canonical identity trust, PE CUI validation, non-sandbox disclosure, zero bundled binaries) wired into `Options -> MTL & XUAT Settings`.

---

## 6. Batch 5 — `PERF-01` / `T-12` (Incremental Cache & Bounded Parallel XUAT + Search Scanning)

**Target Checkpoint Commit:** `perf(v1.6.1): batch 5 — PERF-01 / T-12 incremental cache and bounded parallel XUAT & search scanning`

- `core/xuat_index.py`: sequential deterministic discovery -> bounded `ThreadPoolExecutor` read/hash/decode/parse (`len >= 4`) -> deterministic index-order merge preserving `ScanHealth.PARTIAL`/`ERROR` and precedence.
- `core/search_engine.py`: bounded parallel search (`len >= 4`) respecting immutable open-doc snapshots (`test_bugfix_w2a`), fast cancellation, deterministic result ordering, and `(path, mtime_ns, size)` LRU cache (`MAX_SEARCH_FILE_CACHE = 256`) with save/replace invalidation.

---

## 7. Consolidated Final Gate (Chores Agent — ONE Pass After Batch 5)

1. Reconcile intentionally updated tests + add lean real-behavior tests for Batches 1–5 (including **`Light -> Dark -> Light -> Dark` bidirectional theme-switch verification** confirming zero leftover dark widgets in Daylight and dark menubar + dark XUAT pills in Dark Mode).
2. Sync `CHANGELOG.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `DECISIONS.md`, `MILESTONES.md`, `FEATURES.md`, and `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`.
3. Regenerate N-4 (`MISORA_SYMBOL_INDEX.md`) and verify `CHECK PASS`.
4. Run full 46+ headless CI suites + isolated Live Windows Tk suites (**1 process per suite**), Rule 22, AST zero-`import misora`, `0` new `.pyc`.
5. Push `release/v161-marathon` -> PR -> Hosted CI 3/3 GREEN (`ubuntu-latest`, `windows-latest`, `publish`) -> merge -> sync `D:\Misora-Editor`.
