# Draft Implementation Plan — `v1.5.0` Track 5: All Script Excel-Like Selection & Highlighting, Dark Native Chrome, and Right-Aligned Title Version

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase audit, critique, expansion, and finalization)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `40033c80d4bab3dafdc13222ea0a8d2ef627c0a5` (post-Track 4 + N-4 `3b33490f` + PA-02b layout reconciliation `40033c80`, internal `__version__ = "1.4.15.38"`)
- **Version & CI Policy (`DEC-01A` / `DEC-16`):** Keep internal `__version__ = "1.4.15.38"` during Track 5 (`v1.5.0` release cut occurs in the dedicated release-cut PR right after Track 5 passes). Keep Hosted CI pinned at **43 suites** (add new pure-Python headless tests inside existing registered suites).
- **Master Roadmap Pointer:** `ImaterialC/A` `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` — covers **`WISH-09`** (reconciles `T-10`), **`WISH-10`**, and **`WISH-11`**.

---

## 1. Observable Goals

1. **`WISH-09` — All Script Excel-Like Range Selection & Clear Pointer-vs-Selected Visuals:**
   - Enable range selection (`Shift + Up/Down` arrows extending/shrinking from an anchor, `Shift + Click` on cards/checkboxes) alongside existing checkbox/card clicks across virtualized `_AllScriptPoolCard` slots (preserving the 1,000-card pool cap and zero full-list rebuilds).
   - Keep **Active Pointer** (focused/cursor box where `Insert Box` and typing operate) unmistakably distinct from **Selected** cards (distinct accent border + active indicator vs tinted selection fill, plus clear combined styling when both apply).
2. **`WISH-10` — Dark Scrollbars & Dark Windows Native Title Bar:**
   - **Title bar:** Pure-stdlib `ctypes` `dwmapi.dll` `DwmSetWindowAttribute` (`DWMWA_USE_IMMERSIVE_DARK_MODE = 20`, fallback `19`) on the top-level wrapper HWND for `MisoraApp` and `tk.Toplevel` dialogs on startup and live theme switches (safe no-op on non-Windows).
   - **Scrollbars:** Theme scrollbars consistently across Dark/Light palettes (e.g., `ttk.Scrollbar` `clam` `TScrollbar` style / live refresh in `_apply_styles()` and `_apply_theme_and_fonts_live()`), preserving all `test_mod_*` AST locks.
3. **`WISH-11` — Right-Aligned Version in Window Title Bar:**
   - Render version at the far right of the title bar so dirty `*`, filename, and episode title stay intact on the left:
     - No file open: `Misora: Story Editor v<version>`
     - File open: `<*>filename.unity3d — Episode Title — Misora: Story Editor v<version>` (preserving Q-12 65-char truncation and `*` prefix).

---

## 2. Proposed Architecture & Touchpoints

- **`ui/mixins/all_script_view.py` & `misora.py` (`WISH-09`):**
  - Track selection anchor (`_as_selection_anchor`), update `_selected_boxes` on `Shift + Up/Down` and `Shift + Click` while keeping `current_box_idx` as the pointer, and apply distinct visual states for `pointer`, `selected`, and `pointer+selected` inside `_apply_as_card_visual_state()` while preserving `AllScriptViewMixin` callable locks.
- **`core/win_chrome.py` (NEW, stdlib-only) & `misora.py` / `ui/dialogs/*.py` (`WISH-10`):**
  - Pure-stdlib `apply_windows_dark_title_bar(hwnd, enabled: bool)` helper (zero Tk dependency; safe on Linux/CI).
  - Unify/refresh `TScrollbar` (`clam`) colors on theme changes and audit remaining classic `tk.Scrollbar` widgets while preserving `test_mod_06`/`test_mod_07`/`test_mod_11` AST locks.
- **`misora.py` (`WISH-11`):**
  - Update `_build_window_title()` to append `v{version}` at the far right; reconcile any exact title assertion in `tests/test_v15_s11d_import_ux_productivity.py`.

---

## 3. Open Design Points & Verification Focus for Smart Agent

- Verify `Shift + Up/Down` inside All Script card `txt_body` widgets does not conflict with normal caret movement inside a single card's lines (e.g., anchor step vs intra-card cursor, and `Ctrl+Alt` box shortcuts).
- Audit `test_mod_06`, `test_mod_07`, `test_mod_10`, `test_mod_11`, `test_pa02b_headless_contract`, and `test_v15_s11d_import_ux_productivity` before editing.
- Verify no `assets/icons/**` edits (`DEC-04`), Rule 22 intact, and zero `.pyc` delta.
