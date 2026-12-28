# Misora Editor — `v1.6.1` Full Marathon Detailed Implementation Plan (Rev 4 — Full UI, Live Preview & MTL Overhaul)

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Status:** DETAILED IMPLEMENTATION PLAN (Rev 4 — Live-Source + All 4 Owner Screenshot Audit Complete)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main@34f6521945f2398203b51a0d2f1e9a69b9cc3597` (`__version__ = "1.6.0"`, post-PR #81 `56a83618`, `ai-slices@3843fb90`, 46 registered CI suites)
- **Isolated Worktree & Branch:** `D:\Misora-Editor-v161` on branch `release/v161-marathon` branched off `origin/main` (`34f6521945f2398203b51a0d2f1e9a69b9cc3597`). Never mutate `D:\Misora-Editor` destructively.
- **Versioning (`DEC-31`):** Single 3-segment bump `1.6.0` -> `1.6.1` in Batch 1 (one consolidated release PR to `main`).

---

## 0. Critical Live-Source & Screenshot Audit Catches (Read Before Touching Code)

1. **Official `85 CHANGE_WINDOW` Mapping (`core/adv_commands.py:155`):**
   - Authoritative enum from `Assembly-CSharp.dll` (`53a366fd...`) locked in `core/adv_commands.py`:
     - **`1 = "Normal"`** (rounded cream/white box with thin gold border & corner ornaments)
     - **`2 = "Feeling"`** (wavy/scalloped cloud-like thought bubble with callout dots/tail)
     - **`3 = "Emphasis"`** (spiky/jagged shout burst bar with sharp angular tail)
   - All UI dropdowns, tooltips, `core/adv_edits.py` values, and `assets/preview_frames.py` renderers MUST obey `WINDOW_NAMES = {1: "Normal", 2: "Feeling", 3: "Emphasis"}`.
2. **Dark Mode Remaining White-Contrast Glares (Observed on `v1.6.0` Main + Options Screenshots):**
   - **Main Window:** Bright white Win32 native menubar (`File Edit View Tools Options Help`), bright white `No match` pill inside `XUAT Cache`, bright blue `ADV unlocked` button, and garish neon lavender active buttons/tabs (`Opened Files`, `MTL`, `Dialogue`, `Refresh All`, `Raw Commands`, `←`, `Inject / Export...`).
   - **Options & Settings (`MTL & XUAT Settings` + other tabs):**
     - `Timeout (s)` `Spinbox` renders with a glaring **pure white background**.
     - `MTL Engines & Providers` `ttk.Notebook` tabs (`Google | DeepL | Local / Sugoi | Custom HTTP | ATLAS V14 | LLM / OpenAI`) render as **bright light-gray/white tabs with washed-out white text**.
     - `Active Engine` & `MeCab Backend` `ttk.Combobox` have stark bright borders/button contrast.
     - `MTL & XUAT Settings` active sidebar button & `Save MTL Settings` use neon purple.
3. **Dark → Daylight (`Misora Purple & White`) Leftover Dark-Color Bug (Observed on `v1.6.0` Daylight Screenshot):**
   - Switching Dark → Daylight leaves **4 dark artifacts**:
     1. Inactive left-dock tab **`Search Results`** (`btn_tab_search`) stays pitch black.
     2. Row 1 **`btn_lock_box`** stays pitch black.
     3. Row 2 **`btn_pin_speaker`** stays pitch black.
     4. Row 1 disabled **`Next >` / `< Prev`** chevron icon renders inside a dark gray/black square.
4. **Pure Pillow Preview Guard (`NO-02`, `tests/test_v15_s03_all_script_preview_paste.py`):**
   - `Guard 2` forbids `AtlasAdv.(png|jpg|unity3d|asset)` or `Image.open(...AtlasAdv)` inside `misora.py` and `assets/preview_frames.py`.
   - Render all 3 adaptive frames (`Normal` / `Feeling` / `Emphasis`) using **pure Pillow 4× supersampled anti-aliased drawing** inside `assets/preview_frames.py`. **NEVER delete, move, or reject any user local research/datamine files.**
5. **Post-`v1.6.0` Modular Kernel, Options-Tab & Mixin AST Locks:**
   - `misora.py` (~3,140 L facade) delegates to 13 kernels in `ui/kernels/` and 5 tabs in `ui/dialogs/options_tabs/` (exact 5 `CATEGORIES` locked, zero `"Offline Plugins"` label).
   - Preserve exact 9-mixin MRO and `MOD-01..13` callable-count / `tk.*Var` locks on `ui/mixins/*` (`ChromeMixin` 16/16, `PanelsMixin` 13/2, `AllScriptViewMixin` 55, `MtlDrawerMixin` 26 callables / 3× `after(50)` / 1 `StringVar`, `ShellIntegrationMixin` 27/5). Host all new widgets/helpers in dedicated `ui/` or `ui/kernels/` modules (`ui/dark_menubar.py`, `ui/mtl_drawer_helpers.py`, `ui/preview_ruby.py`, `ui/replace_prescan_dialog.py`, `ui/tier2_restore_dialog.py`).
   - Zero runtime module-scope `import misora` inside `ui/**`; preserve Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), 0 `core.*` imports in `core/story_worker.py`, `PYTHONDONTWRITEBYTECODE=1`, and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc`).
6. **Exact Tier-2 Golden Vectors (`docs/specs/TIER2_BACKUP_CONTRACT.md`):**
   - `source_group_sha256`, `committed_group_sha256`, and `original_payload_sha256` MUST match the 3 exact SHA-256 golden vectors pinned by `tests/test_pa05a_headless_contract.py::test_tier2_golden_vectors`.

---

## 1. Marathon Execution Architecture (6 Code-First Batches -> Single Final Gate)

- **Batches 1–6** run sequentially via **Smart Agent** (`Tidak perlu Plan`, `New Tab`) on `D:\Misora-Editor-v161` (`release/v161-marathon`).
- **Per-Batch Fast Gate ONLY (No full unittest matrix between batches):**
  1. BOM-safe UTF-8-SIG in-memory compile across all modified/added `.py` files (`py -3.12 -B -W error::SyntaxWarning`)
  2. AST check: zero runtime module-scope `import misora` inside `ui/**`
  3. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`; `core/story_worker.py` has 0 `core.*` imports)
  4. `0` new `.pyc` files
  5. **ONE local checkpoint commit per batch** (no push, no N-4 regen, no changelog/ledger edits between batches)
- **Single Consolidated Final Gate (Chores Agent — ONE pass after Batch 6):** Reconcile intentionally updated tests + add lean real-behavior tests for Batches 1–6 (including bidirectional `Light -> Dark -> Light -> Dark` sweep!) -> run all 46+ headless CI suites + isolated Live Windows Tk suites (1 process per suite!) -> sync docs & roadmap ledger -> regenerate N-4 (`CHECK PASS`) -> push -> Hosted CI 3/3 GREEN -> PR & merge.

---

## 2. Batch 1 — `v1.6.1` Desktop UI/UX Overhaul, Complete Dark/Light Fix & Live Split Dialogue+Preview

**Target Checkpoint Commit:** `feat(v1.6.1): batch 1 — dark menubar & full ttk dark polish, Dark->Light fix, inline ADV controls, live split auto-resize Preview, ruler tooltips & Ctrl+wheel nav`

### 2.1 Version Bump (`DEC-31`)
- `__init__.py`: bump `__version__ = "1.6.0"` -> `"1.6.1"`.

### 2.2 Complete Dark Mode Sweep (Main Menubar + Options/Dialogs Zero White Glare)
- **Files:** `ui/dark_menubar.py` (NEW, zero `import misora`), `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`, `ui/xuat_cache.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/options_tabs/*.py`, `assets/icon.py`, `misora.py`.
- **Custom Dark Main Menubar (`ui/dark_menubar.py`):**
  - Wraps the 6 existing top-level `tk.Menu` cascades (`File`, `Edit`, `View`, `Tools`, `Options`, `Help`) without violating `ChromeMixin`'s 16/16 AST lock.
  - Dark Mode: detaches bright white Win32 native menubar (`app.configure(menu="")`), packs `DarkMenuBar` seamlessly below the DWM dark title bar (`bg=t["bg_dark"]`, `fg=t["fg_text"]`, 1 px bottom border `t["border"]`, calm hover/open highlight), recursively themes all `tk.Menu` popups (`bg=t["bg_panel"]`, `fg=t["fg_text"]`, `activebackground`, `disabledforeground`), supports click, hover-glide across headers, `<Alt-f/e/v/t/o/h>`, `<Escape>`, and outside-click dismissal.
  - Daylight Mode: hides `DarkMenuBar` and restores native `app.configure(menu=app.menubar)` with light popup colors.
- **Eliminate ALL Remaining White Glares in Dark Mode (`_apply_styles()` + Options Modal + Dialogs):**
  - **`TSpinbox` & `tk.Spinbox` (`Timeout (s)`, font sizes, etc.):** Style `fieldbackground=t["bg_editor"]`, `background=btn_bg`, `foreground=t["fg_text"]`, `arrowcolor=t["fg_text"]`, `bordercolor=t["border"]`, `insertcolor=t["misora_pink"]`, `selectbackground=t["highlight_bg"]` (never white!).
  - **`TNotebook` & `TNotebook.Tab` (`MTL Engines & Providers` tabs & any notebook):** Style `TNotebook` (`background=t["bg_panel"]`, `bordercolor=t["border"]`, `lightcolor=t["border"]`, `darkcolor=t["border"]`) and `TNotebook.Tab` (`background=dark_tab_inactive`, `foreground=t["fg_muted"]`; `selected` -> `background=calm_plum_active`, `foreground="#F3EEF9"`; `active` hover -> `background=dark_tab_hover`, `foreground=t["fg_text"]`) so every tab label has WCAG >= 6.0:1 contrast with zero bright white/gray tabs!
  - **`TCombobox` (`Active Engine`, `MeCab Backend`, `Size`, `Type`):** Configure `fieldbackground=t["bg_editor"]`, `background=btn_bg`, `foreground=t["fg_text"]`, `arrowcolor=t["fg_text"]`, `bordercolor=t["border"]`, `lightcolor=t["border"]`, `darkcolor=t["border"]`, and Tk option database `*TCombobox*Listbox*Background` / `*Foreground` / `*selectBackground` for dark dropdown popdowns!
  - **`XUAT Cache` Provenance Pills (`ui/xuat_cache.py`):** Use low-glare dark-tinted pills in Dark Mode (`No match`: `#2A2738` / `#B4AFC4`; `Active Game`: `#173326` / `#86EFAC`; `BackUp Translation`: `#182942` / `#93C5FD`; `XUAT Archive`: `#3B2C16` / `#FCD34D`) instead of bright white `#F1F5F9`.
  - **Calm Dark Accents (`assets/icon.py`, `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`):** Desaturate loud neon lavender/purple active fills (`Opened Files`, `MTL`, `Dialogue`, `Refresh All`, `Raw Commands`, `←`, `Save MTL Settings`, `Inject / Export...`, Options sidebar active button) into cohesive muted plum/amethyst (`#4C3563` / `#5B3E78`, hover `#6A498B`, pressed `#3E2B52`, fg `#F3EEF9`, WCAG >= 6.5:1), keeping `THEME_PRESETS` count == 4.

### 2.3 Fix Dark → Daylight (`Misora Purple & White`) Leftover Dark-Color Bug
- **Files:** `ui/kernels/theme_style_kernel.py`, `ui/pa01_layout.py`, `ui/mixins/panels.py` (within 13/2 AST lock), `ui/mixins/bottom_dock.py`, `ui/mixins/side_drawer.py`, `ui/xuat_cache.py`.
- Re-theme bidirectionally on EVERY live theme switch (`_apply_theme_and_fonts_live()`):
  1. Left dock tabs (`btn_tab_search` & `btn_tab_files` — both active AND inactive), `btn_dock_pin`, `btn_reopen_left`, `btn_open_more`.
  2. Row 1 `btn_lock_box` (`bg`, `fg`, `activebackground`, `highlightbackground`, fresh theme-matched `lock_open`/`lock_closed` icon).
  3. Row 2 `btn_pin_speaker` (`bg`, `fg`, `activebackground`, `relief`, fresh icon for pinned & unpinned).
  4. Row 1 nav capsule (`btn_prev`, `btn_next`, `lbl_box_counter`, `nav_capsule`): reset `bg`/`fg`/`disabledforeground` and regenerate normal + disabled chevron icons cleanly on the new `bg_panel` (eliminating dark square artifacts around disabled `Next >` / `< Prev`).
  5. Bottom Dock, Side Drawer, `AdvInspector`, `XUAT Cache` card buttons/pills, and open `OptionsSettingsModal` / Toplevels.

### 2.4 Clean Header Layout & Inline `Size` + `Type` on `Actor:` Row (Zero `"Double-click to edit"` Text)
- **Files:** `ui/adv_inspector.py`, `ui/mixins/panels.py` (respect 13/2 AST lock), `ui/dual_view.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `ui/dialogs/options_tabs/appearance_tab.py`, `misora.py`.
- **Removed:** Full-width ADV status strip above `ruler_clean`, loud blue `ADV unlocked` button, full-width Details panel (`Segment 1 · UID ...` + `Close`), and **NO `"Double-click to edit"` hint badge** in the UI chrome.
- **Row 1 (`gd_header`):** Clean aligned chrome (`[ 🔓 ]` `[ 💬 Dialogue ]` `[ 👁 Preview ]` `[ ◫ Dual ]` · `[ < Prev ] Box X / N [ Next > ]` · `~46/57d · 3/3L`).
- **Row 2 (`speaker_view_row`):**
  - `Actor:` `[ Kokkoro ]` `[ ▼ ]` `[ 📌 ]` · `|` · **`Size:` `[ 23 ▼ ]`** · **`Type:` `[ Normal ▼ ]`** · `|` · `🔊 vo_adv_0000260_000 (5 segs)`
  - `AdvInspector` mounts directly inside `app.speaker_view_row` (graceful fallback if headless stub lacks `speaker_view_row`).
  - Calm resting display (no lock banner, no accidental single-click/scroll edits); **double-click** activates narrow inline combobox (`Size`: presets + typed integer `4..100`; `Type`: readonly `Normal` / `Feeling` / `Emphasis`) and posts dropdown immediately.
  - Rich 350 ms hover tooltips show frame type explanation (`Dialogue message-box frame type`), effective state, saved/unsaved diff, and per-segment technical provenance (`describe_sources()`).
  - Scope preference `adv_default_edit_scope` (`"local"` = `This box only` default, or `"shared"` = `Shared setter`) lives in `Options -> Appearance & Customize`; single-box/local edits commit atomically (`DocumentRecordsDelta`) with command-only XUAT suppression, and shared-range edits prompt once (`Apply to All` / `This Box Only` / `Cancel`).
  - Fix `ui/dual_view.py::_sync_source_ruler_alignment()` so relocated `AdvInspector` adds zero phantom height to Dual View Source.

### 2.5 Live Split `Dialogue + Preview` View & Tier-Ruler Auto-Resizing Game Preview
- **Files:** `assets/preview_frames.py`, `assets/__init__.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/box_edit_kernel.py`, `ui/kernels/theme_style_kernel.py`, `ui/mixins/panels.py` (within AST lock), `misora.py`.
- **Two-Pane Stacked `Dialogue + Preview` Mode (Adopting Owner Reference Layout):**
  - When `Preview` (`var_preview_compiled`) is toggled ON in Dialogue page view, **keep the editable Dialogue Editor (`ruler_clean` + `gutter_clean` + `txt_dialogue`) visible in the top half AND show the Live Game Preview (`dialogue_preview_canvas`) directly below it inside a resizable vertical split** so the translator sees real-time game rendering as they type! (Pressing `Preview` again cleanly collapses the preview pane back to full-height Dialogue Editor; All Script Preview and Box 0 continue functioning cleanly without regressions.)
  - Debounced live preview refresh (`~30–50 ms` on `_on_dialogue_edited` / `_commit_speaker_edit` / ADV `Size`/`Type` change) so typing feels instant with zero lag.
- **Actual-Game Auto-Resize Tied to Tier Ruler (`core/ruler_tiers.py` `PROFILE_CALIBRATED_S23_NORMAL`):**
  - Compute the active box's real effective scale from `evaluate_dialogue_resize()` + active `36 TEXT_SIZE` (`_effective_preview_adv_state()`):
    - When `Size == 23` & `Type == Normal` (calibrated `s23-normal` profile): use `fit.q` directly (`23 -> 21 -> 19 -> 17 -> 13 -> 11 -> 9` across `57d/3L`, `60d/3L`, `67d/4L`, `72d/4L`, `96d/5L`, `115d/5L`, `144d/6L`), scaling the Preview dialogue font size proportionally (`preview_font_px = max(7, round(base_preview_px * (fit.q / 23.0)))`)!
    - When explicit `36 TEXT_SIZE != 23` is active on the box: scale proportionally by `effective_size / 23.0` (clamped safely to readable bounds) so large shout lines (`38`, `50`) and small whispers (`18`) visually match in-game proportions!
    - Keep the outer game dialogue frame (`Normal` / `Feeling` / `Emphasis`) at its **fixed calibrated game proportions** so the user immediately sees the text auto-shrinking inside the frame as they cross `57d`, `60d`, `67d`, `72d`, `96d`, `115d`, `144d` or 4L–6L — and visibly bleeding if exceeding 144d / 6L!
- **Adaptive Game Frame Silhouettes (`assets/preview_frames.py`, Pure Pillow 4× Supersampled, Zero `AtlasAdv` Refs per `NO-02`):**
  - `get_dialogue_frame_image(width, height, window_type=1, master=None)`:
    - **`1 = Normal`:** Warm cream-white rounded capsule (`#F8F6F0`), thin champagne-gold outer border (`#C8A86B`), white inner rim, delicate gold corner scroll/diamond ornaments, rose-pink `#C24270` speaker nameplate with optional voice icon indicator when `box.voice_cue` is set (no nameplate for narration), and pink `▼` advance arrow.
    - **`2 = Feeling`:** Wavy/scalloped soft cloud-white bubble (`#F7F8FC`) with gold-silver scalloped outline and trailing callout cloud circles.
    - **`3 = Emphasis`:** Jagged/spiky white shout burst (`#FFFFFF`) with radiating angular spikes, gold-amber outline (`#C8A86B`), sharp diagonal tail, and unobstructed inner safe area.

### 2.6 Dynamic Tier Ruler Hover Tooltips (`ui/dialogue_ruler.py`) & `Ctrl + MouseWheel` Nav (Including Box 0)
- Attach 350 ms dynamic `<Motion>` zone tooltip to `ruler_clean` & `ruler_cont` explaining `57d / 60 / 67 / 72 / 96 / 115 / 144`, `3L–6L`, and amber/red/underline meanings.
- Bind `<Control-MouseWheel>` (and X11 `<Control-Button-4/5>`) across editor, preview, Box 0, All Script, and Dual View surfaces to navigate `Prev / Next` box smoothly including entering/leaving **Box 0**.

---

## 3. Batch 2 — MTL Drawer Overhaul (Auto Live Translate, Engine Pinning, Reordering, `⚙` Gear Config, Separate/Renameable `Sugoi` & `Local`)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 2 — MTL live auto-translate, engine pin/reorder, per-card gear config & separate renameable Sugoi/Local`

- **Files:** `core/mtl_engine.py`, `ui/mtl_drawer_helpers.py` (NEW — module-level helpers keeping `MtlDrawerMixin` strictly at **26 callables / 3× `after(50)` / 1 `StringVar`**!), `ui/mixins/mtl_drawer.py` (minimal hook calls only, preserving AST lock!), `ui/xuat_cache.py`, `ui/dialogs/options_tabs/mtl_xuat_tab.py`, `ui/kernels/mtl_host_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `misora.py`.

### 3.1 Always-Visible `⚙` Gear Config Button Next to `↻` Refresh on Every MTL Card
- Add a compact **`⚙` Gear icon button** immediately next to `↻` Refresh on EVERY external MTL engine card header (`Google`, `DeepL`, `Sugoi`, `Local`, `ATLAS V14`, `LLM / OpenAI`, and Batch 5's `Custom CLI`), alongside existing `🌐` Globe (where applicable) and `←` Apply.
- Clicking `⚙` opens `Options & Settings -> MTL & XUAT Settings` and immediately focuses that exact engine's notebook tab (`select_mtl_engine(engine_id)`).
- Ensure `Sugoi` (`"Local / Sugoi"`) and `Local` (`"Custom Offline HTTP"`) each have their own clearly accessible config tab, URL input, trust checkbox, and `Save & Test`.

### 3.2 Separate `Sugoi` & `Local` + User-Renameable MTL Card Labels
- **Display Label Cleanups (Internal Engine IDs 100% Preserved for Zero Breaking Changes):**
  - `"Local / Sugoi"` -> default visible display name **`"Sugoi"`** (removes `"Local / "` prefix!).
  - `"Custom Offline HTTP"` -> default visible display name **`"Local"`** (can be enabled right alongside `"Sugoi"` as a separate card in the MTL Drawer!).
  - `"ATLAS V14 (32-bit Bridge)"` -> default visible display name **`"ATLAS V14"`** (Issue E; technical 32-bit details remain in hover tooltip & Options).
- **Custom Rename Support (`mtl_display_names: Dict[str, str]` in `MTLConfig` / `misora_config.json`):**
  - Each engine tab in `Options -> MTL & XUAT Settings` includes a compact `Display Name:` field (blank = default label, max 32 chars, trimmed).
  - Right-clicking any MTL card header also offers **`Rename…`**, **`Pin / Unpin`**, **`Move Up`**, **`Move Down`**, and **`Configure…`**.
  - Internal routing, cache keys, S1 trust identities, and test engine IDs continue using canonical engine IDs unchanged.

### 3.3 Auto Live Translate on Box Navigation (Default ON When MTL Drawer Active, Auto-OFF When Inactive)
- **State & Lifecycle:**
  - Persist `mtl_auto_translate: bool = True` (default **ON**).
  - **Active Gate:** Auto Live Translate runs **ONLY** when BOTH:
    1. The Right Side Drawer is **open/visible** AND its active tab is **`"mtl"`** (in Dialogue mode), AND
    2. `mtl_auto_translate` is ON (user can toggle pause/resume cleanly via a compact toggle button in the MTL Drawer header).
  - **Automatic OFF When Inactive:** Switching the Right Drawer to `AI Prompt` / `NGUI Glossary`, or closing/collapsing the Right Drawer, **automatically disarms live auto-translate** and cancels any pending debounce timer so ZERO background translation calls fire while the drawer is inactive. Re-opening the MTL Drawer resumes automatically for the active box!
- **Execution & Safety:**
  - Triggered on box switch (`_refresh_mtl_drawer_box` when `(doc_id, box_uid)` changes, skipping Box 0, empty/punct-only text, and locked boxes if appropriate — note: read-only MTL preview on locked boxes is safe since Apply still enforces Translation Lock).
  - **180 ms debounce** collapses rapid `Prev/Next` or `Ctrl+MouseWheel` stepping so only the destination box triggers dispatch; existing `(file_path, doc_id, box_uid, src_hash, req_seq)` stale guards drop out-of-date replies.
  - **Cache-First & Paid-API Safety:**
    - Always checks `XUAT Cache` and 256-entry LRU session cache first (0 network cost on revisit!).
    - On cache miss, auto-dispatches enabled **free / offline / pinned** engines (`Google`, `Sugoi`, `Local`, `ATLAS V14`, `Custom CLI`).
    - Paid APIs (`DeepL`, `LLM / OpenAI`) are **skipped during auto-live-translate unless explicitly opted-in** (or explicitly pinned by the user with a clear `"Auto-translates on box switch (uses API quota)"` tooltip) so users never accidentally burn paid credits!

### 3.4 Per-Card `📌` Pinning (Top Position After `XUAT Cache`) & Reorderable MTL Engine Stack
- **Pinned Engines (`mtl_pinned_engines: List[str]` in `misora_config.json`):**
  - Add a compact **`📌` Pin toggle button** on each external MTL card header (next to `⚙` and `↻`).
  - **`XUAT Cache`** is ALWAYS pinned at **Slot #1 (top)**.
  - Any pinned external engine automatically moves to the **top directly below `XUAT Cache`** (preserving order among pinned engines); unpinned enabled engines sit below them.
  - Clicking `📌` immediately re-packs the card stack in place without destroying widget state or losing scratchpad text!
- **Custom Engine Ordering (`mtl_engine_order: List[str]` in `misora_config.json`):**
  - Default order: `["Google", "DeepL", "Local / Sugoi", "Custom Offline HTTP", "ATLAS V14 (32-bit Bridge)", "LLM / OpenAI"]` (plus `"Custom Offline CLI"` in Batch 5).
  - Reorder via:
    1. Right-click card header -> **`Move Up`** / **`Move Down`**, AND
    2. Compact **`▲` / `▼`** order controls in `Options -> MTL & XUAT Settings` (`ENABLED MTL ENGINES` list).
  - Effective visual order is deterministic: `["XUAT Cache"] + [pinned engines in user order] + [unpinned enabled engines in user order]`.

---

## 4. Batch 3 — `MECAB-02` & `Q-18` (Independent Wakati, Full-JP Romaji Ruby & Dialogue Preview Ruby)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 3 — MECAB-02 independent Wakati/full-JP Romaji Ruby and Q-18 Dialogue Preview Ruby`

- **Independent `Wakati` (`core/mecab/{config,formatter,runtime}.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/dual_view.py`, `ui/mixins/bottom_dock.py`, `ui/dialogs/options_tabs/mecab_glossary_tab.py`):**
  - `READING_TARGETS = ("none", "hiragana", "katakana", "romaji")` + `wakati: bool = False` + `ruby_scope: str = "kanji_only"` (`"kanji_only"` | `"all_japanese"`), with automatic backward-compatible migration (`reading_target="wakati"` -> `reading_target="none", wakati=True`).
  - `MecabToken.word_break_after: bool = False` renders visual `word_gap_px` in `RubyCanvasView` and single space in inline text while preserving `"".join(t.surface for t in tokens) == original == clean_text`.
  - `ruby_scope == "all_japanese"` attaches Romaji/kana readings above Kanji + Hiragana + Katakana while preserving `kanji_only` Furigana as an option.
- **`Q-18` Game-Style Dialogue Preview Ruby (`ui/preview_ruby.py` NEW, `ui/kernels/theme_style_kernel.py` / `box_edit_kernel.py`):**
  - Render NGUI `[rub:ruby]base[/rub]` (and optional render-only MeCab Ruby in Preview) directly onto `dialogue_preview_canvas` inside the live auto-resizing `Normal`/`Feeling`/`Emphasis` frame, scaling ruby font size in lockstep with Tier Ruler auto-resize (`ruby_px = max(6, round(preview_font_px * 0.50))`), preserving `wrap="none"` bleed, `_sweep_cstyle_tags`, and synced `txt_dialogue_preview`.

---

## 5. Batch 4 — `PA-06` (`T-17`/`T-18`/`T-19`) & Desktop Ergonomics (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`, Issue G)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 4 — PA-06 4-scope Find & Replace, T-17/T-18/T-19 and T-05/T-06b/T-07/T-08/T-22 ergonomics`

- Symmetric 4 scopes (`Current File` default, `Opened Files`, `Selected Folder`, `Whole Game`) shared by Find & Replace; closing Search bar clears transient `"search_hit"` editor tags without clearing results + `Clear Highlights` button + WCAG-safe amber hit palette (Issue G).
- 4-stage pre-scan broad Replace All flow (`ui/replace_prescan_dialog.py` NEW): enumerate -> warn/narrow to Current File -> cancellable snapshot scan (`test_bugfix_w2a`) -> confirm & atomic write (`DEC-18`/`DEC-21`).
- `T-19` Select All includes Box 0 (`-1`) by default while preserving `BUGFIX-W1B` Box 0 Replace protection.
- `T-05` path validation cues, `T-06b` last-file/exit Save Project prompt, `T-07` 350 ms tooltip audit (`DEC-03`), `T-08` narrow-screen polish, and `T-22` `Project` vs `Game Folder` terminology.

---

## 6. Batch 5 — `PA-05c` (`T-11` / `T-13`) & `PA-05b2` (Open Issue #40)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 5 — PA-05c Tier-2 backup/Original Data (T-11/T-13) and PA-05b2 custom offline CLI plugin`

- `core/tier2_backup.py` (NEW, Rule 22): full `docs/specs/TIER2_BACKUP_CONTRACT.md` implementation matching all 3 golden SHA-256 vectors (`f536a5c9...`, `14f0857c...`, `8a8752a5...`), strict JSON v1 + `misora.pristine` manifest verification, 1:1 reconciliation excluding `_pa04_continuation`, crash-isolated atomic sidecar commit post-primary-save, and human-readable XUAT backup/revert (`T-13`).
- `ui/tier2_restore_dialog.py` (NEW, zero `import misora`): preview + confirmed Restore via `BoxSnapshotReplaceDelta` through `_apply_delta` in 1 Undo batch + Tier-2 provenance badge (`T-11`).
- `core/mtl_plugins/custom_cli_plugin.py` (NEW): optional `"Custom Offline CLI"` plugin reusing `core/win32_process.py` (`shell=False`, Win32 Job Object `KILL_ON_JOB_CLOSE`, S1 canonical identity trust, PE CUI validation, non-sandbox disclosure, zero bundled binaries) wired into `Options -> MTL & XUAT Settings` + Batch 2 MTL Drawer `⚙` / `📌` / rename / reorder support.

---

## 7. Batch 6 — `PERF-01` / `T-12` (Incremental Cache & Bounded Parallel XUAT + Search Scanning)

**Target Checkpoint Commit:** `perf(v1.6.1): batch 6 — PERF-01 / T-12 incremental cache and bounded parallel XUAT & search scanning`

- `core/xuat_index.py`: sequential deterministic discovery -> bounded `ThreadPoolExecutor` read/hash/decode/parse (`len >= 4`) -> deterministic index-order merge preserving `ScanHealth.PARTIAL`/`ERROR` and precedence.
- `core/search_engine.py`: bounded parallel search (`len >= 4`) respecting immutable open-doc snapshots (`test_bugfix_w2a`), fast cancellation, deterministic result ordering, and `(path, mtime_ns, size)` LRU cache (`MAX_SEARCH_FILE_CACHE = 256`) with save/replace invalidation.

---

## 8. Consolidated Final Gate (Chores Agent — ONE Pass After Batch 6)

1. Reconcile intentionally updated tests + add lean real-behavior tests for Batches 1–6 (including `Light -> Dark -> Light -> Dark` bidirectional theme sweep + Options Dark styling check, live split Dialogue+Preview Tier-Ruler auto-resize, MTL auto-translate/pin/reorder/gear/rename, `MECAB-02` + `Q-18`, `PA-06`, `PA-05c` + `PA-05b2`, `PERF-01` cold/warm timings).
2. Sync `CHANGELOG.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `TECHNICAL_SPEC.md`, `DECISIONS.md`, `MILESTONES.md`, `FEATURES.md`, and `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`.
3. Regenerate N-4 (`MISORA_SYMBOL_INDEX.md`) and verify `CHECK PASS`.
4. Run full 46+ headless CI suites + isolated Live Windows Tk suites (**1 process per suite**), Rule 22, AST zero-`import misora`, `0` new `.pyc`.
5. Push `release/v161-marathon` -> PR -> Hosted CI 3/3 GREEN (`ubuntu-latest`, `windows-latest`, `publish`) -> merge -> sync `D:\Misora-Editor`.
