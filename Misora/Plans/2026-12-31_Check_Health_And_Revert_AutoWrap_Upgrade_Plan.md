# Misora — Check Health Repair & Revert Auto Word Wrap (CLI + GUI) Implementation Plan

- **Date:** 2026-12-31
- **Status:** **EXECUTION-READY (DIRECT SMART AGENT IMPLEMENTATION -> CHORES AGENT VERIFICATION)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ a7cd7923d17cc1b3aa968e98417b483e6961867f` (code HEAD `1a027f45b3404f0bb03702505c10b99b9610e28f`, `__version__ = "1.6.7"`)
- **Scope Relationship:** Independent from `2026-12-31_V168_Post_MimiRev3_Repair_And_Hardening_Lead_Plan.md` (`0d072126`, Stage-0 / worker auto-fix); can land before or after `v1.6.8` (bump `__init__.__version__` `+1` per `DEC-31` at merge time).

---

## 1. Objective

Eliminate dependence on AI agents for fixing auto-wrap / formatting damage on already-installed or open story bundles by:
1. **Fixing concrete bugs in Check Health (`core/story_qc.py`)** that currently corrupt or false-reject post-compile verification when PA-04 continuation boxes are present.
2. **Upgrading installed Bundle Health diagnostics (`core/installed_bundles.py`, `core/bundle_integrity.py`)** so Check Health catches auto-wrap / linebreak / PA-04 / illegal-break formatting anomalies directly against pristine CDN originals.
3. **Integrating deterministic 0-token Revert Auto Word Wrap (Unwrap + optional PA-04 continuation box merge)** into the existing repair tools across **both CLI (`story.bat` Option 7 / `check-integrity`) and GUI (`Tools -> Check Installed Bundle Integrity...` + `Tools -> Auto Word Wrap...`)**, including safe **single and batch** execution with atomic `.bak` rollback, receipt retirement, PA-04 registry sync, and inspection ledger invalidation.

---

## 2. Live Code Audit Findings (`main @ a7cd7923`)

### Existing Repair Surfaces Already Present (To Upgrade In-Place)
- **CLI:** `story.bat` Option 7 (`Check Installed Integrity`) / `story.bat check-integrity` (`core/story_launcher.py:installed_tools`, `_installed_action`; `core/story_workflow.py:main`) backed by `core/bundle_integrity.py`.
- **GUI (Installed Bundles):** `Tools -> Check Installed Bundle Integrity...` (`ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py`, `ui/kernels/bundle_tools_kernel.py`), backed by the exact same `core/bundle_integrity.py` engine.
- **GUI (Active Open Document):** `Tools -> Auto Word Wrap...` (`ui/dialogs/common.py:AutoWordWrapDialog`), backed by `core/word_wrap.py`.

### Verified Bugs & Gaps Blocking Check Health & Revert Auto-Wrap

| ID | Severity | Verified File & Symbol | Concrete Defect / Gap |
|---|---|---|---|
| **CH-01** | **P0/P1 (Real Bug)** | `core/story_qc.py:check_compiled_bundle_health()` (`264–356`) & `core/story_apply.py:rebuild()` (`200–236`) | When `auto_insert_box=True` inserts >= 1 PA-04 continuation box via `apply_auto_insert_boxes()`, `doc.records` grows and every subsequent record index shifts. `check_compiled_bundle_health()` still indexes `doc.records[row_idx]` using **pre-insertion** `field["rows"]` from `addresses` (causing `IndexError` → `reopen_failed` or reading wrong records). Worse, reopened scratch bundles lose ephemeral `_pa04_continuation` attributes because `restore_artificial_box_tags()` is never called in `check_compiled_bundle_health()`, making both `empty_continuation_box` and `was_split` dead code and triggering false-positive `stripped_native_linebreaks`. |
| **CH-02** | **P1 (Real Gap)** | `core/bundle_integrity.py:check_integrity()` & `core/installed_bundles.py:View`/`describe()` | Installed Check Health only checks Unity parse, `hazards()`, `misnamed`, `duplicate`, and `view.differences(original)` (`asset`, `path_id`, `layout`, `others`). It misses installed formatting/health defects: **(a)** auto-wrapped ADV dialogue/narration (`compiled_breaks > orig_breaks`, including single-line CDN slots wrapped into multi-line), **(b)** >3-line overflow boxes, **(c)** registered PA-04 auto-inserted continuation boxes, **(d)** illegal `<br>` / `/n` break hacks, **(e)** stripped native linebreaks (`compiled_breaks < orig_breaks` on non-split boxes), and **(f)** empty PA-04 continuation boxes. |
| **CH-03** | **P1 (Missing Capability)** | `core/word_wrap.py` & `core/bundle_integrity.py` | `core/word_wrap.py` has `wrap_text()` and `_join_paragraph_lines()`, but **no public deterministic `unwrap_text()` / revert-autowrap API** and **no PA-04 continuation-box merge/revert helper**. `core/bundle_integrity.py` has no recovery action to revert auto-wrap (unwrap extra breaks and optionally merge registered PA-04 continuation boxes back into their parent box) with `.bak` rollback and round-trip verification. |
| **CH-04** | **P1 (CLI + GUI UX Gap)** | `core/story_launcher.py` (`installed_tools`, `_installed_action`), `core/story_workflow.py` (`check-integrity`), `ui/dialogs/bundle_audit_common.py`, `ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/common.py` | **(a)** CLI Option 7 / `check-integrity` only batch-fixes `--fix-names`; single-file menu lacks `Revert Auto Word Wrap` and there is no batch repair/unwrap option (`--revert-wrap` / interactive batch).<br>**(b)** GUI `BundleIntegrityDialog` uses `selectmode="browse"` (1 row at a time), has only `Auto-Rename` / `Repair vs CDN` / `Restore Backup` / `Quarantine`, and has no `Revert Auto-Wrap` (single or batch) or `Health Findings` visibility.<br>**(c)** Desktop `AutoWordWrapDialog` only wraps forward — no `Revert / Unwrap` mode for the active open document. |

---

## 3. Concrete Technical Design

### Track 1 — Deterministic Unwrap & PA-04 Merge Engine (`core/word_wrap.py`, `core/continuation_box.py`)
1. **`unwrap_text(text: str, *, break_char: str = "\n", target_breaks: int | None = None, preserve_blank_paragraphs: bool = True) -> WrapResult` (or `UnwrapResult`) in `core/word_wrap.py`:**
   - Pure stdlib + `core.ngui_tags` (Rule 22 compliant).
   - Normalizes `break_char` / literal `\n` / `\r\n` to `\n`, splits into lines, and uses `_join_paragraph_lines()` (preserving NGUI tags, ruby `[rub:...]...[/rub]`, placeholders `{0}`/`{playername}`, and smart CJK vs Latin spacing without duplicating spaces or dropping characters).
   - **Targeted break fidelity:**
     - When `target_breaks == 0` (pristine CDN slot had 0 linebreaks — the 90%+ case where auto-wrap inserted all breaks): collapses wrapped lines cleanly into a single unbroken line (`changed = True` if breaks were removed).
     - When `target_breaks is None` (offline / active-editor manual unwrap without CDN reference): joins wrapped lines within each paragraph (preserving intentional double-blank paragraph breaks when `preserve_blank_paragraphs=True`, or flattening to 1 line when `False`).
     - When `target_breaks > 0` and current breaks exceed `target_breaks`: conservatively unwraps to 1 line ONLY when explicitly forced or when unwrap mode is `"flatten_all"`; by default in `"cdn_safe"` mode, unwraps slots with `orig_breaks == 0` cleanly (zero risk of losing intentional multi-line pauses) and optionally offers `"flatten_all"` when the user wants every extra break removed. (Make the default conservative and lossless, with clear reporting of skipped vs unwrapped slots.)
   - Re-encodes using the document's exact `doc.break_char` (`\n` vs `\\n`) without mutating untargeted records.
2. **Safe PA-04 Continuation Box Revert Helper (`core/continuation_box.py` — `merge_artificial_continuation_boxes(doc) -> int`):**
   - Only operates on boxes verified as artificial via `is_artificial_box(doc, idx)` (restored strictly via SHA-256-bound `restore_artificial_box_tags()` — **never** guesses or deletes original game boxes!).
   - Walks artificial boxes in reverse order (`idx = len(doc.boxes) - 1` down to `1`):
     - Confirms `box[idx]` is a single-segment continuation whose preceding box `box[idx - 1]` has matching `kind` and `speaker`.
     - Strips redundant NGUI boundary close/reopen carry-over tags (`[-]` + `[RRGGBB]` / `[/b]` + `[b]`, etc.) added by `split_wrapped_lines_into_boxes()`, joins the text back onto `box[idx - 1]` using `unwrap_text` / `_join_paragraph_lines`, and calls `delete_artificial_box(doc, idx)` so synthetic `touch#10` breakers are cleanly removed.
     - Fails closed (skips that box and leaves it intact) if any structural mismatch occurs.

### Track 2 — Fix `core/story_qc.py` Check Health (`CH-01`)
1. **Fix PA-04 Index Shift & Reopen Tag Loss in `check_compiled_bundle_health()`:**
   - Accept optional `expected_continuations: Sequence[int] | None` (or `artificial_descriptors` / in-memory `continuation_doc` metadata) from `story_apply.rebuild()` so `check_compiled_bundle_health()` knows the exact post-insertion record indices of both **original** records and **inserted PA-04 continuation** records (plus their synthetic `touch#10` breakers) on the reopened scratch bundle!
   - Specifically, build a deterministic mapping from each original pre-insertion record index (in `addresses`) to its exact post-insertion record index in the reopened `doc.records` by skipping the known inserted PA-04 record indices (`artificial_rec_indices | synth_breaker_indices`).
   - Run `empty_continuation_box` check against those verified post-insertion continuation record indices (no longer dead code!).
   - Compute `was_split` accurately from whether an original record has verified continuation box(es) immediately following it (and verify total non-empty text across parent + continuations preserves content without false-positive `stripped_native_linebreaks`).
   - Keep backward compatibility when `check_compiled_bundle_health()` is called without PA-04 metadata (e.g., `auto_insert_box=False` or existing tests).

### Track 3 — Upgrade Installed Bundle Check Health & Revert Auto-Wrap Recovery (`core/installed_bundles.py`, `core/bundle_integrity.py`)
1. **Extend `View` & `Health` with Non-Destructive Health/Wrap Diagnostics (`CH-02`):**
   - Add lightweight, read-only health analysis for ADV bundles inside `check_integrity()` (using `view` and `original` when available, plus local-only checks when offline):
     - `wrapped_slots`: count of ADV dialogue/narration slots where `compiled_breaks > orig_breaks` (when CDN `original` exists) OR multi-line wrapped slots (offline fallback).
     - `overflow_boxes`: count of ADV dialogue/narration boxes with >3 lines.
     - `continuation_boxes`: count of SHA-256-verified PA-04 continuation boxes (`slot.continuation == True`).
     - `illegal_break_slots`: count of slots containing `<br>` or `/n` hacks (not present in CDN `original`).
     - `stripped_break_slots`: count of non-split slots where `orig_breaks >= 1` and `compiled_breaks < orig_breaks`.
     - `empty_continuations`: count of verified PA-04 continuation slots that are blank.
   - **Status classification (preserving existing status contracts!):**
     - Keep `DUPLICATE_CONFLICT`, `CORRUPT`, `MISNAMED`, `REPAIRABLE` precedence intact for structural/container defects.
     - Add **`WRAP_HEALTH`** (or **`HEALTH_ISSUE`** — pick one clean canonical status name, e.g., **`HEALTH_ISSUE`** so it naturally covers auto-wrap, >3-line overflow, PA-04 continuation split, illegal `<br>`/`/n`, and stripped breaks!) when structural integrity is clean (`layout`/`others` match) **but** one or more health/wrap findings exist.
     - Add structured `health_notes` / `wrapped_count` / `continuation_count` / `can_revert_wrap` metadata on `Health` (with safe defaults so all existing callers/tests constructing `Health(...)` positionally or reading `.status == "OK"` keep working cleanly!).
     - *Important backward-compatibility check:* Bundles with 0 structural issues and 0 health/wrap issues remain `status == "OK"`. Only bundles with actual detected wrap/health anomalies (e.g., extra wrap breaks vs CDN, >3 lines, PA-04 continuations, illegal `<br>`/`/n`, stripped breaks, empty continuations) surface as `HEALTH_ISSUE`!
2. **Add `revert_autowrap(audit, result, *, merge_continuations=True, flatten_all=False)` & `repair_health(...)` in `core/bundle_integrity.py` (`CH-03`):**
   - Runs under `config.lock(ensure_safe_directory(audit.state))` with the exact same safety invariants as `recover()`:
     - `_guard(audit, result)` (rejects read-only folders, duplicates, misnamed, hard-links, SHA drift).
     - Stages edits in a same-volume temp dir (`tempfile.TemporaryDirectory(dir=item.path.parent)`).
     - Restores PA-04 tags via `restore_artificial_box_tags(audit.registry, result.sha, doc, is_bundle=True)`.
     - If `merge_continuations=True` and verified PA-04 continuation boxes exist: merges them back via `merge_artificial_continuation_boxes(doc)`.
     - Unwraps modified ADV dialogue/narration slots via `unwrap_text()` (matching CDN `orig_breaks` when `original` is available; removing illegal `<br>`/`/n` hacks if `repair_illegal_breaks=True`).
     - Saves via `bundle_io.save_bundle_story(..., expected_source_sha256=result.sha)`, reopens via `inspect_file()`, verifies 0 `hazards` and 0 structural drift against `original` (when `merge_continuations=True`, `layout` returns to 100% CDN parity!).
     - Writes verified `.bak` rollback copy via `_backup()`, captures `_owned_receipt()`, invalidates `Ledger(audit)`, updates/clears `audit.registry` (if PA-04 boxes were merged/removed), atomically publishes via `publish_file_atomic(..., overwrite=True, forbidden_samefile_path=rollback)`, and retires receipt via `_retire()`.
   - Returns `(rollback_path, summary_dict)` (e.g., `unwrapped_slots`, `merged_continuations`, `fixed_illegal_breaks`, `remaining_status`).
   - Also allow running `revert_autowrap` on a healthy `"OK"` ADV bundle *if* the user explicitly selects it (e.g., offline without CDN when they know it was auto-wrapped) — fail closed cleanly with `"No auto-wrap breaks or PA-04 continuation boxes found to revert"` if `changed == 0` (zero disk write on no-op!).

### Track 4 — Upgrade CLI & GUI Repair Options (`CH-04`)
1. **CLI (`core/story_workflow.py` + `core/story_launcher.py` — Option 7 / `check-integrity`):**
   - Add CLI flags on `check-integrity`:
     - `--revert-wrap`: batch revert Auto Word Wrap (+ merge verified PA-04 continuation boxes) on all eligible `HEALTH_ISSUE` / ADV targets (respects `--ids` and `--type`; requires `--yes` when non-interactive or prompts once interactively; dry-run preview count before mutating!).
     - `--keep-boxes`: optional modifier for `--revert-wrap` to unwrap linebreaks without merging PA-04 continuation boxes.
     - `--repair-all`: batch run safe structural `Repair vs CDN` + `Auto-Rename` (`--fix-names`) + `Revert Auto-Wrap` on confirmed repairable/health-issue bundles with confirmation preview.
   - Upgrade interactive **Option 7 (`Check Installed Integrity`)** in `core/story_launcher.py`:
     - `_report_installed()` prints concise health breakdown (wrapped slots, >3L overflow, PA-04 splits, illegal breaks).
     - Before single-file picker, when `>= 1` bundle has `HEALTH_ISSUE` or `MISNAMED` or `REPAIRABLE`, offer **batch quick actions** right at the top of the menu:
       - `Revert Auto Word Wrap (ALL affected ADV bundles)`
       - `Auto-Rename (ALL misnamed bundles)`
       - `Repair vs CDN (ALL repairable bundles)`
       - plus selecting any individual bundle.
     - Inside single-bundle `_installed_action()`, add **`Revert Auto Word Wrap (unwrap & merge PA-04 boxes)`** whenever the bundle is ADV (and not `CORRUPT`/`MISNAMED`/`DUPLICATE_CONFLICT`).
2. **GUI — Installed Bundle Integrity Checker (`ui/dialogs/bundle_integrity_dialog.py`, `ui/dialogs/bundle_audit_common.py`, `ui/kernels/bundle_tools_kernel.py`):**
   - Upgrade `BundleIntegrityDialog` (`Tools -> Check Installed Bundle Integrity...`):
     - Add **`Revert Auto-Wrap`** action button (`ACTIONS["revert_wrap"] = "Revert Auto-Wrap"`) enabled for ADV bundles with `HEALTH_ISSUE` (or `OK` ADV bundles when selected, failing cleanly on no-op) and a **`Revert All Auto-Wrap…`** / multi-select (`selectmode="extended"` with clear selection count!) batch action so users can select multiple or all `HEALTH_ISSUE` bundles and revert them in one background job with progress bar & single summary dialog (preserving `bundle_tools_kernel.reserve()` dirty-tab protection across all targeted paths!).
     - Add concise `Health` / wrap-count details in the detail pane (`Wrapped slots`, `>3L boxes`, `PA-04 splits`, `Illegal breaks`, `Stripped breaks`) and include `HEALTH_ISSUE` in the filter dropdown (`Problems only` + status filter).
   - Keep `ChromeMixin` (`ui/mixins/chrome.py`) **100% untouched** (zero risk to the 16-callable / 16-TkVar AST lock!), because `Tools -> Check Installed Bundle Integrity...` already exists there!
3. **GUI — Active Open Document Revert Auto-Wrap (`ui/dialogs/common.py` + `ui/kernels/box_edit_kernel.py` / `misora.py`):**
   - Inside existing `AutoWordWrapDialog` (`Tools -> Auto Word Wrap...`), add a clean mode radio / button **`Revert Auto-Wrap (Unwrap Lines)`** (with optional checkbox `Also merge PA-04 continuation boxes` when artificial boxes exist in the active doc), executing through the existing undo batch (`begin_batch` / `end_batch` in `finally:` so `Ctrl+Z` reverts in 1 step!).
   - Preserves zero module-scope `import misora` across `ui/**`!

---

## 4. Hard Invariants
- Preserve Rule 22 (`core.*` imports load neither `tkinter` nor `UnityPy`).
- Preserve zero module-scope `import misora` across all `ui/**` modules.
- Preserve `ChromeMixin` 16/16 lock (do NOT add methods/TkVars to `ui/mixins/chrome.py`) and all existing `test_architecture_guard.py` locks.
- Preserve `core/story_worker.py` 100% pure stdlib (untouched in this track).
- Never mutate `C:\[Gacha]\PriconneRe-TL` or real game folders during automated tests; all write operations use atomic temp staging, verified `.bak` rollback, receipt retirement, and `Ledger` invalidation.
- Never delete or modify original game boxes when reverting PA-04 continuation boxes — strictly fail-closed on SHA-256 `misora_artificial_boxes.json` registry match.

---

## 5. Verification Plan (Phase 2 — Chores Agent)
1. **Real-Program Smoke First:**
   - Disposable scratch copy of a real ADV `.unity3d` bundle: apply `wrap=ON` + `auto_insert_box=True` -> verify `check_compiled_bundle_health()` (`CH-01`) passes with 0 false errors -> run `check_integrity()` and confirm `HEALTH_ISSUE` detects wrapped slots + PA-04 splits -> run `revert_autowrap()` (both single & batch) -> verify `.bak` created, PA-04 boxes merged back, linebreaks restored to CDN parity, `check_integrity()` returns `OK`, and UnityPy reopen passes!
   - Launch `story.bat check-integrity --help` and verify new flags (`--revert-wrap`, `--keep-boxes`, `--repair-all`) and Option 7 menu rendering with zero `cp1252` issues.
2. **Lean Headless Regression Coverage (Existing Tiered Suites Only):**
   - `tests/test_v162_integrity_and_translation_inspection.py`: `HEALTH_ISSUE` detection (wrapped breaks, >3L overflow, PA-04 continuation, illegal `<br>`/`/n`, stripped breaks), single & batch `revert_autowrap()` with `.bak` rollback + PA-04 merge + ledger invalidation + no-op safety.
   - `tests/test_story_workflow_headless_contract.py`: `CH-01` regression proving `story_apply.rebuild(..., auto_insert_box=True)` + `story_qc.check_compiled_bundle_health()` succeeds when >= 2 PA-04 continuation boxes shift subsequent record indices (and still catches an empty continuation box or genuine stripped break!).
   - `tests/test_story_cli_resilience_and_ui.py`: `unwrap_text()` NGUI/ruby/placeholder/CJK+Latin spacing + `merge_artificial_continuation_boxes()` fail-closed guard + CLI `--revert-wrap` flag validation.
3. **Full Tiered CI & Delivery:**
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 1 -v`
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v`
   - Regenerate & verify `docs/architecture/MISORA_SYMBOL_INDEX.md --check` (`CHECK PASS`), `git diff --check`, `0` new `.pyc`.
