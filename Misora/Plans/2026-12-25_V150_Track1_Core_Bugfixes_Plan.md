# Misora Editor `v1.5.0` Track 1 — Core Editor Bug Fixes Implementation Plan

- **Date:** 2026-12-25
- **Target Repo & Baseline:** `ImaterialC/Misora-Editor` @ `main` (`39ee80ae70186fde969cc76faae5c69e15df2b22`, internal `__version__ = "1.4.15.38"`)
- **Roadmap Source:** [`ImaterialC/A` — `2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md`](https://github.com/ImaterialC/A/blob/main/Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md) (`68ade666`)
- **Version Policy:** Keep internal `__version__ = "1.4.15.38"` during Track 1 (per 2026-12-25 Roadmap Charter; bump to `1.5.0` only on the dedicated release-cut PR after Tracks 1–4 pass).

---

## Goal Description

Investigate and resolve the four Track 1 core desktop editor defects in `ImaterialC/Misora-Editor`:

1. **`BUG-NEW-01` (Pixel Ruler & All Script 54d Calibration Drift):** Eliminate the ~10-digit calibration drift where the `54d` vertical ruler, red `line_overflow` highlight, `lbl_char_overflow` indicator, All Script card width, Auto Word Wrap, Box 0 summary metric, and Dialogue Preview capsule trigger/clip at 44–45 digits instead of 54–55 digits when the JP font preset (`nintendoP_Humming-E_002pr`) or any wider custom font is active.
2. **`BUG-NEW-02` (Per-File Cross-Box Undo/Redo with Reliable Auto-Jump):** Fix Dialogue/Box 0 Undo/Redo transition bugs, uncommitted edit drops on box navigation, redundant/clobbering clean-view sync, missing focus/jump feedback, root shortcut CapsLock gaps, and bounded history depth so Undo/Redo steps cleanly across all boxes in the active opened file and reliably jumps to and displays the affected box (or Meta/Box 0).
3. **`BUG-NEW-03` (`Ctrl+A -> Copy -> Paste` Extra Linebreak):** Fix Tk `Text`'s built-in `<<SelectAll>>` class binding (which selects `"1.0"` through `"end"`, capturing Tk's synthetic trailing sentinel `\n`) so `Ctrl+A -> Ctrl+C -> Ctrl+V` produces an exact, byte-identical copy across all `tk.Text` editors without appending a phantom newline.
4. **`BUG-NEW-04` (Cross-Instance `Copy Box -> Paste Box` Failure):** Replace Tk's broken Windows delayed-rendering / stale-ownership clipboard calls in `safe_clipboard_set()` and `safe_clipboard_get()` with eager Win32 `CF_UNICODETEXT` I/O (`core/win_clipboard.py`, preserving full test-double compatibility and non-Windows Tk fallback) plus Meta-only CSIF paste handling, so copying dialogue box(es) in Misora Instance A and pasting into Misora Instance B works immediately without going through a `.txt` file.

---

## Empirical Root-Cause Summary (Live-Verified on Windows 11)

All four defects were investigated directly in source and reproduced/measured using read-only live Python/Tk diagnostics against `main@39ee80ae` on the host Windows 11 environment:

| Bug ID | Root Cause (Verified) | Live Diagnostic Evidence |
|---|---|---|
| **`BUG-NEW-01`** | `_get_ruler_measure_font()` (`misora.py:8940`) hardcodes `PRESET_GLOBAL` (`Nunito Bold`, `9.0 px/digit`, `54d = 486 px`), while rendering and text measurement use `_get_dialogue_measure_font()` (active preset — `nintendoP_Humming-E_002pr` in `misora_config.json`, `11.0 px/digit`, `54d = 594 px`). Comparing `11 px/digit` glyphs against a `486 px` threshold yields `486 / 11 = 44.18` digits: digit 44 (`484 px`) fits, digit 45 (`495 px`) overflows and clips in All Script cards, and `lbl_char_overflow` inflates counts by `11/9` (+22.2%, e.g. `110/54d` for 90 digits). The exact same mismatch also affects Auto Word Wrap (`_get_word_wrap_params`), XUAT import wrap (`ui/dialogs/xuat.py:621`), Box 0 summary (`measure_box0_summary_metrics`), and Dialogue Preview (`_render_dialogue_preview_frame`). | At `11pt`: `Nunito Bold` 54d = `486 px`; `nintendoP_Humming-E_002pr` 54d = `594 px`. With `safe_w = 594` and `body_w = 614`, live `tk.Text.bbox('1.53') = (592, 5, 11, 24)` fits cleanly inside `605 px` inner width, while `bbox('1.54') = (603, 5, 2, 24)` clips right at digit 55. |
| **`BUG-NEW-02`** | `MasterUndoJournal` already stores per-file isolated stacks and `_apply_delta(BoxEditDelta)` updates `self.current_box_idx`, **but** live inspection revealed five concrete defects in the UI/host wiring: **(1)** `_apply_delta(BoxEditDelta)` and `_apply_delta(BoxStructuralDelta)` never clear `self.is_box0_active = False`, so undoing a dialogue edit from Meta (Box 0) fails to jump out of Box 0; **(2)** `on_undo()` / `on_redo()` unconditionally call `_sync_clean_view_to_current_box()` right after `_update_views()`, which clobbers Box 0 header (`"Meta"` → `"Box 1 / N"`), overwrites speaker/voice/nav buttons, and interferes with Preview mode; **(3)** `on_prev_box()` / `on_next_box()` do not flush pending `txt_dialogue` / `entry_speaker` / `txt_box0_summary` edits via `_commit_widget_edit()`, allowing pasted or uncommitted edits to be dropped across box navigation; **(4)** jumping to another box on Undo/Redo does not restore editor focus or scroll/caret cleanly, and root `<Control-z>`/`<Control-y>` lacks CapsLock `<Control-Z>`/`<Control-Y>` & `"break"`; **(5)** `MAX_HISTORY = 50` in `core/undo_journal.py` can evict earlier boxes during a single dense editing session. | Live `MisoraApp` repro confirmed: undoing Box 1 from Meta leaves `is_box0=True, panel_box0_packed=True, counter='Box 1 / 3'`; undoing a Meta edit leaves `is_box0=True, panel_box0_packed=True, counter='Box 1 / 3'`. |
| **`BUG-NEW-03`** | `misora.py:4195–4198` lets `Ctrl+A` pass through (`return None`) to Tk's default `Text` class `<<SelectAll>>` binding (`%W tag add sel 1.0 end`). In Tk `Text`, `"end"` lies **after** the mandatory synthetic trailing sentinel `\n`. Copying that selection puts `text + "\n"` on the clipboard, and pasting appends an extra linebreak. (Meanwhile `select_active_editor_text()` and `AIPromptPanel._on_ctrl_a()` already use `"end-1c"`.) | Live Tk repro: initial `'Line 1\nLine 2'` → `<<SelectAll>>` selects `('1.0', '3.0')` = `'Line 1\nLine 2\n'` → `<<Copy>>` + `<<Paste>>` yields `'Line 1\nLine 2\n'`. With `"1.0"` to `"end-1c"`, `''`, `'Single'`, `'Line 1\nLine 2'`, and `'Line 1\nLine 2\n'` all round-trip 100% identically. |
| **`BUG-NEW-04`** | On Windows, Tk's `clipboard_clear(); clipboard_append(text); update_idletasks()` uses delayed rendering (`WM_RENDERFORMAT`) and an in-process selection ownership cache. Live two-process reproduction proved **three failures**: **(1)** if Instance B previously copied anything, Instance B's `clipboard_get()` **permanently returns Instance B's stale local text** even after Instance A copies via `on_box_copy()` and both instances pump `update()`; **(2)** immediately after `safe_clipboard_set()` (`update_idletasks()`), Win32 clipboard formats are `[]` (empty); **(3)** closing Instance A wipes the OS clipboard. Going through a `.txt` file (Notepad) accidentally worked because Notepad calls Win32 `OpenClipboard` + `EmptyClipboard` + `SetClipboardData(CF_UNICODETEXT, ...)`, forcibly evicting Instance B's stale ownership. Additionally, `on_box_paste()` rejects Meta-only CSIF (`@@!title`/`@@!summary`) as `"Dialogue Box clipboard is empty"`. | Live two-process repro: Process B copies `'FROM_B_FIRST'`, Process A copies `'@@Pecorine\nFrom A 1\n'` via Tk, Process B still reads `'FROM_B_FIRST'` across steps 2–5. With `selection clear -selection CLIPBOARD` + Win32 `OpenClipboard` / `EmptyClipboard` / `SetClipboardData(CF_UNICODETEXT, hmem)`, Process B reads `'@@ペコリーヌ\nやばいですね☆\nLine 2\n'` immediately, survives Process A exit, and same-process `clipboard_get()` updates synchronously without `update()`. |

---

## User Review Required

> [!IMPORTANT]
> **Contract Change on `BUG-NEW-01` (Supersedes U19/U-07 "Constant Pixel Width Across Fonts"):**
> Existing tests `tests/test_v15_s02_fonts_ruler_metrics.py:163` and `tests/test_v15_s09_core_fixes_54d.py:390` explicitly assert `safe_w_global == safe_w_jp` (keeping the ruler pixel width locked to `Nunito Bold` even when `nintendoP_Humming-E_002pr` is selected).
>
> That assertion is **mathematically incompatible** with `BUG-NEW-01`: because `Nunito Bold` (`9 px/digit`) and `nintendoP_Humming-E_002pr` (`11 px/digit`) have different digit widths, any fixed pixel boundary in `Nunito Bold` will ALWAYS cut off `nintendoP_Humming-E_002pr` at 44 digits.
>
> **Proposed New Contract:** Calibrate `safe_w` against `_get_dialogue_measure_font()` (the **active** dialogue font), so that for **every** preset (`Global`, `JP`, or custom) and font size:
> - 54 digits fit (`has_width_overflow == False`, `d_equiv == 54`),
> - digit 55 triggers red overflow (`overflow_raw_start == 54`),
> - the `54d` ruler line lands directly after digit 54,
> - All Script cards display 54 digits unclipped, and
> - Auto Word Wrap / XUAT Import Wrap / Box 0 Summary / Dialogue Preview all stay 1:1 aligned with the active font.
>
> *Scope boundary note:* Keep Track 1 strictly at `54d` calibration; multi-tier `54/59/66/74/75+` & 4L/5L coupling remains cleanly deferred to Track 2 (`WISH-01` + `DEC-08` amendment).

> [!NOTE]
> **Design Choice on `BUG-NEW-04` (Portable CSIF vs Optional Lossless Private Clipboard Format):**
> - **Recommended for Track 1 (Option A — Pure Win32 `CF_UNICODETEXT` CSIF):** Keep the OS clipboard payload strictly canonical CSIF UTF-16LE text (matching the ledger requirement, zero custom format complexity, full interoperability with Notepad/AI tools, full XU003/glossary safety, while same-instance copies retain the lossless 6-field `_box_clipboard` fast-path).
> - **Alternative (Option B — Win32 `CF_UNICODETEXT` + Registered Private Format `MisoraBoxSnapshotV1`):** Publish a strictly schema-validated JSON `BoxSnapshot` payload (bound to the SHA-256 of the `CF_UNICODETEXT` CSIF text) alongside `CF_UNICODETEXT` so cross-instance Misora-to-Misora pastes also preserve `voice_cue`, multi-segment splits, `raw_breaks`, and `extra_args` losslessly, automatically falling back to CSIF if edited in another app.
>
> Please confirm whether **Option A** (recommended for Track 1 simplicity) or **Option B** is preferred.

---

## Open Questions

> [!WARNING]
> **1. `BUG-NEW-02` Live Reproduction Confirmation:**
> In our live test on `main@39ee80ae`, basic Box 1 edit → Next → Box 2 edit → Undo → Undo **did** step back from Box 2 to Box 1, whereas the following concrete paths failed or broke:
> - Pressing Undo while on **Meta (Box 0)** (fails to jump out of Box 0; corrupts header counter to `Box N / M`),
> - Undoing a **Meta (Box 0)** edit (header counter/speaker/nav immediately clobbered to `Box 1 / N`),
> - Navigating boxes via `Next`/`Prev` immediately after a paste, cut, IME commit, or unsubmitted speaker edit (pending edit not committed to `undo_journal`),
> - Pressing `Ctrl+Z` while focus was inside an **MTL Scratchpad** or **AI Prompt Panel** (which intentionally have local `undo=True` widget undo, confined to that scratchpad),
> - Pressing `Ctrl+Z` with CapsLock ON when focus was on a toolbar/nav button, or exceeding `MAX_HISTORY = 50` in a long session.
>
> Did the reported 1-box Undo confinement happen during one of the cases above (e.g., after visiting Box 0, using Quick Edit / MTL Scratchpad, pasting/typing rapidly across boxes, or in a `.unity3d` / LipSyncOthers file), or is there another specific sequence you observed so we can add an exact regression test for it?

> [!NOTE]
> **2. `BUG-NEW-02` History Depth (`MAX_HISTORY`):**
> Are you comfortable raising `MAX_HISTORY` in `core/undo_journal.py` from `50` to `200` per file (no existing test hardcodes `50`), and showing a brief toast on cross-box Undo/Redo jump (e.g. `Undid Edit box #2 (jumped to Box #2)`) in addition to updating the status bar?

> [!NOTE]
> **3. Should Track 1 Ship as One PR or Two Focused PRs?**
> All four bugs are cleanly decoupled and touch mostly non-overlapping helpers (~150–220 LOC total plus focused tests), so **one Track 1 PR** is cohesive and matches the roadmap table. Alternatively, if you want to validate `BUG-NEW-01` (visual ruler/All Script calibration) independently of the Win32 clipboard change (`BUG-NEW-04`), they can be split cleanly into 1A (`BUG-NEW-01` + `BUG-NEW-03`) and 1B (`BUG-NEW-02` + `BUG-NEW-04`). Default recommendation: **single Track 1 PR** with 4 clearly separated commit/test sections.

---

## Architecture Overview

```mermaid
flowchart LR
    subgraph BUG1["BUG-NEW-01: 54d Active-Font Calibration"]
        FM["_get_dialogue_measure_font()"] --> RM["_get_ruler_measure_font()"]
        RM --> SW["_get_54d_reference_safe_w()"]
        SW --> M1["_measure_dialogue_metrics() & line_overflow"]
        SW --> M2["_draw_single_pixel_ruler() (Dialogue & All Script)"]
        SW --> M3["_compute_as_card_metrics() (_as_body_w)"]
        SW --> M4["Auto Word Wrap / XUAT Wrap / Box 0 / Preview"]
    end

    subgraph BUG2["BUG-NEW-02: Per-File Cross-Box Undo + Auto-Jump"]
        NAV["on_prev_box / on_next_box / jump"] --> FLUSH["_commit_widget_edit() + _flush_quick_edit_session()"]
        UNDO["on_undo / on_redo"] --> DELTA["_apply_delta(): set is_box0_active & current_box_idx"]
        DELTA --> VIEW["_update_views() (no Box 0 clobber) + focus/see"]
    end

    subgraph BUG3["BUG-NEW-03: Ctrl+A Copy/Paste"]
        SA["Text class <<SelectAll>> -> 1.0..end-1c"] --> COPY["<<Copy>> / <<Cut>> (clamp phantom end)"]
        COPY --> PASTE["<<Paste>> -> byte-identical text"]
    end

    subgraph BUG4["BUG-NEW-04: Cross-Instance Copy/Paste Box"]
        A["Instance A: on_box_copy()"] --> WSET["safe_clipboard_set() -> selection clear + Win32 CF_UNICODETEXT"]
        WSET --> OS["Windows OS Clipboard (eager UTF-16LE)"]
        OS --> WGET["Instance B: safe_clipboard_get() -> Win32 CF_UNICODETEXT"]
        WGET --> B["on_box_paste() / Ctrl+V CSIF chooser (incl. Meta-only)"]
    end
```

---

## Proposed Changes

### Component 1 — `BUG-NEW-01`: Active-Font 54d Calibration

#### `[MODIFY]` `misora.py` (`L8940–L8972`, `L2295–L2335`)
- Update `_get_ruler_measure_font(self)` to return `self._get_dialogue_measure_font()` (preserving the method signature for any external/test callers while unifying ruler calibration and active text measurement onto the exact same font family, size, and weight).
- Update `_get_54d_reference_safe_w(self)` docstring and implementation to measure the 54-digit reference string (`"1234567890" * (DIALOGUE_MAX_DIGITS // 10) + "1234567890"[: DIALOGUE_MAX_DIGITS % 10]`) using `_get_ruler_measure_font()` (which now equals `_get_dialogue_measure_font()`).
- In `_apply_theme_and_fonts_live()`:
  - Ensure `self._compute_as_card_metrics()` is refreshed whenever fonts change (even if currently in Dialogue view, so cached `self._as_body_w` and Dual View width calculations stay current immediately).
  - If `var_preview_compiled` is active, re-render the Dialogue Preview capsule with the updated `safe_w` and `d_font_tuple`.

```python
def _get_ruler_measure_font(self) -> tkfont.Font:
    """Return the active dialogue measurement font so 54d ruler/overflow/cards align 1:1 (BUG-NEW-01)."""
    return self._get_dialogue_measure_font()

def _get_54d_reference_safe_w(self) -> int:
    """Return canonical 54 digit-width pixel boundary calibrated to the active dialogue font."""
    rf = self._get_ruler_measure_font()
    sample = "1234567890" * (DIALOGUE_MAX_DIGITS // 10) + "1234567890"[: (DIALOGUE_MAX_DIGITS % 10)]
    return max(1, int(rf.measure(sample)))
```

#### `[MODIFY]` `ui/mixins/panels.py` (`L1483`)
- Initialize `self.txt_dialogue_preview` with `font=d_font_tuple` instead of `font=(d_fam, d_sz)` so preview glyph width matches `_get_dialogue_measure_font()` (e.g., `Nunito` bold weight) without fallback drift.

#### `[MODIFY]` `ui/mixins/all_script_view.py` (`L758–L776`)
- Update `_compute_as_card_metrics()` docstring to reflect active-font 54d calibration. Live `bbox` testing confirmed `safe_w + (body_padx * 2) + (body_bd * 2) + 2` fits all 54 digits cleanly with a 2px margin for both `Nunito Bold` (`486 -> 506px`) and `nintendoP_Humming-E_002pr` (`594 -> 614px`), clipping only at digit 55.

#### `[MODIFY]` `tests/test_v15_s02_fonts_ruler_metrics.py` & `tests/test_v15_s09_core_fixes_54d.py`
- Update the obsolete `assertEqual(safe_w_global, safe_w_jp)` assertions to assert the active-font 54d invariant across **both** `PRESET_GLOBAL` and `PRESET_JP`:
  - `safe_w` equals `active_font.measure("1234567890" * 5 + "1234")` for both presets,
  - 54 digits have `has_width_overflow == False` and `d_equiv == 54` under both `PRESET_GLOBAL` and `PRESET_JP`,
  - 55 digits have `has_width_overflow == True` and `overflow_raw_start == 54` under both presets.

---

### Component 2 — `BUG-NEW-02`: Per-File Cross-Box Undo/Redo with Auto-Jump

#### `[MODIFY]` `core/undo_journal.py` (`L20`)
- Raise `MAX_HISTORY` from `50` to `200` (if approved; preserves bounded memory per file while preventing dense box editing from evicting earlier boxes prematurely).
- Keep per-file isolation (`_file_states[_norm_path(file_path)]`), coalescing (`same_box and same_source and same_file`), and `prune_file()` contracts intact.

#### `[MODIFY]` `misora.py` (`L4477–L4480` — `_bind_shortcuts`)
- Add CapsLock-safe `<Control-Z>` and `<Control-Y>` root bindings and return `"break"` from root `<Control-z>` / `<Control-Z>` / `<Control-y>` / `<Control-Y>` / `<Control-Shift-z>` / `<Control-Shift-Z>` so Undo/Redo always fires reliably even when focus is on a toolbar/navigation button rather than an editor widget (still respecting modal grab and local-undo panels like `AIPromptPanel` / `MTL` scratchpads, which bind at widget level and return `"break"` before reaching root).

#### `[MODIFY]` `misora.py` (`L8785–L8845` — `on_prev_box`, `on_next_box`)
- Flush pending edits in active editor widgets (`self._commit_widget_edit()`) alongside `self._flush_quick_edit_session()` **before** changing `self.current_box_idx` / `self.is_box0_active` (and before `_navigate_pinned_speaker`), ensuring pasted/IME/speaker edits are always recorded in `undo_journal` before moving to another box.

#### `[MODIFY]` `misora.py` (`L11434–L11605`, `L11850–L12085`, `L6565` — `on_undo`, `on_redo`, `_apply_delta`, `_sync_clean_view_to_current_box`)
1. **Fix `is_box0_active` in `_apply_delta()`:**
   - In `BoxEditDelta` (`L11884`): explicitly set `self.is_box0_active = False` when jumping to `target_idx`.
   - In `BoxStructuralDelta` (`L12028`, `L12058`): explicitly set `self.is_box0_active = False` when boxes remain after insert/delete (falling back to Box 0 only if `len(self.current_doc.boxes) == 0` and `has_metadata()`).
   - Verify `MetadataDelta`, `DocumentRecordsDelta`, and `BoxSnapshotReplaceDelta` branches remain consistent.
2. **Eliminate Box 0 / Preview clobbering in `on_undo()` and `on_redo()`:**
   - Add `if getattr(self, "is_box0_active", False): return` guard at the top of `_sync_clean_view_to_current_box()`.
   - In `on_undo()` / `on_redo()`, skip calling `_sync_clean_view_to_current_box()` when `self.is_box0_active`, `self.var_continuous_view.get()`, or `self.var_preview_compiled.get()` is active.
3. **Auto-jump focus, scroll, and visual feedback:**
   - Capture `prev_target = (-1 if self.is_box0_active else self.current_box_idx)` before applying deltas.
   - When Undo/Redo lands on a dialogue box in Dialogue View (non-Preview), ensure `txt_dialogue.see("1.0")` and restore focus cleanly to `txt_dialogue` (or `txt_box0_summary` when jumping to Meta/Box 0) when no modal grab is active.
   - In All Script View, `_update_views()` already invokes `_focus_continuous_box(target_idx, move_cursor=True)` to scroll and highlight the jumped card.
   - Sync `open_documents[open_k]["current_box_idx"]` and `["is_box0_active"]` after jump.
   - When `new_target != prev_target`, include the destination in status/toast feedback (e.g., `Undid: Edit box #2 (Box #2)` or `Undid: Edit Story Metadata (Meta)`).
4. **Sync Row 3 Undo/Redo tooltips in `ui/mixins/chrome.py` (`L768` — `_sync_edit_menu_states`):**
   - Update `btn_ribbon_undo` / `btn_ribbon_redo` tooltips with `undo_label` / `redo_label` so translators immediately see which box will be undone/redone next.

---

### Component 3 — `BUG-NEW-03`: `Ctrl+A -> Copy -> Paste` Extra Linebreak

#### `[MODIFY]` `misora.py` (`L4451–L4465` — `_bind_shortcuts`)
- Add `_on_text_select_all(self, event: tk.Event) -> Optional[str]` and bind it on Tk's `"Text"` class for `<<SelectAll>>`:
  ```python
  def _on_text_select_all(self, event: tk.Event) -> Optional[str]:
      """Select full Text contents excluding Tk's trailing sentinel newline (BUG-NEW-03)."""
      w = getattr(event, "widget", None)
      if not isinstance(w, tk.Text):
          return None
      try:
          if not w.winfo_exists():
              return "break"
          w.tag_remove("sel", "1.0", tk.END)
          if w.compare("1.0", "<", "end-1c"):
              w.tag_add("sel", "1.0", "end-1c")
          if str(w.cget("state")) != "disabled":
              w.mark_set(tk.INSERT, "end-1c")
              w.see(tk.INSERT)
      except tk.TclError:
          pass
      return "break"
  ```
- Bind `self.bind_class("Text", "<<SelectAll>>", self._on_text_select_all)` inside `_bind_shortcuts()`.
  - Covers `<Control-Key-a>`, `<Control-Lock-Key-A>`, and `<Control-Key-slash>` on **every `tk.Text` widget** across the app (`txt_dialogue`, `txt_box0_summary`, `txt_continuous`, `txt_quick_edit`, `_qe_seg_widgets`, All Script cards, `txt_raw`, MTL scratchpads, Subtitle editor, dialogs), leaves `Entry`/`TEntry` untouched, and keeps `_on_misora_shortcut()` returning `None` for native `Ctrl+A` (preserving `test_p3_s13_ribbon_shortcuts.py:338`).
- **Defense-in-depth on `<<Copy>>` / `<<Cut>>`:** Clamp `sel.last` to `"end-1c"` **only** when `w.compare("sel.last", "==", "end")` before running `tk_textCopy` / `tk_textCut`, so mouse-dragged/triple-clicked EOF selections also never leak Tk's synthetic sentinel `\n`, while intentional newlines before EOF remain untouched.

#### `[MODIFY]` `ui/pa01_layout.py` (`L452–L470` — `select_active_editor_text`)
- Clear any existing `"sel"` tag (`widget.tag_remove("sel", "1.0", "end")`) before adding `"sel"` on `("1.0", "end-1c")` (and skip `tag_add` when empty), matching `_on_text_select_all()`.

#### `[MODIFY]` `misora.py` (`L6340–L6375` — `on_text_cut`, `on_text_copy`, `on_text_paste`)
- Resolve target widget using `self._get_active_text_widget()` (falling back to `self.txt_dialogue`) so Row 3 Text Cut/Copy/Paste buttons also target Box 0 Summary and Quick Edit cleanly instead of hardcoding `txt_dialogue`.

---

### Component 4 — `BUG-NEW-04`: Cross-Instance `Copy Box -> Paste Box`

#### `[NEW]` `core/win_clipboard.py`
- Pure-stdlib Win32 clipboard helper (zero Tkinter dependency, 64-bit safe `ctypes.wintypes` `argtypes`/`restype`, guarded to `sys.platform == "win32"`):
  - `win32_clipboard_set(text: str, hwnd: int = 0, retries: int = 5, delay: float = 0.05) -> bool`:
    - Encodes `text` as UTF-16LE + NUL (`\x00\x00`), retries `OpenClipboard(hwnd or None)`, calls `EmptyClipboard()`, allocates `GMEM_MOVEABLE`, copies bytes, unlocks, calls `SetClipboardData(CF_UNICODETEXT, hmem)` (freeing `hmem` only on failure), and always calls `CloseClipboard()` in `finally`.
  - `win32_clipboard_get(hwnd: int = 0, retries: int = 5, delay: float = 0.05) -> Optional[str]`:
    - Retries `OpenClipboard(hwnd or None)`. If `IsClipboardFormatAvailable(CF_UNICODETEXT)` is false, returns `""`. Otherwise locks `GetClipboardData(CF_UNICODETEXT)`, reads `ctypes.wstring_at(ptr)`, unlocks, closes clipboard, and returns text with `\r\n` / `\r` normalized to `\n`. Returns `None` only if `OpenClipboard` failed after all retries.

#### `[MODIFY]` `misora.py` (`L1052–L1081` — `safe_clipboard_get`, `safe_clipboard_set`)
- Add `_is_tk_clipboard_method_patched(self, *names: str) -> bool` checking whether any named method (`clipboard_get`, `clipboard_clear`, `clipboard_append`) is overridden in `vars(self)` or on `type(self)` compared to `tk.Misc` so unit tests that monkey-patch `app.clipboard_get` or `patch.object(app, "clipboard_clear", ...)` continue exercising the exact mocked Tk path.
- In `safe_clipboard_get(self)`:
  - If `sys.platform == "win32"` and not patched: read via `win32_clipboard_get(hwnd=...)`; if it returns a `str`, return it immediately (bypassing Tk's stale in-process selection cache). Fall back to `self.clipboard_get()` only if `win32_clipboard_get` returned `None`.
  - Otherwise: existing Tk `clipboard_get()` retry loop + CRLF/CR normalization.
- In `safe_clipboard_set(self, text: str) -> bool`:
  - If `sys.platform == "win32"` and not patched:
    1. Synchronously clear Tk's in-process clipboard ownership without re-entering `update()`:
       `self.tk.call("selection", "clear", "-selection", "CLIPBOARD")` (wrapped in `try/except tk.TclError`).
    2. Write eager UTF-16LE text via `win32_clipboard_set(text, hwnd=self.winfo_id())`.
    3. Return `True` on success, `False` (with warning log) on failure.
  - Otherwise: existing Tk `clipboard_clear(); clipboard_append(text); update_idletasks()` retry loop.

#### `[MODIFY]` `misora.py` (`L7209–L7265` — `on_box_paste`)
- Keep the existing in-instance `_box_clipboard` lossless 6-field fast-path when `getattr(self, "_box_clipboard_text", None) == clip_text`.
- When pasting from another Misora instance (`_box_clipboard` is `None` and `clip_text.strip()` is non-empty):
  - Parse `clip_text` with `core.script_codec.parse(clip_text)` as already done for dialogue blocks.
  - **Meta-only CSIF handling:** If `not parsed_blocks and not result.metadata.is_empty()` and `self.current_doc.has_metadata()`, route cleanly to `self._show_paste_preview_and_apply(clip_text, source_label="Box Paste Clipboard", confirm=confirm)` instead of falsely reporting `"Dialogue Box clipboard is empty"`.
- Verify all entry points in Instance B work directly after Instance A's `on_box_copy()`:
  - `Ctrl+Alt+V` / `Edit -> Paste Dialogue Box(es)...` (`on_box_paste()`),
  - Row 3 `Replace` (`on_box_paste(mode="replace")`),
  - `Ctrl+V` inside `txt_dialogue` / Row 3 Text `Paste` (`_handle_editor_csif_paste` → `_show_csif_paste_chooser`),
  - `Ctrl+Shift+V` (`on_paste_cross_box()`).

---

## Verification Plan

### Automated Tests

Run all targeted existing suites plus a new dedicated Track 1 regression suite (`tests/test_v15_track1_core_bugfixes.py`) with `python -B -W error::SyntaxWarning`:

1. **New Track 1 Regression Suite (`tests/test_v15_track1_core_bugfixes.py`):**
   - **BUG-NEW-01:**
     - Under BOTH `PRESET_GLOBAL` (`Nunito Bold`) and `PRESET_JP` (`nintendoP_Humming-E_002pr`), assert 54 digits do NOT overflow (`has_width_overflow == False`, `d_equiv == 54`, `txt_dialogue.tag_ranges("line_overflow") == ()`), and 55 digits DO overflow at exact index 54 (`overflow_raw_start == 54`).
     - Under `PRESET_JP`, verify All Script card `_as_body_w` fits all 54 digits (`txt_body.bbox("1.53")` fully inside inner text width) and clips at digit 55.
     - Verify Auto Word Wrap under `PRESET_JP` wraps at 54 digits rather than 44 digits.
   - **BUG-NEW-02:**
     - Multi-box Dialogue edit (Box 1 → Box 2 → Box 3) → repeated Undo jumps 3 → 2 → 1 and restores exact text; repeated Redo jumps 1 → 2 → 3.
     - Per-file isolation: edits in File A and File B maintain independent stacks and never bleed across files.
     - Box 0 transitions: editing Box 1, navigating to Box 0 (Meta), pressing Undo exits Box 0 (`is_box0_active == False`, `panel_box0_metadata` unpacked, `clean_editor_row` packed) and jumps to Box 1; editing Box 0, navigating to Box 1, pressing Undo jumps back to Box 0 with `lbl_box_counter == "Meta"` (not clobbered to `"Box 1 / N"`).
     - Uncommitted paste/speaker edit followed immediately by `on_next_box()` commits to `undo_journal` and is undoable with auto-jump.
   - **BUG-NEW-03:**
     - Live `tk.Text` `<<SelectAll>>` + `<<Copy>>` + `<<Paste>>` on `txt_dialogue`, `txt_box0_summary`, and `txt_quick_edit` reproduces exact identical text for single-line, multi-line, trailing-newline, and empty strings (zero extra linebreak added).
     - Mouse-dragged EOF selection reaching `"end"` does not leak Tk's sentinel `\n` on copy/paste.
   - **BUG-NEW-04:**
     - Real **two-subprocess** Windows test: Process B first copies local text via Tk (`clipboard_append`), Process A copies CSIF dialogue box(es) (ASCII + Japanese Unicode) via `safe_clipboard_set()`, Process B reads via `safe_clipboard_get()` immediately and gets Process A's exact CSIF text (both while Process A is alive AND after Process A exits).
     - End-to-end `on_box_paste(confirm=False, mode="insert")` and `mode="replace"` from OS-clipboard-only CSIF (with `_box_clipboard = None`) including single box, multi-box, non-contiguous sparse CSIF, narration box, and Meta-only CSIF, plus XU003 placeholder leak guard preservation.

2. **Existing Suites to Run:**
   ```powershell
   python -B -W error::SyntaxWarning -m unittest `
     tests.test_v15_track1_core_bugfixes `
     tests.test_v15_s02_fonts_ruler_metrics `
     tests.test_v15_s09_core_fixes_54d `
     tests.test_p3_s17_pixel_rulers `
     tests.test_p3_s07_undo_locks_raw `
     tests.test_p3_s13_ribbon_shortcuts `
     tests.test_v15_s03_all_script_preview_paste `
     tests.test_bugfix_w1b_replace_undo_save_kernel `
     tests.test_stab_w2_04_t15_cross_file_clipboard_meta `
     tests.test_phase2_required
   ```
3. **Symbol Index Check:**
   - Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and run its `--check` mode per `AGENTS.md` once Python source changes are applied.

### Manual Verification (Native Windows 11, 125% DPI)

1. **`BUG-NEW-01`:** With `Japanese — nintendoP_Humming-E_002pr` selected, type `1234567890` repeated in Dialogue view — confirm `54d` ruler line and red overflow highlight start cleanly at **digit 55** (after 54 digits) and indicator reads `54/54d · 1/3L` at 54 digits. Switch to **All Script** — confirm 54 digits fit inside card box cleanly and digit 55 clips. Repeat with `Global — Nunito Bold`.
2. **`BUG-NEW-02`:** Open two files (File A and File B). In File A Dialogue view, edit Box 1, Box 5, Box 10, and Meta (Box 0). Press `Ctrl+Z` repeatedly — confirm Misora steps backward across every edited box, auto-jumping to each box (and toggling cleanly between Meta and Dialogue boxes), and `Ctrl+Y` steps forward identically without touching File B's history.
3. **`BUG-NEW-03`:** In Dialogue view (and Quick Edit / Box 0 Summary), press `Ctrl+A` → `Ctrl+C` → `Ctrl+V` repeatedly (and paste into another box) — confirm line count and trailing characters stay 100% identical with zero extra blank line.
4. **`BUG-NEW-04`:** Open **two Misora windows simultaneously**. Copy something in Window B first, then use `Copy Box` (Row 3 `Copy` or `Ctrl+Alt+C`) in Window A, switch to Window B, and use `Ctrl+Alt+V` (`Edit -> Paste Dialogue Box(es)...`), Row 3 `Replace`, and `Ctrl+V` inside `txt_dialogue` — confirm the paste chooser/replacement works directly on the first attempt with zero `.txt` workaround, including Japanese text and even after closing Window A.
