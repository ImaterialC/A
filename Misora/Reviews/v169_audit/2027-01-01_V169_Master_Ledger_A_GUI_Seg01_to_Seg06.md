# Misora `v1.6.9` — Master Ledger A: GUI, Shortcuts, Highlights, Mixins, Kernels, Dialogs & MTL/XUAT/Glossary UI (Segments 01–06)

- **Baseline:** `ImaterialC/Misora-Editor` `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Parent Index:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Cross_Audit_Recapitulation.md` (Rev 4)
- **Completeness Guarantee (Rev 4 FINAL — Zero Range-Bundling):** **100% lossless 1-to-1 mapping** of every single `BUG` (108 rows), `OVERENG` (52 individual items), and `OPINION` (73 individual items) from all 12 Segment 01–06 reports (6 GPT Web + 6 Qwen = **202,994 bytes**), synced with `ADJ-03`, `ADJ-04`, `ADJ-07`, `ADJ-08` and direct live-code P1 verification.

---

## Segment 01 — Shortcuts, NumLock/AltGr, Focus & Grab Lifecycle
- **Sources:** `2027-01-01_Seg01_Shortcuts_Focus_Grabs_GPT.md` (11,382 B) · `Qwen_markdown_20270101_9kg0kcczd.md` (20,626 B)
- **Raw Checksum:** GPT `2 BUG / 1 OVERENG / 3 OPINION` · Qwen `13 BUG / 7 OVERENG / 8 OPINION` (Overlaps: `-2 BUG` -> **13 BUG / 8 OVERENG / 11 OPINION**).

### 1.1 BUG (13 Deduplicated — 100% Mapped)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S01-B01** | **P1** | Qwen `BUG-01` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `misora.py:1961-1991,2046-2050,2365-2366` (`_on_misora_shortcut`, `_guard_root_shortcut`) | Read-only viewer guard checks `not is_shift`, letting `Ctrl+Shift+V` leak into `on_paste_cross_box` from `txt_results`/`txt_raw_text`; `_guard_root_shortcut` has `block_auxiliary` but no read-only viewer check. Block mutating Shift shortcuts on read-only viewers in both paths. |
| **S01-B02** | **P1** | Qwen `BUG-02` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/live_preview.py:242-264` (`_ensure_txt_dialogue_editable`) | Unconditionally sets `txt_dialogue.state="normal"` without checking `is_box_locked(idx)` (unlike `box_edit_kernel.py:1052`), unlocking locked box editors on Preview off/split/Legacy exit. Add `is_box_locked` guard. |
| **S01-B03** | **P2** | **BOTH** (GPT `#1` + Qwen `BUG-03`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `misora.py:1841,1910-1925` (`_is_auxiliary_input_widget`, `_get_active_text_widget`) | **Adjudicated (`ADJ-04`):** Real host attribute is `self._ai_prompt_panel` (`side_drawer.py:203-209`). `_is_auxiliary_input_widget` looks up `self.ai_prompt_panel`, so `Ctrl+L`, `Ctrl+Shift+V`, and `Ctrl+Alt+*` leak to root when focused in `txt_ai_prompt`. Fix lookup to `_ai_prompt_panel`. |
| **S01-B04** | **P2 / TRADE-OFF** | **BOTH** (GPT `#2` + Qwen `BUG-04`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/live_preview.py:520-539` (`on_dialogue_content_changed`) | **Adjudicated (`ADJ-03`):** When `prev_eff=="split"` and focus is on `txt_dialogue`, early-return skips `evaluate_effective_mode` (`editor_full` Split->Legacy auto-switch). Intentional `v1.6.9` anti-lock guard while typing; owner must decide whether to keep focused editing (update docstring + re-eval on `<FocusOut>`) or switch immediately. |
| **S01-B05** | **P2** | Qwen `BUG-05` (+ GPT `OP#1`) | `PROVEN-IN-SANDBOX` | `ui/mixins/speaker_autocomplete.py:375-417` (`_restore_speaker_entry_focus`) | Whitelist only exempts 5 editors (`txt_dialogue`, `txt_quick_edit`, `search_entry`, `replace_entry`, `txt_box0_summary`); `entry_speaker.focus_force()` + nested `self.update()` can steal focus from All Script cards, AI Prompt, Raw edit, QE segments, and MTL scratchpads. Use generic editor predicate and drop nested `update()`. |
| **S01-B06** | **P2** | Qwen `BUG-06` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/dark_menubar.py:103-112,297-343` (`show`, `dismiss`) | `show()` calls `self.dismiss()` before `self.previous_focus = self.app.focus_get()`, overwriting originating editor with transient menu/root across header hops (File->Edit->Escape loses editor focus). Capture/preserve `previous_focus` before internal dismiss. |
| **S01-B07** | **P2** | Qwen `BUG-07` | `PROVEN-IN-SANDBOX` | `ui/dark_menubar.py:225-253` (`click`) | Outside-click calls `dismiss(restore=False)` and `_focus_clicked` skips `takefocus=="0"` widgets (Label/Frame background), dropping editor focus completely. Restore `previous_focus` when clicked widget is non-focusable. |
| **S01-B08** | **P2** | Qwen `BUG-08` | `PROVEN-IN-SANDBOX` | `misora.py:1787-1799` (`on_insert_ruby._commit`) | When `selected_base` was non-empty, `_commit` ignores user edits to `b_txt` (Base Text field) and re-wraps original widget selection. Replace selection with edited `b_txt`. |
| **S01-B09** | **P2** | Qwen `BUG-09` | `PROVEN-IN-SANDBOX` | `misora.py:2251-2272` (`_on_entry_select_all`, `_bind_shortcuts`) | Binds only `"Entry"` and checks `isinstance(w, tk.Entry)`; misses `ttk.Entry` (`TEntry`) in dialogs/options. Bind `TEntry` and accept `(tk.Entry, ttk.Entry)`. |
| **S01-B10** | **P2** | Qwen `BUG-10` | `PROVEN-IN-SANDBOX` | `misora.py:2332-2359` (`_bind_shortcuts`) | Root `<Control-s>`, `<Control-q>`, `<Control-t>` lack uppercase `<Control-S>/<Control-Q>/<Control-T>` twins -> dead with CapsLock on untagged focus targets. Add uppercase twins (with Shift-bit check where needed). |
| **S01-B11** | **P2** | Qwen `BUG-11` | `PROVEN-IN-SANDBOX` | `misora.py:2094` (`_on_misora_shortcut` step 5) | CSIF `Ctrl+V` checks `isinstance(event.widget, tk.Widget)` (true for Button/Label/Canvas) and passes non-Text widgets directly to `_handle_editor_csif_paste`. Restrict to `isinstance(event.widget, tk.Text)`. |
| **S01-B12** | **P2** | Qwen `BUG-12` | `SOURCE-OBSERVED` | `ui/kernels/box_edit_kernel.py:1086,1107` (`_on_dialogue_edited`) | Indexes `self.current_doc.boxes[idx]` without bounds check (`0 <= idx < len(boxes)`). Stale index after delete/merge raises `IndexError`. |
| **S01-B13** | **P2** | Qwen `BUG-13` | `PROVEN-IN-SANDBOX` | `ui/live_preview.py:558-607` (`install_box_wheel.navigate`) | Resets `remainder=0` after 1 nav on Windows (`delta=240` -> 1 box only); bypasses accumulator on non-Windows (hyper-sensitive trackpads). Consume `remainder // 120` notches consistently. |

### 1.2 OVERENG (8 Distinct — 100% Mapped)
- **S01-OE01 (GPT `#1`):** Duplicate `if self.var_continuous_view.get():` All Script exit block in `misora.py:1469-1474` (`apply_ngui_wrapper`; second branch unreachable).
- **S01-OE02 (Qwen `OV-01`):** `ui/dark_menubar.py` full custom `Listbox` menu engine (root of `S01-B06/B07`).
- **S01-OE03 (Qwen `OV-02`):** `ui/live_preview.py:115-160` pixel-calibrated 3-condition preview fallback with magic constants (`22/22/16/30`, `520`, `26px`, `\n`-only ignoring wrap).
- **S01-OE04 (Qwen `OV-03`):** `ui/legacy_seam.py:15-58` uncached dynamic host resolution (`sys.modules`/`Path`) on hot paths.
- **S01-OE05 (Qwen `OV-04`):** `ui/mixins/speaker_autocomplete.py` layered `after_idle` + `focus_force` + nested `update()` + 4 flags + 20 ms FocusOut defer.
- **S01-OE06 (Qwen `OV-05`):** `misora.py:1832-1888` `_get_active_text_widget` long hand-maintained candidate enumeration.
- **S01-OE07 (Qwen `OV-06`):** `ui/live_preview.py:558-607` global `<Map>` bindtag injection for Ctrl+Wheel box navigation.
- **S01-OE08 (Qwen `OV-07`):** `ui/ai_prompt_panel.py:40-42,446-513` verbose double-case binding boilerplate + speculative `k/d/n` blocked keys.

### 1.3 OPINION (11 Individual Items — 100% Unbundled)
- **S01-OP01 (GPT `#1`):** Speaker focus restore should use ownership-based predicate rather than narrow whitelist + `focus_force`.
- **S01-OP02 (GPT `#2`):** Add transition-focused Windows/Tk test sequence for `DarkMenuBar` (open -> submenu -> outside-click -> Alt mnemonic -> theme change -> modal grab).
- **S01-OP03 (GPT `#3`):** Registration asymmetry: `txt_mtl_all_list` is in `_is_readonly_viewer_widget` (`misora.py:1941`) but omitted from `_bind_shortcuts` (`L2267-2297`); document non-focusability or register consistently.
- **S01-OP04 (Qwen `#1`):** Centralized modifier handling (`is_alt_modifier`, AltGr, CapsLock `bind_all` find) is solid — keep and extend to root `s/q/t` and `ttk.Entry`.
- **S01-OP05 (Qwen `#2`):** Consolidate aux / viewer / editable-workspace widget lists into a single source of truth.
- **S01-OP06 (Qwen `#3`):** `ui/live_preview.py:450-455` `cycle_preview_mode` couples to external checkbutton auto-toggle side effect (`var_preview_compiled`); direct callers with var False become no-ops. Make cycle self-contained.
- **S01-OP07 (Qwen `#4`):** `ui/live_preview.py:518-527` `preview_tokens` keys on `id(current_doc)` (GC id-reuse risk); prefer `weakref` or monotonic doc serial.
- **S01-OP08 (Qwen `#5`):** `ui/dark_menubar.py:76` `<Alt-{label[0].lower()}>` collides if two menus share first letter; `speaker_autocomplete.py:281-287` `_on_speaker_key_release` skip-list omits `ISO_Level3_Shift`, `Caps_Lock`, `Num_Lock`, `Scroll_Lock`.
- **S01-OP09 (Qwen `#6`):** `ui/kernels/box_edit_kernel.py:1237` `on_clear_dialogue_skeleton` calls `self.logger.exception(f"Failed to clear box {i}:", e)` (stray %-format arg).
- **S01-OP10 (Qwen `#7`):** Add automated binding-table, modifier-matrix, DarkMenuBar focus, and preview regression tests.
- **S01-OP11 (Qwen `#8`):** Severity rationale (P1 = mutation/editability invariants; P2 = focus/UX).

---

## Segment 02 — UI Highlight/Selection, WCAG, Ruler, Preview & Ruby
- **Sources:** `2027-01-01_Seg02_Highlights_Ruler_Preview_Ruby_GPT.md` (10,665 B) · `Qwen_markdown_20270101_edi1ea8sp.md` (17,729 B)
- **Raw Checksum:** GPT `5 BUG / 2 OVERENG / 6 OPINION` · Qwen `19 BUG (2 P1 + 11 P2 + 6 in BUG-14) / 6 OVERENG / 6 OPINION` (Overlaps: `-2 BUG`, `-1 OE` -> **22 BUG / 7 OVERENG / 12 OPINION**).

### 2.1 BUG (22 Deduplicated — 100% Mapped Individually)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S02-B01** | **P1** | Qwen `BUG-01` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/preview_ruby.py:105-158` (`parse_markup`), `ui/kernels/theme_style_kernel.py:1493-1626` (`_insert_compiled_ngui_text`) | Both preview renderers emit `[color=...]`, `[/color]`, and `[c]hex[/c]` as literal text despite `core/ngui_tags.py` recognizing `_COLOR_MARKUP`. Handle `_COLOR_MARKUP` via shared semantics table. |
| **S02-B02** | **P1** | Qwen `BUG-02` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/preview_ruby.py:142-143`, `ui/kernels/theme_style_kernel.py:1493-1626` | `[/]` resets style flags/font scale only (`style = Style()`) and does NOT clear `colors`/`color_stack`, leaking color through the rest of the message. Clear color stack on `[/]` in both renderers. |
| **S02-B03** | **P2** | **BOTH** (GPT `#1` + Qwen `BUG-04`) | `PROVEN-IN-SANDBOX` | `ui/pa01_layout.py:841-867` (`get_pa01_box_cluster_palette`) | 2-candidate `best_contrast_fg(surface, fg_text, "#ffffff")` lacks black candidate & 4.5 floor (`2.59:1` on `#888888`, `1.23-1.37:1` on neon). Route through `_ensure_wcag_fg`. |
| **S02-B04** | **P2** | GPT `#2` | `PROVEN-IN-SANDBOX` | `ui/kernels/theme_style_kernel.py:601-626` (`_configure_editor_rich_tags`) | `compiled_ruby`/`compiled_player` use `best_contrast_fg(highlight_bg, accent, "#ffffff")` -> `3.545:1` on `#888888`. Use `_ensure_wcag_fg`. |
| **S02-B05** | **P2** | GPT `#3` | `PROVEN-IN-SANDBOX` | `ui/kernels/theme_style_kernel.py:192-197,714-717` | `Header.TLabel`, `Muted.TLabel`, `label_accent`, `label_voice` place raw theme colors on `bg_dark`/`bg_panel` (`1.00:1` on neon). Route through `_ensure_wcag_fg`/`contrast_safe_accent_fg`. |
| **S02-B06** | **P2** | GPT `#4` | `PROVEN-IN-SANDBOX` | `ui/kernels/theme_style_kernel.py:133-138,202-208` | `ribbon_primary_btn` reuses base `accent_fg` on `action_hover` (`3.545:1` on mixed custom theme). Compute hover foreground from `action_hover` like `Pink.TButton`. |
| **S02-B07** | **P2** | **BOTH** (GPT `#5` + Qwen `BUG-12`) | `PROVEN-IN-SANDBOX` | `ui/pa01_layout.py:1235-1281` (`measure_box0_summary_metrics`) | `para.split(" ")` drops leading/trailing spaces and undercounts whitespace-only paragraphs (dead `not words` branch; 80 spaces -> 0px, suppresses Box 0 overflow warning). Preserve whitespace & append unconditionally per paragraph. |
| **S02-B08** | **P2** | Qwen `BUG-03` | `PROVEN-IN-SANDBOX` | `ui/theme_utils.py:145-150,162-172` (`best_contrast_fg`, `action_colors`) | Default `dark_fg="#14141a"` causes `best_contrast_fg("#7a7a7a")` to pick `#ffffff` at `4.292 < 4.5` (pure `#000000` gives `4.89`). Floor with `#000000`/`#ffffff`. |
| **S02-B09** | **P2** | Qwen `BUG-05` | `PROVEN-IN-SANDBOX` | `ui/theme_utils.py:248-315` (`get_all_script_card_palette`) | Returns no `fg` token (`1.00-1.09:1` on adversarial `#888888`/neon) despite "WCAG-safe" docstring; 1-retry rail distinctness guard (`L272-275`) can still collide. |
| **S02-B10** | **P2** | Qwen `BUG-06` | `PROVEN-IN-SANDBOX` | `ui/theme_utils.py:80,96,136-142,268`; `theme_style_kernel.py:52-54` | Light/dark classification uses 3 inconsistent surfaces (`bg_dark`, `bg_editor`, `bg_panel`), causing `fg_accent="#f3eef9"` (`< 4.29:1`) on mixed-surface custom themes. Unify on one surface. |
| **S02-B11** | **P2** | Qwen `BUG-07` | `SOURCE-OBSERVED` | `ui/kernels/theme_style_kernel.py:1246-1490` | Dynamically created `cstyle_*` tags outrank `search_hit`/`sel` in non-ruby preview Text (no re-raise after insert). Re-raise `search_hit`/`sel` after compiled inserts. |
| **S02-B12** | **P2** | Qwen `BUG-08` | `SOURCE-OBSERVED` | `ui/kernels/theme_style_kernel.py:121-573` | Incomplete `inactiveselectbackground`/selection theming on `entry_box0_title/subtitle`, `entry_speaker`, `txt_results`, `txt_opened_files`, `txt_glossary`. |
| **S02-B13** | **P2** | Qwen `BUG-09` | `PROVEN-IN-SANDBOX` | `ui/ruby_layout.py:94,118-126,152-153`; `ui/ruby_view.py:26-533` | Oversized single ruby token stays on one line (`content_width=316` at `max_width=100`); `RubyCanvasView` has only vertical scroll, making right overflow unreachable. |
| **S02-B14** | **P2** | Qwen `BUG-10` | `SOURCE-OBSERVED` | `ui/dialogue_ruler.py:7-28,32-107`; `adv_host_kernel.py:1796-1816` | Ruler origin ignores `txt_dialogue.xview()` horizontal scroll while docstring L8 claims "even after scrolling". Sync `xview()` or document as static scale. |
| **S02-B15** | **P2** | Qwen `BUG-11` | `LIVE-VERIFIED` | `ui/preview_ruby.py:237`; `theme_style_kernel.py` | Hidden Text mirror appends ruby reading with no separator (`漢字かんじ`). Format with `format_inline_tokens` semantics (`漢字(かんじ)`). |
| **S02-B16** | **P2** | Qwen `BUG-13` | `PROVEN-IN-SANDBOX` | `ui/preview_ruby.py:115-126` | Nested ruby `[rub:outer][rub:inner]AB[/rub][/rub]` leaks literal `[/rub]` and drops inner reading. |
| **S02-B17** | **P2-lite** | Qwen `BUG-14a` | `SOURCE-OBSERVED` | `ui/kernels/theme_style_kernel.py:1246-1451` | Nameplate width measured regular-weight while drawn bold -> long speaker names can overflow plate. |
| **S02-B18** | **P2-lite** | Qwen `BUG-14b` | `SOURCE-OBSERVED` | `ui/kernels/theme_style_kernel.py:601-669` | `ngui_tag` candidate loop silently retains possibly-failing `accent_yellow` when no candidate passes all 3 mixed surfaces. |
| **S02-B19** | **P2-lite** | Qwen `BUG-14c` | `SOURCE-OBSERVED` | `ui/pa01_layout.py:557-612` (`bind_editor_reflow`) | Binds `<Configure>` with `add="+"` on 8 widgets per call; repeated calls accumulate handlers. |
| **S02-B20** | **P2-lite** | Qwen `BUG-14d` | `SOURCE-OBSERVED` | `assets/icon.py` (`_create_fallback_icon`) | Hardcoded 32px coordinates (`7..24px`) produce wrong glyph at `size != 32`. |
| **S02-B21** | **P2-lite** | Qwen `BUG-14e` | `PROVEN-IN-SANDBOX` | `ui/ruby_layout.py:103-108,155` | Trailing `\n` adds full empty row (`content_height` 52 vs 30, `line_count` 2; matches Text convention, cosmetic). |
| **S02-B22** | **P2-lite** | Qwen `BUG-14f` | `PROVEN-IN-SANDBOX` | `ui/preview_ruby.py:153-154` | Only `{0}`/`{playername}` substitute; `{1}` remains literal (confirm intent for `{\d+}`). |

### 2.2 OVERENG (7 Distinct — 100% Mapped)
- **S02-OE01 (BOTH: GPT `#1` + Qwen `OVERENG-05`):** Duplicated per-Tk-root bounded FIFO image-cache plumbing in `assets/preview_frames.py:15-66,507-535` & `assets/icon.py:26-37,143-258` (FIFO thrashes light/dark variants; extract shared LRU primitive).
- **S02-OE02 (GPT `#2`):** `ui/preview_ruby.py:174-260` duplicates per-run work building both hidden Text widget and Canvas draw records.
- **S02-OE03 (Qwen `OVERENG-01`):** Per-character `cstyle_*` gradient tag/run churn (`theme_style_kernel.py:1513-1544`, `preview_ruby.py:165-179`); 16/32-step shared ramp cuts Tk tags ~10x.
- **S02-OE04 (Qwen `OVERENG-02`):** 450-line `_apply_theme_and_fonts_live` with ~30 role branches + 9 copy-pasted `inactiveselectbackground` blocks (direct cause of `S02-B12`).
- **S02-OE05 (Qwen `OVERENG-03`):** `assets/icon.py` `THEME` duplicates `ui/theme_utils.py` `THEME_PRESETS["Misora Purple & White"]` value-for-value.
- **S02-OE06 (Qwen `OVERENG-04`):** Two work-area resolvers (`ui/geometry.py:_get_work_area` vs `ui/widgets.py:_resolve_work_area:62-69`).
- **S02-OE07 (Qwen `OVERENG-06`):** Dead alias `accent_panel_fg` (`theme_style_kernel`), duplicated `_is_locked_idx` (`pa01_layout.py:85-93` vs `151-159`), fragile `NavigationButton.configure` state->image override.

### 2.3 OPINION (12 Individual Items — 100% Unbundled)
- **S02-OP01 (GPT `#1`):** Preserve Tk-free `ui/ruby_layout.py` vs Tk-owning `ui/ruby_view.py` boundary.
- **S02-OP02 (GPT `#2`):** Ruler math is deliberately bounded; keep tooltip thresholds (`dialogue_ruler.py:17-25`) tied to calibration profile.
- **S02-OP03 (GPT `#3`):** `ui/geometry.py:202-206` hard `400x300` minimum is a policy leak if reused for small utility dialogs; make minimum caller-selectable.
- **S02-OP04 (GPT `#4`):** FIFO caches are properly bounded at 128 and pruned on teardown (not unbounded leaks).
- **S02-OP05 (GPT `#5`):** `assets/splash.py:58-59,69-89` centers fixed `600x400` against full screen, not monitor work area or DPI scale (manual check on small/high-DPI displays).
- **S02-OP06 (GPT `#6`):** Verification boundary (no Windows display/Tk loop exercised).
- **S02-OP07 (Qwen `#1`):** Unify contrast resolver with `#000000`/`#ffffff` floor + single light/dark classification surface.
- **S02-OP08 (Qwen `#2`):** Share one NGUI tag-semantics table between `preview_ruby` and `_insert_compiled_ngui_text`; retain 3000-soup fuzz harness as regression test.
- **S02-OP09 (Qwen `#3`):** Add h-scroll (or width clamp) to `RubyCanvasView`; align ruler code+docstring on scroll; format mirror copy with inline furigana.
- **S02-OP10 (Qwen `#4`):** Core math praise (selection/search palettes, 8000-case geometry, ruby layout, gradient fuzz, 60x6 ruler).
- **S02-OP11 (Qwen `#5`):** Audit coverage note (`ui/widgets.py`, `assets/preview_frames.py`, `_raise_dialogue_tags` remain for next pass).
- **S02-OP12 (Qwen `#6`):** Segment 02 verdict: Conditional Pass requiring `S02-B01/B02/B03/B08` before next stabilization wave.

---

## Segment 03 — Workspace Mixins, Dual View & Subtitle Editor
- **Sources:** `2027-01-01_Seg03_Workspace_Mixins_Dual_Subtitle_GPT.md` (8,316 B) · `Qwen_markdown_20270101_utkbgzz0v.md` (16,856 B)
- **Raw Checksum:** GPT `3 BUG / 2 OVERENG / 4 OPINION` · Qwen `19 BUG (3 P1 + 16 P2 incl. sub-items H1-4 & L1-2) / 8 OVERENG / 9 OPINION` (Overlaps: `-2 BUG` -> **20 BUG / 10 OVERENG / 13 OPINION**).

### 3.1 BUG (20 Deduplicated — 100% Mapped Individually, Including `ADJ-08`)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S03-B01** | **P1** | Qwen `P1-A` | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:125-150` (`_broadcast`, `set_paused`) | Any transient exception in `set_entries`/`set_paused` permanently calls `self.detach(view)` on a live docked console -> log feed dies permanently. Detach only when `not view.winfo_exists()`. |
| **S03-B02** | **P1** | **BOTH** (GPT `#1` + Qwen `P1-B`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/dual_view.py:605-660,1160-1169` (`_snapshot_for_index`, `populate_pool_card_source`) | Cache key builds full nested tuple over every box/seg/record arg on every lookup (`~3.98 ms/call`, `~39.8 ms` per 10-card scroll frame). Replace with `O(1)` monotonic document/snapshot revision counter. |
| **S03-B03** | **P1** | Qwen `P1-C` | `LIVE-VERIFIED` | `ui/mixins/side_drawer.py:166-209,457-462`; `misora.py` | `_side_drawer_pinned` has zero readers anywhere in repo -> Pin button is a dead placebo. Wire into narrow-layout auto-collapse or remove button (owner call D2). |
| **S03-B04** | **P2** | GPT `#2` | `SOURCE-OBSERVED` | `ui/mixins/all_script_view.py:1484-1490` (`_layout_as_visible_cards`) | Slices full `_as_slot_offsets[dlg_start_slot:]` (`O(N)`) before `bisect_right`. Pass `lo=dlg_start_slot` directly to `bisect_right`. |
| **S03-B05** | **P2** | **BOTH** (GPT `#3` + Qwen `P2-B`) | `PROVEN-IN-SANDBOX` | `panels.py:1619,1653`, `side_drawer.py:223`, `dual_view.py:142,165`, `debug_console.py:316`, `subtitle_editor.py:49-149` | Missing `exportselection=False` on `entry_box0_title/subtitle`, `ent_glossary_filter`, `source_box0_title/subtitle`, `_search_entry`, and subtitle `find`/timing `ttk.Entry`. |
| **S03-B06** | **P2** | Qwen `P2-A` | `PROVEN-IN-SANDBOX` | `ui/mixins/side_drawer.py:457-462` | Pin button builds with `📌` while `_side_drawer_pinned=False` -> first click is visual no-op (`📌` -> `📌`). Start with `📍` (if keeping Pin). |
| **S03-B07** | **NON-BUG / STYLE-NIT** | Qwen `P2-C` vs GPT `OE#1` | **ADJUDICATED (`ADJ-08`)** | `debug_console.py:285-286`, `bottom_dock.py:338`, `subtitle_editor.py:56-60,263,750,826` | Positional `tk.*Var(self)` is 100% valid Tkinter (`Variable.__init__(self, master=None, ...)`). GPT Seg 03 is right; NOT a runtime bug — optional style nit only. |
| **S03-B08** | **P2** | Qwen `P2-D` | `SOURCE-OBSERVED` | `ui/mixins/all_script_view.py:1863-1926` (`_focus_continuous_box`) | Keyboard/search navigation between cards does not sweep ghost `"sel"` on non-active cards (click path does). Clear `"sel"` in `_set_as_active_card`/`_focus_continuous_box`. |
| **S03-B09** | **P2** | Qwen `P2-E` | `PROVEN-IN-SANDBOX` | `side_drawer.py:211-290`, `panels.py:198,264` | `<Shift-Button-1>` unguarded on disabled click lists (`txt_glossary`, `txt_results`, `txt_opened_files`), allowing ghost selection extension. |
| **S03-B10** | **P2** | Qwen `P2-F` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:482-509` (`_render`) | Unconditional `see("end")` yanks user reading scrollback; full `delete`+reinsert of up to 2000 lines every 200ms/keystroke. Gate on tail-follow (`yview()[1] >= 0.999`) + incremental append. |
| **S03-B11** | **P2** | Qwen `P2-G` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:161-202,250-268` (`open_popout`, `shutdown`) | `open_popout` lacks `_stopped` guard after `shutdown()` nulls `self.app`, creating implicit root `Toplevel(None)`. |
| **S03-B12** | **P2** | Qwen `P2-H1` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:119-123` (`_append`) | `if items:` is truthy for empty generator -> broadcasts unnecessarily. |
| **S03-B13** | **P2** | Qwen `P2-H2` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py` (`set_paused`, `_paused_pending`) | `deque(maxlen=2000)` silently drops oldest paused entries with no overflow indicator. |
| **S03-B14** | **P2** | Qwen `P2-H3` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:88-103` (`start`) | Seed dedupe by `(timestamp,level,category,message)` drops distinct queued event identical to history. |
| **S03-B15** | **P2** | Qwen `P2-H4` | `PROVEN-IN-SANDBOX` | `ui/dialogs/debug_console.py:64-72` (`attach`) | Unguarded setter exception propagates while leaving throwing view registered in `views`. |
| **S03-B16** | **P2** | Qwen `P2-I` | `SOURCE-OBSERVED` | `ui/mixins/all_script_view.py:624-692` (`_on_toggle_continuous_view`) | Caret restore checks `if not self.current_doc`, so leaving All Script with an open doc loses active card caret offset (resets to `1.0`). |
| **S03-B17** | **P2** | Qwen `P2-J` | `SOURCE-OBSERVED` | `ui/dual_view.py:481-546` (`_set_active`) | If `split.add` raises, `active=False` while `requested` remains `True` -> user must toggle twice to recover. |
| **S03-B18** | **P2** | Qwen `P2-K` | `SOURCE-OBSERVED` | `ui/dual_view.py:1160-1341`; `all_script_view.py:1340-1363` | `populate_pool_card_source` formats & inserts hidden `txt_source` on every scroll rebind even when Dual View is inactive. |
| **S03-B19** | **P2** | Qwen `P2-L1` | `SOURCE-OBSERVED` | `ui/subtitle_editor.py:512-521` (`restore_original`) | Direct `s.original.by_uid[self.row.uid]` raises `KeyError` on added cues if invoked directly. |
| **S03-B20** | **P2** | Qwen `P2-L2` | `SOURCE-OBSERVED` | `ui/subtitle_editor.py:296-323` (`populate`) | Direct `passes[s.filter]` raises `KeyError` if stale/unknown filter value is restored from persistence. |

### 3.2 OVERENG (10 Distinct — 100% Mapped)
- **S03-OE01 (GPT `#1`):** Keyword `master=` style rule stricter than Tk positional constructor contract (`ADJ-08`).
- **S03-OE02 (GPT `#2`):** `_compute_as_selectable_order` / `_compute_as_shift_selection` / `_focus_continuous_box` (`all_script_view.py:27-64,1884-1900`) do repeated `O(N)` list builds & linear searches; maintain index map.
- **S03-OE03 (Qwen `#1`):** Legacy-seam ceremony (`resolve_legacy_callable`/`resolve_legacy_symbol` re-resolving top-level imports on every build/filter call).
- **S03-OE04 (Qwen `#2`):** `ui/mixins/chrome.py:15-41` `_ReplaceRowProxy` 27-line pack/grid adapter bypassed by `_show_replace_row`/`_hide_replace_row` (`L633-653`).
- **S03-OE05 (Qwen `#3`):** Dead WCAG `hl_fallback`/`hl_fg` calculations in `all_script_view.py:1048-1338`.
- **S03-OE06 (Qwen `#4`):** Dual View O(N) snapshot cache invalidation (see `S03-B02`).
- **S03-OE07 (Qwen `#5`):** Mid-file `import tkinter` cargo-cult comment in `debug_console.py:273-276`.
- **S03-OE08 (Qwen `#6`):** `debug_console.py:542-581` `_on_destroy` manually nulls private `ToolTip` fields instead of `tip.destroy()`.
- **S03-OE09 (Qwen `#7`):** `dual_view.py:790-991` `refresh_source` re-themes ~20 widgets (`apply_theme(sync_pool=False)`) on every box navigation.
- **S03-OE10 (Qwen `#8`):** Tripled MeCab stale-gen guard stacks across `bottom_dock.py` `_refresh_raw_text_panel` and `dual_view.py` `refresh_source`/`populate_pool_card_source`.

### 3.3 OPINION (13 Individual Items — 100% Unbundled)
- **S03-OP01 (GPT `#1`):** `all_script_view.py:485-486,525-526` `<Double-Button-1>` `"break"` on `lbl_src_meta`/`lbl_meta` is immediately overwritten by generic loop at `L558-567` (contradictory/dead guard).
- **S03-OP02 (GPT `#2`):** `bottom_dock.py:628-641` `_switch_bottom_tab` ignores `_flush_quick_edit_session()` boolean return.
- **S03-OP03 (GPT `#3`):** MeCab request keys capture `runtime.dispatch_epoch` (`dual_view.py:1273`, `bottom_dock.py:931`) but completion closures ignore it (check or remove from key).
- **S03-OP04 (GPT `#4`):** Other major lifecycle paths (card borders, click-list drag guards, subtitle import preview, debug popout detach) look sound.
- **S03-OP05 (Qwen `#1`):** Prioritize fixing `S03-B01` (detach-on-transient) and `S03-B02` (O(1) snapshot cache).
- **S03-OP06 (Qwen `#2`):** Wire or delete side-drawer pin (`S03-B03`/`S03-B06`).
- **S03-OP07 (Qwen `#3`):** Sweep `exportselection=False` & `master=` with a lint rule (`S03-B05`/`S03-B07`).
- **S03-OP08 (Qwen `#4`):** Add tail-follow gate + incremental append to DebugConsole (`S03-B10`).
- **S03-OP09 (Qwen `#5`):** Centralize `"sel"` clearing in active-card transition (`S03-B08`) and guard `Shift-Button-1` (`S03-B09`).
- **S03-OP10 (Qwen `#6`):** Capture per-card caret offset when leaving All Script (`S03-B16`) and skip hidden-source population (`S03-B18`).
- **S03-OP11 (Qwen `#7`):** Fragile index-based menu restore in `subtitle_editor.py:181-202` (`movie_menus`) & `chrome.py` (`_sync_edit_menu_states` hardcodes entries 0/1) — prefer label-keyed restore.
- **S03-OP12 (Qwen `#8`):** `subtitle_editor.py:818-860` (`export_script`) checks `path.resolve() in open_documents` instead of `_find_open_doc_key`.
- **S03-OP13 (Qwen `#9`):** Raw-extractor backslash-stripping note + verified-correct positive checks (20,000-case Shift range math, glossary line-map, MeCab stale-gen guards, subtitle import preview, `Text.count("displaylines")`, `PanedWindow(hide=True)`).

---

## Segment 04 — Desktop Core Kernels: Doc I/O, Persistence, Undo, Clipboard/Raw, Replace & Wrap
- **Sources:** `2027-01-01_Seg04_Desktop_Core_Kernels_Search_GPT.md` (13,333 B) · `Qwen_markdown_20270101_z1fjxjm4p.md` (30,503 B)
- **Raw Checksum:** GPT `7 BUG (1 P1 + 6 P2) / 1 OVERENG / 3 OPINION` · Qwen `18 BUG (3 P1 + 15 P2) / 7 OVERENG / 9 OPINION` (Overlaps: `-2 BUG` -> **23 BUG / 8 OVERENG / 12 OPINION**). *(Note: Qwen body-audited 4/9 files; `replace_kernel`, `search_replace`, `word_wrap_kernel`, `box_clipboard_raw_kernel`, `shell_integration` were body-audited by GPT only).*

### 4.1 BUG (23 Deduplicated — 100% Mapped Individually)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S04-B01** | **P1** | GPT `#1` | `LIVE-VERIFIED` | `ui/kernels/undo_kernel.py:130-161,959-1049` (`_apply_bulk_file_delta`) | Bulk-file Undo/Redo overwrites post-operation external disk edits without comparing live file against expected Replace-All SHA/text; rollback also restores opposite Replace-All snapshot rather than pre-undo live bytes. Store both-side SHA-256 and abort on mismatch. |
| **S04-B02** | **P1** | **BOTH** (GPT `#2` + Qwen `BUG-04-03`) | `LIVE-VERIFIED` | `ui/kernels/undo_kernel.py:243-466,671-755,758-803,806-941,1056-1098` | `_apply_document_records_delta`, `_apply_box_structural_delta`, `_apply_box_snapshot_replace_delta` leave `sync_manager`, locks, metadata, and `_widget_owners` outside rollback guards; failing delta is never reversed by outer batch loop and op is restored to retryable stack when `applied_deltas` is empty. |
| **S04-B03** | **P1** | **BOTH** (GPT `#5` + Qwen `BUG-04-01`) | `LIVE-VERIFIED` | `ui/kernels/document_io_kernel.py:851-885` (`_update_views` L875-883) | Page-view render `except` recovery still sets `state="normal"` and stamps `"dialogue"` owner even when `insert` failed partway, allowing partial/empty widget text to overwrite the model on next flush/save. |
| **S04-B04** | **P1** | Qwen `BUG-04-02` | `LIVE-VERIFIED` | `ui/kernels/persistence_kernel.py:959-1046` (`_sync_open_bundle_after_disk_restore`) | Fails to handle subtitle cache invariant (`doc is None`, `subtitle=SubtitleSession`). Assigns new `doc/env/obj` before crashing on `b_doc.boxes`, pairing stale `SubtitleSession` with fresh Unity env/obj. Mirror `_reload_diverged_entry_from_disk`. |
| **S04-B05** | **P2** | GPT `#3` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:418-435,498-563,620-637` | Plain-text and v2-script Save have no external-disk conflict preflight (only bundles run `_check_external_bundle_conflict_before_save`). Add compare-before-write fingerprint prompt. |
| **S04-B06** | **P2** | GPT `#4` | `SOURCE-OBSERVED` | `box_clipboard_raw_kernel.py:19-31`; `persistence_kernel.py:853-863,1132-1154,1206-1215` | `on_enter_raw_edit_mode` ignores `_flush_active_widget()` returning False; `save_project` unconditionally calls `_exit_raw_edit_mode(refresh=False)`, silently discarding dirty Raw Commands buffer. |
| **S04-B07** | **P2** | GPT `#6` | `SOURCE-OBSERVED` | `ui/kernels/box_clipboard_raw_kernel.py:130-227,704-775` (`on_apply_raw_commands`, `on_box_cut`) | Both mutate AST and unregister JP keys before committing Undo delta with no surrounding rollback handler. Wrap in document checkpoint + undo batch. |
| **S04-B08** | **P2** | GPT `#7` | `LIVE-VERIFIED` | `ui/kernels/replace_kernel.py:767-945` (`_write_replace_all` L918-934) | Text/v2 Replace All checks SHA then calls `write_atomic_utf8` separately (residual TOCTOU window; bundle path passes `expected_source_sha256`). |
| **S04-B09** | **P2** | Qwen `BUG-04-04` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:208-216` (`_flush_active_widget`) | Speaker flush exceptions swallowed (`except Exception: pass`) and returns `True`, silently losing speaker edit on tab switch/save-project. |
| **S04-B10** | **P2** | Qwen `BUG-04-05` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:153-163` (`_widget_owner_matches`) | Same-document fallback allows commit when `edit_modified()` is True even if stamped box UID differs from active box (cross-box write risk). |
| **S04-B11** | **P2** | Qwen `BUG-04-06` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:184-188,200-206` (`_flush_active_widget`) | Plain-text continuous view flushes `txt_continuous` without checking `var_preview_compiled` or widget owner (asymmetric with `_has_pending_reload_edits:889`). |
| **S04-B12** | **P2** | Qwen `BUG-04-07` | `SOURCE-OBSERVED` | `ui/kernels/document_io_kernel.py:521-537` (`open_file`) | `reload_from_disk` prunes undo journal only for subtitles; story reload leaves old deltas able to resurrect pre-reload memory over reloaded disk state. |
| **S04-B13** | **P2** | Qwen `BUG-04-08` | `SOURCE-OBSERVED` | `ui/kernels/document_io_kernel.py:1184-1229` (`_reload_diverged_entry_from_disk`) | Bundle branch skips refreshing `entry["original_metadata"]`, `_invalidate_glossary_lifetime`/`_new_doc_lifetime_id`, and `tier2_kernel.attach`. |
| **S04-B14** | **P2** | Qwen `BUG-04-09` (+ GPT `OP#1`) | `LIVE-VERIFIED` | `ui/kernels/document_io_kernel.py:1584-1604,1650-1697` (`_inject_document_entry`) | Separate-destination Inject marks source entry `dirty=False` + `mark_saved(cur_p)` even though source file was untouched, disarming reload/close prompts (owner call D4). |
| **S04-B15** | **P2** | Qwen `BUG-04-10` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:504-515` (`_persist_document_core`) | Save preflight guards run outside `try:` block; reload exceptions escape unhandled instead of triggering `refuse_save()`. |
| **S04-B16** | **P2** | Qwen `BUG-04-11` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:662-666`; `undo_kernel.py:11-32` | Post-write bookkeeping (`_record_saved_checkpoint`, `mark_saved`, `_dirty_state_changed`, unguarded `record_saved_baseline`) sits inside primary save `try:`, reporting "Save Failed" after verified disk write. |
| **S04-B17** | **P2** | Qwen `BUG-04-12` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:633-643` | Absent cache entry on plain-text save silently defaults to `utf-8`/`has_bom=False`/`newline=None` and writes `saved_text` into throwaway dict. |
| **S04-B18** | **P2** | Qwen `BUG-04-13` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:99-102,871,916-919` (`_expected_widget_owner`) | Subtitle branch indexes `rows[session.index]` without bounds check; `IndexError` escapes `on_reload`. |
| **S04-B19** | **P2** | Qwen `BUG-04-14` | `SOURCE-OBSERVED` | `ui/kernels/persistence_kernel.py:444-446,1176` | `_save_active_document_state` & `workspace_session` use raw path equality instead of `_find_open_doc_key` (BUG-24 Windows casing). |
| **S04-B20** | **P2** | Qwen `BUG-04-15` | `SOURCE-OBSERVED` | `ui/kernels/document_io_kernel.py:93-105` (`_process_opened_folder`) | Counts failed `open_file()` calls as successes and forces search scope to `"current"` even when `opened == 0`. |
| **S04-B21** | **P2** | Qwen `BUG-04-16` | `SOURCE-OBSERVED` | `ui/kernels/undo_kernel.py:173-189,243-466` (`on_undo`, `on_redo`, `_restore_failed_undo_op`) | When compensating rollback fails, op is dropped from both stacks without invalidating `saved_revision`, causing journal-fallback dirty eval to mislabel dirty state. |
| **S04-B22** | **P2** | Qwen `BUG-04-17` | `SOURCE-OBSERVED` | `ui/kernels/undo_kernel.py:243-466` (`on_undo`, `on_redo` flush preamble) | Non-subtitle flush calls `_flush_quick_edit_session()` + `_commit_widget_edit()` with no return-value check or error catch (asymmetric with subtitle `_flush_active_widget()`). |
| **S04-B23** | **P2** | Qwen `BUG-04-18` | `SOURCE-OBSERVED` | `ui/replace_prescan_dialog.py:28-43,74-115` (`run_scan`, `_wait`) | Non-`Exception` worker death hangs `SimpleQueue.get()`/spinner forever; `grab_set()` `TclError` after `deiconify()` leaks visible non-modal Toplevel + running worker + `after` timer. |

### 4.2 OVERENG (8 Distinct — 100% Mapped)
- **S04-OE01 (GPT `#1`):** `ui/mixins/search_replace.py:360-399` `on_start_search` runtime signature negotiation & mock `side_effect` introspection around `_run_background_search`.
- **S04-OE02 (Qwen `OVERENG-04-01`):** `ui/replace_prescan_dialog.py:47-48,81-83` `_test_bypass_dialogs` global flag forks production concurrency semantics.
- **S04-OE03 (Qwen `OVERENG-04-02`):** `document_io_kernel.py:1063-1171` `_snapshot_and_remap_doc_metadata` tautological in both restore callers (`persistence_kernel.py:976,1067` pass `expected_doc=new_doc`).
- **S04-OE04 (Qwen `OVERENG-04-03`):** `undo_kernel.py:243-353` vs `356-466` ~110L verbatim `on_undo`/`on_redo` twins.
- **S04-OE05 (Qwen `OVERENG-04-04`):** `persistence_kernel.py:500-710` 211L dual-mode `_persist_document_core` with fragile `is tracked` identity checks.
- **S04-OE06 (Qwen `OVERENG-04-05`):** `document_io_kernel.py:1515-1526` vs `1545-1556` duplicated doc-kind classification ladder.
- **S04-OE07 (Qwen `OVERENG-04-06`):** `undo_kernel.py:819-906` manual 12-field memento (still misses `_widget_owners`).
- **S04-OE08 (Qwen `OVERENG-04-07`):** Large monolith hotspots (`on_box_paste` 284L, `_show_box_paste_mode_dialog` 160L, `on_start_search` 181L, `apply_auto_word_wrap` 375L, `revert_auto_word_wrap` 377L).

### 4.3 OPINION (12 Individual Items — 100% Unbundled)
- **S04-OP01 (GPT `#1`):** Name separate-destination Inject distinctly from source saved.
- **S04-OP02 (GPT `#2`):** Replace All 4-scope safeguards, `_replace_box_preserving_segments`, `_select_result_index` Preview shutdown, and `on_reload` Raw check look sound.
- **S04-OP03 (GPT `#3`):** Coverage boundary (source-only, no Win32 DnD/Tk/UnityPy execution).
- **S04-OP04 (Qwen `#1`):** Unify fail-closed flush policy across dialogue, speaker, undo, and save preflights.
- **S04-OP05 (Qwen `#2`):** Separate primary-write failure from secondary bookkeeping failure; move `record_saved_baseline` inside checkpoint try.
- **S04-OP06 (Qwen `#3`):** Decide reload<->history contract explicitly across all document kinds.
- **S04-OP07 (Qwen `#4`):** Model separate-destination inject as distinct `injected` state rather than `dirty=False` + `mark_saved`.
- **S04-OP08 (Qwen `#5`):** Document DEC-18 size+mtime fast-path reliance on Layer-2 SHA inside `save_bundle_story`.
- **S04-OP09 (Qwen `#6`):** DnD hit-test (`_is_point_in_editor_workspace`) reviewed sound (`shell_integration.py` ctypes wndproc unaudited by Qwen).
- **S04-OP10 (Qwen `#7`):** Fail closed/re-detect encoding on absent entry; note `_apply_bulk_file_delta` closed-file encoding inheritance & XU003 arming asymmetry.
- **S04-OP11 (Qwen `#8`):** Pending Qwen body-audit probes for 5 monoliths (`replace_kernel`, `search_replace`, `word_wrap_kernel`, `box_clipboard_raw_kernel`, `shell_integration`).
- **S04-OP12 (Qwen `#9`):** Audit honesty note (all 18 findings SOURCE-OBSERVED).

---

## Segment 05 — Options Modal, Bundle Integrity/Inspector UI, Tier-2 Restore UI & Lifecycle
- **Sources:** `2027-01-01_Seg05_Dialogs_Options_Integrity_Lifecycle_GPT.md` (8,834 B) · `Qwen_markdown_20270101_n5ez36th7.md` (24,464 B)
- **Raw Checksum:** GPT `2 BUG / 2 OVERENG / 3 OPINION` · Qwen `10 BUG / 8 OVERENG / 7 OPINION` (Overlaps: `-1 OE` -> **12 BUG / 9 OVERENG / 10 OPINION**). *(Qwen `paths_tab.py` & `mecab_glossary_tab` slice 1 index-only).*

### 5.1 BUG (12 Distinct — 100% Mapped, Including `ADJ-07`)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S05-B01** | **P2** | GPT `#1` | `SOURCE-OBSERVED` | `ui/dialogs/options_tabs/ai_log_tab.py:253-277` (`_save_quick_launch_urls`) | Ignores `_save_user_prefs(silent=True)` returning `False` (e.g. DPAPI/IO error) and reports "AI Quick Launch URLs saved." Roll back in-memory map and show error on failure. |
| **S05-B02** | **P2** | GPT `#2` | `SOURCE-OBSERVED` | `ui/kernels/lifecycle_prefs_kernel.py:135-139,195-212` (`_on_app_exit`) | Exit-time prefs-save failure calls `set_status(...)` immediately before `destroy()`, making warning invisible and contradicting docstring. Show synchronous modal warning or clarify contract. |
| **S05-B03** | **P2** | Qwen `B1` | `PROVEN-IN-SANDBOX` | `ui/dialogs/continuation_warning.py:333-358` (`_fit_and_center`) | Clamps against primary `winfo_screenwidth/height` instead of monitor work area -> dialog jumps off secondary monitors. Use `ui.geometry.sanitize_window_geometry`. |
| **S05-B04** | **P2** | **BOTH** (Qwen `B2` + GPT `OP#2`) | `LIVE-VERIFIED` + `PROVEN-IN-SANDBOX` | `ui/kernels/bundle_tools_kernel.py:212-231` (`finish_many`) | Silently skips reopening all previously closed tabs if user switched active tab or started editing mid-job (no status/toast). Reopen in background or notify user explicitly. |
| **S05-B05** | **P2** | Qwen `B3` | `SOURCE-OBSERVED` | `ui/tier2_restore_dialog.py:98,200-204,274` (`_preview`, `show_xuat_backup`) | Unguarded `win.grab_set()` without `update_idletasks`/`wait_visibility`; on `TclError`, leaves orphan non-modal Toplevel open with live commit callbacks. |
| **S05-B06** | **P2 (NARROWED via `ADJ-07`)** | Qwen `B4` | **ADJUDICATED (`ADJ-07`)** + `LIVE-VERIFIED` | `ui/dialogs/common.py:908-916`, `options_modal.py:200`, `inject_dialog.py:171`, `continuation_warning.py:322`, `setup_wizard.py:185` | **Live-code correction (`ADJ-07`):** `AutoWordWrapDialog` DOES call `_build_ui` -> `update_idletasks()` -> `grab_set()` in order (`dce3faa0`). Genuine remaining defect is silent `try/except: pass` modality degradation across dialogs without retry/error surfacing. Centralize shared modal-grab lease helper. |
| **S05-B07** | **P2** | Qwen `B5` | `LIVE-VERIFIED` | `ui/dialogs/bundle_audit_common.py:563-612,724-753` (`close`) | `close(shutdown=True)` clears `app._bundle_mutating` immediately while non-daemon writer thread may still be mid-write. Keep lock until worker acknowledges or bounded-join. |
| **S05-B08** | **P2** | Qwen `B6` | `SOURCE-OBSERVED` | `ui/kernels/lifecycle_prefs_kernel.py:134-215,488-590` (`_on_app_exit`) | Sets `completed_destroy = True` *before* `self.destroy()`; if `destroy()` raises partway, `_exit_in_progress` wedges `True` permanently blocking future WM_DELETE. |
| **S05-B09** | **P2** | Qwen `B7` | `SOURCE-OBSERVED` | `ui/kernels/lifecycle_prefs_kernel.py:623-824` (`_load_user_prefs`) | Corrupt-config recovery backs up file but leaves partially mutated `self.*` fields/dicts from before the throw instead of resetting cleanly to defaults. |
| **S05-B10** | **P2** | Qwen `B8` | `LIVE-VERIFIED` | `ui/kernels/bundle_tools_kernel.py:201-210` (`reserve_many`) | Rollback reopen loop has no per-path `try/except`; one `open_file` failure masks original error and strands remaining closed tabs. |
| **S05-B11** | **P2** | Qwen `B9` | `SOURCE-OBSERVED` | `ui/dialogs/options_modal.py:295-409` (`show_category`) | Draft-preservation guard covers only `("mtl", "appearance")`; switching away discards unsaved Quick Launch / Paths / Debug drafts. |
| **S05-B12** | **P2** | Qwen `B10` | `SOURCE-OBSERVED` | `ui/dialogs/common.py:897-899,929-1181` (`AutoWordWrapDialog`) | Apply button stays enabled when `total_boxes == 0`; `_on_apply` mutates `app._ww_allow_tier2_tolerance`/`_ww_auto_insert_boxes` before `apply_auto_word_wrap` succeeds. |

### 5.2 OVERENG (9 Distinct — 100% Mapped)
- **S05-OE01 (GPT `#1`):** Duplicate global Tcl `after` timer sweeps in `lifecycle_prefs_kernel.py:178-186` & `335-369`.
- **S05-OE02 (BOTH: GPT `#2` + Qwen `O4`):** ~100L manual widget cycle-breaking in `destroy()` (`L488-590`) + reflective `inspect.signature` child-widget teardown (`L417-480`) across inconsistent `_close`/`_teardown`/`_on_close` names.
- **S05-OE03 (Qwen `O1`):** `tier2_kernel.py:211-231` + `tier2_restore_dialog.py:165,170,175` runs full evidence chain (disk read + dual parse + Ed25519) 3x per restore click and on every tab attach on UI thread.
- **S05-OE04 (Qwen `O2`):** `tier2_kernel.py:176-194` `_doc_lineage_state` cache key is `O(document)` per call -> `O(doc^2)` across render pass.
- **S05-OE05 (Qwen `O3`):** `tier2_restore_dialog.py:183-185` recomputes full lineage for every applied box (`O(applied * doc)`).
- **S05-OE06 (Qwen `O5`):** `options_modal.py:432-751` 86-method (~320L) mechanical delegation facade.
- **S05-OE07 (Qwen `O6`):** `bundle_tools_kernel.py:26` bool-as-index `DIALOGS[inspect]`; `translation_inspector_dialog.py` `counts()` mutates button styles as side effect.
- **S05-OE08 (Qwen `O7`):** `finish_many`/`reserve_many` double-open `active_closed` tab; `finish_many:216` conflates `success_paths=()` with `None`.
- **S05-OE09 (Qwen `O8`):** `mtl_xuat_tab.py:1305` dead `tab_eng == xuat_cache.ENGINE` branch; `options_modal.py:212-269` `_refresh_modal_theme` walks entire widget tree on every Quick Launch keystroke.

### 5.3 OPINION (10 Individual Items — 100% Unbundled)
- **S05-OP01 (GPT `#1`):** Standardize 4 modal grab lifecycles into one shared lease helper.
- **S05-OP02 (GPT `#2`):** Reopen closed recovery tabs in background or explicitly warn user; keep partial-cancellation disclosure prominent.
- **S05-OP03 (GPT `#3`):** `AutoWordWrapDialog`, multi-file revert, Tier-2 proof, DPAPI pre-serialization & geometry clamping look coherent at source level.
- **S05-OP04 (Qwen `3.1`):** Verified-safe negatives (MTL engine-ID mapping, `_focus_continuous_box(-1)` Box-0 sentinel, `checked_path` return identity, XUAT revert core TOCTOU, `+-N` geometry, DPAPI abort order).
- **S05-OP05 (Qwen `3.2`):** Unify 4 modal lifecycles + 3 geometry policies (`sanitize_window_geometry`).
- **S05-OP06 (Qwen `3.3`):** Options commit semantics inconsistent (Appearance revertible vs Log/XUAT/order immediate; Live Preview mutates `app.prefs`/`app.theme` in place; Quick Launch saves whole prefs).
- **S05-OP07 (Qwen `3.4`):** Wrap `bundle_audit_common._poll._complete` in `try/finally` to restore `_controls()`; add `prepared`/batch close mode to eliminate `O(n^2)` `close_file` churn during `reserve_many`.
- **S05-OP08 (Qwen `3.5`):** Institutionalize sandbox probe tests (`reserve_many`/`finish_many`, multi-monitor geometry, continuation centering, DPAPI abort).
- **S05-OP09 (Qwen `3.6`):** Coverage disclosure (`paths_tab.py` & `mecab_glossary_tab` slice 1 index-only).
- **S05-OP10 (Qwen `3.7`):** Overall verdict: prioritize `S05-B03/B04/B05/B06`.

---

## Segment 06 — MTL Drawer, XUAT Dialogs & Host Kernels
- **Sources:** `2027-01-01_Seg06_MTL_XUAT_Glossary_UI_Hosts_GPT.md` (11,443 B) · `Qwen_markdown_20270101_11xl4msxu.md` (26,064 B)
- **Raw Checksum:** GPT `3 BUG / 4 OVERENG / 5 OPINION` · Qwen `16 BUG (1 P1 + 15 P2) / 6 OVERENG / 10 OPINION` (Overlaps: `-1 BUG` [GPT `#1` splits cleanly across Qwen `B04` + `B05`] -> **18 BUG / 10 OVERENG / 15 OPINION**). *(Qwen `mtl_settings_dialog.py` & `xuat_cleanup_dialog.py` index-only).*

### 6.1 BUG (18 Deduplicated — 100% Mapped Individually)
| Master ID | Sev | Origin (Source ID) | Status / Evidence | File:Line & Symbol | Finding & Concrete Fix |
|---|---|---|---|---|---|
| **S06-B01** | **P1** | Qwen `SEG06-B01` | `LIVE-VERIFIED` | `ui/dialogs/mtl_batch_dialog.py:43,91-93,151-160,259-306,538-542` | `_begin_batch` sets `_is_running=True` before fallible `var_delay.get()` (free-text Spinbox) / engine build and before creating `_worker_cancel` or starting poll. First-run error -> `_on_close` raises `AttributeError` (unclosable modal); later-run error -> `withdraw()` without poll -> **invisible Toplevel holds app grab forever**. |
| **S06-B02** | **P2** | **BOTH** (GPT `#1a` + Qwen `SEG06-B04`) | `SOURCE-OBSERVED` | `ui/mixins/mtl_drawer.py:497-520,847-868`; `ui/mtl_drawer_helpers.py:330-343` | Dialogue scratchpad hand-edited drafts are silently discarded on box navigation (`reset_external`) and on Dialogue->All Script mode switch (`_set_mtl_drawer_mode` destroys card widgets with no flush). |
| **S06-B03** | **P2** | **BOTH** (GPT `#1b` + Qwen `SEG06-B05`) | `SOURCE-OBSERVED` | `ui/mixins/mtl_drawer.py:1189-1194,1237-1244,1377-1388`; `ui/mtl_drawer_helpers.py:293-307` | In-flight *manual* engine results unconditionally overwrite user-typed scratchpad drafts (Dialogue & All Script) and call `edit_reset()` destroying Ctrl+Z recovery (empty guard exists only for live-auto). |
| **S06-B04** | **P2** | GPT `#2` | `SOURCE-OBSERVED` | `ui/kernels/mtl_host_kernel.py:408-429,543-568,1135-1176` | 3 single-result MTL apply paths (drawer Apply, All Script Apply Selected, F8 poll) mutate AST without rollback if `undo_journal.record()` raises (unlike `mtl_batch_dialog` & `glossary_host_kernel`). |
| **S06-B05** | **P2** | GPT `#3` | `SOURCE-OBSERVED` | `ui/kernels/xuat_host_kernel.py:244-260`; `ui/mtl_drawer_helpers.py:406-409` | `_supersede_xuat_build()` clears `_xuat_index_callbacks` and notifies only singleton `_xuat_on_superseded`, silently dropping joined live-auto waiters. |
| **S06-B06** | **P2** | Qwen `SEG06-B02` | `SOURCE-OBSERVED` | `ui/kernels/xuat_host_kernel.py:264,309,387,459` (`_publish_xuat`) | Kernel def requires keyword-only `unavailable` with no default; 3 internal call sites omit it (masked only by `misora.py:3229` wrapper; breaks direct kernel hosts and wedges `_xuat_loading=True`). |
| **S06-B07** | **P2** | Qwen `SEG06-B03` | `SOURCE-OBSERVED` | `ui/kernels/xuat_host_kernel.py:486-521` (`on_import_from_xuat`) | Runs blocking sync `build_xuat_index` on Tk thread and drops 3-category snapshot (`_publish_xuat(None)`) *before* checking if Import dialog is already open. |
| **S06-B08** | **P2** | Qwen `SEG06-B06` | `SOURCE-OBSERVED` | `ui/mixins/mtl_drawer.py:1310-1322` (`_flush_mtl_all_scratchpad`) | Silently discards user-typed All-Script scratchpad text whenever XUAT is transiently unusable (e.g. background scan loading). |
| **S06-B09** | **P2** | Qwen `SEG06-B07` | `SOURCE-OBSERVED` | `ui/dialogs/mtl_assistant_dialog.py:969-988` (`_on_apply`) | Records `BoxEditDelta` without `old_seg_texts`/`new_seg_texts` and uses raw `old_box.uid` (diverges from batch/drawer/F8/import apply paths; breaks multi-seg Undo). |
| **S06-B10** | **P2** | Qwen `SEG06-B08` | `SOURCE-OBSERVED` | `ui/dialogs/mtl_assistant_dialog.py:862,904-930` (`_on_fetch_all`) | Queries paid engines (`DeepL`, `LLM / OpenAI`) in parallel with zero consent prompt and zero rate-limit delay. |
| **S06-B11** | **P2** | Qwen `SEG06-B09` | `SOURCE-OBSERVED` | `ui/dialogs/mtl_assistant_dialog.py:689-693` (`_on_engine_change`) | Mutates `app.mtl_config.active_engine` in place bypassing `commit_mtl_config_transaction` (no rev bump/invalidation; later leaks into prefs when pinning a card). |
| **S06-B12** | **P2** | Qwen `SEG06-B10` | `SOURCE-OBSERVED` | `ui/kernels/glossary_host_kernel.py:1150-1155` | Raises bare `IndexError` to Tk callback for out-of-range sparse clipboard indices instead of `messagebox.showwarning`. |
| **S06-B13** | **P2** | Qwen `SEG06-B11` | `SOURCE-OBSERVED` | `ui/kernels/glossary_host_kernel.py:1258,1324-1340,1387-1412` | Ordinary-paste rollback fails to restore `_modified_boxes`/`_modified_box_uids`/`current_box_idx`; lipsync merged branch risks `DocumentRecordsDelta(old_records=None)`. |
| **S06-B14** | **P2** | Qwen `SEG06-B12` | `SOURCE-OBSERVED` | `ui/mixins/mtl_drawer.py:976-1022,1267,1622`; `core/mtl_engine.py:747` | Gate-blocked dispatches leak `req_revs` and cancel prior in-flight request; synchronous `t.start()` error leaks `_mtl_single_pending` (50 ms poll forever). |
| **S06-B15** | **P2** | Qwen `SEG06-B13` | `SOURCE-OBSERVED` | `ui/xuat_cache.py:383-397,464-468,528-551` (`invalidate_engines`) | Resets previously `"stale"` edited-survivor card to `prov=None, stale=False`, laundering it past "Refresh required" gate. |
| **S06-B16** | **P2** | Qwen `SEG06-B14` | `SOURCE-OBSERVED` | `ui/xuat_cache.py:667-680`; `ui/kernels/mtl_host_kernel.py:402` | XUAT card scratchpad is editable & applied at Apply time, yet unconditionally wiped on every index publish/box refresh. |
| **S06-B17** | **P2** | Qwen `SEG06-B15` | `SOURCE-OBSERVED` | `ui/kernels/mtl_host_kernel.py:890` (`_on_mtl_all_script_apply_all`) | Omits `allow_manual_override=True`, silently skipping direct-bypass rows shown as ✓ ready in list. |
| **S06-B18** | **P2** | Qwen `SEG06-B16` | `SOURCE-OBSERVED` | `ui/dialogs/mtl_batch_dialog.py:235-253` | Miscounts newly-locked boxes as "unresolved", overstates fallback count across skipped rows, and shows "Engine changed" on `_is_running` re-entrancy. |

### 6.2 OVERENG (10 Distinct — 100% Mapped)
- **S06-OE01 (GPT `#1`):** 5 overlapping XUAT provenance validators (`usable`, `external_miss_decision`, `cached_external`, `all_result_valid`, `external_card_valid` at `ui/xuat_cache.py:265-553`).
- **S06-OE02 (GPT `#2`):** `ui/xuat_cache.py` mixes pure cache policy, async orchestration, and multiple Tk dialogs.
- **S06-OE03 (GPT `#3`):** `ui/dialogs/mtl_batch_dialog.py:21-28` imports private helpers directly from `mtl_assistant_dialog.py`.
- **S06-OE04 (GPT `#4`):** `ui/kernels/glossary_host_kernel.py:1001-1444` owns the generic ordinary-script paste pipeline.
- **S06-OE05 (Qwen `SEG06-O1`):** Hand-rolled `_DaemonMTLPool` + 50ms busy-wait + dispatcher thread (`mtl_host_kernel.py:716-858`; double-error emission & 3x rate-limit drift).
- **S06-OE06 (Qwen `SEG06-O2`):** `mtl_assistant_dialog.py:643-644` polls queue at 20 Hz forever even while idle.
- **S06-OE07 (Qwen `SEG06-O3`):** `glossary_host_kernel.py:790,1033,1179` switches UX path via `askyesno.__module__ != "tkinter.messagebox"` + `_glossary_test_hook`.
- **S06-OE08 (Qwen `SEG06-O4`):** `glossary_host_kernel.py:849-975` triple full-AST deepcopy + private journal surgery under `_lock`.
- **S06-OE09 (Qwen `SEG06-O5`):** Positional 5/6/7/8/10-tuple `req_meta` algebra across `mtl_drawer.py` & `mtl_host_kernel.py` (replace with dataclass).
- **S06-OE10 (Qwen `SEG06-O6`):** `ui/xuat_cache.py:64-65,81-84` strips `<...>` HTML tags from plain Tk label error strings, mangling `<int>`/`<urlopen error>`.

### 6.3 OPINION (15 Individual Items — 100% Unbundled)
- **S06-OP01 (GPT `#1`):** Strong MTL stale-result discipline (provider rev, identity, hash, seq, provenance) — preserve when consolidating.
- **S06-OP02 (GPT `#2`):** Conservative XUAT 3-category gating — do not weaken.
- **S06-OP03 (GPT `#3`):** Clean cleanup preview isolation.
- **S06-OP04 (GPT `#4`):** Thorough Glossary publication/apply barriers & XU003 ingress guards (good model for weaker MTL Apply paths).
- **S06-OP05 (GPT `#5`):** Conservative drawer pin/reorder preserving widget undo stacks.
- **S06-OP06 (Qwen `#1`):** Preserve strong batch/import/cleanup/glossary identity patterns.
- **S06-OP07 (Qwen `#2`):** **XU003 guards are arming-scoped (`glossary_host_kernel.py:352-354,380-381`)** — disarming glossary after masked copy lets `[[G_...]]` tokens paste & save as literal story text; scan regardless of arming.
- **S06-OP08 (Qwen `#3`):** Aborted glossary copy leaves masked payload on OS clipboard (`L650-655`); consider scrubbing/restoring clipboard on abort.
- **S06-OP09 (Qwen `#4`):** `mtl_drawer.py:1114-1117` uses `Path(file_p).resolve() not in open_documents` instead of `_find_open_doc_key` (drops results under symlink/junction dirs).
- **S06-OP10 (Qwen `#5`):** F8 (`mtl_host_kernel.py:1100-1107`) discards results for `uid`-None/0 boxes (unlike `mtl_batch_dialog` index fallback).
- **S06-OP11 (Qwen `#6`):** `mtl_assistant_dialog.py:634-639` ignores `translate_cancelled` queue message -> stale "Translating..." label.
- **S06-OP12 (Qwen `#7`):** `mtl_drawer_helpers.py:117-124` `sync_cards` `KeyError`s on missing card and fails to `pack_forget` cards not in `order`.
- **S06-OP13 (Qwen `#8`):** Minor grab hygiene: `xuat_cache.py:1060` unguarded `parent.grab_current()`; `glossary_preview.py:410-417` single try wraps `grab_set`+`wait_window` (grab error skips wait and leaves orphan non-modal dialog).
- **S06-OP14 (Qwen `#9`):** `_poll_xuat_index_queue:471-481` breaks mid-fanout on supersession, dropping remaining joined listeners without terminal notice.
- **S06-OP15 (Qwen `#10`):** Coverage debt: `mtl_settings_dialog.py`, `xuat_cleanup_dialog.py`, and `mtl_host_kernel.py:85-360` need body-level follow-up + fake-Tk harnesses.
