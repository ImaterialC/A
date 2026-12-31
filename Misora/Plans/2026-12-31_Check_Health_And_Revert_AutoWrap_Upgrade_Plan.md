# Misora `v1.6.8` Marathon Wave 2 — Check Health Repair & Revert Auto Word Wrap (CLI + GUI) Implementation Plan (Rev 2)

- **Date:** 2026-12-31
- **Status:** **EXECUTION-READY (MARATHON WAVE 2 ON `fix/v168-stage0-autofix-hardening` — DIRECT SMART CODING -> UNIFIED CHORES VERIFICATION)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Active Local Branch & Working Tree:** `fix/v168-stage0-autofix-hardening` (off `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f`, with uncommitted Wave 1 `D1`/`D2`/`D4` repairs and `__version__ = "1.6.8"` already in place — **preserve all Wave 1 edits; do NOT switch/reset branch or re-bump version**)
- **Companion Wave 1 Plan:** [2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md](2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md) (`0d072126`)

---

## 1. Objective

Eliminate dependence on AI agents for fixing auto-wrap / formatting damage on already-installed or open story bundles by:
1. **Fixing concrete post-compile Check Health bugs (`CH-01`)** in `core/story_qc.py` + `core/story_apply.py` where PA-04 continuation box insertions shift `doc.records` indices and lose ephemeral `_pa04_continuation` tags on reopen.
2. **Upgrading installed Bundle Check Health (`CH-02`)** in `core/bundle_integrity.py` so structurally intact bundles with formatting/wrap anomalies (extra wrap breaks vs CDN, >3-line overflow, PA-04 splits, illegal `<br>`/`/n`, stripped native breaks, empty continuations) surface honestly as **`HEALTH_ISSUE`** instead of silently reporting `"OK"`.
3. **Integrating deterministic 0-token Revert Auto Word Wrap (`CH-03` + `CH-04`)** — lossless unwrap + fail-closed PA-04 continuation box merge with NGUI carry-over seam cleanup — directly into existing **CLI** (`story.bat` Option 7 / `check-integrity`) and **GUI** (`Tools -> Check Installed Bundle Integrity...` single + multi-select/batch, and `Tools -> Auto Word Wrap...` active-document revert in `ui/kernels/word_wrap_kernel.py`).

---

## 2. Verified Live Source Seams & Subtle Edge Cases (`main @ a7cd7923`)

| ID | Exact Verified File & Symbol | Concrete Defect / Edge Case Caught in Live Source |
|---|---|---|
| **CH-01** | `core/story_qc.py:check_compiled_bundle_health()` (`264–356`) & `core/story_apply.py:rebuild()` (`200–236`) | When `auto_insert_box=True` inserts PA-04 continuation records via `apply_auto_insert_boxes()`, `doc.records` grows and every subsequent record index shifts. `check_compiled_bundle_health()` still indexes `doc.records[row_idx]` with **pre-insertion** `field["rows"]` from `addresses` (risking `IndexError -> reopen_failed` or checking the wrong record). Worse, reopening `scratch` drops ephemeral `_pa04_continuation` attributes because `restore_artificial_box_tags()` is never invoked inside `check_compiled_bundle_health()`, making both `empty_continuation_box` and `was_split` dead code and causing false-positive `stripped_native_linebreaks`. |
| **CH-02** | `core/installed_bundles.py:_adv()` & `core/bundle_integrity.py:check_integrity()` | Because `_adv()` intentionally excludes SHA-256-verified PA-04 `artificial` records and `_pa04_owner_uid` breakers from `view.layout`, a bundle that was auto-wrapped + PA-04-split currently produces `view.differences(original) == ()` and reports **`status == "OK"`** with zero visibility into extra wrap breaks, >3L overflow, PA-04 splits, illegal `<br>`/`/n`, or stripped native breaks. *(Conversely, if its `misora_artificial_boxes.json` entry is missing/tampered, `view.differences(original)` contains `"layout"` and stays fail-closed `"CORRUPT"` — never guess artificial boxes!)* |
| **CH-03** | `core/word_wrap.py` (`split_wrapped_lines_into_boxes`, `_join_paragraph_lines`, `_parse_open_tag_meta`, `_parse_close_tag_kind`) & `core/continuation_box.py` (`delete_artificial_box`, `restore_artificial_box_tags`) | `core/word_wrap.py` has forward wrap + PA-04 NGUI tag carry-over splitting, but no inverse: **(a)** no public `unwrap_text()`, **(b)** no `strip_carryover_tag_seam(left, right)` inverse helper to remove synthetic `[-]`+`[FF0000]` / `[/b]`+`[b]` carry-over seams when merging continuation boxes back, and **(c)** no `merge_artificial_continuation_boxes(doc)` helper in `core/continuation_box.py`. |
| **CH-04a** | `core/story_launcher.py` (`installed_tools`, `_report_installed`, `_installed_action`) & `core/story_workflow.py` (`main` `check-integrity`) | Option 7 / `check-integrity` only supports batch `--fix-names` (`MISNAMED`). There is no `--revert-wrap` / `--keep-boxes` / `--flatten-all` / `--repair-all` CLI support, no batch menu actions at the top of Option 7, and no `Revert Auto Word Wrap` entry in `_installed_action()`. **Wave 1 overlap note:** `core/story_launcher.py` and `core/story_workflow.py` have uncommitted Wave 1 edits (`D1`/`D2`) — apply Wave 2 cleanly on top without disturbing Wave 1. |
| **CH-04b** | `ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/kernels/bundle_tools_kernel.py` | `BundleAuditDialog` uses `selectmode="browse"` (1 row only) and `bundle_tools_kernel.reserve()` reserves 1 row at a time. Batch GUI revert requires multi-row reservation (`reserve_many` / `finish_many`) that validates/closes ALL affected clean open tabs upfront (failing closed if any targeted open tab is dirty/editing), protects all paths via `app._bundle_mutating`, supports cooperative cancel between files in `_worker`, and invalidates caches/dialogs for every mutated path. `ui/mixins/chrome.py` must stay **100% untouched** (16/16 AST lock). |
| **CH-04c** | `ui/dialogs/common.py` (`AutoWordWrapDialog`) & `ui/kernels/word_wrap_kernel.py` (`apply_auto_word_wrap`) & `misora.py` (thin façade) | Active-editor wrapping lives in **`ui/kernels/word_wrap_kernel.py`** (NOT `box_edit_kernel.py`!). Note an existing subtlety in `word_wrap_kernel.py`: when `doc.snapshot_state()` exists, `old_records` wasn't always deep-copied, so `revert_auto_word_wrap()` MUST explicitly capture `old_records = host.copy.deepcopy(doc.records)` + `old_removed = set(doc.removed_records)` whenever `merge_continuations=True` so `DocumentRecordsDelta` is always recorded cleanly (with `AUD-09` unconditional rollback on error, locked-box skipping, Box 0 immunity, and `DualView` refresh). |

---

## 3. Exact Technical Specification (Tracks 1–4)

### Track 1 — Deterministic Unwrap & PA-04 Merge Engine (`core/word_wrap.py`, `core/continuation_box.py`)

1. **`core/word_wrap.py` (Rule 22 pure stdlib + `core.ngui_tags`):**
   - Add frozen `UnwrapResult(unwrapped_text: str, original_lines: int, new_lines: int, removed_breaks: int, changed: bool)`.
   - Add **`strip_carryover_tag_seam(left: str, right: str) -> Tuple[str, str]`**:
     - Exact inverse of `split_wrapped_lines_into_boxes()`'s NGUI tag carry-over: while `left` ends with a stack-tracked closing tag (`_parse_close_tag_kind`, excluding `reset_all` `[/]`) and `right` starts with a matching opening tag (`_parse_open_tag_meta`) of the same `kind`, peel both off cleanly (innermost-out / LIFO order). Never mutates ruby `[rub:...]...[/rub]`, placeholders, or mismatched tags.
   - Add **`unwrap_text(text: str, *, break_char: str = "\n", preserve_blank_paragraphs: bool = True, clean_illegal_breaks: bool = False) -> UnwrapResult`**:
     - Optionally normalizes illegal `<br>` / `<br/>` / standalone `/n` (using the exact conservative regex from `story_qc._ILLEGAL_BREAK_HACK_RE`) to `\n` before unwrapping when `clean_illegal_breaks=True`.
     - Normalizes `break_char` / `\r\n` / `\r` / literal `\\n` to `\n`, splits lines, and joins wrapped lines using `_join_paragraph_lines()` (smart CJK vs Latin boundary spacing, preserving NGUI tags, ruby, and `{0}`/`{playername}` verbatim).
     - When `preserve_blank_paragraphs=True`: preserves intentional empty-line paragraph separators (`""` lines). When `False`: joins all non-empty lines into one unbroken line.
     - Re-encodes any remaining `\n` back to `break_char` (`"\n"` or `"\\n"`).
   - Export `UnwrapResult`, `strip_carryover_tag_seam`, `unwrap_text` in `core/word_wrap.py` and `core/__init__.py`.

2. **`core/continuation_box.py` (`merge_artificial_continuation_boxes`):**
   - Add **`merge_artificial_continuation_boxes(doc: StoryDocument, *, target_box_indices: Optional[Set[int]] = None, locked_box_indices: Optional[Set[int]] = None) -> Tuple[int, Set[int]]`** returning `(merged_count, touched_parent_uids)`:
     - **Fail-closed guarantee:** ONLY touches boxes where `is_artificial_box(doc, idx)` is `True` (strictly restored via SHA-256 `restore_artificial_box_tags()` or live session `_pa04_continuation`). Original story boxes are NEVER deleted or merged.
     - Iterates in strict reverse order (`idx = len(doc.boxes) - 1` down to `1`):
       - Skips if `idx` is not artificial, or `len(doc.boxes[idx].segs) != 1`, or `locked_box_indices` contains `idx` or `idx - 1`, or `target_box_indices` is provided and neither `idx` nor its root parent is targeted.
       - Confirms `parent = doc.boxes[idx - 1]` has `len(parent.segs) == 1`, `parent.kind == cur.kind`, and `parent.speaker == cur.speaker`.
       - Extracts raw text of parent & continuation (handling `print#6` arg 1 / `tag#35` arg 0), normalizes breaks, calls `strip_carryover_tag_seam(parent_tx, cont_tx)`, joins cleanly via `_join_paragraph_lines([left, right])` (skipping blank continuation text cleanly without adding stray spaces!), writes back using `doc.break_char`, and calls `delete_artificial_box(doc, idx)` (removing owned synthetic `touch#10` breakers atomically).
       - Captures per-box rollback snapshot so any unexpected guard error restores and skips that box cleanly.
     - Export `merge_artificial_continuation_boxes` in `core/continuation_box.py`.

---

### Track 2 — Fix Post-Compile Check Health (`CH-01`: `core/story_qc.py`, `core/story_apply.py`)

1. **`core/story_apply.py:rebuild()`:**
   - Immediately before `save_bundle_story()` (when `family is ADV` and `inserted_boxes > 0`), call `continuation_box.build_artificial_box_descriptors(doc, is_bundle=True)` to obtain exact post-insertion `(artificial_descriptors, synth_breakers)`.
   - Extract:
     - `artificial_rec_indices = frozenset(d["record_idx"] for d in artificial_descriptors)`
     - `synth_breaker_indices = frozenset(b["record_idx"] for b in synth_breakers)`
   - Pass `artificial_rec_indices` and `synth_breaker_indices` into `story_qc.check_compiled_bundle_health(...)`.
2. **`core/story_qc.py:check_compiled_bundle_health()`:**
   - Add optional keyword parameters `artificial_rec_indices: Sequence[int] | AbstractSet[int] | None = None` and `synth_breaker_indices: Sequence[int] | AbstractSet[int] | None = None` (default `None` for full backward compatibility).
   - Build exact pre-insertion -> post-insertion index map `orig_to_post: list[int]` by listing all `i in range(len(doc.records))` NOT in `inserted_set = set(artificial_rec_indices) | set(synth_breaker_indices)`:
     - Pre-insertion `row_idx` maps deterministically to `post_idx = orig_to_post[row_idx]`.
     - If `len(orig_to_post)` is too small for any `row_idx`, emit `missing_record` cleanly (never crash with `IndexError`).
   - Check every verified `art_idx in sorted(artificial_rec_indices)` on the reopened `doc.records`:
     - Verify non-empty (`empty_continuation_box` — now genuinely active!), zero `compiled_japanese_remains`, zero `compiled_markup_hazard`, zero `compiled_illegal_break`.
   - Compute `was_split` accurately: `post_idx` is split iff any `art_idx in artificial_rec_indices` lies strictly between `post_idx` and the next non-inserted record (or `orig_to_post[row_idx + 1]`). Keep `is_continuation_record()` fallback only if `artificial_rec_indices is None`.

---

### Track 3 — Upgrade Installed Bundle Check Health & Revert Auto-Wrap (`CH-02`, `CH-03`: `core/bundle_integrity.py`)

1. **Extend `Health` dataclass (100% backward-compatible defaults):**
   - Keep existing 8 positional fields unchanged: `item, status, sha, size, reason, cdn_sha, cdn_warning, backups = ()`.
   - Add optional trailing fields with safe defaults:
     - `wrapped_slots: int = 0`
     - `overflow_boxes: int = 0`
     - `continuation_boxes: int = 0`
     - `illegal_break_slots: int = 0`
     - `stripped_break_slots: int = 0`
     - `empty_continuations: int = 0`
   - Add helper property `has_health_issues` and `can_revert_wrap` (True for ADV when not `CORRUPT`/`MISNAMED`/`DUPLICATE_CONFLICT` and (`wrapped_slots > 0` or `continuation_boxes > 0` or `overflow_boxes > 0` or `illegal_break_slots > 0`)).
2. **Non-False-Positive Health Inspection inside `check_integrity()`:**
   - For readable ADV bundles with `view` (not `CORRUPT` / `DUPLICATE_CONFLICT` / `MISNAMED` / `REPAIRABLE`):
     - Build `orig_by_key = {s.key: s for s in original.slots}` when `original` exists.
     - Count:
       - `continuation_boxes`: slots with `s.continuation == True`
       - `empty_continuations`: slots with `s.continuation == True` and `s.blank`
       - `illegal_break_slots`: dialogue/narration slots matching `_ILLEGAL_BREAK_HACK_RE` where CDN original (if present) does NOT match it
       - `overflow_boxes`: distinct ADV dialogue/narration boxes with `> 3` lines (normalized breaks)
       - `wrapped_slots` & `stripped_break_slots` (ONLY when `original` is available so offline intentional multi-line dialogue never false-positives!): compare normalized break counts per dialogue/narration slot (`compiled_breaks > orig_breaks` -> `wrapped_slots += 1`; `orig_breaks >= 1 and compiled_breaks < orig_breaks` and box not followed by continuation -> `stripped_break_slots += 1`).
     - If any of the 6 counters > 0: set `status = "HEALTH_ISSUE"` and populate concise `reason` (e.g., `"Auto-wrapped (14 slots) · PA-04 splits (2) · >3L boxes (1)"`).
     - If all 6 counters == 0 and no structural/naming/hazard defect: keep `status = "OK"` (100% compatible with existing tests!).
3. **Add `revert_autowrap()` & `revert_autowrap_batch()` in `core/bundle_integrity.py`:**
   - **`revert_autowrap(audit, result, *, merge_continuations: bool = True, flatten_all: bool = False, fix_illegal_breaks: bool = True) -> tuple[Path, dict[str, Any]]`**
     - Rejects non-ADV, `audit.read_only`, `item.duplicate`, `item.misnamed`, `result.status in ("CORRUPT", "REPAIRABLE", "DUPLICATE_CONFLICT", "MISNAMED")`.
     - Acquires `with config.lock(ensure_safe_directory(audit.state)):`:
       1. `raw = _guard(audit, result)`
       2. `original = audit.pristine(item)` if `item.source and item.source.stat` else `None` (note: if `result.cdn_sha` is set, require matching `original`!).
       3. Stages `scratch` inside `tempfile.TemporaryDirectory(prefix=".misora-", dir=item.path.parent)` with exact copy of `raw`.
       4. Opens `scratch` via `opened(scratch, ADV, item.sid)`:
          - Restores PA-04 tags via `continuation_box.restore_artificial_box_tags(config.checked(audit.registry), result.sha, doc, is_bundle=True)`.
          - If `merge_continuations`: calls `merged_boxes, _ = continuation_box.merge_artificial_continuation_boxes(doc)`.
          - Maps surviving original slots against `original` (when available) via `describe()` / record ordinals:
            - Cleans illegal `<br>`/`/n` if `fix_illegal_breaks` and absent in CDN original.
            - Unwraps dialogue/narration slots:
              - When `original` exists and `orig_breaks == 0` and `cur_breaks > 0`: unwraps with `preserve_blank_paragraphs=False`.
              - When `original` exists and `orig_breaks > 0` and `cur_breaks > orig_breaks`: unwraps only if `flatten_all=True`, else increments `skipped_multibreak` (conservative lossless default!).
              - When `original` is `None` (offline explicit revert): unwraps any multi-line dialogue/narration slot (`preserve_blank_paragraphs=not flatten_all`).
          - If `merged_boxes == 0 and unwrapped_slots == 0 and fixed_illegal == 0`: **fail closed cleanly with `ValueError("No auto-wrap breaks or PA-04 continuation boxes to revert")` (zero disk writes, zero backup spam!).**
          - Saves via `bundle_io.save_bundle_story(loaded.env, loaded.text_asset_obj, doc, scratch, expected_source_sha256=result.sha)`.
       5. Verifies `scratch` via `inspect_file(item, scratch, temp_reg)`: asserts 0 `hazards` and (when `original` exists) `staged.differences(original) == ()`!
       6. Creates verified `.bak` rollback via `_backup()`, captures `_owned_receipt()`, invalidates `Ledger(audit)`, updates `audit.registry` (saving remaining PA-04 descriptors if `not merge_continuations` and continuations remain, or clearing if merged!), calls `_guard()`, atomically publishes `publish_file_atomic(scratch, item.path, overwrite=True, forbidden_samefile_path=rollback)`, and retires receipt via `_retire()`.
       7. Returns `(rollback_path, {"unwrapped_slots": ..., "merged_continuations": ..., "fixed_illegal_breaks": ..., "skipped_multibreak": ..., "sha": staged.sha})`.

---

### Track 4 — Upgrade CLI & GUI Repair Surfaces (`CH-04`)

1. **CLI (`core/story_workflow.py` + `core/story_launcher.py`):**
   - Preserve ALL uncommitted Wave 1 edits in both files!
   - In `core/story_workflow.py`: add CLI flags valid for `check-integrity`:
     - `--revert-wrap`: revert Auto Word Wrap (+ merge PA-04 boxes) across eligible ADV bundles (requires `--yes` when non-interactive, or confirms interactively).
     - `--keep-boxes`: modifier with `--revert-wrap` (`merge_continuations=False`).
     - `--flatten-all`: modifier with `--revert-wrap` (`flatten_all=True`, also unwraps slots whose CDN original had breaks).
     - `--repair-all`: batch run safe `Auto-Rename` (`MISNAMED`) + `Repair vs CDN` (`REPAIRABLE`) + `Revert Auto-Wrap` (`HEALTH_ISSUE`) with confirmation preview (`--yes` required when non-interactive).
   - In `core/story_launcher.py`:
     - Upgrade `_report_installed()` to display `HEALTH_ISSUE` breakdown clearly (no non-ASCII/cp1252 hazards).
     - In `installed_tools()` (interactive Option 7): when `action == "check-integrity"` and affected rows exist, offer batch quick actions above the single-file list whenever eligible rows exist (`[BATCH] Revert Auto-Wrap for ALL N health-issue ADV bundles`, `[BATCH] Auto-Rename ALL N misnamed bundles`, `[BATCH] Repair vs CDN ALL N repairable bundles`), with 1 confirmation prompt and per-file progress/summary!
     - In `_installed_action()` (single bundle): add **`Revert Auto Word Wrap (unwrap & merge PA-04 boxes)`** (and option to keep PA-04 boxes if `row.continuation_boxes > 0`) whenever `row.item.family is ADV` and `row.status not in ("CORRUPT", "REPAIRABLE", "MISNAMED", "DUPLICATE_CONFLICT")`.

2. **GUI — Installed Bundle Integrity Checker (`ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/kernels/bundle_tools_kernel.py`):**
   - **Do NOT touch `ui/mixins/chrome.py`!**
   - In `ui/kernels/bundle_tools_kernel.py`:
     - Add `reserve_many(app, rows, action)` and `finish_many(app, reservation, action, results_ok)` mirroring `reserve()`/`finish()` safely across multiple rows: refuses upfront if ANY targeted open tab is dirty/editing, tracks every path in `app._bundle_mutating`, closes clean open tabs cleanly, invalidates caches/dialogs after completion, and reopens clean tabs.
   - In `ui/dialogs/bundle_audit_common.py` + `ui/dialogs/bundle_integrity_dialog.py`:
     - Add `multi_select = True` on `BundleIntegrityDialog` (`selectmode="extended"` on `self.tree`, keeping `TranslationInspectorDialog` `"browse"`).
     - Add `ACTIONS["revert_wrap"] = "Revert Auto-Wrap"` and `ACTIONS["revert_wrap_batch"] = "Revert All Auto-Wrap…"` (or smart batch button enabled whenever >= 1 `HEALTH_ISSUE` ADV bundle exists in `self.rows` or >= 2 ADV rows are selected).
     - When `len(selected_rows) > 1`: disable single-only actions (`open`, `rename`, `repair`, `restore`, `quarantine`) and enable `revert_wrap` for the selected eligible ADV rows (showing count in confirmation modal); also provide one-click batch revert for all `HEALTH_ISSUE` ADV rows in the current scan.
     - Support cooperative cancellation between bundles during batch revert (`cancel.is_set()`) with live `i/N` progress bar and concise final summary (`Reverted X | Skipped/No-op Y | Failed Z | Backups in ...`).
     - Surface `HEALTH_ISSUE` in the status filter dropdown (as `"warn"` tag) and show exact counts (`Wrapped slots`, `>3L boxes`, `PA-04 splits`, `Illegal breaks`, `Stripped breaks`) in `details(row)`.

3. **GUI — Active Open Document Revert (`ui/dialogs/common.py`, `ui/kernels/word_wrap_kernel.py`, `misora.py`):**
   - In `ui/kernels/word_wrap_kernel.py`:
     - Add **`revert_auto_word_wrap(self, scope: str = "all", *, merge_continuations: bool = True, preserve_blank_paragraphs: bool = True) -> Dict[str, int]`**:
       - Mirrors `apply_auto_word_wrap()`'s exact safety contracts: Box 0 immunity, locked-box skipping, active-widget / Quick Edit / All Script flush, undo-batch active guard when `merge_continuations=True`, `AUD-09` unconditional rollback via `snapshot_state()` + explicit `old_records = host.copy.deepcopy(doc.records)` / `old_removed = set(doc.removed_records)` so `DocumentRecordsDelta` is ALWAYS recorded when `merged_boxes > 0` (and `BoxEditDelta` batch when only text unwrapped), multi-segment per-segment unwrap (`seg_texts=new_segs`), `DualView` refresh, and status/toast summary (`Unwrapped X | Merged Y PA-04 box(es) | Skipped Z locked`).
   - In `misora.py`: add thin 3-line façade `revert_auto_word_wrap(...)` delegating to `word_wrap_kernel.revert_auto_word_wrap(...)` (matching `apply_auto_word_wrap`).
   - In `ui/dialogs/common.py` (`AutoWordWrapDialog`):
     - Add clean Action mode selector (`Wrap Lines (54d × 3)` vs `Revert Auto-Wrap (Unwrap)`) — toggling smoothly disables forward-only wrap options and enables revert options (`Preserve blank paragraph breaks`, `Merge PA-04 continuation boxes` when `supports_structural`), calling `self.app.revert_auto_word_wrap(...)` on Apply!
     - Keep zero module-scope `import misora` in all `ui/**` files!

---

## 4. Hard Invariants
- **Preserve all uncommitted Wave 1 (`D1`/`D2`/`D4`, `__version__ = "1.6.8"`) changes on `fix/v168-stage0-autofix-hardening`.**
- Do NOT touch `core/story_worker.py` (stays pure stdlib / zero `core.*`), `ui/mixins/chrome.py` (16/16 lock), or `assets/icons/**` (`DEC-04`).
- Preserve Rule 22 (`core.*` loads neither `tkinter` nor `UnityPy`) and zero module-scope `import misora` in `ui/**`.
- Fail-closed PA-04 safety: never delete/merge any box without SHA-256 `misora_artificial_boxes.json` match (on disk) or verified `is_artificial_box()` (in editor).
- Smart Agent stops after coding + compile/AST/Rule 22 checks — Chores Agent runs unified verification for the entire `v1.6.8` marathon (Wave 1 + Wave 2) afterward.
