# Misora v1.5.3 final implementation plan

**26 December 2026 · Phases 1 and 2 · Ready for Lead approval**

Give translators a Dialogue guide that explains why the game may shrink text. A short fourth line should show line pressure while a long first line keeps its own width warning. Show the commands behind the estimate and make uncertainty visible. Inspecting a box must leave the story, undo history and exported data unchanged.

**Recommendation.** Ship the two foundations together in one code merge. Use 57d as the estimated unshrunk width for Normal at S=23. Keep 54d for operations that rewrite text and for existing fixed layouts. A digit (d) is a reference width measured in the active font. S denotes the requested text size. It is neither an English character count nor a guarantee of in-game fit.

## Decision record

| Lead proposal or question | Decision for this release | Why |
|---|---|---|
| Replace empirical tiers | Add a profile and switch only the clean story Dialogue path. Retain the legacy API. | Other callers read the same metrics. One global change alters previews, imports and wrap output. |
| Wrap at 57d with 60d tolerance | Retain strict 54d and opt-in 59d tolerance. | A three-digit margin is useful for proportional text. The captures do not test English wrapping or justify different edits and undo results. |
| Seven labels and a 145+ step | Offer seven finite boundaries, drop labels that do not fit, report the last observation separately. | 145×3 says nothing about unlimited width or seven lines. |
| Fix the overwritten safe zone | Protect the bottom lane and paint the safe band explicitly. Separate width color from line underline. | The current accent crosses the baseline. A full-height wipe is unproven. |
| Surface official commands | Append official IDs and names to disabled rows. Keep all editable text in the existing dialect. | Legacy aliases conflict with official IDs and some affect grouping. |
| Infer active settings | Project commands in record order, retain per-segment evidence and flag ambiguity. | Branch execution, persistence and reset rules remain unverified. |

### Audit basis and limits

- [Misora main at 13038ba3](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/__init__.py) is 1.5.2. The remote `ai-slices` pointer was `7ab7357f603329c77dcb3ee6ce54d950a8ea5d0b`. The [workflow](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/.github/workflows/ci-headless.yml#L115-L167) lists 43 suites. These are source and registration checks. This audit did not run Misora, its suites, hosted jobs or the game.
- This plan resolves the [Lead proposal](https://github.com/ImaterialC/A/blob/27d957a0b88423ff1507a57863dec93e607715f6/Misora/Plans/2026-12-26_V153_Ruler_Formula_And_ADV_Command_Foundation_Lead_Plan.md) against the [updated roadmap](https://github.com/ImaterialC/A/blob/27d957a0b88423ff1507a57863dec93e607715f6/Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md). Auto Story, `story.bat` and Story CLI remain held for Mimi. No command insertion, rewrite tools, new per-box editing, bundle changes, XUnity changes, ML work or new preferences.
- The [interop, XUnity and 93-bundle research](https://github.com/ImaterialC/A/blob/8fbd32fe78d5429fa698b7fb70eaaa2da31f4d9d/Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) supplies enum spellings and observed argument shapes. All observed 36 and 85 commands had one argument. Their sequences matched across all 36 paired JP and Global stories. It cannot establish the native renderer, initial values, clamps or lifetime of a setting. Do not infer geometry from plugin options.
- The [30-image calibration](https://github.com/ImaterialC/A/blob/fca16da990b8b18873bb0b5477c085b7806dc761/Misora/Research/2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md) includes two frame comparisons and an earlier 58×1 image with different geometry. The remaining 27 observations include repeats and fit the model used to derive it. Use them as regression examples. Independent validation remains open. The Normal frame stays fixed. Predict a text state inside it.

## 1. Keep measurement contracts separate

[The constant](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/dialogs/common.py#L23) stays `DIALOGUE_MAX_DIGITS = 54`, with the same `misora` re-export. `test_mod_03` checks identity. `test_t02` and callers supply the numeric constraint. Do not rebind it locally. Keep `_get_54d_reference_safe_w()` and `_get_tier_reference_widths()` legacy.

| Consumer | Contract to preserve |
|---|---|
| [Auto Word Wrap](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L17507-L17576) and [wrap kernel](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/word_wrap.py#L431-L515) | Leave the algorithm and defaults alone. Tolerance off means wrap at 54d. When enabled, eligible text up to 59d and three lines may stay intact. Otherwise reflow at 54d. Keep split opt-in, protected tokens, transaction and undo behavior. |
| [All Script](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/mixins/all_script_view.py#L844), Quick Edit, [XUAT](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/dialogs/xuat.py#L621) | Keep the 54d card and dialog calculations, font refresh and import geometry. Check XUAT at 736, 777 and 1142 too. |
| [Preview](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L3819), import paths and continuous view | Keep legacy metrics and `ruler_cont`. Trace the 54d callers near 16101, 16573, 16620 and 17766. Preserve Box 0's separate 57d × 5L scaling from the 54d reference. |
| Active story `txt_dialogue`, `ruler_clean`, `gutter_clean` and indicator | Opt in explicitly. Reuse one measurement and one state snapshot per refresh. Keep all four surfaces consistent. |

The wrap option currently calls 59d “Tier-2”. Update the copy at [common.py](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/dialogs/common.py#L1026-L1032) to read **Allow wrap tolerance (55–59d, up to 3 lines)**. Preserve setting keys and defaults. Explain the separate wrap target in the Dialogue tooltip. Revisit 57d wrapping only after comparing actual English reflows, splits and in-game results.

## 2. Phase 1 · Pure resize evaluation

Extend [core/ruler_tiers.py](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/ruler_tiers.py). Keep `DialogueTierResult`, constants, `digit_sample`, `compute_dialogue_tier`, `compute_tier_reference_widths` and `get_tier_palette` intact. Route `PROFILE_LEGACY_54` through the old logic for 54/59/66/74/75+, fourth line T3 and five or more T5. Avoid a second approximation of legacy behavior.

Add frozen `ResizeStepSpec`, `RulerCalibrationProfile` with a tuple of steps, and `DialogueResizeResult`. Use `PROFILE_CALIBRATED_S23_NORMAL` with the following lookup. The fitted q identifies a display state and u is a nominal digit advance. Neither is a Tk font size. The fitted budgets `floor(1152/u)` and `floor(120/(q+11))` explain the table. Use its discrete rows directly.

| Step | q | u | Width in d | Lines | Palette tier |
|---:|---:|---:|---:|---:|---:|
| 1 | 23 | 20 | 57 | 3 | 1 |
| 2 | 21 | 19 | 60 | 3 | 2 |
| 3 | 19 | 17 | 67 | 4 | 3 |
| 4 | 17 | 16 | 72 | 4 | 4 |
| 5 | 13 | 12 | 96 | 5 | 5 |
| 6 | 11 | 10 | 115 | 5 | 5 |
| 7 | 9 | 8 | 144 | 6 | 5 |

1. Measure `font.measure(digit_sample(n))` independently at each boundary through an injected callable. Require complete positive, nondecreasing pixel widths. Reject invalid profiles at construction. Missing or unusable measurements produce an unavailable estimate and clear stale paint.
2. `evaluate_dialogue_resize` takes maximum visible width in pixels, logical line count, boundary widths, explicit profile and optional ADV context. Find the first row fitting each axis inclusively. Take the greater **step index**. Equivalently choose the first row fitting both. Four, five and six short lines choose 67, 96 and 144. Width can still win. Never compare palette numbers or rounded digits to choose a step.
3. Return profile ID, both axis steps, selected step, q, palette projections, effective capacity in digits and pixels, independent pressure flags, confidence and reasons. Width pressure begins above w57 and vertical pressure above three lines. For an out-of-range axis retain the other result and both pressure flags. Leave the joint step and capacity unset. Use a separate range status so unsupported settings and excessive input can coexist.
4. Treat **145×3 → q7** as a single observation. Store it in the calibration fixtures with u=6. Only identify it as an observed match with explicit evidence of the canonical digit run and matching marker layout. Pixels alone cannot identify it. Return no cap or extension lane even there. Do not ship a 192d limit, a catch-all step or a predicted q for other widths above w144 or counts above six. Flag interpolation across unsampled 73–94, 97–113 and 116–139 as estimation. Intermediate states may exist.

## 3. Phase 2 · Official commands and read-only state

### Preserve both vocabularies

Create `core/adv_commands.py` using only the standard library. Expose a read-only `OFFICIAL_COMMAND_NAMES` mapping with all 129 values from the pinned interop appendix, including −1 NONE and 127 MAX around 0…126. Record the interop `Assembly-CSharp.dll` SHA-256 `53a366fdba5f3d71f21438a40138b311925cafaaaff38ce1b8ee61eee68d1ff1` in its docstring. Preserve exact spellings. Use named constants for 36, 41, 85, 113–115, 121–123 and the branch set {7, 8, 11}. Export the public API through `core/__init__.py` and cover both package and script import paths in `misora.py`.

`format_official_command_label(id)` emits `41 WINDOW_VISIBLE` or `999 UNKNOWN_999`. Use numeric IDs exclusively for official lookup. Leave [story_ast.py](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/story_ast.py#L237-L243), its maps, uniqueness guard, breaker IDs and text projection untouched. ID 36 decodes as `cmd_36` while `situation` maps back to 36, 41 is `bloom`, 7/8/11 are legacy `bgm/se/wait` and 35 is legacy `tag` but official SHAKE_TEXT. Renaming these could change the document itself.

In [the disabled Raw view](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L5990-L6040), append a short column after the existing marker, index, padded alias and arguments, e.g. ` >> [007] bloom          'true'   | 41 WINDOW_VISIBLE`. Keep one entry per record, alignment, active scroll target, Box 0 markers, unknown aliases and the custom LipSyncOthers renderer. Preserve the literal `>> [000] title` prefix checked by `test_p3_s03_binary_v2`. Use the module formatter directly so the test's minimal host works.

Respect the edit-mode early return. [Edit](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L6076) must still start from `to_v2_text()`. [Apply](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L6352) parses that dialect alone. Never strip decorations out of editor input or reverse-map official labels. Preserve existing whole-document Edit, Apply, decline, cancel, rollback, selection and undo. No new ADV write path.

### Resolve the state that precedes each segment

`resolve_document_adv_state(doc)` returns a map keyed by zero-based box index, empty for absent and non-story inputs. Use structural access without importing the model. Frozen `BoxAdvState` values own copied tuples or read-only copies, including raw parameters, provenance and reasons. A frozen object holding a mutable dictionary is insufficient.

1. Follow [the current projection](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/story_ast.py#L344-L405). Index each `seg.record.uid` to its owning box and segment. Use the first active segment UID as box provenance. Traverse `doc.records` in stored execution order once, skipping UIDs in `removed_records`. Never sort by UID or use display order to infer intervening commands.
2. Keep a running state. Snapshot it immediately before each segment and retain the first snapshot as the summary. Preserve later snapshots and flag a mixed box when state, uncertainty or relevant source changes. Missing or ambiguous links are unresolved. Do not silently select a different segment. Exercise 85 or 123 between two same-speaker PRINTs. A 36 already breaks boxes in this projection.
3. Keep PA-04 originals and continuations separate. Never regroup, clone commands, change artificial tags, descriptor hashes or registry data, or bypass `scan_continuation_hazards`. All snapshots are derived, disposable data outside the document.
4. Refresh once per document projection in O(records + segments). Retain the document and boxes objects and compare identity, since `_rebuild_boxes` replaces the list. Invalidate on any in-place command change, Apply, undo/redo, reload, insertion, deletion or continuation rebuild. Clear on close. Selection reads the cached map. Never rescan on each keypress or key freshness only to record count. Same-length replacement and a different document with the same indices are regression cases.

| ID | What the projection may say |
|---|---|
| 36 TEXT_SIZE | Accept one positive ASCII decimal within signed 32-bit range as a parsing convention. A valid 23 restores the size assumption only. Other sizes are uncalibrated. |
| 85 CHANGE_WINDOW | Decode 1 Normal, 2 Feeling, 3 Emphasis. Zero, missing and unknown values are invalid. Only Normal qualifies. |
| 41 WINDOW_VISIBLE | Parse true/false case-insensitively. Report the latest value or unknown separately. Do not infer a layout reset or suppress text based on visibility. |
| 113 TEXT_COLOR, 121 TEXT_OFFSET, 122 TEXT_START, 123 TEXT_SPACING_Y | Keep latest raw argument tuples and source UIDs. Show them verbatim as diagnostics. Infer no units or reset values. Any active 123, even zero, disqualifies the estimate. Flag other unmodelled commands in the tooltip. |
| 7 TAG, 8 GOTO, 11 CHOICE | Mark subsequent observations branch-uncertain even if the first override occurs later. Keep the flag through the rest of the linear scan. This deliberately sacrifices coverage where reachability or joins cannot be resolved. |

Track unset, explicit valid and invalid separately. Retain full raw tuples and source UIDs even on missing, malformed, oversized or extra arguments. Fail closed on invalid size/window, including extra arguments. A newer valid value replaces that field. No invented resets at touch, visibility or window switches. This is a linear estimate of state, with no claim of native control-flow simulation.

**Confidence policy.** Explicit S=23 and Normal with no disqualifier qualify for the calibrated profile. If either is unset, allow the same reference under visible `~` assumed defaults and identify each assumption. A missing story snapshot is unresolved. For invalid or unsupported size/window, active spacing, branches, mixed or unresolved state, return `uncalibrated` with all reasons. Show e.g. `S38 · Emphasis · ?` and the actual line count. Keep a clearly identified Normal reference scale and reference pressure cues only. Suppress selected q, capacity, active bar and any claim of fit. An isolated evaluator test can request a profile directly without proving the current box qualifies.

## 4. Integrate the editor

### One set of pixels and offsets

Keep [`_measure_dialogue_metrics(text)`](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L9884-L9973) on its one-argument legacy contract. Extract common rendering and offset logic with explicit boundaries. Add a story Dialogue wrapper that accepts context and supplies w57, w60 and `digit_w = w57 / 57`. Never consult selection from the generic measurement function.

Preserve `safe_w`, `digit_w`, `line_count`, `has_line_overflow`, `has_width_overflow`, `lines` and the tier metadata (`tier_widths_px`, `tier`, `horiz_tier`, `vert_tier`, `effective_limit_digits`, `exceeds_tier2`). Keep legacy fallback for six-key callers. Add `resize_result`, `adv_state` and nullable `effective_cap_w` on the new path. A combined tier flag cannot decide the horizontal color. Drop the proposed per-line overflow against the selected cap. That cap already fits every line by construction.

Preserve LF splitting including empty and trailing lines. Ignore NGUI markup for width, measure ruby base group 3, count each placeholder as one atomic `PlayerName` sample and keep raw offsets. Measure rendered prefixes with the same font. Locate the first unit whose inclusion strictly exceeds each threshold, mapping back to the unit start. Test non-BMP characters against actual Tk indices. Round only for display and show `>57` when rounding would hide pressure.

### Independent highlights

[Current code](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L10038-L10104) paints entire fourth and later lines red, overlaps red with amber and suppresses amber on earlier lines in a multiline box. Clear all three pressure tags before reapplying. Restrict them to `txt_dialogue`. Clear stale state on transitions and keep Box 0, Preview, continuous, Quick Edit and All Script immune.

| Tag | Range on each logical line | Style |
|---|---|---|
| `line_overflow_tier2` | [first over w57, first over w60) | Tier 2 `hl_fg` and `hl_bg` |
| `line_overflow` | [first over w60, end) | Existing red overflow pair |
| `line_overflow_vertical` | [line start, end) on lines 4+ | `underline=1` only. Leave foreground, background, underline color and font unset. |

Missing starts produce no tag. Missing amber end means end of line. A unit crossing both thresholds goes straight to red. Exclude the newline. Amber and red never overlap. The underline composes with both. A blank fourth line has no ink, so keep `gutter_overflow` on `gutter_clean` and the line counter.

Raise low to high in this exact order on the clean widget, skipping absent tags.

`line_overflow_vertical < line_overflow_tier2 < line_overflow < ngui_tag < search_hit < sel`

Apply after [rich tag configuration](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L2854-L2908), both NGUI refreshes near 4399 and 6781 and any subsequent retagging that changes precedence. A later lone `tag_raise("ngui_tag")` can undo the order. Preserve other widgets' current search and selection behavior.

On clean Dialogue, unset the current `underline=True` option on both horizontal tags with an empty Tk option. Setting it to false would mask the lower tag. Keep search's own emphasis. The line counter and gutter remain readable when selection takes priority.

### Contrast and density

Use [WCAG 2.2 text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) of at least 4.5∶1 for small text and [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) of at least 3∶1 for essential lines against adjacent colors. Compare unrounded ratios. These checks cover the proposed editor changes only.

The following are calculated from the pinned editor and palette colors. The vertical underline inherits the visible foreground. It adds no fill and no change to text metrics.

| Surface | Light foreground / background | Dark foreground / background | Ratios, light / dark |
|---|---|---|---|
| Amber | `#663c00 / #fff3cd` | `#ffe082 / #423714` | 8.57 / 9.08 |
| Red | `#9b111e / #ffd6dc` | `#ff8fa3 / #4a1c24` | 6.38 / 6.55 |
| Gutter warning | `#c9184a / #e8e8e8` | `#ff5c7c / #2d2d30` | 4.62 / 4.63 |

Plain editor contrast is about 15.98 for Purple White, 15.53 for Classic Dark, 16.22 for Midnight and 14.73 for Clean Daylight. **Clean Daylight needs a fix.** Its NGUI foreground `#9a6700` yields 4.39 over amber and 3.69 over red. For clean Dialogue choose an NGUI foreground that passes on all three backgrounds. Retain the accent if it passes, otherwise try `#663c00` in light themes and `#ffe082` in dark themes. Verify custom themes and use a tested foreground per background if necessary. Test actual composites for NGUI, compiled spans, search, selection, pill and gutter. Tick colors as small labels fail on some bands (dark T1 about 3.72). Use `hl_fg` matched to the band under the label and check both sides where text straddles a boundary.

[The present ruler](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L10120-L10222) uses a synthetic minimum width, collision tests without viewport containment, and an accent from x0 at `ch−3..ch−1`. The change belongs in the clean draw path.

1. Preserve the mapped editor origin and measure the real canvas viewport. Defer unmapped or tiny canvases. Reserve the PA-01 Select Box window and its bounds on `ruler_clean` only. Canvas item IDs are local to a canvas.
2. Draw the safe band [x0, x57) explicitly, then successive bands, with neutral space beyond the model. Clip all drawing. Reserve a two-pixel bottom lane. The active extension starts at x57 and ends at min(selected boundary, viewport edge). Draw it only for a positive finite extension with a usable profile. Never recolor the baseline left of x57. Emphasize the actual cap tick only if visible. A clipped edge never becomes a cap.
3. Draw visible boundary ticks even when a label loses space. Try **57d, 60, active boundary**, then the remaining 67, 72, 96, 115, 144 in order, deduplicated, before decade labels. Skip duplicate decade ticks. Use the actual `canvas.bbox`, require full containment and two pixels of clearance from accepted labels and the reserved control. Omit clipped labels. Make the full table available in the tooltip.
4. Replace the [two-tier redraw key](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L10032-L10037) at initialization, indicator update, reset and [redraw](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L10257-L10295). Include profile, exact steps, cap, range and confidence. Coalesce redraws through the existing scheduler. Invalidate measurements on font, zoom and DPI changes. Repaint on theme, resize, gutter, selection and view changes, including return from Box 0. Do not carry an ADV tooltip into a different box.

**Density check.** An isolated Windows Tk 8.6.15 font probe at 96 dpi, scaling 4/3, used Nunito Bold and the canonical samples. Values are pixels from x0, before padding. The Global default in source is 11 pt. The requested 13 and 14 pt cases are useful stress tests.

| Font | 57d | 60 | 67 | 72 | 96 | 115 | 144 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 11 pt | 513 | 540 | 603 | 648 | 864 | 1035 | 1296 |
| 13 pt | 570 | 600 | 670 | 720 | 960 | 1150 | 1440 |
| 14 pt | 627 | 660 | 737 | 792 | 1056 | 1265 | 1584 |

At 1280 px, subtracting a 340 px dock and 6 px sash leaves at most 934 px before other insets. With x0 = 40, the 96 tick lands at 904, 1000 or 1096. Expect 57–72 in that example, 96 only when space permits and neither 115 nor 144. Segoe UI 7 bold at `bx−2` with NE anchoring left about 15/18/21 px between the first two labels. The probe used a standalone Tk canvas. Validate actual bounding boxes at runtime.

Keep `lbl_char_overflow` compact, e.g. `~65/67d · 4/3L`. Use the widest line for the numerator. The first denominator is the selected capacity and the second is the unshrunk line budget. Use `?` for unknown capacity. For an out-of-range estimate show the measured width and line count with “outside model” in the tooltip. Show width, lines, both steps, q, uncertainty, wrap policy, source UIDs, size, window, visibility and raw layout tuples through `ui.pa01_layout.set_tooltip_text`. Replace stale bootstrap wording in `ui/mixins/panels.py` with neutral copy if needed. Do not add panel methods, Tk variables or a second root.

## 5. Delivery and acceptance

**Implementation order after approval.** First ratify a narrow amendment to [DEC-08](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/docs/project/DECISIONS.md#L15)'s empirical Dialogue thresholds. Preserve its other contracts. Build the evaluator and registry independently, then the resolver, disabled Raw labels and editor integration. Switch the clean default only after confidence handling is wired. Keep one integrated code merge. Under [DEC-31](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/docs/project/DECISIONS.md#L38) change the root `__init__.__version__` from 1.5.2 to 1.5.3 once. Recheck the base and reconcile the version if another code merge lands first. This planning publication, later documentation and N-4 do not bump it. No public release or tag is implied.

### Regression evidence to require

Keep the workflow at 43 registered suites. Extend the two registered modules below during the authorized testing pass. Keep Tk out of hosted imports. Capture baseline results separately before attributing any failure to these changes.

**`tests/test_pa01_layout_helpers.py`** — replay the 27 late rows with their capture IDs, including duplicates. The table groups them by fitted q. Each pair is first-line digits × logical lines.

| q | Observations |
|---:|---|
| 23 | 57×1, 57×3 |
| 21 | 59×3, 60×3 |
| 19 | 57×4, 60×4, 66×3, 67×3 twice, 67×4 |
| 17 | 68×3, 72×3, 72×4 |
| 13 | 72×5, 95×3, 96×4, 96×5 |
| 11 | 114×3, 115×3 twice, 115×4, 115×5 |
| 9 | 96×6, 115×6, 140×3, 144×3 |
| 7 | 145×3 observation only, no capacity |

Test predictions separately, including 58, 61, 73 and 96×3. Test every measured boundary at −1, equality and +1 pixel, one through seven lines, both axis winners, equal steps, invalid data, 145-equivalent prose, 146+, flags, unknown settings and exact legacy parity. Preserve existing 54d wrap tests.

**`tests/test_stab_w1_05_ast_voice_span.py`** — independently check all 129 spellings against the pinned transcription, sentinel handling and unknowns. Exercise actual projected records with deleted commands, reordered UIDs, implicit vs explicit defaults, 38→23, all windows, malformed arguments, visibility, raw tuples, branches before and after overrides, mixed segments, PA-04 chains and non-story input. Verify immutability and refresh after same-count Apply, undo and reload. Compare maps, document, dirty state, undo depth, canonical V2 and binary exports before and after inspection. Use byte equality where the existing serializer guarantees it. Do not conflate parser normalization with inspection changes.

**Windows Tk acceptance.** Extend `test_v15_s02_fonts_ruler_metrics`. Pin the following example using canonical runs with short intervening lines. Measure the actual indices, canvas coordinates and stacking order.

- Start at 60×3 with short lines 2 and 3. Line 1 has amber `[1.57, 1.60)` only. The cap is 60.
- Add a 65-digit fourth line. The cap becomes 67 and the numerator becomes 65. Line 1 stays unchanged. Line 4 has underline `[4.0, 4.65)`, amber `[4.57, 4.60)` and red `[4.60, 4.65)`. The gutter marks line 4. Repeat with a short and then blank fourth line to exclude a blanket red row.
- Add a short fifth line for 96, then return to three lines for 60. Assert no stale tags, gutter, tooltip or bar. Separately force 96→115→144 with a constant palette tier. Inspect the lane start, clipped cap, reserved window and collisions at narrow and wide sizes.
- Cover all four themes, selection and search over NGUI, ruby, placeholders, trailing LF, zoom, DPI, hidden line numbers, repeated switches, S38 + Emphasis, branch ambiguity and reload. Verify no new scan per keystroke and no stale state on document replacement.

| Focused guard suites in `tests/` | Required review |
|---|---|
| `test_t04_overflow_line4_numerator`, `test_t02_next_tooltip`, `test_pa02b_live_tk`, `test_v15_s09_core_fixes_54d` | Split obsolete full-row red, 60d, pill and tooltip expectations from still-valid legacy and Box 0 checks. Keep six-key compatibility. Check PA-02b near 215/456 and S09 near 448–476. |
| `test_p3_s17_pixel_rulers`, `test_p3_s18_game_preview`, v15 S03, S10, S11, S11b and S11c | Verify ruler origins, selection control, Preview, All Script, Quick Edit and XUAT geometry. Keep fixed-width assertions, including S10 near 244/253 and S11 near 398/446. |
| `test_v15_s06_tools_word_wrap`, `test_v15_track1_core_bugfixes`, PA-01 helpers | Keep 54 + LF + 5 for a strict 59-digit case, opt-in tolerance, splitting and undo. |
| `test_p3_s03_binary_v2` and `test_p3_s19_raw_commands_edit` | Guard disabled prefixes, Edit with zero decorations, no-change exports, real edits, invalid input, decline, undo, rollback and save/reopen with unknown IDs and escaped arguments. |

### Release checks and rollback

- Follow the repository's implementation handoff and separate testing and chores pass. Keep `test_mod_03` and mixin locks intact (06 Chrome 16/16, 07 Panels 13/2, 10 All Script 55 callables, 11 Shell 27/5 and zero `after_cancel`). Preserve MRO, Rule 22 (`import core` loads neither Tk nor UnityPy), DEC-04 icons and existing user files. No source changes to the serializer, wrap kernel or workflow are planned.
- Sync the approved decision, Technical Specification, project state, milestones and changelog in their canonical homes. Update active bugs, history and manual QA only on actual status changes. Respect 6,144 bytes for AGENTS and 15,360 for PROJECT_STATE. After the indexed Python commit run `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` and repeat with `--check`. Commit generated N-4 separately.
- Verify workflow steps A–E in a clean disposable checkout, preserving existing bytecode elsewhere. Record exact commands, environment, commit, pass/skip/fail/error counts, remaining manual checks and hosted Ubuntu and Windows Python 3.12 results on the delivered head. Do not infer success from registration. Investigate regressions before enabling the default.
- Roll back by routing clean Dialogue through the legacy adapter and removing the inspector decoration and derived state consumption together. Revert the integrated change if necessary under DEC-31. No story or settings migration is needed. To withdraw this plan alone, revert its single documentation commit in A.

**Phase 3 remains separate.** Collect independent same-frame S=23 captures at 58/61/73 and in the long gaps, S=38 at 34/35 and 36/37, S=50 at 26/27, and short one- vs four-line samples. Compare windows 2/3 and spacing with identical text. Establish persistence, ordering, valid ranges, restoration points and effects across branches and linked continuations before considering any command write feature.
