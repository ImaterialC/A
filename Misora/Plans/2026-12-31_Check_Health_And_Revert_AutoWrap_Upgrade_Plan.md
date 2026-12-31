# Misora `v1.6.8` Marathon Wave 2 — Check Health Repair & Revert Auto Word Wrap (CLI + GUI) Implementation Plan (Rev 3 — Test-Contract & Edge-Case Locked)

- **Date:** 2026-12-31
- **Status:** **EXECUTION-READY (MARATHON WAVE 2 ON `fix/v168-stage0-autofix-hardening` — DIRECT SMART CODING -> UNIFIED CHORES VERIFICATION)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Active Local Branch & Working Tree:** `fix/v168-stage0-autofix-hardening` (off `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f`, with uncommitted Wave 1 `D1`/`D2`/`D4` repairs and `__version__ = "1.6.8"` already in place — **preserve 100% of Wave 1 edits; do NOT switch/reset branch or re-bump version**)
- **Companion Marathon Plans:**
  - Wave 1 (Stage-0 & Auto-Fix): [2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md](2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md) (`0d072126`)
  - Wave 3 (Ruler & Stuck Workspace): [2026-12-31_V168_Wave3_Ruler_And_Stuck_Editor_Fix_Plan.md](2026-12-31_V168_Wave3_Ruler_And_Stuck_Editor_Fix_Plan.md) (`282e89e0`)

---

## 1. Objective

Eliminate dependence on AI agents for fixing auto-wrap / formatting damage on already-installed or open story bundles by:
1. **Fixing concrete post-compile Check Health bugs (`CH-01`)** in `core/story_qc.py`, `core/story_apply.py`, and `core/story_parallel.py` where PA-04 continuation box insertions shift `doc.records` indices, lose ephemeral `_pa04_continuation` tags on reopen, and leave continuation records unchecked.
2. **Upgrading installed Bundle Check Health (`CH-02`)** in `core/bundle_integrity.py` so structurally intact ADV bundles with wrap/formatting anomalies (extra wrap breaks vs CDN, >3-line overflow across full multi-segment boxes, PA-04 continuation splits, illegal `<br>`/`/n`, stripped native breaks, empty continuations) surface honestly as **`HEALTH_ISSUE`** instead of silently reporting `"OK"`.
3. **Integrating deterministic 0-token Revert Auto Word Wrap (`CH-03` + `CH-04`)** — lossless unwrap + exact-tag-matching NGUI carry-over seam cleanup + fail-closed SHA-256 PA-04 continuation box merge — into existing **CLI** (`story.bat` Option 7 / `check-integrity` single & batch) and **GUI** (`Tools -> Check Installed Bundle Integrity...` single/multi-select/batch, and `Tools -> Auto Word Wrap...` active-doc revert in `ui/kernels/word_wrap_kernel.py`).

---

## 2. Live-Source & Test-Contract Audit Catches (`main @ a7cd7923`)

| Catch | Exact Verified File & Symbol | Concrete Trap Caught & Mandatory Handling |
|---|---|---|
| **C1 (Exact NGUI Carry-Over Seam Color Safety)** | `core/word_wrap.py:split_wrapped_lines_into_boxes()`, `_parse_open_tag_meta()`, `_parse_close_tag_kind()`, `_advance_tag_stack()` | `split_wrapped_lines_into_boxes()` closes with `reversed(active_stack)` and reopens with `active_stack` (e.g., `left` ends with `[/b][-]`, `right` starts with `[FF0000][b]`). Peeling the seam naively by tag `kind` alone would corrupt distinct adjacent colors (`[FF0000]Red[-]` + `[00FF00]Green[-]` -> red `Green`!). **Fix:** Compute the active stack of `left` immediately before its trailing closing tag and peel `(close_tok, open_tok)` ONLY when `closed_open_raw.lower() == right_open_raw.lower()`. |
| **C2 (Unwrap Spacing Near Tags & Ellipsis `…`)** | `core/word_wrap.py:_join_paragraph_lines()`, `_is_cjk_char()` | **(a)** `_join_paragraph_lines()` only checks `acc.endswith(" ") or nxt.startswith(" ")`; if a space sits immediately *before* a trailing NGUI tag (`"Hello [FF0000]"` + `"world[-]"`), `endswith(" ")` is `False` and inserts a double space! Must also check `prev_tokens[p_vis].kind == "space"` / `nxt_tokens[n_vis].kind == "space"`.<br>**(b)** `_is_cjk_char()` classifies `"…"` (U+2026) as `"cjk"`, so `"Wait…\nwhat?"` would glue into `"Wait…what?"` without a space! In a dedicated `_join_unwrap_lines()` helper (leaving `_join_paragraph_lines()` unchanged for existing `wrap_text` tests), insert a single space after `"…"` when the next visible token is `latin`/`placeholder` (not closing punctuation), while keeping 0 space before `cjk`. |
| **C3 (`--keep-boxes` SHA-256 PA-04 Registry Corruption Trap)** | `core/bundle_integrity.py` + `core/continuation_box.py:save_artificial_box_registry_entry()` | When `revert_autowrap(..., merge_continuations=False)` unwraps text while keeping PA-04 continuation boxes, the bundle SHA changes (`result.sha` → `staged.sha`). If `audit.registry` (`misora_artificial_boxes.json`) is NOT updated for `staged.sha`, the next scan fails SHA lookup and marks the bundle `CORRUPT` (`layout` mismatch)! **Fix:** Stage a temp registry for `inspect_file(item, scratch, temp_reg)` verification, save `staged.sha` into `audit.registry` whenever surviving artificial boxes remain, and **keep** the old `result.sha` entry untouched so `.bak` rollback restoration still recognizes its PA-04 boxes. |
| **C4 (Two-Step Merge → Unwrap Order & Multi-Segment Box Overflow)** | `core/installed_bundles.py:_adv()`, `core/story_apply.py:inject()`, `core/bundle_integrity.py` | **(a)** In `check_integrity()`, `overflow_boxes` (>3 lines) MUST concatenate segments sharing the same `box` ID (matching `StoryDocument.Box.text`), not check individual segments separately, while `wrapped_slots` compares per-`Slot.key` against `original` (`orig_by_key`).<br>**(b)** In `revert_autowrap()`, ALWAYS run `merge_artificial_continuation_boxes(doc)` **first** (restoring 1-to-1 `Slot.key` parity with `original`), and THEN run the `unwrap_text()` pass **second**! When `merge_continuations=False`, also unwrap surviving `extra*` continuation slots cleanly. |
| **C5 (Existing `test_v162` & `test_v15_s06` Hard Contracts)** | `tests/test_v162_integrity_and_translation_inspection.py`, `tests/test_v162_dialogs_live_tk.py`, `tests/test_v15_s06_tools_word_wrap.py`, `ui/kernels/word_wrap_kernel.py` | **(a)** `test_v162` asserts exact error regexes `"--fix-names requires check-integrity"` and `"--deep and --clear-cache require inspect-translations"` — keep those exact error strings intact and add separate validation checks for the new flags! Use `getattr(args, ...)` in `installed_tools()` so minimal `SimpleNamespace` mocks never fail.<br>**(b)** `test_v162` asserts **zero runtime `import misora`** in `bundle_tools_kernel.py`, `bundle_audit_common.py`, `bundle_integrity_dialog.py`, `translation_inspector_dialog.py` and **exact 16 callables** on `ChromeMixin` (do NOT touch `ui/mixins/chrome.py`!).<br>**(c)** `test_v162_dialogs_live_tk.py` asserts `d_int.timer is None` and weakref garbage-collection on `close()` — zero reference cycles or leaked timers.<br>**(d)** `word_wrap_kernel.py` currently skips `old_records = deepcopy(doc.records)` when `doc.snapshot_state()` exists! `revert_auto_word_wrap()` MUST explicitly capture `old_records` & `old_removed` whenever `effective_merge` is `True` so `DocumentRecordsDelta` is always recorded cleanly (`AUD-09` rollback preserved). |
| **C6 (Post-PA-04 Check Health Reopen & Continuation Audits)** | `core/story_qc.py:check_compiled_bundle_health()`, `core/story_apply.py:rebuild()`, `core/story_parallel.py:rebuild_episode_worker()` | Pass `artificial_rec_indices` and `synth_breaker_indices` (from `build_artificial_box_descriptors(doc, is_bundle=True)`) from `rebuild()` into `check_compiled_bundle_health()`, and pass `wrap_enabled=wrap_enabled` explicitly from `rebuild_episode_worker()` & `install()`. Map pre-insertion `row_idx -> orig_to_post[row_idx]` deterministically AND validate every continuation record in `artificial_rec_indices` for `empty_continuation_box`, `compiled_japanese_remains`, `compiled_markup_hazard`, and `compiled_illegal_break`. |

---

## 3. Exact Technical Specification (Tracks 1–4)

### Track 1 — Deterministic Unwrap & Fail-Closed PA-04 Merge (`core/word_wrap.py`, `core/__init__.py`, `core/continuation_box.py`)

1. **`core/word_wrap.py` (Rule 22 pure stdlib + `core.ngui_tags`):**
   - Frozen dataclass:
     `UnwrapResult(unwrapped_text: str, original_lines: int, new_lines: int, removed_breaks: int, changed: bool)`.
   - **`strip_carryover_tag_seam(left: str, right: str) -> Tuple[str, str]`:**
     - Exact inverse of `split_wrapped_lines_into_boxes()` using active-stack verification (`C1`):
     - While `left` ends with a stack-tracked closing tag (`_parse_close_tag_kind(close_tok)` not `None` and `!= "reset_all"`) and `right` starts with a stack-tracked opening tag (`_parse_open_tag_meta(open_tok)` matching `kind`), compute the active stack of `left[:-len(close_tok)]` via `_advance_tag_stack()` and find the matching open entry from the top of the stack.
     - Peel `close_tok` off `left` and `open_tok` off `right` **ONLY** when `matched_open_raw.lower() == open_tok.lower()`. Stop immediately on any mismatch, ruby `[rub:...]...[/rub]`, placeholder, or non-tag token.
   - **`_join_unwrap_lines(lines: List[str]) -> str`:**
     - Joins lines cleanly (`C2`): no double spaces when `acc.endswith(" ")` / `nxt.startswith(" ")` / `prev_tokens[p_vis].kind == "space"` / `nxt_tokens[n_vis].kind == "space"`; no space at CJK boundaries EXCEPT insert a single space when `prev_tokens[p_vis].raw == "…"` and `nxt_tokens[n_vis].kind in ("latin", "placeholder")` and `nxt_tokens[n_vis].raw not in GYOTO_KINSOKU`.
   - **`unwrap_text(text: str, *, break_char: str = "\n", preserve_blank_paragraphs: bool = True, clean_illegal_breaks: bool = False) -> UnwrapResult`:**
     - When `clean_illegal_breaks=True`: replaces `<br>` / `<br/>` / standalone `/n` (same regex as `story_qc._ILLEGAL_BREAK_HACK_RE`) with `\n`.
     - Normalizes `break_char`, `\r\n`, `\r`, and literal `\\n` to `\n`.
     - When `preserve_blank_paragraphs=True`: groups non-empty runs separated by `""` lines and joins each paragraph via `_join_unwrap_lines()`. When `False`: joins all non-empty lines via `_join_unwrap_lines()` (preserving empty string if all blank).
     - Re-encodes any surviving `\n` back to `break_char`.
     - Computes `removed_breaks = max(0, original_lines - new_lines)` and `changed = (unwrapped_text != text)`.
   - Export `UnwrapResult`, `strip_carryover_tag_seam`, `unwrap_text` in `core/word_wrap.py` and `core/__init__.py`.

2. **`core/continuation_box.py` (`merge_artificial_continuation_boxes`):**
   - Signature:
     `merge_artificial_continuation_boxes(doc: StoryDocument, *, target_box_indices: Optional[Set[int]] = None, locked_box_indices: Optional[Set[int]] = None) -> Tuple[int, Set[int]]`
     returning `(merged_count, touched_parent_uids)`.
   - **Fail-closed guarantee:** ONLY operates on boxes where `is_artificial_box(doc, idx)` is `True` (strictly restored via SHA-256 `restore_artificial_box_tags()` or live session `_pa04_continuation`). Original story boxes are NEVER deleted.
   - Pre-computes root original ancestor for each artificial chain (`root_of[idx]`) so if `target_box_indices` includes either a parent box OR its continuation box, the chain merges cleanly (unless either box is in `locked_box_indices`).
   - Walks in strict reverse order (`idx = len(doc.boxes) - 1` down to `1`):
     - Confirms `cur = doc.boxes[idx]` is artificial with `len(cur.segs) == 1`, `parent = doc.boxes[idx - 1]` has `len(parent.segs) == 1`, `parent.kind == cur.kind`, and `parent.speaker == cur.speaker`.
     - Captures per-box rollback snapshot (`orig_records`, `orig_removed`, `orig_parent_args`).
     - Extracts raw text of `parent` and `cur` (`print` arg 1 / `tag` arg 0), normalizes breaks to `\n`, runs `left, right = strip_carryover_tag_seam(parent_norm, cont_norm)`, joins cleanly with `_join_unwrap_lines([left, right])` (if `right` is empty/whitespace-only, keeps `left` unchanged without stray space!), writes back with `doc.break_char`, calls `delete_artificial_box(doc, idx)`, and records `parent_rec.uid` in `touched_parent_uids`.
     - On any `(ValueError, IndexError, RuntimeError)`: restores snapshot cleanly and skips that box.
   - Export `merge_artificial_continuation_boxes` in `core/continuation_box.py`.

---

### Track 2 — Fix Post-Compile Check Health (`CH-01`: `core/story_qc.py`, `core/story_apply.py`, `core/story_parallel.py`)

1. **`core/story_apply.py` (`rebuild`, `install`) & `core/story_parallel.py` (`rebuild_episode_worker`):**
   - In `rebuild()`: when `family is ADV` and `inserted_boxes > 0`, compute `(art_descs, synth_brks) = continuation_box.build_artificial_box_descriptors(doc, is_bundle=True)` BEFORE `save_bundle_story()`, extract `artificial_rec_indices = frozenset(d["record_idx"] for d in art_descs)` and `synth_breaker_indices = frozenset(b["record_idx"] for b in synth_brks)`, and pass both to `story_qc.check_compiled_bundle_health(...)`.
   - Pass explicit `wrap_enabled=wrap_enabled` from `rebuild_episode_worker()` and derive/pass cleanly in `install()`.
2. **`core/story_qc.py:check_compiled_bundle_health()`:**
   - Add optional kwargs `artificial_rec_indices: Sequence[int] | AbstractSet[int] | None = None` and `synth_breaker_indices: Sequence[int] | AbstractSet[int] | None = None` (backward-compatible default `None`).
   - Build exact pre-insertion -> post-insertion map:
     ```python
     art_set = set(artificial_rec_indices or ())
     brk_set = set(synth_breaker_indices or ())
     inserted_set = art_set | brk_set
     orig_to_post = [i for i in range(len(doc.records)) if i not in inserted_set]
     ```
   - Map every pre-insertion `row_idx` in `field["rows"]` via `post_idx = orig_to_post[row_idx]` (if `row_idx >= len(orig_to_post)`, append `missing_record` error cleanly — never raise `IndexError`!).
   - Validate every `art_idx in sorted(art_set)` on the reopened `doc.records`:
     - Bounds check + extract text arg (`print` arg 1 / `tag` arg 0) -> enforce `empty_continuation_box`, `compiled_japanese_remains`, `compiled_markup_hazard`, and `compiled_illegal_break`.
   - Compute `was_split` accurately:
     - When `art_set` is non-empty: `next_orig_post = orig_to_post[row_idx + 1] if (row_idx + 1) < len(orig_to_post) else len(doc.records)`; `was_split = any(post_idx < a < next_orig_post for a in art_set)`.
     - Fallback to `is_continuation_record()` scan only when `artificial_rec_indices is None`.

---

### Track 3 — Upgrade Installed Bundle Check Health & Revert Auto-Wrap (`CH-02`, `CH-03`: `core/bundle_integrity.py`)

1. **Extend `Health` dataclass (100% backward-compatible defaults):**
   - Keep existing 8 positional fields unchanged: `item, status, sha, size, reason, cdn_sha, cdn_warning, backups = ()`.
   - Append optional trailing fields defaulting to `0`:
     `wrapped_slots: int = 0`, `overflow_boxes: int = 0`, `continuation_boxes: int = 0`, `illegal_break_slots: int = 0`, `stripped_break_slots: int = 0`, `empty_continuations: int = 0`.
   - Add properties:
     - `has_health_issues`: True if any of the 6 counters > 0.
     - `can_revert_wrap`: True if `item.family is ADV`, `not item.duplicate`, `not item.misnamed`, `status not in ("CORRUPT", "REPAIRABLE", "DUPLICATE_CONFLICT", "MISNAMED")`, and (`wrapped_slots > 0` or `continuation_boxes > 0` or `overflow_boxes > 0` or `illegal_break_slots > 0`).
2. **Health diagnostics inside `check_integrity()`:**
   - Keep strict status precedence: `DUPLICATE_CONFLICT` > `CORRUPT` > `MISNAMED` > `REPAIRABLE` > `HEALTH_ISSUE` > `OK`.
   - Run ADV health inspection on readable ADV bundles (`view` present, no hazards, no structural drift):
     - `continuation_boxes`: count of `s in view.slots` with `s.continuation`.
     - `empty_continuations`: count of `s in view.slots` with `s.continuation and s.blank`.
     - `illegal_break_slots`: dialogue/narration slots matching `story_qc._ILLEGAL_BREAK_HACK_RE` (and not matching in CDN `orig_by_key[s.key]` when `original` exists).
     - `overflow_boxes`: group dialogue/narration slots by `s.box` (`s.box is not None`), concatenate `"".join(s.text for s in segs)` per box, normalize breaks, count distinct boxes with `> 3` lines (`C4a`).
     - When `original` exists (zero offline false positives!):
       - Identify original boxes that have a following continuation slot (`split_boxes`: any box `b` where a continuation slot exists at `b + 1`, or any `continuation_boxes > 0` box chain).
       - For each non-continuation dialogue/narration slot `s` present in `orig_by_key`: compare normalized break count `cur_breaks` vs `orig_breaks`:
         - `cur_breaks > orig_breaks` -> `wrapped_slots += 1`
         - `orig_breaks >= 1 and cur_breaks < orig_breaks and not is_split_slot` -> `stripped_break_slots += 1`
     - If any of the 6 counters > 0 and current status would be `"OK"`: set `status = "HEALTH_ISSUE"` and build concise ASCII-safe `reason` (e.g., `"Auto-wrapped (14 slots) | PA-04 splits (2) | >3L boxes (1)"`).
     - Note: Bundles with all 6 counters == 0 stay `status = "OK"` (100% compatible with `test_v162_integrity_and_translation_inspection.py`!).
3. **`revert_autowrap()` in `core/bundle_integrity.py`:**
   - Signature:
     `revert_autowrap(audit, result, *, merge_continuations: bool = True, flatten_all: bool = False, fix_illegal_breaks: bool = True) -> tuple[Path, dict[str, Any]]`
   - Guards: reject `audit.read_only`, `item.family is not ADV`, `item.duplicate`, `item.misnamed`, `result.status in ("CORRUPT", "REPAIRABLE", "DUPLICATE_CONFLICT", "MISNAMED")`.
   - Under `with config.lock(ensure_safe_directory(audit.state)):`:
     1. `raw = _guard(audit, result)`
     2. `original = audit.pristine(item) if item.source and item.source.stat else None` (if `result.cdn_sha` is set, verify `original is not None and original.sha == result.cdn_sha`).
     3. Stage `scratch` inside `tempfile.TemporaryDirectory(prefix=".misora-", dir=item.path.parent)` with exact `raw` bytes.
     4. Open `scratch` via `opened(scratch, ADV, item.sid)`:
        - Restore PA-04 tags via `continuation_box.restore_artificial_box_tags(config.checked(audit.registry), result.sha, doc, is_bundle=True)`.
        - **Step 1 (`C4b`):** If `merge_continuations`: `merged_continuations, _ = continuation_box.merge_artificial_continuation_boxes(doc)`.
        - **Step 2 (`C4b`):** Rebuild ordinal view via `_adv(doc)` (from `installed_bundles`) so surviving slots map cleanly to `orig_by_key`:
          - For each dialogue/narration slot `s`:
            - Check if illegal `<br>`/`/n` is present (and absent in CDN original) -> `has_illegal`.
            - Determine unwrap eligibility:
              - If `s.continuation` (only possible when `merge_continuations=False`): unwrap (`preserve_blank_paragraphs=not flatten_all`).
              - Else if `original` exists and `s.key in orig_by_key`:
                - `orig_breaks = _norm_break_count(orig_by_key[s.key].text)`
                - If `orig_breaks == 0` and (`cur_breaks > 0` or `has_illegal`): unwrap with `preserve_blank_paragraphs=False`.
                - Else if `orig_breaks > 0` and `cur_breaks > orig_breaks`: unwrap ONLY if `flatten_all=True`, else increment `skipped_multibreak`.
                - Else if `has_illegal` and `fix_illegal_breaks`: clean illegal breaks only (preserving native breaks).
              - Else (offline explicit revert, `original is None`): unwrap if `cur_breaks > 0` or `has_illegal` (`preserve_blank_paragraphs=not flatten_all`).
            - Apply changed text back to `doc.records[s.index].args[s.arg]` using `doc.break_char`.
        - **No-op safety:** If `merged_continuations == 0 and unwrapped_slots == 0 and fixed_illegal_breaks == 0`: raise `ValueError("No auto-wrap breaks or PA-04 continuation boxes found to revert")` (0 disk writes, 0 `.bak` created!).
        - Save via `bundle_io.save_bundle_story(loaded.env, loaded.text_asset_obj, doc, scratch, expected_source_sha256=result.sha)`.
        - If surviving artificial boxes remain (`not merge_continuations` and `any(continuation_box.is_continuation_record(r) for r in doc.records)`): save temp registry `scratch_reg` keyed by `staged_sha` (`C3`).
     5. Reopen & verify `staged = inspect_file(item, scratch, scratch_reg)`: reject if `staged.hazards` or (`original` and `staged.differences(original)`).
     6. Transaction commit (identical safety invariants to `recover()`):
        - `rollback = _backup(audit, result, raw)` (keeps old `result.sha` in `audit.registry` so rollback stays PA-04-valid!)
        - `claim = _owned_receipt(audit, result, rollback)`
        - `read(scratch, staged.sha)`
        - `Ledger(audit).invalidate(item.relative)`
        - `_guard(audit, result, original)`
        - If `continuation_doc is not None` (`C3`): `continuation_box.save_artificial_box_registry_entry(config.checked(audit.registry), staged.sha, continuation_doc, source_path=str(item.path), is_bundle=True)`
        - `publish_file_atomic(scratch, item.path, overwrite=True, forbidden_samefile_path=rollback)`
        - `_retire(claim, rollback)`
        - Return `(rollback, {"unwrapped_slots": ..., "merged_continuations": ..., "fixed_illegal_breaks": ..., "skipped_multibreak": ..., "sha": staged.sha})`.

---

### Track 4 — Upgrade CLI & GUI Repair Surfaces (`CH-04`)

1. **CLI (`core/story_workflow.py` + `core/story_launcher.py`):**
   - Preserve 100% of uncommitted Wave 1 (`D1`/`D2`) edits in both files!
   - Preserve exact existing error strings in `story_workflow.py` (`C5a`: `"--fix-names requires check-integrity"`, `"--deep and --clear-cache require inspect-translations"`).
   - Add CLI flags for `check-integrity`:
     - `--revert-wrap`: batch revert Auto Word Wrap (+ merge verified PA-04 continuation boxes) across eligible ADV bundles (dry-run summary + requires `--yes` when non-interactive, or 1 confirmation prompt when interactive).
     - `--keep-boxes`: modifier (`merge_continuations=False`; requires `--revert-wrap` or `--repair-all`).
     - `--flatten-all`: modifier (`flatten_all=True`; requires `--revert-wrap` or `--repair-all`).
     - `--repair-all`: batch run safe `Auto-Rename` (`MISNAMED`) -> `Repair vs CDN` (`REPAIRABLE`) -> `Revert Auto-Wrap` (`HEALTH_ISSUE`) in that exact order, re-scanning between phases so renamed bundles can also be unwrapped, with confirmation preview (`--yes` required when non-interactive).
   - In `core/story_launcher.py`:
     - Use `getattr(args, ...)` for all new flags inside `installed_tools()` (`C5a`).
     - Upgrade `_report_installed()` to show concise ASCII-safe `HEALTH_ISSUE` counts (no `cp1252` issues).
     - In interactive **Option 7 (`Check Installed Integrity`)**:
       - When affected rows exist, prepend batch quick-actions above individual files:
         - `[BATCH] Revert Auto-Wrap for ALL N health-issue ADV bundles` (when `>= 1` `can_revert_wrap`)
         - `[BATCH] Auto-Rename ALL N misnamed bundles` (when `>= 1` `MISNAMED`)
         - `[BATCH] Repair vs CDN ALL N repairable bundles` (when `>= 1` `REPAIRABLE`)
       - In `_installed_action()` (single bundle): add **`Revert Auto Word Wrap (unwrap & merge PA-04 boxes)`** (and **`Revert Auto Word Wrap (keep PA-04 boxes)`** when `row.continuation_boxes > 0`) for any ADV row not in `("CORRUPT", "REPAIRABLE", "MISNAMED", "DUPLICATE_CONFLICT")`.

2. **GUI — Installed Bundle Integrity Checker (`ui/kernels/bundle_tools_kernel.py`, `ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`):**
   - **Do NOT touch `ui/mixins/chrome.py`!** Zero runtime `import misora` (`C5b`); zero leaked timers / ref cycles (`C5c`).
   - In `ui/kernels/bundle_tools_kernel.py`:
     - Add `reserve_many(app, rows, action)` and `finish_many(app, reservation, action, success_paths)`:
       - Validates ALL targeted open tabs upfront (refuses before closing ANY tab if any targeted open tab is dirty or actively editing!).
       - Records all targeted canonical keys in `app._bundle_mutating`, closes clean open tabs cleanly, and in `finish_many` clears `_bundle_mutating`, invalidates search/dialog caches for all mutated paths, and reopens clean tabs.
   - In `ui/dialogs/bundle_audit_common.py` + `ui/dialogs/bundle_integrity_dialog.py`:
     - Enable `multi_select = True` (`selectmode="extended"`) on `BundleIntegrityDialog` (keeping `TranslationInspectorDialog` `"browse"`).
     - Add `ACTIONS["revert_wrap"] = "Revert Auto-Wrap"` and `ACTIONS["revert_wrap_all"] = "Revert All Auto-Wrap…"`.
     - Single selection (`len == 1`): existing behavior + `Revert Auto-Wrap` enabled for eligible ADV rows (including `HEALTH_ISSUE` and explicit `OK` ADV rows, failing cleanly on no-op).
     - Multi selection (`len > 1`): show multi-select summary in `self.detail`, disable single-only actions, enable `Revert Auto-Wrap` for selected eligible ADV rows.
     - `Revert All Auto-Wrap…`: enabled whenever `s.installed` and `any(r.can_revert_wrap for r in self.rows)`.
     - Allow `Cancel` button during batch revert (`cancel.is_set()` checked between files, emitting `f"{i}/{total} ..."` progress for determinate bar, reporting `"Cancelled after reverting X of Y..."` without claiming writes were discarded).
     - Show `Wrapped slots`, `>3L boxes`, `PA-04 splits`, `Illegal breaks`, `Stripped breaks` in `BundleIntegrityDialog.details(row)` and include `HEALTH_ISSUE` count in `counts(rows)` when > 0.

3. **GUI — Active Open Document Revert (`ui/kernels/word_wrap_kernel.py`, `ui/dialogs/common.py`, `misora.py`):**
   - In `ui/kernels/word_wrap_kernel.py`:
     - Add **`revert_auto_word_wrap(self, scope: str = "all", *, merge_continuations: bool = True, preserve_blank_paragraphs: bool = True) -> Dict[str, int]`**:
       - Mirrors `apply_auto_word_wrap()`'s full safety contract: active-widget / Quick Edit / All Script flush, Box 0 immunity, locked-box skipping, active-undo-batch guard when `effective_merge` is True, `AUD-09` unconditional rollback via `snapshot_state()` + **explicit `old_records = host.copy.deepcopy(doc.records)` & `old_removed = set(doc.removed_records)`** (`C5d`).
       - Order: (1) snapshot target UIDs -> (2) `merge_artificial_continuation_boxes()` if `effective_merge` -> (3) re-resolve surviving target indices by UID -> (4) unwrap per-box / per-segment via `host.unwrap_text()` -> (5) clean up deleted continuation UIDs from `_modified_box_uids` / `_original_jp_by_uid` / `_locked_box_uids` + `sync_manager.unregister_jp_keys()` -> (6) record ONE `DocumentRecordsDelta` if `merged_boxes > 0` else ONE `undo_journal.batch("Revert Auto Word Wrap")` of `BoxEditDelta(..., source="word_wrap_revert")` -> (7) refresh views, `DualView`, overflow indicator, and show summary toast (`Unwrapped X | Merged Y PA-04 box(es) | Skipped Z locked`).
   - In `misora.py`: add thin 3-line façade `revert_auto_word_wrap(...)` delegating to `word_wrap_kernel.revert_auto_word_wrap(...)`.
   - In `ui/dialogs/common.py` (`AutoWordWrapDialog`):
     - Add `self.var_action = tk.StringVar(master=self, value="wrap")` (`Wrap Lines (54d × 3)` vs `Revert Auto-Wrap (Unwrap)`) + `self.var_revert_merge_boxes` + `self.var_revert_preserve_paragraphs`.
     - Default `"wrap"` preserves 100% compatibility with existing `AutoWordWrapDialog` tests; switching to `"revert"` swaps option states cleanly and invokes `self.app.revert_auto_word_wrap(...)` on Apply!

---

## 4. Hard Invariants
- **Preserve 100% of uncommitted Wave 1 (`D1`/`D2`/`D4`, `__version__ = "1.6.8"`) changes** on `fix/v168-stage0-autofix-hardening` (do NOT switch/reset branch or re-bump version).
- Do NOT touch `core/story_worker.py` (stdlib-only), `ui/mixins/chrome.py` (16/16 lock), or `assets/icons/**` (`DEC-04`).
- Preserve Rule 22 (`core.*` loads neither `tkinter` nor `UnityPy`), zero runtime `import misora` across `ui/**`, and fail-closed PA-04 safety.
- Stop after coding + compile/AST/Rule 22 checks — Chores Agent verifies the full `v1.6.8` marathon (Wave 1 + Wave 2 + Wave 3) in one unified final pass.
