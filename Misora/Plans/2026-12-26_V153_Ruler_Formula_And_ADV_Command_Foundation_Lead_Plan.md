# Implementation Plan (Lead Version) — `v1.5.3`: Calibrated Dialogue Resize Evaluator, Horizontal/Vertical Overlay Fix & Official ADV Command Foundation (Phase 1 + Phase 2)

- **Author:** Lead Web AI (Gemini) — **for Senior Smart Agent local codebase audit, critique, tempering, and finalization**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.2` (`main@13038ba3ebdb009d03dd098677d65d59857742c8`, `ai-slices@7ab7357f603329c77dcb3ee6ce54d950a8ea5d0b`)
- **Target Version (`DEC-31`):** **`1.5.3`** (compact 3-segment `+1` per code merge; docs-only / N-4 commits never increment `__version__`).
- **Evidence Basis:**
  - Static IL, XUnity, and 93-Bundle Census: `ImaterialC/A` `Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md` (`8fbd32fe`)
  - 30-Screenshot Pixel Calibration & Mathematical Fit: `ImaterialC/A` `Misora/Research/2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md` (`fca16da9`)
- **CI & Architecture Governance:**
  - Keep Hosted CI pinned at exactly **43 suites** (place all new pure-Python headless tests inside existing registered CI suites; update live-Tk ruler tests in `tests/test_v15_s02_fonts_ruler_metrics.py`).
  - Preserve **Rule 22** (`import core` loads neither `tkinter` nor `UnityPy`), **`DEC-04`** (`assets/icons/**` untouched), and **every** mixin AST lock: `PanelsMixin` (`test_mod_07`, exact 13 callables / 2 `tk.*Var`), `ChromeMixin` (`test_mod_06`, 16/16), `AllScriptViewMixin` (`test_mod_10`, 55 callables), `ShellIntegrationMixin` (`test_mod_11`, 27/5, zero `after_cancel`), plus byte caps (`AGENTS.md <= 6,144 B`, `PROJECT_STATE.md <= 15,360 B`).
  - **Wire-Format Invariant:** NEVER break `core/story_ast.py` `_CMD_MAP`, `_INV_CMD_MAP`, the uniqueness guard, `.v2.txt` round-trips, binary serialization, or `PA-04` continuation boxes.

---

## 1. Goal & Scope Boundary (Strictly Verified Facts — Zero Extrapolated Guessing)

Deliver **Phase 1 + Phase 2** cleanly in `v1.5.3` using only what is empirically verified on `8fbd32fe` and `fca16da9`:

1. **Profile-Driven Calibrated Resize Evaluator (`core/ruler_tiers.py`):**
   - Replace the hardcoded `54 / 59 / 66 / 74` + `4L->66d / 5L->75+d` math with a clean, profile-driven discrete resize evaluator anchored on the verified `S=23 Normal` ladder (`27/27` exact fit in `fca16da9`: `57d@3L`, `60d@3L`, `67d@4L`, `72d@4L`, `96d@5L`, `115d@5L`, `144d@6L`), while preserving the legacy `54/59/66/74` profile and all legacy return keys for compatibility.
   - Explicitly surface `confidence="uncalibrated"` whenever a box has non-default `36 TEXT_SIZE != 23`, `85 CHANGE_WINDOW != 1`, active `123 TEXT_SPACING_Y`, or branch uncertainty — **never shipping unverified `S=38/50` extrapolations as hard limits**.
2. **Fix Tier-1 Overlay Overwrite & Decouple Horizontal vs Vertical Visuals (`misora.py`):**
   - Eliminate the confirmed bug where vertical ruler activation (`>= 4` lines) paints over the Tier-1 safe zone (`x0..x_safe`) on `ruler_clean` and suppresses horizontal Tier-2 highlights (`_apply_overflow_highlights`).
   - Compute horizontal overflow spans uniformly on **every** line (including lines `4+`), and show vertical pressure through disjoint visual cues (gutter line-number highlight, Row 1 indicator pill, dedicated vertical underline/style below horizontal tags, and a dedicated non-overlapping bottom capacity lane on the ruler canvas).
3. **Official `Elements.CommandNumber` Read-Only Registry & Execution-Order Per-Box ADV State Resolver (`core/adv_commands.py` + `misora.py`):**
   - Ship the complete verified `0..126` `Elements.CommandNumber` table (from `Assembly-CSharp.dll` `8fbd32fe`) in a pure-stdlib module without mutating `core/story_ast.py`'s legacy wire map.
   - Walk active `doc.records` in execution order to resolve each box's active `36 TEXT_SIZE`, `85 CHANGE_WINDOW` (`1=Normal`, `2=Feeling`, `3=Emphasis`), `41 WINDOW_VISIBLE`, and raw argument tuples for `113 TEXT_COLOR`, `121 TEXT_OFFSET`, `122 TEXT_START`, `123 TEXT_SPACING_Y` — surfaced read-only in the Dialogue header pill/tooltip and Raw Commands display.

**Explicitly Out of Scope for `v1.5.3` (Gated on Phase 3 Follow-Up Captures -> `v1.5.4`):**
- No live editing/insertion of `36 TEXT_SIZE` or `85 CHANGE_WINDOW` commands yet (Phase 3 waits for verified `S=38/50`, `FEELING`, `EMPHASIS`, and `123` captures + verified visibility-order rules).
- No changes to `core/word_wrap.py` wrapping algorithm or `story.bat` / Story CLI (Auto Story remains HELD until Mimi finishes).

---

## 2. File-by-File Implementation Design

### 2.1 Version & Governance (`__init__.py`, `docs/project/DECISIONS.md`, `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.2"` -> `__version__ = "1.5.3"` (`DEC-31`).
2. **`docs/project/DECISIONS.md`:** Amend `DEC-08` (or add `DEC-32`) noting the 2026-12-26 30-screenshot calibration (`57/60/67/72/96/115/144`, `3L/4L/5L/6L` at `S=23 Normal`) superseding the earlier rough `54/59/66/74` eyeball thresholds, while keeping `LEGACY_EMPIRICAL_54` available for comparison and marking `S!=23` / `FEELING` / `EMPHASIS` as uncalibrated pending Phase 3 captures.
3. **Concise doc sync** in `CHANGELOG.md`, `PROJECT_STATE.md` (`<= 15,360 B`), `docs/project/MILESTONES.md`, and `docs/specs/TECHNICAL_SPEC.md`.

---

### 2.2 New Pure-Stdlib Module: `core/adv_commands.py` (Rule 22 Compliant)

Zero `tkinter` or `UnityPy` imports. Depends only on stdlib + optional duck-typed `StoryDocument` / `Record` inspection.

1. **Canonical Official Enum Registry (`OFFICIAL_COMMAND_NAMES: Dict[int, str]`):**
   - Transcribe all 129 verified entries (`-1: "NONE"`, `0: "TITLE"`, ..., `36: "TEXT_SIZE"`, `41: "WINDOW_VISIBLE"`, `85: "CHANGE_WINDOW"`, `113: "TEXT_COLOR"`, `121: "TEXT_OFFSET"`, `122: "TEXT_START"`, `123: "TEXT_SPACING_Y"`, ..., `126: "CUSTOM_ANIMATION"`, `127: "MAX"`) directly from `8fbd32fe`.
   - Constants:
     - `CMD_TEXT_SIZE = 36`
     - `CMD_WINDOW_VISIBLE = 41`
     - `CMD_CHANGE_WINDOW = 85`
     - `CMD_TEXT_COLOR = 113`
     - `CMD_CHOICE_TEXT_COLOR = 114`
     - `CMD_NAME_COLOR = 115`
     - `CMD_TEXT_OFFSET = 121`
     - `CMD_TEXT_START = 122`
     - `CMD_TEXT_SPACING_Y = 123`
     - `CONTROL_FLOW_BRANCH_IDS = frozenset({7, 8, 11})` (`TAG`, `GOTO`, `CHOICE`)
     - `WINDOW_TYPE_NAMES = {0: "Invalid", 1: "Normal", 2: "Feeling", 3: "Emphasis"}`
     - `DEFAULT_TEXT_SIZE = 23`
     - `DEFAULT_WINDOW_TYPE = 1`
   - Helper `format_official_command_label(cmd_id: int, legacy_name: str = "") -> str`:
     - Returns e.g. `"41 WINDOW_VISIBLE"` (or `"41 WINDOW_VISIBLE (bloom)"` when `legacy_name` differs meaningfully and `include_legacy=True`; unknown IDs -> `f"{cmd_id} UNKNOWN_{cmd_id}"`). Never resolves display labels back through `_INV_CMD_MAP`!

2. **Immutable Per-Box ADV State Snapshot & Resolver (`BoxAdvState`, `resolve_document_adv_state(doc)`):**
   - `@dataclass(frozen=True) class BoxAdvState:`
     - `box_idx: int`
     - `box_uid: Optional[int]`
     - `text_size: Optional[int]` (`None` when never explicitly set upstream; `int` when parsed cleanly from `36` arg 0)
     - `effective_text_size: int` (`text_size if text_size is not None else DEFAULT_TEXT_SIZE`)
     - `text_size_explicit: bool`
     - `text_size_raw: Optional[str]` (preserves unparseable/malformed arg for diagnostics)
     - `text_size_source_uid: Optional[int]`
     - `window_type: int` (`1=Normal`, `2=Feeling`, `3=Emphasis`)
     - `window_type_explicit: bool`
     - `window_type_raw: Optional[str]`
     - `window_type_source_uid: Optional[int]`
     - `window_visible: Optional[bool]` (latest `41` arg 0 parsed case-insensitively `"true"`/`"false"`)
     - `raw_layout_cmds: Dict[int, Tuple[str, ...]]` (latest active raw args for `113`, `121`, `122`, `123` — zero guessed schema!)
     - `has_branch_uncertainty: bool` (set `True` if a `TAG`/`GOTO`/`CHOICE` occurred while a non-default `36` or `85` was active or across a branch join)
     - `has_mixed_segment_state: bool` (set `True` if a multi-segment box has a `36`/`85`/`123` command interleaved between its segments)
   - `resolve_document_adv_state(doc: Any) -> Dict[int, BoxAdvState]`:
     - Returns `{}` gracefully for non-`StoryDocument` docs (e.g., `LipSyncOthersDocument` or `None`).
     - Walks active `doc.records` (skipping `doc.removed_records`), maps every segment `Record.uid` to its owning `box_idx`, and records the exact state active at each box's first segment (flagging `has_mixed_segment_state` if subsequent segments in the same box see a state change).
     - `is_calibrated_normal_s23` property on `BoxAdvState`: `True` iff `effective_text_size == 23`, `text_size_raw is None` (or valid `"23"`), `window_type == 1`, `123 not in raw_layout_cmds`, `not has_branch_uncertainty`, and `not has_mixed_segment_state`.
   - Re-export public symbols cleanly from `core/__init__.py`.

---

### 2.3 Profile-Driven Resize Evaluator (`core/ruler_tiers.py`)

Keep ALL existing public symbols and legacy behavior (`compute_dialogue_tier`, `compute_tier_reference_widths`, `get_tier_palette`, `TIER_*_MAX_DIGITS`, `DIALOGUE_SAFE_MAX_LINES`, `DialogueTierResult`) 100% intact for backward compatibility.

1. **New Pure-Python Data Model:**
   ```python
   @dataclass(frozen=True)
   class ResizeStepSpec:
       step_index: int          # 1-based severity/rank (1 = unshrunk default)
       state_q: int             # Fitted discrete client state label (23, 21, 19, 17, 13, 11, 9, 7)
       unit_u: int              # Empirical digit advance unit (20, 19, 17, 16, 12, 10, 8, 6)
       max_digits: Optional[int]# Exact digit capacity floor(1152/u) (None for unbounded tail)
       max_lines: Optional[int] # Exact vertical line capacity floor(120/(q+11))
       visual_tier: int         # Mapped 1..5 WCAG palette bucket for consistent UI coloring
       label: str               # Ruler tick label ("57d", "60", "67", "72", "96", "115", "144", "145+")

   @dataclass(frozen=True)
   class RulerCalibrationProfile:
       profile_id: str          # "calibrated_s23_normal" | "legacy_empirical_54"
       requested_size: int      # 23
       window_type: int         # 1 (Normal)
       safe_max_digits: int     # 57 (calibrated) | 54 (legacy)
       tolerance_max_digits: int# 60 (calibrated) | 59 (legacy)
       safe_max_lines: int      # 3
       steps: Tuple[ResizeStepSpec, ...]
   ```
2. **Built-In Profiles:**
   - **`PROFILE_CALIBRATED_S23_NORMAL`** (verified 27/27 in `fca16da9`):
     - `(step=1, q=23, u=20, max_digits=57, max_lines=3, visual_tier=1, label="57d")`
     - `(step=2, q=21, u=19, max_digits=60, max_lines=3, visual_tier=2, label="60")`
     - `(step=3, q=19, u=17, max_digits=67, max_lines=4, visual_tier=3, label="67")`
     - `(step=4, q=17, u=16, max_digits=72, max_lines=4, visual_tier=4, label="72")`
     - `(step=5, q=13, u=12, max_digits=96, max_lines=5, visual_tier=5, label="96")`
     - `(step=6, q=11, u=10, max_digits=115, max_lines=5, visual_tier=5, label="115")`
     - `(step=7, q=9,  u=8,  max_digits=144, max_lines=6, visual_tier=5, label="144")`
     - `(step=8, q=7,  u=6,  max_digits=None, max_lines=None, visual_tier=5, label="145+")`
   - **`PROFILE_LEGACY_54`** (`54 / 59 / 66 / 74 / 75+`, `4L->66d`, `5L->75+d`) kept for comparison / legacy tests.
3. **Evaluator Function (`evaluate_dialogue_resize(...) -> DialogueResizeResult`):**
   - Inputs: `max_line_px: int`, `line_count: int`, `boundary_widths_px: Mapping[int, int]`, `profile: RulerCalibrationProfile = PROFILE_CALIBRATED_S23_NORMAL`, `adv_state: Optional[BoxAdvState] = None`.
   - Computes **three independent results**:
     - `horiz_step`: first `ResizeStepSpec` with `max_digits is None or max_line_px <= boundary_widths_px[max_digits]`
     - `vert_step`: first `ResizeStepSpec` with `max_lines is None or line_count <= max_lines`
     - `selected_step`: the more shrunk of `(horiz_step, vert_step)` (`max` by `step_index`, i.e., `min` by `state_q`)!
   - Computes `confidence: str` (`"calibrated"` when `adv_state is None` or `adv_state.is_calibrated_normal_s23`, else `"uncalibrated"`), `effective_limit_digits = selected_step.max_digits`, `horiz_limit_digits = horiz_step.max_digits`, `vert_limit_digits = vert_step.max_digits`, `visual_tier = selected_step.visual_tier`, `horiz_visual_tier = horiz_step.visual_tier`, `vert_visual_tier = vert_step.visual_tier`, `has_horizontal_pressure = (horiz_step.step_index >= 2)`, `has_vertical_pressure = (vert_step.step_index >= 2)`.
   - Helper `compute_profile_reference_widths(measure_fn, profile)` measuring exact pixel positions for every finite `max_digits` in `profile.steps` with monotonic floor.
   - **Important Check for Smart Agent:** Notice `DIALOGUE_MAX_DIGITS = 54` in `misora.py` is tested by `test_mod_03` (`ui/dialogs/common.py` re-export identity!), `test_v15_s02_fonts_ruler_metrics.py`, and All Script card width (`_get_54d_reference_safe_w()`). Keep `DIALOGUE_MAX_DIGITS = 54` constant intact (do NOT break `test_mod_03`!), and make the active ruler profile explicit (`DEFAULT_RULER_PROFILE = PROFILE_CALIBRATED_S23_NORMAL`) while deciding cleanly whether All Script cards / Auto Word Wrap stay at conservative `54d` or track `profile.safe_max_digits` (`57d`).

---

### 2.4 Fix Tier-1 Overlay Overwrite & Decouple Horizontal/Vertical Visuals (`misora.py`)

1. **Cached Per-Document ADV State Lookup (`misora.py`):**
   - Add `_get_active_box_adv_state(self) -> Optional[BoxAdvState]` (with lightweight cache keyed by `(id(doc), len(doc.records), len(doc.removed_records), current_box_idx, is_box0_active)` — invalidated automatically on structural edits, undo/redo, raw command apply, and file switch).
2. **`_measure_dialogue_metrics(self, text: str)` (`misora.py`):**
   - Preserve ALL 6 legacy keys (`safe_w`, `digit_w`, `line_count`, `has_line_overflow`, `has_width_overflow`, `lines`) + legacy Track 2 keys (`tier`, `horiz_tier`, `vert_tier`, `effective_limit_digits`, `exceeds_tier2`, `tier_widths_px`) so zero existing callers break.
   - Use active `RulerCalibrationProfile` (`PROFILE_CALIBRATED_S23_NORMAL`) + `_get_active_box_adv_state()`:
     - `safe_w = boundary_widths_px[profile.safe_max_digits]` (`57d` calibrated; `54d` if legacy profile selected).
     - `tol_w = boundary_widths_px[profile.tolerance_max_digits]` (`60d` calibrated; `59d` if legacy profile selected).
     - Add `resize_result: DialogueResizeResult`, `adv_state: Optional[BoxAdvState]`, `effective_cap_w: Optional[int]` (the pixel width of `selected_step.max_digits`, e.g. `67d` at 4L, `96d` at 5L!), and per-line `effective_overflow_raw_start` in addition to `overflow_raw_start` (`> safe_w`) and `tier2_overflow_raw_start` (`> tol_w`).
3. **Fix `_draw_single_pixel_ruler()` (`misora.py`):**
   - **Never overwrite the Tier-1 safe zone (`x0 .. x_safe`):**
     - Paint the Tier-1 safe band (`x0 .. x_safe`) explicitly FIRST with `palette[1]["band"]`.
     - Paint the discrete shrink bands ONLY from `x_safe` rightward (`x57..x60`, `x60..x67`, `x67..x72`, `x72..x96`, `x96..cw` — or adaptive visible boundaries within `cw`).
     - **Separate bottom capacity lane (`ch - 3 .. ch`):** ONLY draw the horizontal/coupled capacity indicator from `x_safe` to `cap_x` (NEVER from `x0` to `x_safe`!), OR draw a clean 2px bottom accent ONLY inside the expanded capacity segment `[x_safe, cap_x]` plus a bold vertical boundary tick at `cap_x` so the Tier-1 safe band `[x0, x_safe]` remains 100% clean and untouched even when `line_count == 4, 5, 6`!
     - When `adv_state` is uncalibrated (`S != 23` or `Feeling`/`Emphasis`), show a subtle non-alarming visual cue on the ruler/label (e.g., `~57d?` or `(S=38 uncal.)`) instead of claiming exact `S=23` pixel limits.
4. **Fix `_apply_overflow_highlights()` & `_configure_editor_rich_tags()` (`misora.py`):**
   - Add a dedicated disjoint tag **`line_overflow_vertical`** (e.g., subtle underline or muted vertical-pressure tint, layered **BELOW** both `line_overflow_tier2` and `line_overflow` via `tag_raise` order: `line_overflow_vertical` < `line_overflow_tier2` < `line_overflow` < `ngui_tag` < `search_hit`!).
   - In `_apply_overflow_highlights(widget)`:
     - Clear `line_overflow`, `line_overflow_tier2`, and `line_overflow_vertical` (keeping Box 0, Preview, All Script, and Quick Edit 100% immune).
     - For **EVERY** line `ln` (`1..N`, including `ln >= 4`!):
       - **Vertical pressure (`ln >= 4`):** apply ONLY `line_overflow_vertical` to `f"{ln}.0" .. f"{ln}.end"` (plus existing `gutter_overflow` on the line-number gutter!) — NEVER blanket-painting the entire line with horizontal `line_overflow`!
       - **Horizontal pressure (every line, regardless of `line_count`!):**
         - If `ov_start is not None` (`pixel_width > safe_w`):
           - Paint amber `line_overflow_tier2` on the tolerance span `[ov_start, t2_end]` (or `[ov_start, end]` if `t2_end is None`) — **EVEN WHEN `line_count >= 4`!**
           - Paint red `line_overflow` strictly on `[t2_end, end]` when `t2_end is not None`!
         - Result: Going `3L -> 4L -> 5L -> 3L` with a 60-digit Line 1 and a 65-digit Line 4 keeps Line 1's `[0..57d]` safe zone clean, keeps Line 1's `[57d..60d]` amber intact, marks Line 4's vertical pressure via gutter + `line_overflow_vertical`, AND marks Line 4's `[57d..60d]` amber + `[60d..65d]` red cleanly with zero overwriting!
5. **Update Row 1 Indicator Pill (`_update_char_overflow_indicator`) & Raw Commands Display (`_update_raw_view`):**
   - Keep `PanelsMixin` exact 13-callable / 2-`tk.*Var` AST lock untouched (reuse existing `self.lbl_char_overflow` and its tooltip via `set_tooltip_text()`!).
   - Display concise calibrated readout:
     - Normal calibrated `S=23`: `f"{d_prefix}{d_equiv}/{limit_str} · {line_count}/{DIALOGUE_MAX_LINES}L{suffix}"` (e.g., `42/57d · 2/3L`, `58/60d · 3/3L · q21`, `57/67d · 4/3L · q19`, `72/96d · 5/3L · q13`).
     - Non-default ADV state (e.g., `36(38)` + `85(3)`): append concise badge `· S38 · Emphasis (uncal)` and populate `lbl_char_overflow`'s tooltip with exact resolved `TEXT_SIZE`, `CHANGE_WINDOW`, `WINDOW_VISIBLE`, and any raw `113/121/122/123` commands!
   - In `_update_raw_view()` (read-only display column/comment, preserving exact editable Raw Commands syntax!): display official enum name alongside numeric ID so translators inspecting Raw Commands immediately see `36 TEXT_SIZE`, `41 WINDOW_VISIBLE`, `85 CHANGE_WINDOW`, etc. (Smart Agent to verify `test_p3_s19_raw_commands_edit` so zero raw-command parser/format test breaks!).

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

| Suite | Runner | New / Updated Regression Coverage |
|---|---|---|
| `tests/test_pa01_layout_helpers.py` | Hosted CI (43) | - Full 27-point `fca16da9` calibration table verification against `evaluate_dialogue_resize(..., PROFILE_CALIBRATED_S23_NORMAL)` (`57@3L->q23`, `57@4L->q19`, `60@3L->q21`, `60@4L->q19`, `67@3L/4L->q19`, `68/72@3L/4L->q17`, `72@5L->q13`, `96@3L/4L/5L->q13`, `96@6L->q9`, `115@3L..5L->q11`, `115@6L->q9`, `144@3L->q9`, `145@3L->q7`).<br>- Legacy `PROFILE_LEGACY_54` backward-compatibility checks.<br>- `adv_state` non-default `S=38` / `Feeling` / `Emphasis` / `123 TEXT_SPACING_Y` / branch uncertainty -> `confidence == "uncalibrated"`. |
| `tests/test_stab_w1_05_ast_voice_span.py` | Hosted CI (43) | - `core/adv_commands.py` registry completeness (`0..126` + `-1`/`127`, `36=TEXT_SIZE`, `41=WINDOW_VISIBLE`, `85=CHANGE_WINDOW`, `123=TEXT_SPACING_Y`, unknown-ID fallback).<br>- `resolve_document_adv_state()` execution-order tracking across `36` override + `36(23)` reset, `85` Normal/Feeling/Emphasis, `41` visibility, raw `113/121..123`, branch uncertainty (`7`/`8`/`11`), multi-segment mixed state, tombstoned `removed_records`, and `PA-04` continuation boxes.<br>- Proof that `core/story_ast.py` `_CMD_MAP`/`_INV_CMD_MAP` and `.v2.txt`/binary round-trip are 100% unchanged! |
| `tests/test_v15_s02_fonts_ruler_metrics.py` | Live Tk | - Update expected ruler labels to calibrated `57d / 60 / 67 / 72 / 96` (or visible calibrated labels) + test `3L -> 4L -> 5L -> 3L` transition with a 60-digit Line 1 and long Line 4 proving:<br>  1. `ruler_clean` Tier-1 safe band (`x0..x57`) is NEVER covered by the active capacity bar when `line_count >= 4`;<br>  2. Line 1 keeps `[0..57d]` untagged and `[57d..60d]` tagged `line_overflow_tier2` (amber) even at 4–5 lines;<br>  3. Line 4 gets disjoint `line_overflow_vertical` + `gutter_overflow` AND preserves horizontal `line_overflow_tier2`/`line_overflow` spans on Line 4 without clobbering.<br>- Verify Light & Dark WCAG contrast, zoom/font switch, and non-default `36(38)`/`85(3)` badge + tooltip display. |

---

## 4. Open Audit & Critique Points for Senior Smart Agent (Local Disk Check)

1. **Auto Word Wrap Target (`54d` vs `57d`):** Now that `57d` is the verified unshrunk ceiling for repeating digits at `S=23`, should `apply_auto_word_wrap()` keep wrapping at `54d` (a built-in 3-digit safety margin for proportional English kerning/punctuation) or switch to `57d` with `60d` tolerance? Check `tests/test_v15_s06_tools_word_wrap.py` and `tests/test_pa01_layout_helpers.py` before deciding!
2. **Ruler Visual Density (`57d / 60 / 67 / 72 / 96 / 115 / 144`):** On a `1280px` wide Misora window, check how far right `96d`, `115d`, and `144d` fall in pixels at default Dialogue font size (`13pt`/`14pt` Nunito Bold), and confirm `_try_label()` collision suppression keeps `57d / 60 / 67 / 72` crisp without crowding.
3. **Raw Commands Display vs Editability (`test_p3_s19_raw_commands_edit`):** Inspect `_update_raw_view()` and `on_apply_raw_commands()` in `misora.py` to make sure surfacing official `Elements.CommandNumber` names (e.g. via a non-intrusive comment/tooltip/header or read-only display column) NEVER breaks `Raw Commands` edit/apply round-trip or `test_p3_s19_raw_commands_edit`!
4. **All Script Card Width (`_get_54d_reference_safe_w()`):** Verify whether `tests/test_v15_s10_all_script_quick_edit.py` or `tests/test_v15_s11_xuat_archiving_progress.py` pins All Script / Import dialog box widths specifically to `54d` (`DIALOGUE_MAX_DIGITS`). Keeping `DIALOGUE_MAX_DIGITS = 54` for those fixed layout contracts while using the calibrated `57/60/67/72/96/115/144` profile for Dialogue ruler/metrics may be much cleaner and safer.
5. **Tag Priority & Theme Contrast for `line_overflow_vertical`:** Verify exact WCAG AA (`>= 4.5:1`) contrast for `line_overflow_vertical` in both Light and Dark themes, and verify `txt_dialogue_preview`, `txt_box0_summary`, All Script cards, and `txt_quick_edit` remain 100% immune.
