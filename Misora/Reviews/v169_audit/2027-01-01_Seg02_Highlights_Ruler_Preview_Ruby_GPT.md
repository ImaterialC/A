# Blind adversarial audit — Segment 02

- **Source:** `ImaterialC/Misora-Editor`
- **Audited ref:** `main` at `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Scope:** the 12 requested theme, tag, ruler, ruby, PA-01, geometry, widget, and asset modules.
- **Method:** canonical file reads pinned to the audited commit; pure-Python contrast and deterministic width-accounting probes. No UnityPy, Windows display, Tk GUI, or manual visual QA was used. Sandbox results below are limited to the exact pure calculations described.

## 1. BUG (P0/P1/P2)

### P2 — PA-01 button foreground can fail WCAG AA on custom themes — PROVEN-IN-SANDBOX

`ui/pa01_layout.py:841-867`, `get_pa01_box_cluster_palette()`, chooses `cluster_fg` and `btn_fg` using `best_contrast_fg(surface, theme["fg_text"], "#ffffff")`. Unlike `_ensure_wcag_fg()` in `ui/theme_utils.py:175-199`, this resolver does not guarantee a 4.5:1 minimum when the supplied custom foreground is itself unsuitable. The returned `btn_fg` is applied as real button text by `ui/kernels/theme_style_kernel.py:220-230` (`_apply_theme_and_fonts_live()`).

Probe results:
- Uniform `#888888` theme: `cluster_fg/cluster_bg = 2.883:1`; `btn_fg/btn_bg = 2.593:1`.
- Neon theme (`fg_text=#ffff00`): cluster and button text are also below 4.5:1 (approximately 1.23:1 and 1.37:1).

Built-in themes pass this pair check. The defect is limited to adversarial custom palettes, but the PA-01 button text becomes materially hard to read. Resolve against black/white (or use `_ensure_wcag_fg`) rather than treating arbitrary `fg_text` as a safe dark candidate.

### P2 — Compiled ruby/player tags can fall below 4.5:1 — PROVEN-IN-SANDBOX

`ui/kernels/theme_style_kernel.py:601-626`, `_configure_editor_rich_tags()`, assigns `compiled_ruby` and `compiled_player` foregrounds using `legacy.best_contrast_fg(highlight_bg, accent, "#ffffff")`. `best_contrast_fg()` only selects the better of those two candidates; it does not enforce WCAG AA (`ui/theme_utils.py:162-172`).

With the adversarial uniform `#888888` theme, both accent candidates are `#888888`; white is selected, but white on `#888888` is only **3.545:1**. The same failure occurs for compiled Ruby/player spans rendered through the preview Text widget. Built-in preset colors pass. Use the minimum-ratio resolver already present in `ui/theme_utils.py:175-199` for these tag foregrounds.

### P2 — Several semantic label roles bypass contrast correction — PROVEN-IN-SANDBOX

`ui/kernels/theme_style_kernel.py:714-717` configures `Header.TLabel` with raw `misora_pink` and `Muted.TLabel` with raw `fg_muted`; the base `TLabel` surface is set to `bg_dark` at line 714. The same bypass appears in the `label_accent` and `label_voice` role branches at lines 192-197, which place raw accent colors on `bg_panel`.

In the neon adversarial theme, `Header.TLabel` uses magenta text on the magenta `bg_dark` (1.00:1), and `label_voice` uses green text on the green `bg_panel` (1.00:1). These are actual themed label paths, not merely unused palette outputs. Route text-bearing role colors through `_ensure_wcag_fg` / `contrast_safe_accent_fg`; retain raw colors only for non-text decoration.

### P2 — Ribbon primary-button hover reuses foreground chosen for the base fill — PROVEN-IN-SANDBOX

`ui/kernels/theme_style_kernel.py:133-138`, `_apply_theme_and_fonts_live()`, computes one `accent_fg` against `action_bg`. The `ribbon_primary_btn` branch then reuses that foreground for both the base fill and the different `action_hover` fill (`ui/kernels/theme_style_kernel.py:202-208`). This differs from the `Pink.TButton` map in `ui/kernels/theme_style_kernel.py:799-810`, which computes foregrounds for each state.

A mixed custom theme with white `bg_dark/bg_panel`, `misora_pink=#000000`, and `misora_pink_hover=#888888` produces white foreground on both states: 21.00:1 on the base fill, but only **3.545:1** on hover. `action_colors()` supplies fills, not paired foregrounds (`ui/theme_utils.py:145-150`). Compute the hover foreground from `action_hover` for this Tk role as well.

### P2 — Box 0 summary width accounting drops leading/trailing spaces — PROVEN-IN-SANDBOX

`ui/pa01_layout.py:1235-1281`, `measure_box0_summary_metrics()`, splits each paragraph with `para.split(" ")` and reconstructs candidates with `candidate = word if not cur else f"{cur} {word}"` (`1251-1255`). Empty split fields are lost when `cur` is empty, and trailing empty fields are not consistently emitted. This undercounts visible whitespace in the width estimate. The result controls the Box 0 summary status color at `ui/kernels/adv_host_kernel.py:1323-1329`.

Deterministic sandbox reproduction using a 10-pixel-per-character measure function and the source's 570-pixel 57d capacity:
- Two leading spaces plus 56 characters have an actual width of 580px, but the helper reports 560px and `is_overflow=False`.
- Eighty spaces have an actual width of 800px, but the helper reports 0px and `is_overflow=False`.

This does not mutate synopsis text; it can suppress the intended overflow warning for whitespace-padded content. Preserve whitespace when measuring or explicitly normalize the source text and make that policy visible to the user.

### Probe disposition — no defect found in the other requested palette/tag paths

- `get_text_selection_palette()` (`ui/theme_utils.py:90-116`): active selection foreground/background and the foreground against `inactive_bg` passed the built-in and four requested adversarial theme probes. Call sites set `inactiveselectbackground` alongside the same selection foreground, including `theme_style_kernel.py:393-415,439-477`.
- `get_search_hit_palette()` (`ui/theme_utils.py:72-87`): the generated amber foreground is passed through `_ensure_wcag_fg(..., min_ratio=4.5)`; tested pairs passed.
- `action_colors()` (`ui/theme_utils.py:145-150`): it returns fills only. The standard ttk button styles calculate foregrounds per state; the separately reported defect is the ribbon Tk role reusing one foreground.
- `get_all_script_card_palette()` (`ui/theme_utils.py:247-315`): it returns surface/border tokens rather than foregrounds. The All Script consumer computes `hdr_fg`, `card_fg`, and muted glyph/badge colors with contrast helpers (`ui/mixins/all_script_view.py:1159-1177`); no failing text pair was found in the tested themes.
- `_highlight_ngui_tags()` and `_highlight_ngui_tags_for_widget()` (`ui/kernels/theme_style_kernel.py:1629-1669,1759-1777`) rebuild NGUI ranges and raise the selection/search/overflow tags. `_raise_dialogue_tags()` establishes the explicit priority order in `ui/kernels/adv_host_kernel.py:1394-1400`: overflow bands, NGUI syntax, search hit, then selection. No layering defect was established from source inspection.
- The preview path clears prior preview items, hides the Text window when Canvas ruby rendering owns the ink, and raises the nameplate last (`ui/kernels/theme_style_kernel.py:1257-1264,1414-1434`). No stale-highlight defect was established.
- `RubyCanvasView` switches selection colors on focus transitions (`ui/ruby_view.py:307-308,393-407`) and copies either selected clean surfaces, the clicked token, or inline furigana (`ui/ruby_view.py:458-495`). No focus/copy defect was established from the source path.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **LOW — duplicated bounded image-cache plumbing — SOURCE-OBSERVED.** `assets/preview_frames.py:15-66,507-535` and `assets/icon.py:26-37,143-205,230-258` each maintain a per-Tk-root cache with an entry cap, interpreter-liveness checks, FIFO eviction, and explicit pruning. The separation of preview art from icon assets is reasonable; the repeated lifecycle/eviction mechanics are the maintenance cost. Consider extracting only the small shared bounded-cache primitive if future changes keep both implementations in lockstep. Do not merge the caches themselves across Tk interpreters.
- **LOW — ruby preview maintains two render representations — SOURCE-OBSERVED.** `ui/preview_ruby.py:174-260` inserts each styled run into the hidden read-only Text widget and also builds Canvas draw records; `ui/kernels/theme_style_kernel.py:1422-1434` hides the Text window while the Canvas owns the visible ruby rendering. This preserves a text-backed representation, but it duplicates per-run insertion/tag work. Keep it while the hidden Text has an inspection/compatibility consumer; otherwise make that mirror lazy. No performance regression was measured here.

## 3. OPINI / KRITIK / SARAN (OPINION)

- **Good separation — SOURCE-OBSERVED.** `ui/ruby_layout.py:1-7,46-145` is a Tk-free layout/hit-test layer, while `ui/ruby_view.py:27-123,223-289` owns the Canvas and lifecycle. That is a useful boundary; avoid moving Tk details back into the layout module.
- **Ruler math is deliberately bounded — SOURCE-OBSERVED.** `ui/dialogue_ruler.py:32-107` refuses unsupported profiles, missing widths, unmapped/undersized canvases, and colliding labels. The caller schedules only a bounded retry (`ui/kernels/adv_host_kernel.py:1462-1490`). This is preferable to painting guessed measurements. The tooltip's fixed explanatory thresholds at `ui/dialogue_ruler.py:17-25` should remain tied to the same calibration profile when that profile changes.
- **Geometry is robust but policy-heavy — SOURCE-OBSERVED.** `ui/geometry.py:154-214` resolves a monitor work area and preserves right/bottom anchoring before containment clamping. Its hard 400x300 minimum at lines 202-206 is appropriate for a main window, but is a policy leak if the same helper is used for smaller utility dialogs; consider a caller-selectable minimum rather than changing the current main-window behavior globally.
- **The FIFO caches are bounded, not unbounded leaks — SOURCE-OBSERVED.** Both asset modules cap entries at 128 and the app teardown prunes root-owned entries (`ui/kernels/lifecycle_prefs_kernel.py:509-514`). FIFO is simpler than LRU; switch only if profiling shows repeated regeneration under cache churn.
- **Small-display splash behavior merits a manual check — SOURCE-OBSERVED.** `assets/splash.py:58-59,69-89` always centers a fixed 600x400 splash against full screen dimensions, not the monitor work area or DPI scale. This is not a proven defect, but could be clipped or awkward on a smaller work area/high-scale display.
- **Verification boundary — SOURCE-OBSERVED.** No Windows display or Tk event loop was exercised. In particular, native tag priority, focus delivery, clipboard integration, Win32 monitor selection, image presentation, and splash behavior remain source-audited rather than visually/runtime verified.
