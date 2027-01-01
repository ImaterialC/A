# Misora/Reviews/v169_audit/2027-01-01_Seg02_Highlights_Ruler_Preview_Ruby_Qwen.md

**Blind adversarial audit — Segment 02**
Repo: `ImaterialC/Misora-Editor` @ `main` · commit `8ced16c5a67a0bab8b144685a136009941e8a8e9` · `v1.6.9`
Date: 2027-01-01 · Auditor: Qwen (gatekeeper blind pass) · Scope: no UnityPy, no Windows display.

**Method & evidence policy.** All canonical files were fetched as raw bytes at `8ced16c5` (raw.githubusercontent + jsdelivr fallback) and line numbers below refer to those bytes. Riri slice indexes (`83794b7d0d3e`) were used only for monolith navigation; slice-derived line spans were cross-checked against canonical downloads. ⚠️ The web-extractor summarizer was caught corrupting source (mangled `GRADIENT_RE`, dropped `\\n` escapes, and a fabricated `inactiveslectbackground` typo); **all such artifacts were discarded** — canonical bytes show `inactiveselectbackground` spelled correctly at 9 sites (kernel L292, 382, 400, 414, 447, 460, 472, 520, 1407). Sandbox has **no `_tkinter`**, so Tk-runtime behavior is `SOURCE-OBSERVED`; pure math/parsers were executed and are `PROVEN-IN-SANDBOX`. Two planned numeric runs (cluster-palette exec, box0-metrics exec) were cut short by tool quota; those items are honestly labeled `SOURCE-OBSERVED` with derived arithmetic.

**Coverage limits (blind-audit honesty).** `ui/widgets.py` and `assets/preview_frames.py` were downloaded canonical but only audited at index/usage level this pass (no body-level findings claimed). `_raise_dialogue_tags` is referenced (kernel L660, L1772; adv_host L387/411/1433) but defined outside Segment 02 — its internal order is not asserted. `assets/icon.py` / `assets/splash.py` findings rest on extractor text that was structurally sanity-checked; treat as lower-confidence `SOURCE-OBSERVED`.

---

## 1. BUG (P0/P1/P2)

**No P0 found.** 3000-case markup fuzz, 8000-case geometry fuzz, and ruler degenerate-viewport probes produced zero crashes / zero containment breaches.

### BUG-01 · P1 · `PROVEN-IN-SANDBOX` — `[color=…]` / `[/color]` / `[c]hex[/c]` markup renders as literal text in the game preview
- `ui/preview_ruby.py` L105–158 (`parse_markup`, esp. the fall-through `emit(raw)` at L155–156); twin in `ui/kernels/theme_style_kernel.py` L1493–1626 (`_insert_compiled_ngui_text`, final `else: emit_styled_run(tok)`) — twin is `SOURCE-OBSERVED`.
- `core/ngui_tags.py` L29/L48–61 (`NGUI_TOKEN_RE` includes `_COLOR_MARKUP`) recognizes these tokens, but neither renderer handles them.
- Sandbox: `parse_preview_ruby("[color=ff0000]hello[/color]")` → cells `('[color=ff0000]',''), ('hello',''), ('[/color]','')`; `"[c]ff0000[/c]hi"` → `('[c]ff0000[/c]',''), ('hi','')`.
- Impact: preview fidelity — the exact thing the frame exists for — shows raw markup. Fix: handle `_COLOR_MARKUP` in both parsers (push/pop color) or strip via the central masker.

### BUG-02 · P1 · `PROVEN-IN-SANDBOX` — `[/]` does not close color spans (NGUI `[/]` closes *all* tags)
- `ui/preview_ruby.py` L142–143: `[/]` resets `style` only; `colors` stack untouched. Twin: kernel `_insert_compiled_ngui_text` L1493–1626 (`[/]` branch resets flags/`font_scale`, not `color_stack`) — `SOURCE-OBSERVED`.
- Sandbox: `"[ff0000]red[/]after"` → `after` still `#ff0000`; control `[-]` correctly pops (`after` → `None`).
- Impact: wrong colors for the remainder of the message in both preview paths. Fix: clear `colors`/`color_stack` on `[/]` in both renderers (keep one shared semantics table).

### BUG-03 · P2 · `PROVEN-IN-SANDBOX` — `best_contrast_fg()` default `dark_fg="#14141a"` opens a sub-4.5 contrast band; `action_colors()` light branch passes custom fills straight into it
- `ui/theme_utils.py` L162–172 (`best_contrast_fg`), L145–150 (`action_colors` light branch returns `misora_pink*` verbatim).
- Sandbox: `best_contrast_fg("#7a7a7a") == "#ffffff"` at **4.292 < 4.5** (pure `#000000` would give 4.89 — the near-black default is the culprit). Failing fills `#7a7a7a` proven for all three action fills under `ADV gray-7a` and `ADV mixed-surfaces` themes.
- Consumers (`SOURCE-OBSERVED`): `ui/pa01_layout.py` L870–917 (`sync_pa01_view_segments`, `best_contrast_fg(selected_bg)`), L1059–1072 (`sync_dock_tabs`), kernel `_apply_styles` L672–1106 (`fg_accent`, `TEntry`/`Treeview` `selectforeground=fg_accent`).
- Fix: floor the resolver with pure `#000000`/`#ffffff` (as `_ensure_wcag_fg` L198 already does) or route all callers through `_ensure_wcag_fg`.

### BUG-04 · P2 · `SOURCE-OBSERVED` (derived) — `get_pa01_box_cluster_palette()` two-candidate foreground has no contrast floor
- `ui/pa01_layout.py` L841–867: `cluster_fg/btn_fg = best_contrast_fg(bg, fg_text, "#ffffff")` — only *theme fg* vs *white*; no black option, no `min_ratio`.
- Light cluster `#ede4fa` with adversarial `fg_text="#aaaaaa"` → picks `#aaaaaa` at ≈1.9 (white ≈1.2); `fg_text="#7a7a7a"` similarly fails. Numeric exec was quota-cut; arithmetic derived from canonical WCAG math. Built-in presets pass.
- Fix: same pure-black/white floor as BUG-03.

### BUG-05 · P2 · `PROVEN-IN-SANDBOX` (ratios) — `get_all_script_card_palette()` guarantees fill *distinctness* but no text contrast; docstring claims “WCAG-safe”
- `ui/theme_utils.py` L248–315. Returns no `fg` token; callers use theme `fg_text` (`SOURCE-OBSERVED` consumer assumption).
- Sandbox card_bg vs `fg_text`: `ADV all-#888888` → **1.00** (normal/active) / 1.03 (selected); `ADV neon` active `#00ffff` vs `#00ff00` → **1.09**; `ADV light-fg-on-light` → 2.32 / 1.91 / 1.77. Built-ins pass.
- Also `SOURCE-OBSERVED`: the one-retry distinctness guard (L272–275) can still collide — construct `highlight_bg = blend(panel,#2563eb,0.28)` and `accent_blue` so the 0.24 rail equals it; the fallback reproduces `highlight_bg` → rail invisible on active+selected cards. Fix: return a contrast-checked `fg` token and loop the distinctness fallback.

### BUG-06 · P2 · `PROVEN-IN-SANDBOX` (divergence) — light/dark classification uses three different surfaces
- `ui/theme_utils.py`: `is_light_theme` L136–142 uses **bg_dark**; `get_text_selection_palette` L96 uses **bg_editor**; `get_search_hit_palette` L80 and card palette L268 use **bg_panel**; kernel `_is_light_theme` L52–54 uses **bg_panel**.
- Sandbox `ADV mixed-surfaces` (bg_dark `#ffffff`, bg_editor `#000000`): action fills go light-branch while selection goes dark-branch. Worse, kernel `_apply_styles` then forces `fg_accent="#f3eef9"` because `dark_panel` (bg_panel) is dark — near-white on the light-branch fill `#7a7a7a` is **< 4.29** (white already fails at 4.292, proven; `#f3eef9` is darker than white). Fix: one canonical classification surface.

### BUG-07 · P2 · `SOURCE-OBSERVED` — compiled `cstyle_*` tags outrank `search_hit`/`sel` in the preview frame path
- Kernel `_get_or_create_compiled_style_tag` L1454–1490 creates tags *during* `_insert_compiled_ngui_text` L1493–1626, i.e. **after** `_configure_editor_rich_tags` L601–669 raised `search_hit`/`sel`. Tk rule (text.n, quoted): “When a tag is defined … it is given a priority higher than any existing tag.”
- `_render_dialogue_preview_frame` L1246–1451 (non-ruby path) never re-raises after insert → on the disabled-but-selectable preview Text, selection/search foreground is overridden by NGUI run colors (contrast unguaranteed on amber/sel fills). `_highlight_ngui_tags` L1629–1668 re-raises on later passes, masking it in the main editor. Fix: re-raise `search_hit`/`sel` after compiled inserts.

### BUG-08 · P2 · `SOURCE-OBSERVED` — inactive-selection theming coverage is incomplete
- Kernel sets `inactiveselectbackground` at 9 verified sites, but `entry_box0_title` / `entry_box0_subtitle` (blocks between L472 and L520 in `_apply_theme_and_fonts_live` L121–573), `entry_speaker` (walk role, L154–307), and `txt_results` / `txt_opened_files` / `txt_glossary` get no inactive/select theming → unfocused selection falls back to Tk’s light-gray inactive fill; dark-theme white `selectforeground` becomes unreadable. Classic copy-paste gap (see OVERENG-02). Fix: table-driven Text/Entry theming.

### BUG-09 · P2 · `PROVEN-IN-SANDBOX` (layout) + `SOURCE-OBSERVED` (view) — ruby layout can overflow horizontally; `RubyCanvasView` has no horizontal scroll
- `ui/ruby_layout.py` L94/L118–126/L152–153: oversized single token stays on one line — sandbox: 30-char token at `max_width=100` → `content_width=316`.
- `ui/ruby_view.py` L26–533: only `vscroll` (L~90), mousewheel vertical only (L371–386); `scrollregion` width grows but content past the right edge is unreachable. Fix: clamp/wrap oversized cells or add h-scroll.

### BUG-10 · P2 · `SOURCE-OBSERVED` — ruler and zone-help ignore the editor’s horizontal scroll; docstring overclaims
- `ui/dialogue_ruler.py` L7–28 (`bind_zone_help` uses `event.x`, zones at `origin+measure`), L32–107. Origin comes from `adv_host_kernel._redraw_pixel_rulers` L1796–1816 (`rootx` delta + `bd` + `padx` only); **no `xview` anywhere** in adv_host (grep-verified). With `wrap="none"` wide lines scrolled, bands/ticks stay fixed while text moves; L8 docstring “even after scrolling” is misleading. Fix: sync origin to `txt_dialogue.xview()` or document as a static reference scale.

### BUG-11 · P2 · `SOURCE-OBSERVED` — hidden Text mirror copies base+reading concatenated
- `ui/preview_ruby.py` L237 (`widget.insert("end", cell.reading, ("compiled_ruby",))`) and kernel ruby branch in `_insert_compiled_ngui_text` append the reading with no separator → mirror copy yields `漢字かんじ`. Contrast: `RubyCanvasView` copy is clean — sandbox `extract_selected_surface` → `'漢字です\n猫です。'`, inline → `'漢字(かんじ)です\n猫(ねこ)です 。'` (`ui/ruby_layout.py` L214–229). Fix: mirror with `format_inline_tokens` semantics.

### BUG-12 · P2 · `SOURCE-OBSERVED` — `measure_box0_summary_metrics` undercounts whitespace-only paragraphs; dead branch
- `ui/pa01_layout.py` L1235–1281: for a paragraph of only spaces, `words=["","",…]`, `cur` stays `""`, and `if cur or not words:` never appends (`not words` is impossible after `split(" ")`) → `line_count` short by one per such paragraph; advisory 5L overflow can be missed. Exec quota-cut; logic read from canonical bytes. Fix: append unconditionally per paragraph.

### BUG-13 · P2 (edge) · `PROVEN-IN-SANDBOX` — nested ruby leaks inner tag and drops inner reading
- `ui/preview_ruby.py` L115–126 + `NGUI_TOKEN_RE` non-greedy base: `"[rub:outer][rub:inner]AB[/rub][/rub]"` → cell `('[rub:inner]AB', reading='outer')` + literal `'[/rub]'`. Malformed-ish input, but the renderer should degrade gracefully (strip or reject).

### BUG-14 · P2-lite cluster · `SOURCE-OBSERVED` unless noted
- **Nameplate measure/render weight mismatch** — kernel L1246–1451: `plate_w` from regular-weight `f.measure(sp_clean)` but text drawn `(d_fam, …, "bold")` → long speaker names can overflow the plate.
- **`ngui_tag` candidate loop silent fallback** — kernel L601–669: candidates `(accent_yellow, t2 hl_fg, #000000, #ffffff)` must pass on `(bg_editor, t2 hl_bg, t5 hl_bg)`; mixed-surface themes (mid/light editor + dark tier bands) admit no candidate → keeps possibly-failing `accent_yellow` with no log.
- **`bind_editor_reflow` binding accumulation** — `ui/pa01_layout.py` L557–612 binds `<Configure>` with `add="+"` on 8 widgets per call; repeated calls stack handlers (caller frequency unverified).
- **Fallback icon hardcoded 32px geometry** — `assets/icon.py` `_create_fallback_icon` uses fixed 7..24px coordinates for any `size` → wrong glyph at size≠32.
- **Trailing-newline phantom row** — `PROVEN-IN-SANDBOX`: `ui/ruby_layout.py` L103–108/L155 → trailing `\n` adds a full empty row (`content_height` 52 vs 30, `line_count` 2). Cosmetic; matches Text-widget convention, arguably fine.
- **`{1}` placeholder literal** — `PROVEN-IN-SANDBOX`: only `{0}`/`{playername}` substitute (`preview_ruby.py` L153–154); confirm intent for `{\d+}`.

### Adversarial probes that PASSED (recorded for gatekeeper balance)
- `PROVEN-IN-SANDBOX` WCAG ≥4.5 for **all 4 presets + #888888 / pure-black / pure-white / neon**: selection `11.85` (light) / `6.79` (dark), inactive `14.21` / `12.50`, search-hit `11.00` / `10.24`. `get_text_selection_palette`’s avoid-set fallback is sound by pigeonhole (4 distinct candidates vs 3-element avoid set).
- `PROVEN-IN-SANDBOX` gradient accounting: hyphen/comma ramps correct; **3000 random tag-soup fuzz → 0 `StopIteration`/`ValueError`**.
- `PROVEN-IN-SANDBOX` `draw_calibrated_ruler`: T1/amber/4L/out-of-range all paint; selector-overlap labels deleted; 60×6 viewport degrades to one band, no crash; `cap=None` safe.
- `PROVEN-IN-SANDBOX` `ui/geometry.py` `sanitize_window_geometry` / `_parse_tk_geometry_detailed`: **5000 + 3000 random cases, 0 containment violations** incl. negative-coordinate monitor; bare `-N` = right/bottom-anchored vs `+-N` = absolute matches Tk `wm` man semantics; `-0-0` → `+1120+480`; invalid `--N` correctly rejected.
- `PROVEN-IN-SANDBOX` ruby wrap boundary (exact-fit stays; −1px wraps), hit-test gap/above/below snapping, focus-dim copy independence (`ruby_view.py` L393–407, L474–496).

---

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

- **OVERENG-01 · Per-character gradient tags/runs.** Kernel `emit_styled_run` (L1513–1544) creates one `cstyle_*` tag **per character** (N-char gradient → N tags), swept by `_sweep_cstyle_tags` L592–598; `preview_ruby.py` L165–179 explodes runs per char. Correct but O(N) Tk-object churn; a 16/32-step shared ramp palette would cut tag count ~10× with invisible quality loss. `SOURCE-OBSERVED`.
- **OVERENG-02 · 450-line `_apply_theme_and_fonts_live` with ~30 role branches + 8 near-identical Text configure blocks.** The 9 copy-pasted `inactiveselectbackground` sites (verified lines) and the *missed* sites (BUG-08) are direct evidence the pattern is error-prone. Table-drive `(widget, role) → options`. `SOURCE-OBSERVED`.
- **OVERENG-03 · Two default-palette sources of truth.** `assets/icon.py` `THEME` duplicates `ui/theme_utils.py` `THEME_PRESETS["Misora Purple & White"]` value-for-value — drift risk; import one. `SOURCE-OBSERVED`.
- **OVERENG-04 · Two work-area resolvers.** `ui/geometry.py` `_get_work_area` (Win32 ctypes, taskbar-excluded) vs `ui/widgets.py` `_resolve_work_area` L62–69 (index-level). Consolidate on the geometry helper. `SOURCE-OBSERVED` (widgets body not line-audited).
- **OVERENG-05 · Triple icon-cache eviction machinery.** `assets/icon.py`: FIFO pressure eviction (`next(iter(...))`, not LRU) + `prune_icon_cache` + `clear_icon_cache`; prune’s liveness check is guarded by `hasattr(img, "_name")` and silently skips when absent. FIFO will thrash light/dark × size variants on theme switches. One LRU with validated keys suffices. `SOURCE-OBSERVED`.
- **OVERENG-06 · Small smells.** Dead alias `accent_panel_fg = _ensure_contrast_fg = …` (kernel `_apply_styles`); `_is_locked_idx` duplicated (`pa01_layout.py` L85–93 vs L151–159); `NavigationButton.config = configure` alias fine but the state→image swap in `configure` is a fragile override point. `SOURCE-OBSERVED`.
- **Not overengineered (defended):** ruler retry/`<Map>` machinery (adv_host L1466–1524) addresses real Tk mapping races; `RubyCanvasView` O(1) theme memo + 25ms resize debounce; `apply_pa01_adaptive_controls` pixel-vs-character width handling for image-bearing classic buttons is a genuine Tk quirk, correctly commented.

---

## 3. OPINI / KRITIK / SARAN (OPINION)

- **Kritik utama:** the contrast *math* is excellent, but the contrast *contract* leaks at the edges — `best_contrast_fg`’s `#14141a` default (BUG-03) and two-candidate pickers (BUG-04/05) undo the guarantees `_ensure_wcag_fg` works hard to provide. One resolver with a pure-black/white floor, used everywhere, closes four findings at once. Unify light/dark classification on a single surface (BUG-06).
- **Saran renderer:** BUG-01/02 show the two NGUI parsers have drifted from the central token regex (`_COLOR_MARKUP` recognized but unhandled; `[/]` semantics wrong in both). Share one tag-semantics table between `preview_ruby` and `_insert_compiled_ngui_text`; the fuzz harness from this pass (3000 soups, 0 crashes) is worth keeping as a regression test.
- **Saran UX:** add h-scroll (or width clamp) to `RubyCanvasView`; decide whether the ruler is a static scale or a column tracker and make code+docstring agree; make the Text mirror copy use inline-furigana formatting.
- **Pujian (terukur):** selection/search palettes survived every adversarial theme; geometry sanitization is provably solid (8000 cases); ruby layout is pure, headless, and boundary-correct; gradient char-counting is fuzz-clean; ruler degrades safely at 60×6. This segment’s *core math* is gatekeeper-grade.
- **Proses audit:** sandbox lacked `_tkinter`, so all Tk-runtime claims are source-observed, not executed; extractor corruption was detected and quarantined (canonical bytes only for citations); `widgets.py`/`preview_frames.py` bodies and `_raise_dialogue_tags`’ definition remain for the next segment pass. Two numeric probes were quota-truncated and are labeled accordingly — no silent upgrades of evidence class.
- **Verdict Segment 02:** **CONDITIONAL PASS** — no P0; 2×P1 (preview markup fidelity) and a cluster of contrast/coverage P2s. Proceed authorization should require BUG-01/02 fixes plus the unified contrast floor (BUG-03/04) before the next STAB wave; remaining P2s can ride the following stabilization charter.