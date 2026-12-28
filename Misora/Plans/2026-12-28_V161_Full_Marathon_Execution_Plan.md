# Misora Editor — `v1.6.1` Full Marathon Detailed Implementation Plan (Rev 2 — Live-Source Verified)

- **Date:** 2026-12-28 (Asia/Jakarta)
- **Status:** DETAILED IMPLEMENTATION PLAN (Rev 2 — Live-Source Verified against `main@34f6521945f2398203b51a0d2f1e9a69b9cc3597`)
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main@34f6521945f2398203b51a0d2f1e9a69b9cc3597` (`__version__ = "1.6.0"`, post-PR #81 `56a83618`, `ai-slices@3843fb90`, 46 registered CI suites)
- **Isolated Worktree & Branch:** `D:\Misora-Editor-v161` on branch `release/v161-marathon` branched off `origin/main` (`34f6521945f2398203b51a0d2f1e9a69b9cc3597`). Never mutate `D:\Misora-Editor` destructively.
- **Versioning (`DEC-31`):** Single 3-segment bump `1.6.0` -> `1.6.1` in Batch 1 (one consolidated release PR to `main`).

---

## 0. Critical Live-Source Audit Catches (Read Before Touching Code)

Direct inspection of `ImaterialC/Misora-Editor@34f65219` surfaced **6 non-obvious traps** that MUST be honored across the marathon:

1. **Official `85 CHANGE_WINDOW` Mapping (`core/adv_commands.py:155`):**
   - Verified authoritative enum from `Assembly-CSharp.dll` (`53a366fd...`) and locked in `core/adv_commands.py`:
     - **`1 = "Normal"`** (rounded cream/white box with thin gold border & corner ornaments)
     - **`2 = "Feeling"`** (wavy/scalloped cloud-like thought bubble with callout dots/tail)
     - **`3 = "Emphasis"`** (spiky/jagged shout burst bar with sharp angular tail)
   - *Trap avoided:* Earlier informal notes inverted `2` and `3`. All UI dropdowns, tooltips, `core/adv_edits.py` values, and `assets/preview_frames.py` frame renderers MUST obey `WINDOW_NAMES = {1: "Normal", 2: "Feeling", 3: "Emphasis"}`.
2. **Pure Pillow Preview Guard (`NO-02`, `tests/test_v15_s03_all_script_preview_paste.py`):**
   - `Guard 2` scans `misora.py` and `assets/preview_frames.py` with `re.compile(r"AtlasAdv\.(?:png|jpg|unity3d|asset)|Image\.open\([^)]*AtlasAdv", re.IGNORECASE)` and fails if matched.
   - *Design rule:* Render all 3 adaptive frames (`Normal` / `Feeling` / `Emphasis`) using **pure Pillow 4× supersampled anti-aliased drawing** inside `assets/preview_frames.py`, faithfully recreating the visual silhouettes without hardcoding any `AtlasAdv` filename/load call in `assets/preview_frames.py` or `misora.py`. **NEVER delete, move, or reject any user local research/datamine files.**
3. **Preview Mode Suppresses `_current_adv_state()` (`ui/kernels/adv_host_kernel.py` / `misora.py`):**
   - `_current_adv_state()` returns `None` whenever `var_preview_compiled.get()` is `True`.
   - *Design rule:* Add a dedicated read-only helper `_effective_preview_window_type()` (and `_effective_preview_adv_state()`) so Dialogue Preview can read the active box's resolved `85 CHANGE_WINDOW` (`1 | 2 | 3`, defaulting to `1` on Default/Unknown/Mixed/Box 0/plain text) without re-enabling clean-Dialogue calibrated ruler overlays in Preview mode.
4. **Post-`v1.6.0` Modular Kernel & Options-Tab Layout (`Wave E2/E3/E4`):**
   - `misora.py` is now a ~3,140-line facade delegating to **13 kernels** under `ui/kernels/` (`adv_host_kernel.py`, `box_clipboard_raw_kernel.py`, `box_edit_kernel.py`, `document_io_kernel.py`, `glossary_host_kernel.py`, `lifecycle_prefs_kernel.py`, `mtl_host_kernel.py`, `persistence_kernel.py`, `replace_kernel.py`, `theme_style_kernel.py`, `undo_kernel.py`, `word_wrap_kernel.py`, `xuat_host_kernel.py`).
   - `ui/dialogs/options_modal.py` delegates to **5 tabs** under `ui/dialogs/options_tabs/` (`appearance_tab.py`, `paths_tab.py`, `mtl_xuat_tab.py`, `mecab_glossary_tab.py`, `ai_log_tab.py`), with `CATEGORIES` locked to exact 5 tuples (`appearance`, `paths`, `mtl`, `ai_quick_launch`, `debug`) and zero `"Offline Plugins"` label.
5. **Strict `MOD-01..13` Mixin AST Locks (`ui/mixins/*`):**
   - Preserve exact 9-mixin MRO (`ChromeMixin`, `PanelsMixin`, `BottomDockMixin`, `SideDrawerMixin`, `SpeakerAutocompleteMixin`, `AllScriptViewMixin`, `ShellIntegrationMixin`, `MtlDrawerMixin`, `SearchReplaceMixin`, `tk.Tk`) and callable-count / `tk.*Var` AST locks (`ChromeMixin` 16/16, `PanelsMixin` 13/2, `AllScriptViewMixin` 55, `MtlDrawerMixin` 26/3/1, `ShellIntegrationMixin` 27/5, etc.).
   - *Design rule:* Host ALL new UI components/helpers (custom dark menubar, inline ADV controls, Preview Ruby renderer, Tier-2 restore dialog, broad Replace pre-scan dialog) in **dedicated `ui/` or `ui/kernels/` modules** rather than adding methods or `tk.*Var` declarations inside locked `ui/mixins/*` classes.
   - *Rule 22 & Zero Runtime `import misora`:* Zero module-scope `import misora` inside `ui/**` (route mockable host symbols via `ui/legacy_seam.py`); `import core` must load neither `tkinter` nor `UnityPy`; `core/story_worker.py` must retain 0 `core.*` imports.
6. **Non-Negotiable Safety & Standing Rules:**
   - **NEVER** delete, move, or reject any user datamine, research, or local asset files.
   - **NO** aggressive/paranoid lock banners or loud `ADV unlocked` buttons.
   - **Exact Tier-2 Golden Vectors (`docs/specs/TIER2_BACKUP_CONTRACT.md`):** `source_group_sha256`, `committed_group_sha256`, and `original_payload_sha256` MUST match the 3 exact SHA-256 golden vectors already pinned by `tests/test_pa05a_headless_contract.py::test_tier2_golden_vectors`.
   - **Python 3.12 Hygiene:** Run all commands with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning` (`0` new `.pyc` files).

---

## 1. Marathon Execution Architecture (Code-First Batches -> Single Final Gate)

- **Batches 1–5** run sequentially via **Smart Agent** on `D:\Misora-Editor-v161` (`release/v161-marathon`).
- **Per-Batch Fast Gate ONLY (No full unittest matrix between batches):**
  1. BOM-safe UTF-8-SIG in-memory compile across all modified/added `.py` files (`py -3.12 -B -W error::SyntaxWarning`)
  2. AST check: zero runtime module-scope `import misora` inside `ui/**`
  3. Fresh-process Rule 22 check (`import core` loads neither `tkinter` nor `UnityPy`, and `core/story_worker.py` has 0 `core.*` imports)
  4. `0` new `.pyc` files
  5. **ONE local checkpoint commit per batch** (no push, no N-4 regen, no changelog/ledger edits between batches)
- **Single Consolidated Final Gate (Chores Agent — ONE pass after Batch 5):** Reconcile intentionally updated tests + add lean real-behavior tests for Batches 1–5 -> run all 46+ headless CI suites + isolated Live Windows Tk suites (1 process per suite!) -> sync docs & roadmap ledger -> regenerate N-4 (`CHECK PASS`) -> push -> Hosted CI 3/3 GREEN -> PR & merge.

---

## 2. Batch 1 — `v1.6.1` Desktop UI/UX Overhaul (Highest Priority)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 1 — inline ADV controls, adaptive preview frames, ruler tooltips, Ctrl+wheel nav & dark menubar`

### 2.1 Version Bump (`DEC-31`)
- `__init__.py`: bump `__version__ = "1.6.0"` -> `"1.6.1"`.

### 2.2 Remove Cluttered ADV Chrome & Relocate Inline Beside `Actor:`
- **Files:** `ui/adv_inspector.py`, `ui/mixins/panels.py` (respect 13/2 AST lock), `ui/dual_view.py`, `ui/kernels/adv_host_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`, `ui/dialogs/options_tabs/appearance_tab.py`, `misora.py`.
- **What is REMOVED from the editor workspace:**
  1. The full-width ADV strip (`Size Default (~23) | Window Default (~Normal)`) packed inside `dual_target_frame` above `ruler_clean`.
  2. The loud blue `ADV unlocked` / `ADV locked ▾` menu button.
  3. The full-width collapsible Details panel (`Segment 1 · UID ...` + `Close` button) and full-width inline edit box that pushed `ruler_clean` and `txt_dialogue` downward.
- **New Inline Placement on the `Actor:` Metadata Row (`speaker_view_row`):**
  - Keep `PanelsMixin`'s exact 13-callable / 2-`tk.*Var` AST lock intact by instantiating `self.adv_inspector = AdvInspector(self)` cleanly and having `AdvInspector.__init__` mount directly inside `app.speaker_view_row` (falling back gracefully to `app.dual_target_frame` only if a headless stub lacks `speaker_view_row`).
  - Layout on `speaker_view_row` (left to right):
    - `Actor:` `[ entry_speaker ]` `[ ▼ ]` `[ 📌 ]`
    - Compact vertical separator
    - `Size` `[ 23 ▼ ]` — compact MS Word-style inline field/combobox (`width=5`, narrow dropdown footprint matching `Actor`). Accepts preset picks `(18, 20, 23, 28, 30, 32, 38, 40, 45, 50, 60)` or typed integer `4..100` (canonical decimal, no spaces/leading zeros).
    - `Type:` `[ Normal ▼ ]` — compact narrow dropdown (`width=9`) listing `Normal`, `Feeling`, `Emphasis` (`WINDOW_NAMES = {1: "Normal", 2: "Feeling", 3: "Emphasis"}`).
    - Existing right-side metadata (`lbl_voice_cue` `vo_adv_...`, `lbl_segs_badge` `[N segs]`).
- **Calm Double-Click Editing Contract (No Aggressive Lock):**
  - **Resting state (default):** `Size` and `Type` render calmly as compact non-intrusive widgets (`23`, `Normal`, subtle dropdown glyph `▾`). Default/assumed values use WCAG-safe muted fg; explicit `Script`/`Inherited` values use normal fg; unsaved edits show a crisp `*` suffix + theme accent; `Invalid`/`Mixed`/`Unknown` show warning accent. Single-click focuses without triggering edits or popups; plain `<MouseWheel>` does **NOT** change values accidentally.
  - **Rich Hover Tooltips (350 ms `ToolTip`, replacing the deleted Details panel):**
    - Hovering `Size` or `Type` shows a structured multi-line tooltip dynamically updated on `refresh()`:
      - For `Type:`: starts with `"Dialogue message-box frame type (Normal / Feeling / Emphasis)"`.
      - Effective status (`Default (~23)` / `38 · Script` / `38 · Inherited` / `Invalid` / `Mixed` / `Unknown` + `Unsaved` diff if changed from saved baseline).
      - Per-segment technical provenance from `describe_sources(state, command)` (`Segment 1 · UID ... · [row] UID args · projected boxes #first–#last`), branch/inline-size uncertainty notices, active edit scope (`This box only` / `Shared`), and `"Double-click to edit"` (or eligibility refusal reason when read-only).
  - **Double-Click Activation (`<Double-Button-1>`, `<Return>`, `<space>`):**
    - Runs `app._adv_flush()` and `app._adv_availability(command)` (`assess_adv_scopes()`).
    - If `adv_command_editing` is disabled in `Options & Settings -> Appearance`: shows calm status/toast message (`"Native ADV editing is disabled — enable in Options → Appearance"`) without popping an aggressive modal or showing lock banners.
    - If eligible: swaps/activates the narrow inline combobox (`state="normal"` for `Size`, `state="readonly"` for `Type`) and posts the narrow dropdown immediately (`event_generate("<Down>")` / Tk combobox popdown).
    - **Commit & Scope Resolution:**
      - Default scope preference `adv_default_edit_scope` (`"local"` = `This box only`, default; or `"shared"` = `Shared setter`) is persisted in `misora_config.json` and configured in **`Options & Settings -> Appearance & Customize`** (`ui/dialogs/options_tabs/appearance_tab.py`) alongside `Allow editing Size and Window in story dialogue`.
      - When target is dedicated single-box -> edits existing setter (`"replace"`).
      - When target is Default or shared and configured scope is `"local"` (or `"shared"` is blocked by a locked sibling/branch while `"local"` is ok) -> proposes `plan_local_adv_override()` (`This box only`) and commits directly upon dropdown selection or `<Return>`, returning to calm resting display!
      - When target is shared and configured scope is `"shared"` -> displays a clean, focused confirmation dialog (`"Apply Size 38 to shared boxes #1–#4? (3 other boxes affected)"` with `Apply to All`, `This Box Only` fallback if local is eligible, and `Cancel`) before committing.
      - `<Escape>` or `<FocusOut>` cancels cleanly without mutating AST, dirty flags, or Undo journal.
      - All commits continue using atomic `_apply_native_adv()` -> `_commit_adv_change()` -> `DocumentRecordsDelta` (`native_adv` / `native_adv_override`) and command-only XUAT suppression unchanged!
  - **Dual View Alignment Cleanup (`ui/dual_view.py`):**
    - In `_sync_source_ruler_alignment()`, only count `inspector` if `inspector.master is app.dual_target_frame` and `inspector.winfo_manager() == "pack"`, so relocating `AdvInspector` onto `speaker_view_row` never adds phantom spacer height to Dual View Source!
  - **Backward-Compatible Method Surface:** Preserve `AdvInspector.refresh(...)`, `AdvInspector.hide()`, `AdvInspector.open(command)`, `AdvInspector.cancel_edit()`, `AdvInspector.close()`, `describe_sources()`, and `ruler_help()` cleanly so callers in `ui/kernels/adv_host_kernel.py` and `misora.py` stay cohesive.

### 2.3 Adaptive Dialogue Preview Frames (`Normal` / `Feeling` / `Emphasis`)
- **Files:** `assets/preview_frames.py`, `assets/__init__.py`, `ui/kernels/theme_style_kernel.py` (or `ui/kernels/box_edit_kernel.py` where `_render_dialogue_preview_frame` lives), `ui/kernels/adv_host_kernel.py`, `misora.py`.
- **Pure Pillow 4× Supersampled Frame Renderers (`assets/preview_frames.py`, strictly zero `AtlasAdv` references per `NO-02`):**
  - Add `get_dialogue_frame_image(width: int, height: int, window_type: int = 1, *, master: Optional[tk.Widget] = None) -> Optional[tk.PhotoImage]` (root-scoped LRU cache `MAX_PREVIEW_CACHE = 128`, preserving `get_dialogue_capsule_image()` as the `window_type == 1` path):
    1. **`window_type == 1` (`Normal`):** Rounded warm cream-white capsule (`#F8F6F0`), thin champagne-gold outer border (`#C8A86B`), crisp white inner rim, and subtle diamond/corner gold ornaments at all four corners.
    2. **`window_type == 2` (`Feeling`):** Wavy/scalloped soft cloud-white bubble (`#F7F8FC`) built from overlapping anti-aliased scalloped arcs along top/bottom/sides with soft gold-silver outline (`#C2B496` / `#D6CBAF`), clean interior fill ensuring full text legibility, and small trailing cloud callout circles on the lower edge.
    3. **`window_type == 3` (`Emphasis`):** Dramatic jagged/spiky burst frame (`#FFFFFF`) with crisp angular radiating spikes along the perimeter edges, gold-amber outer stroke (`#C8A86B`) + bright inner edge (`#F4ECE0`), and a sharp diagonal lightning/shout tail, keeping an unobstructed rectangular inner safe area for text legibility.
- **Host Preview Wiring:**
  - Add `_effective_preview_window_type(self) -> int` on `adv_host_kernel.py` / `MisoraApp`: resolves `resolve_document_adv_state(doc)` for `current_box_idx` even when `var_preview_compiled.get()` is `True`, returning `1`, `2`, or `3` via `effective_value(state, CHANGE_WINDOW)` (defaulting to `1` on Box 0, plain text, Mixed, Unknown, or Invalid).
  - In `_render_dialogue_preview_frame()`: fetch `wtype = self._effective_preview_window_type()`, draw `get_dialogue_frame_image(frame_w, frame_h, window_type=wtype, master=canvas)`, preserve the rose-pink `#C24270` nameplate (omitted for narration), unclipped pink `▼`, `wrap="none"` bleed, and `_sweep_cstyle_tags()`.
  - Also re-render Preview immediately if `Type` or `Size` is edited while Preview is active (or switched on right after editing).

### 2.4 Dynamic Hover Tooltips on Tier Ruler (`ui/dialogue_ruler.py`)
- **Files:** `ui/dialogue_ruler.py`, `ui/kernels/theme_style_kernel.py` / `adv_host_kernel.py`.
- **Implementation:**
  - Add `attach_ruler_tooltip(canvas, app)` / `format_ruler_zone_tooltip(x, origin, widths, result, adv_state)` in `ui/dialogue_ruler.py` using `ui.widgets.create_tooltip(..., delay_ms=350)` with clean teardown on `<Destroy>`.
  - Store the latest drawn `(origin, widths, result, adv_state)` geometry snapshot on the canvas (`canvas._ruler_hover_meta`), and update tooltip text dynamically on `<Motion>` (throttled by zone change so no flicker):
    - **Active hovered zone header:** e.g., `Zone: Tier 1 (≤57d · 3L safe)` / `Zone: Tier 2 (58–60d · 3L mild shrink)` / `Zone: Tier 3 (61–67d · 4L)` / `Zone: Tier 4 (68–72d · 4L)` / `Zone: Tier 5 (73–96d · 5L / 97–115d · 5L / 116–144d · 6L)` / `Zone: >144d (Out of calibrated model)`.
    - **Full threshold legend:** `Steps: 57d (3L) · 60d (3L) · 67d (4L) · 72d (4L) · 96d (5L) · 115d (5L) · 144d (6L)`.
    - **Highlight legend:** `Amber (>57d) = mild horizontal shrink | Red (>60d) = heavy shrink / overflow risk | Underline (Line 4+) = vertical shrink trigger (3L–6L)`.
    - **Legacy/All Script fallback (`ruler_cont`):** Explains `54d / 59d / 66d / 74d / 75+d` and `3L–5L+` tiers clearly.

### 2.5 `Ctrl + MouseWheel` Box Navigation (Including Box 0)
- **Files:** `ui/kernels/box_edit_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py` (`_bind_shortcuts`), `ui/dual_view.py`, `misora.py`.
- **Implementation:**
  - Add `_on_ctrl_mousewheel_nav(self, event: tk.Event) -> str`:
    - Guards: ignore if `subtitle_session` is active, no `current_doc`, modal grab active on another window (`self.grab_current() not in (None, self)`), or `_raw_edit_mode` is active.
    - Direction: `event.delta > 0` (or X11 `event.num == 4`) -> `self.on_prev_box()`; `event.delta < 0` (or X11 `event.num == 5`) -> `self.on_next_box()`.
    - **Box 0 Parity:** Verify `on_prev_box()` steps cleanly from `Box #1` (`current_box_idx == 0`) into **Box 0** (`is_box0_active = True`) whenever `doc.has_metadata()` is True, and `on_next_box()` steps cleanly from **Box 0** into `Box #1` (`current_box_idx = 0`) — both in Dialogue page view AND All Script view!
    - Bind `<Control-MouseWheel>` (and `<Control-Button-4>` / `<Control-Button-5>` on X11) via `bind_class("MisoraShortcuts", ...)` AND explicitly on `txt_dialogue`, `txt_dialogue_preview`, `dialogue_preview_canvas`, `txt_box0_summary`, `entry_box0_title`, `entry_box0_subtitle`, `txt_quick_edit`, `cont_canvas`, `txt_all_script`, and `dual_view` source widgets, returning `"break"` so native scroll does not also fire.
    - Ensure `AdvInspector._wheel()` checks `event.state & 0x0004` (Control) and delegates to `_on_ctrl_mousewheel_nav` instead of swallowing it.

### 2.6 Dark Mode Polish (Custom Dark Menubar + Calmed Dark Accents)
- **Files:** `ui/dark_menubar.py` (NEW, zero `import misora`), `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`, `assets/icon.py`, `misora.py`.
- **Custom Dark Menubar (`ui/dark_menubar.py`):**
  - Build `DarkMenuBar(tk.Frame)` wrapping the existing top-level `tk.Menu` cascade objects (`File`, `Edit`, `View`, `Tools`, `Translator`, `Help`) without modifying `ChromeMixin`'s 16-callable / 16-item AST lock.
  - **Dark Mode (`not app._is_light_theme()`):**
    - Detach the jarring bright white Win32 native menubar (`app.configure(menu="")`) and pack `app._dark_menubar` at top of root (`side="top", fill="x"`, before main container).
    - Style bar items with `bg=t["bg_dark"]`, `fg=t["fg_text"]`, hover/open `bg=t["highlight_bg"]`, subtle 1 px bottom hairline `t["border"]`.
    - Recursively theme all attached `tk.Menu` popups (`bg=t["bg_panel"]`, `fg=t["fg_text"]`, `activebackground=t["highlight_bg"]`, `activeforeground=best_contrast_fg(...)`, `disabledforeground=t["fg_muted"]`, `selectcolor=t["misora_pink"]`, `bd=1`, `relief="solid"`).
    - Support click-to-open, hover-across-headers while open, `<Alt-f/e/v/t/h>` mnemonics, `<Escape>`, and outside-click dismissal cleanly without leaking grabs!
  - **Light Mode (`app._is_light_theme()`):**
    - Hide `app._dark_menubar` (`pack_forget()`) and restore native `app.configure(menu=app.menubar)` cleanly, resetting popup `tk.Menu` colors to crisp Light theme values.
- **Calm Dark Mode Accents (`assets/icon.py`, `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`):**
  - Refine dark theme button/tab/active surface tones (`Misora Classic (Dark)` and `Midnight Violet (Dark)`):
    - Tone down loud hot-pink/neon fills on `Pink.TButton`, active tabs (`bottom_dock`, `side_drawer`), active toggles (`btn_raw_text_mecab`, `btn_dual_view`), and selection chrome to calmer desaturated plum/amethyst accents (e.g. `#6D4678` resting, `#7E538B` hover, `#5A3964` pressed, `#F4EFF8` text — WCAG AA >= 6.0:1), reserving brighter `misora_pink` for small icons, caret, and thin active borders.
    - Keep `THEME_PRESETS` count == 4 and verify every Light & Dark preset passes `wcag_contrast_ratio >= 4.5` across all roles (`Panel.TLabel`, `Panel.TCheckbutton`, `Panel.TRadiobutton`, `Treeview`, All Script 4-state cards, `contrast_safe_accent_fg()`).

---

## 3. Batch 2 — `MECAB-02` & `Q-18` (Independent Wakati, Full-JP Romaji Ruby & Dialogue Preview Ruby)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 2 — MECAB-02 independent Wakati/full-JP Romaji Ruby and Q-18 Dialogue Preview Ruby`

### 3.1 `MECAB-02` — Independent `Wakati` + Full-Japanese Ruby Scope
- **Files:** `core/mecab/config.py`, `core/mecab/formatter.py`, `core/mecab/runtime.py`, `core/mecab/__init__.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/dual_view.py`, `ui/mixins/bottom_dock.py` (check AST locks before adding anything; put heavy logic in helpers!), `ui/dialogs/options_tabs/mecab_glossary_tab.py`.
- **Config Schema (`core/mecab/config.py`):**
  - Update `READING_TARGETS = ("none", "hiragana", "katakana", "romaji")` with labels `{"none": "None (No Reading)", "hiragana": "Hiragana", "katakana": "Katakana", "romaji": "Romaji"}`.
  - Add `RUBY_SCOPES = ("kanji_only", "all_japanese")` with labels `{"kanji_only": "Kanji Only (Furigana)", "all_japanese": "All Japanese Text (Kanji + Kana)"}`.
  - Add fields to `MecabConfig`:
    - `wakati: bool = False`
    - `ruby_scope: str = "kanji_only"`
  - **Backward-Compatible Deserialization (`MecabConfig.from_dict()`):**
    - If legacy config has `"reading_target": "wakati"` and `"wakati"` is absent -> cleanly migrate to `reading_target="none", wakati=True`!
    - Unknown/non-bool `wakati` defaults `False`; unknown `ruby_scope` defaults `"kanji_only"`.
  - Update `config_signature` and `MecabRuntime._cache_key_for_locked()` to include `(reading_target, wakati, ruby_scope)` so toggling Wakati or Ruby Scope never returns stale cached tokens!
- **Tokenization & Formatting (`core/mecab/formatter.py`):**
  - Add `_JP_KANA_OR_KANJI_RE` covering Kanji (`_KANJI_RE`) + Hiragana (`\u3041-\u309f`) + Katakana (`\u30a1-\u30ff`, `\uff66-\uff9f`).
  - Add `word_break_after: bool = False` (default `False`) to `MecabToken` so Wakati word boundaries are represented **purely as presentation metadata** while preserving the ironclad invariant:
    `"".join(t.surface for t in result.tokens) == original_text == result.clean_text`!
  - Update `split_okurigana_token(surface, reading, reading_target, *, ruby_scope="kanji_only")`:
    - If `reading_target in ("none", "wakati")`: return `[MecabToken(surface=surface)]`.
    - If `ruby_scope == "kanji_only"`: preserve exact existing okurigana-stripping Kanji-only logic (unchanged!).
    - If `ruby_scope == "all_japanese"`:
      - If `_JP_KANA_OR_KANJI_RE.search(surface)`:
        - Resolve kana reading: use `reading` if non-empty, else if surface itself contains kana (and no kanji) use `surface` as kana reading!
        - Convert via `convert_reading(resolved_reading, reading_target)`.
        - If converted is non-empty and (for `hiragana`/`katakana`, differs from surface OR for `romaji`, always attach Romaji above Hiragana/Katakana/Kanji!): emit `MecabToken(surface=surface, reading=converted, has_ruby=True)`.
        - For pure ASCII/digits/punctuation/protected/whitespace: emit `MecabToken(surface=surface, has_ruby=False)`.
  - Update `format_mecab_text(..., reading_target="hiragana", wakati=False, ruby_scope="kanji_only", ...)`:
    - Maintain 100% compatibility if caller passes legacy `reading_target="wakati"` (internally treat as `reading_target="none", wakati=True`).
    - When `wakati=True`: mark `word_break_after=True` on the final token emitted for each non-empty MeCab morpheme when followed by another non-newline/non-whitespace/non-protected morpheme.
  - Update `format_inline_tokens(tokens, reading_target, *, wakati=False)`:
    - Emit `surface(reading)` when `has_ruby and reading`, else `surface`, and append `" "` after tokens with `word_break_after=True` when `wakati=True` (or legacy `reading_target == "wakati"`).
- **Ruby Layout & Canvas Spacing (`ui/ruby_layout.py`, `ui/ruby_view.py`):**
  - Add `word_gap_px: float = 0.0` to `RubyLayoutMetrics`. When a token has `word_break_after=True` and `word_gap_px > 0`, advance cursor `x += word_gap_px` after that token (never inserting space characters into `token.surface`!).
  - `extract_selected_surface()` continues returning verbatim clean Japanese source text (`clean_text` parity, DEC-26); `extract_selected_inline()` respects Wakati spacing + readings.
- **UI Wiring (`ui/dual_view.py`, `ui/mixins/bottom_dock.py`, `ui/dialogs/options_tabs/mecab_glossary_tab.py`):**
  - Update `want_ruby` check in `ui/dual_view.py` and `ui/mixins/bottom_dock.py`:
    `want_ruby = bool(is_mecab and cfg is not None and cfg.render_style == "ruby" and cfg.reading_target != "none")` (so **Ruby + Wakati** renders true above-text Ruby with visual word gaps!).
  - Pass `word_gap_px = max(4.0, base_font_size * 0.45)` into `RubyCanvasView` when `cfg.wakati` is `True` (else `0.0`).
  - Update `ui/dialogs/options_tabs/mecab_glossary_tab.py` to expose:
    - `Reading:` (`None`, `Hiragana`, `Katakana`, `Romaji`)
    - `Ruby Scope:` (`Kanji Only`, `All Japanese Text`)
    - Checkbox: `Word spacing (Wakati)` — works independently with Ruby, Inline, or `Reading = None`!

### 3.2 `Q-18` — Game-Style Above-Kanji Ruby in Dialogue Preview
- **Files:** `ui/preview_ruby.py` (NEW — pure parser & Canvas ruby renderer, zero `import misora`), `ui/kernels/theme_style_kernel.py` / `box_edit_kernel.py` (`_render_dialogue_preview_frame`), `misora.py`.
- **Behavior:**
  - Parse NGUI `[rub:ruby_text]base[/rub]` tags alongside standard NGUI styling (`[b]`, `[i]`, `[u]`, `[s]`, `[RRGGBB]`, `[RRGGBB-RRGGBB]`, `[-]`, `[sup]`/`[sub]`) into structured styled runs (`PreviewRubyRun(base, ruby, bold, italic, underline, strike, fg, scale)`).
  - When the active Dialogue box in Preview mode contains `[rub:...]...[/rub]` tags (or when MeCab render-only toggle is ON with Ruby style in Preview):
    - Render the dialogue lines directly onto `dialogue_preview_canvas` inside the active adaptive frame (`Normal` / `Feeling` / `Emphasis` from Batch 1) with true small centered ruby text positioned directly above each base span (`ruby_font_size = max(7, round(d_sz * 0.52))`), honoring `wrap="none"` right/bottom bleed past the calibrated frame and WCAG-safe contrast!
    - Keep `txt_dialogue_preview` populated in sync (hidden or underlying mirror) so existing tests inspecting `txt_dialogue_preview` text/tags and `_sweep_cstyle_tags` remain green, and ensure zero red overflow markers appear in Preview (`test_v15_s11b`).
  - When a box has NO `[rub:...]` tags and MeCab is OFF, keep the fast existing `txt_dialogue_preview` path intact for zero latency overhead.

---

## 4. Batch 3 — `PA-06` (`T-17`/`T-18`/`T-19`) & Desktop Ergonomics (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`, Issue E/G)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 3 — PA-06 4-scope Find & Replace, T-17/T-18/T-19 and T-05/T-06b/T-07/T-08/T-22 ergonomics`

### 4.1 `PA-06` (`T-18`) — Symmetric 4-Scope Find & Replace + Persistent Search Highlight Fix (Issue G)
- **Files:** `ui/mixins/search_replace.py` (respect AST locks; delegate new helpers to `ui/kernels/replace_kernel.py` / `ui/replace_prescan_dialog.py`), `ui/kernels/replace_kernel.py`, `ui/theme_utils.py`, `misora.py`.
- **Symmetric 4 Scopes (`SEARCH_SCOPES = ("Current File", "Opened Files", "Selected Folder", "Whole Game")`):**
  - Default scope: `"Current File"` (explicit `T-18`, never silently scanning whole game on first open).
  - Both Find (`Ctrl+F`) and Replace (`Ctrl+H`) share the exact same 4 scope values; Find remains strictly read-only.
  - Normalize legacy scope strings (`"Current File"`, `"Open Files"` -> `"Opened Files"`, `"Project Folder"` -> `"Whole Game"`, `"Folder"` -> `"Selected Folder"`) gracefully for backward compatibility.
- **Search Highlight Hygiene (Issue G):**
  - Closing the Search/Replace bar (`on_hide_search` / `<Escape>`) automatically clears transient `"search_hit"` highlight tags from active editors without clearing the Search Results list!
  - Add a compact `Clear Highlights` action in Search Results header (clears editor `"search_hit"` tags only, preserving results; clicking any result re-applies highlight on that match).
  - Use a distinct, WCAG AA >= 4.5:1 amber/gold search-hit palette (`bg=#FFE58F / fg=#1F1700` Light; `bg=#5C4408 / fg=#FFF3C4` Dark) clearly distinct from purple app accents and `line_overflow` tags.

### 4.2 `T-17` — 4-Stage Pre-Scan Broad Replace All Warning
- **Files:** `ui/replace_prescan_dialog.py` (NEW, zero `import misora`), `ui/kernels/replace_kernel.py`, `core/search_engine.py`.
- **4-Stage Flow for Broad Scopes (`Opened Files` with >1 file, `Selected Folder`, `Whole Game`):**
  1. **Stage 1 — Fast Candidate Enumeration:** Enumerate target file paths + dirty open-file count without parsing file contents. If `0` candidates, report cleanly and return.
  2. **Stage 2 — Pre-Scan Scope Warning & Narrowing Dialog (`ReplacePrescanDialog`):**
     - Displays exact scope name, candidate file count, dirty open-file warning (if any), and query/replacement preview.
     - Actions: **`Scan & Preview`**, **`Narrow to Current File`** (switches scope to `"Current File"` and runs immediately), or **`Cancel`**.
     - *Non-interactive/headless guard:* Bypass interactive modal only when `getattr(self, "_test_bypass_dialogs", False)` is True so existing automated tests remain deterministic.
  3. **Stage 3 — Cancellable Background Content Scan on Immutable Snapshots (`test_bugfix_w2a`):**
     - Scans candidate files off the Tk main thread using immutable open-doc snapshots (`_build_open_doc_snapshots`) and `threading.Event` cancellation, showing live file counter & Cancel button.
     - Summarizes exact matched files, total matches, locked boxes skipped, cross-segment skips, and unreadable/error files.
  4. **Stage 4 — Explicit Write Confirmation & Transactional Execution:**
     - Requires explicit confirmation before writing disk; runs existing atomic backup/write/rollback (`BulkFileDelta`), `DEC-18`/`DEC-21` stale-disk conflict skip, and provenance summary dialog.

### 4.3 `T-19` — Select All Includes Box 0 by Default (Preserving `BUGFIX-W1B`)
- **Files:** `ui/kernels/box_edit_kernel.py`, `ui/mixins/all_script_view.py`, `ui/pa01_layout.py`, `misora.py`.
- **Behavior:**
  - In `on_select_whole_story()` / `_on_select_all_boxes()`: when `self.current_doc.has_metadata()` is True, set `self._selected_boxes = {-1, *range(len(self.current_doc.boxes))}` (including Box 0 `-1` by default!).
  - Update selection count badges/toasts and All Script Box 0 card selection checkbox cleanly (`_refresh_as_visible_selection_slots()`, `_update_select_all_boxes_ui()`).
  - **Strict `BUGFIX-W1B` Guard:** Ordinary `on_replace_next()` and `on_replace_all()` MUST NEVER mutate Box 0 metadata records (`title` / `subtitle` / `summary`); `on_box_cut()` / `on_box_paste()` continue treating `-1` safely without corrupting metadata.

### 4.4 Ergonomics & Terminology (`T-05`, `T-06b`, `T-07`, `T-08`, `T-22`, Issue E)
- **`T-05` Cross-Framework Path Auto-Detect Validation (`core/setup_wizard.py`, `ui/dialogs/options_tabs/paths_tab.py`):**
  - Add pure validation helper `validate_configured_paths(...)` verifying existence, readability, non-reparse safety, and expected structure (`BepInEx\Translation\en\Text` for Game Folder, readable folder for Project/CDN/Backup), surfacing inline status cues (`OK` / `Missing` / `Symlink/Reparse blocked` / `Not a BepInEx root`) in `Paths & Folders` and `FirstRunSetupWizard`.
- **`T-06b` Close-Window / Last-File Save Project UX (`ui/kernels/document_io_kernel.py`, `ui/kernels/lifecycle_prefs_kernel.py`):**
  - Track workspace-session dirty flag (`_workspace_dirty`: set when open file list or workspace paths change after loading/saving a `.misora` project).
  - On closing the last file or exiting when an active `.misora` project has unsaved workspace changes (and all individual document dirty prompts have succeeded without Cancel), offer a clean non-intrusive `Save Project changes to <name>.misora? (Yes / No / Cancel)` prompt (defaulting cleanly and respecting `_test_bypass_dialogs` & `test_s2`/`test_s8a` cancel invariants).
- **`T-07` Selective 350 ms Tooltip Coverage (`ui/pa01_layout.py`, `ui/mixins/panels.py`, `ui/mixins/bottom_dock.py`, `ui/mixins/search_replace.py`):**
  - Audit all toolbar/header/dock/search controls and attach concise 350 ms `ToolTip`s via `create_tooltip(..., delay_ms=350)` to any remaining unlabeled icon/compact buttons, confirming `ToolTip.on_destroy()` cleanup on every widget (`DEC-03`).
- **`T-08` Narrow-Screen Ribbon Polish + Issue E (`ui/pa01_layout.py`, `ui/mixins/mtl_drawer.py`, `ui/xuat_cache.py`):**
  - Ensure `Prev`/`Next` navigation buttons, `Size`/`Type` inline controls, and MTL drawer `Refresh All` / card `Config` + status controls remain unclipped at narrow widths (`720px` snap-half & `125%` DPI).
  - **Issue E (Display-Only ATLAS Label):** Render `"ATLAS V14"` as the compact visible card header in the MTL drawer (moving `"(32-bit Bridge)"` into the hover tooltip/Options description) while keeping the internal engine identifier `"ATLAS V14 (32-bit Bridge)"` 100% unchanged across `MTL_ENGINES`, `MTLConfig`, `OfflinePluginRuntime`, and `misora_config.json`!
- **`T-22` `Project` vs `Game / Game Folder` Terminology:**
  - Standardize visible labels/tooltips across `Options -> Paths & Folders`, `FirstRunSetupWizard`, menus, and dialogs so **`Project` / `Workspace`** refers to the translator's working `.misora` project/folder and **`Game Folder`** refers to the game install / `BepInEx\Translation\en\Text` directory — preserving all JSON keys (`project_folder`, `xuat_search_roots`, etc.) for 100% config backward compatibility.

---

## 5. Batch 4 — `PA-05c` (`T-11` / `T-13`) & `PA-05b2` (Open Issue #40)

**Target Checkpoint Commit:** `feat(v1.6.1): batch 4 — PA-05c Tier-2 backup/Original Data (T-11/T-13) and PA-05b2 custom offline CLI plugin`

### 5.1 `PA-05c` (`T-11` & `T-13`) — Tier-2 `BackUp Translation` Sidecar, Original Data & Restore
- **Binding Spec:** `docs/specs/TIER2_BACKUP_CONTRACT.md` (100% strict compliance!).
- **New Pure-Stdlib Core Module:** `core/tier2_backup.py` (Rule 22: zero `tkinter`, zero `UnityPy`).
  1. **Canonical Hashing & Golden Vector Parity:**
     - `compute_bundle_key(rel_posix_path: str) -> str`: validates normalized slash-separated workspace-relative path (rejects absolute, `..`, `.`, empty, backslashes, NUL, links/reparse), returns lowercase SHA-256 hex.
     - `canonical_json_bytes(value: Any) -> bytes`: `json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")`.
     - `compute_group_sha256(kind, speaker, voice_cue, records, members) -> str`: `SHA256(b"misora.tier2.v1/group\x00" + canonical_json_bytes([kind, speaker, voice_cue, records, members]))`.
     - `compute_original_payload_sha256(speaker, segments) -> str`: `SHA256(b"misora.tier2.v1/original\x00" + canonical_json_bytes({"segments": segments, "speaker": speaker}))`.
     - Exact bit-for-bit match against all 3 golden vectors in `TIER2_BACKUP_CONTRACT.md` (`f536a5c9...`, `14f0857c...`, `8a8752a5...`).
  2. **Strict JSON v1 & `misora.pristine` Trust Manifest Validation:**
     - `parse_strict_json(raw_bytes: bytes, *, max_bytes=64*1024*1024, max_depth=16)`: rejects UTF-8 BOM, invalid UTF-8, trailing data, duplicate keys, `NaN`/`Infinity`, excessive nesting/size.
     - `validate_tier2_sidecar(data)` & `verify_pristine_manifest(manifest_bytes, expected_manifest_sha256, pristine_bytes_map)`: enforces `format == "misora.tier2"`, `version === 1` (int, not bool/float), `path_id` signed 64-bit int (not bool/float), `additionalProperties: false`, non-empty `assets`/`boxes`/`segments`, unique `asset_id`/`path_id`, exact `pristine_asset_sha256` recomputation from retained pristine bytes. Fail closed (`UNVERIFIED`) on ANY missing or mismatched proof.
  3. **Reconciliation & Lineage Tracking:**
     - `extract_document_groups(doc)` excluding tombstoned records and strictly excluding synthetic `_pa04_continuation` boxes (never assigning an inherited original to a continuation box).
     - `reconcile_tier2_originals(sidecar, pristine_doc, current_doc, committed_asset_bytes, ...)` enforcing strict 1:1 `source_group_sha256` <-> `committed_group_sha256` uniqueness (never breaking duplicate ties by ordinal or first match!).
  4. **Crash-Isolated Secondary Sidecar Writer:**
     - `write_tier2_sidecar_atomic(backup_dir, bundle_key, sidecar_obj, *, expected_prior_sha256=None)`: acquires per-destination lock -> writes private temp file in `<managed BackUp Translation>/` -> `flush()` + `os.fsync()` -> reads back & re-validates full schema + hashes -> `os.replace()` -> verifies final file; removes ONLY transaction-owned temp file on failure.
     - Hooked in `ui/kernels/persistence_kernel.py` ONLY *after* primary save & verification succeed (honoring `DEC-21` `stale_disk_diverged` and `DEC-18` first; secondary failure logs/notifies separately and NEVER rolls back or invalidates the primary save, nor alters `DEC-19` `_clearable_xuat_sets()`).
  5. **Human-Readable XUAT Backup & Selective Revert (`T-13`):**
     - `export_human_readable_xuat_backup(backup_dir, doc, orig_jp_map, ...)` & `parse_xuat_backup_for_revert(path)` in `core/tier2_backup.py`: writes/reads UTF-8 `JP=EN` files under managed `BackUp Translation/` with provenance metadata headers (encoding, bundle key, source SHA-256) compatible with PA-05a read-only discovery (`core/xuat_index.py`).
- **UI Integration (`T-11` Original Data & Tier-2 Restore):**
  - New `ui/tier2_restore_dialog.py` (zero `import misora`):
    - Side-by-side preview of proven original vs current actor and segmented dialogue, explicit per-box selection checkboxes, separate confirmation if the document is dirty, post-prompt state recheck (abort/re-preview if doc or selection changed), skipping locked/changed/ambiguous targets.
    - Builds lossless `BoxSnapshotReplaceDelta` retaining current `voice_cue`, `kind`, and `extra_args` while restoring verified `speaker`, `seg_texts`, and `raw_breaks`, applying through `MisoraApp._apply_delta(delta, reverse=False)` in ONE Undo batch (no implicit save/sync; Undo of Restore returns cleanly to the immediately preceding edit).
  - Update `ui/mixins/bottom_dock.py` / `ui/dual_view.py` (without violating AST locks; helper in `ui/tier2_restore_dialog.py`) to display Tier-2 provenance badge (`Tier-2 Verified` / `Session Snapshot (Tier-1)` / `Unverified`) and trigger Restore Preview + XUAT Backup/Revert (`Tools` / `BackUp Translation`).

### 5.2 `PA-05b2` — Optional Custom Offline CLI Translator Plugin (Issue #40)
- **Files:** `core/mtl_plugins/custom_cli_plugin.py` (NEW), `core/mtl_plugins/__init__.py`, `core/mtl_engine.py`, `core/win32_process.py`, `ui/dialogs/options_tabs/mtl_xuat_tab.py`, `ui/kernels/mtl_host_kernel.py`.
- **Architecture & Security (`DEC-25` Parity):**
  - Reuses **`core/win32_process.py`** (`shell=False`, Win32 `CreateProcessW` + `STARTUPINFOEXW` with `PROC_THREAD_ATTRIBUTE_JOB_LIST` `KILL_ON_JOB_CLOSE` + `IsProcessInJob` verification before `ResumeThread` on Windows; `subprocess.Popen(argv, shell=False, ...)` with process-group kill on POSIX).
  - **S1 Explicit Trust Bound to Canonical Identity:** `canonical_cli_identity(exe_path, args_template, protocol)` (non-resolving normalized path + args + protocol). Trust flag defaults `False`, clears automatically on ANY edit to executable/args/protocol, and is re-verified immediately before spawn (`consent_checker`).
  - **S2 Path & Binary Validation:** Non-reparse pre-normalization path validation (`validate_raw_user_path_no_reparse`), regular executable file check, PE CUI check on Windows (rejecting GUI exes/DLLs). Zero bundled binaries committed.
  - **Wire Protocol & Limits:**
    - Supports `json_stdin` (default: writes single UTF-8 JSON `{"text": ..., "source": ..., "target": ...}\n` to stdin, reads single UTF-8 JSON `{"translation": ...}` from stdout) or `plain_stdin` (writes raw UTF-8 text to stdin, reads UTF-8 translation from stdout).
    - Bounded 256 KiB stdin / 1 MiB stdout / 16 KiB scrubbed stderr, configurable timeout (default `30s`, clamped `1..300s`), `cancel_event` termination, and strict `TagMasker` marker integrity (`S8-MTL-001`).
  - **Options UI (`ui/dialogs/options_tabs/mtl_xuat_tab.py`):**
    - Add `"Custom Offline CLI"` engine tab inside existing `MTL & XUAT Settings` category (preserving exact 5 `CATEGORIES` and zero `"Offline Plugins"` label), with executable path browser, args input, protocol selector (`JSON stdio` / `Plain text stdio`), timeout, explicit S1 Trust checkbox, verbatim `NON_SANDBOX_DISCLOSURE`, and transactional `Save & Test` via `commit_mtl_config_transaction()`.

---

## 6. Batch 5 — `PERF-01` / `T-12` (Incremental Cache & Bounded Parallel XUAT + Search Scanning)

**Target Checkpoint Commit:** `perf(v1.6.1): batch 5 — PERF-01 / T-12 incremental cache and bounded parallel XUAT & search scanning`

- **Files:** `core/xuat_index.py`, `core/search_engine.py`, `ui/kernels/xuat_host_kernel.py`, `ui/mixins/search_replace.py` (minimal/zero callable increase).
- **6.1 Bounded Parallel XUAT Indexing (`core/xuat_index.py`):**
  - Keep `_files(idx, category, cancel_event)` discovery **strictly deterministic and sequential** (preserving exact directory-before-subdir traversal order, `_canonical` symlink/junction/hardlink exclusion, and `excluded_paths` order).
  - Materialize discovered `(path, rel)` list (honoring `cancel_event`), then execute `_read_source` + SHA-256 + `detect_encoding_and_decode` + `_parse_rows` across a bounded `ThreadPoolExecutor(max_workers=min(8, max(2, os.cpu_count() or 2)))` whenever `len(discovered) >= 4` (single-file/tiny scans stay inline with zero thread-pool overhead!):
    - Each worker task checks `cancel_event.is_set()` before I/O and returns an immutable per-file outcome tuple (`(idx_pos, path, rel, ok, stamp, raw_recent, digest, rows, error_kind, error_msg)`).
    - **Deterministic Merge Phase:** Sort/iterate results strictly by `idx_pos` (original discovery order) to populate `idx.file_rows`, `idx.files_indexed`, `idx.file_stats`, `idx.file_fingerprints`, `idx.recent_bytes`, `idx.skipped_files`, `idx.decode_skipped_files`, `idx.blocking_skipped_files`, and `idx.health` (`ScanHealth.PARTIAL` vs `ERROR` vs `EXCLUDED` vs `OK` — 100% identical to serial semantics!).
    - Reusing unchanged files from `previous: XuatIndex` still runs `_verify_open` (catching sharing violations/substitutions) while skipping redundant SHA-256 + decode + regex line parsing.
- **6.2 Bounded Parallel Search & Session Text Cache (`core/search_engine.py`):**
  - Add bounded `ThreadPoolExecutor` inside `ProjectSearchEngine.search_directory()` / `search_files()` for multi-file scans (`len(candidates) >= 4`), strictly honoring:
    - Immutable open-document snapshots (`open_doc_snapshots` from `test_bugfix_w2a` — open files always search in-memory snapshots and NEVER touch disk or stale caches),
    - `cancel_event` checked before dispatch and inside each worker task (fast cooperative abort + `shutdown(wait=False, cancel_futures=True)`),
    - **Deterministic Result Ordering:** Results sorted/emitted deterministically by `(canonical_path_order, box_idx, match_start)` — never random thread-completion order!
    - Thread-safe `on_error` / `on_skipped_lipsync` reporting and zero Tk calls from worker threads (Rule 15 / Rule 22).
  - Add bounded LRU parsed-file text cache (`MAX_SEARCH_FILE_CACHE = 256`, keyed by `(norm_path, st_mtime_ns, st_size)` with automatic invalidation on mismatch or `invalidate_path(path)` on save/replace/inject) so repeated searches across the same folder avoid re-reading/re-decoding unchanged `.txt`/`.v2.txt` and `.unity3d` files!
- **6.3 Honest Measurement Rule (`DEC-06`):** Do not claim zero latency; record actual cold vs warm scan timings during the Consolidated Final Gate.

---

## 7. Consolidated Final Gate (Chores Agent — ONE Pass After Batch 5)

1. **Test Reconciliation & Lean Regression Coverage:**
   - Update only assertions intentionally changed by `v1.6.1` UX/feature contracts (e.g., `test_v154_adv_live_tk.py` for inline `Size`/`Type` on `Actor` row instead of full-width strip/details; `test_mecab_ruby_headless_contract.py` for independent `wakati` + `ruby_scope`; `test_pa05b_headless_contract.py` & `test_pa04_headless_contract.py` for `PA-05b2`/`PA-05c`/`PA-06`/`Q-18` authorization & registered CI suite count; `test_v15_track5_live_tk.py` if dark menubar affects menu bar checks).
   - Add lean, real-behavior-focused regression tests covering Batches 1–5 (inline ADV double-click + tooltips + adaptive `Normal`/`Feeling`/`Emphasis` frames + ruler tooltips + `Ctrl+MouseWheel` incl. Box 0 + dark menubar; `MECAB-02` Wakati + full-JP Romaji Ruby + `Q-18` Preview Ruby; `PA-06` 4-scope + `T-17` pre-scan + `T-19` Box 0 Select All + Issue G highlight clear; `PA-05c` Tier-2 golden vectors/reconciliation/crash isolation/restore Undo + `PA-05b2` custom CLI S1/S2/Job Object; `PERF-01` parallel XUAT/search determinism + cold/warm timing).
2. **Documentation & Ledger Sync:**
   - Update `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/architecture/ARCHITECTURE.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/project/DECISIONS.md` (recording `v1.6.1` amendments), `docs/project/MILESTONES.md`, `docs/project/FEATURES.md`, and `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`.
3. **N-4 Symbol Index Regeneration:**
   - Commit source/test/doc changes first, then run `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` and `--check` (`CHECK PASS`, exit 0).
4. **Full Local Verification (ONE Consolidated Pass):**
   - Full registered headless CI suite matrix (`46+` suites)
   - Isolated Live Windows Tk suites (**1 separate Python process per suite** to prevent Win32 Tk focus interference!)
   - Rule 22, AST zero-`import misora` in `ui/**`, `0` new `.pyc` files, `git ls-files '*.pyc'` empty
5. **Push, Hosted CI & Merge:**
   - Push `release/v161-marathon` -> open PR to `main` -> verify Hosted CI (`ubuntu-latest`, `windows-latest`, `publish`) 3/3 GREEN -> squash/merge PR -> sync `D:\Misora-Editor` -> publish final verification report to `ImaterialC/A`.

---

## 8. Explicitly `UNVERIFIED` / Manual-Only Items (Honest Retention)

- Native Windows **125% OS DPI (`GetDpiForWindow == 120`)** visual sign-offs (`docs/project/MANUAL_QA.md`) for Batch 1 inline controls, dark menubar, and Preview frames.
- Live *Princess Connect! Re:Dive* client playback (`PA-04`, `SUB-02`, native `36`/`85` live-client checks).
- `T-08b` M-1/M-2 operator sign-off, `T-16` live repro, and deferred `T-14` automated ZIP/EXE release pipeline.
