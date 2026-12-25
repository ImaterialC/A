# Implementation Plan (Lead Version) — `v1.5.1`: Post-`v1.5.0` Audit Hardening Wave A (Core Data Integrity, Atomicity & Security)

- **Author:** Lead Web AI (Gemini) — **for Senior Smart Agent local codebase audit, critique, tempering, and expansion**
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.0` (`main@bc064248a3daf9fddd31206830be6dfd473ef36f`, `ai-slices@a66f02c62db51d28d914803d46cb7a230b184591`)
- **Target Version (`DEC-31`, Owner Directive 2026-12-26):** **`1.5.1`** (compact 3-segment `+1` per code merge; docs-only / N-4 index commits do not increment `__version__`).
- **CI Governance:** Keep Hosted CI pinned at exactly **43 suites** (place all new pure-Python headless tests inside existing registered CI suites). Preserve `DEC-04` (`assets/icons/**` untouched), Rule 22 (`import core` loads neither `tkinter` nor `UnityPy`), and all `test_mod_*` mixin AST locks.
- **Evidence Pointers:**
  - Dual-AI Consolidated Synthesis: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_V150_Dual_AI_Consolidated_Synthesis.md` (`aaad138f`)
  - Real Windows `UnityPy` Verification (`AUD-12` confirmed: `5012006.unity3d` has 60 literal `\n`, 0 real LF, 0 CR): `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Real_UnityPy_Windows_Verification.md` (`56688eeb`)

---

## 1. Goal & Release Boundary

Harden every confirmed core data-integrity, atomicity, and security finding from the `v1.5.0` Dual-AI Audit + Windows `UnityPy` verification in one cohesive **`v1.5.1`** release (`13` audit IDs: `AUD-01`, `AUD-02`, `AUD-06`, `AUD-08`, `AUD-09`, `AUD-10`, `AUD-11`, `AUD-12`, `AUD-15`, `AUD-16`, `AUD-17`, `AUD-18`, `AUD-19`), and codify the owner's compact 3-segment `+1`-per-merge versioning rule as **`DEC-31`**.

**Explicitly Out of Scope for `v1.5.1` (Deferred to `v1.5.2` & `v1.5.3+`):**
- GUI selection/anchor remap, Opened Files `<Enter>`, Setup Wizard nested grab, custom-theme WCAG floor, and search regex ReDoS (`AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`) -> **`v1.5.2` (Wave B)**.
- Story CLI pending-receipt recovery, held-slot in-place retry, and Auto Story features (`AUD-05`, `AUD-20`, `AUD-22`) -> **`v1.5.3+` (Misora Auto Story)**.

---

## 2. File-by-File Implementation Design

### 2.1 Version Authority & Governance (`__init__.py`, `docs/project/DECISIONS.md`)

1. **`__init__.py`:** Bump `__version__ = "1.5.0"` -> `__version__ = "1.5.1"`. *(All 5 CI contract tests already use dynamic regex + `core.mtl_engine.APP_VERSION` parity from `95b6e5ca`, so zero hardcoded version-pin churn.)*
2. **`docs/project/DECISIONS.md`:**
   - Amend `DEC-30` note / add **`DEC-31` (`ACTIVE`, 2026-12-26):** Compact 3-segment **`+1` patch increment per code merge** (`1.5.0 -> 1.5.1 -> 1.5.2 -> 1.5.3 ...`) so each merged build shows a short, distinct build version in the window title bar; docs-only and N-4 symbol-index regeneration commits never increment `__version__`.

---

### 2.2 Story AST & Binary Integrity (`core/story_ast.py`)

Covers **`AUD-11` (P1)**, **`AUD-12` (P1)**, and **`AUD-19` (P2 Base64)**.

1. **`AUD-12` — Preserve Literal `\n` Break Convention in `StoryDocument`:**
   - **Verified on real CDN `5012006.unity3d` (`56688eeb`):** 60 literal `\n` (`r"\n"`), 0 real LF, 0 CR. Yet `BREAK_RE` only counts physical control chars, so `self.break_char` defaults to real LF `"\n"` and any `inject_box()` or `story_apply` word wrap silently rewrites literal `\n` to real LF!
   - **Design:**
     - Keep `BREAK_RE` intact for physical breaks, AND in `_rebuild_boxes()` count literal backslash-n sequences (`r"\n"`, respecting odd-backslash parity so escaped `\\n` isn't miscounted — or simple unescaped `\n` matcher `r"(?<!\\)(?:\\\\)*\\n"`) into the same break-style `counter` (keyed as the 2-char string `r"\n"`).
     - `self.break_char = counter.most_common(1)[0][0] if counter else "\n"` now resolves to `r"\n"` for real Priconne ADV scripts like `5012006.unity3d`, while physical-LF/CRLF/VT scripts continue resolving to `"\n"` / `"\r\n"` / `"\v"`!
     - Verify `xuat_to_game(text, break_char)` and `game_to_xuat(raw)` round-trip cleanly when `break_char == r"\n"`:
       - `game_to_xuat("line1\\nline2")` -> `"line1\nline2"`
       - `xuat_to_game("line1\nline2", r"\n")` -> `"line1\\nline2"` (byte-identical on no-op edit AND preserves literal `\n` on new edits/wraps!).
     - Verify `core/story_apply.py:inject` (`wrap(value).replace("\n", doc.break_char)`) automatically inherits `doc.break_char == r"\n"` with zero extra hack!
   - **Caution for Smart Agent to verify:** Check `tests/test_p3_s03_binary_v2.py`, `tests/test_stab_w1_04_v2_empty_and_inject_contract.py`, `tests/test_v15_s06_tools_word_wrap.py`, and `tests/test_story_workflow_headless_contract.py` for any fixture assuming `break_char == "\n"` on a literal-`\n` input!

2. **`AUD-11` — Preceding Same-Speaker Breaker Guard & UID Return in `insert_box()` / `clone_boxes()`:**
   - **Problem:** `insert_box(insert_idx, ...)` only appends a trailing breaker and returns `self.boxes[clamped_idx]`. Inserting/cloning after a same-speaker box with no intervening breaker merges their text (`'aaa'` -> `'aaaaaa'`) and returns the wrong box.
   - **Design:**
     - Mirror `replace_box()`'s `QW-B01` preceding-neighbor check: before inserting `new_records` at `rec_pos`, scan backward across active records (skipping `removed_records`, stopping at any `DEFAULT_BREAKER_IDS`) for the nearest preceding active text record. If it matches `(new_kind, new_speaker)` with no intervening breaker, prepend an empty `Record(cmd_id=10, cmd_name="touch", args=[])` ahead of `new_records`.
     - After `self._rebuild_boxes()`, locate and return the newly inserted box by matching `new_records[0].uid` across `self.boxes` (exact pattern used by `core/continuation_box.py:insert_continuation_box()`), failing closed with `RuntimeError` if not found instead of returning a wrong clamped box.

3. **`AUD-19a` — Strict Base64 Validation in `decode_arg()`:**
   - **Problem:** `decode_arg(raw)` falls back from `base64.b64decode(inv, validate=True)` to permissive `base64.b64decode(inv)`, silently dropping invalid non-Base64 bytes like `!` and mutating binary length on round-trip.
   - **Design:**
     - Allow valid Base64 with ASCII whitespace stripped (`re.sub(rb"[\r\n\t ]+", b"", inv)`), then call `base64.b64decode(cleaned, validate=True)`.
     - On `binascii.Error` / `ValueError`, raise `ValueError("Invalid Base64 in ADV argument payload")` fail-closed instead of silently discarding bytes (verify against all existing tests and real `5012006.unity3d` first!).

---

### 2.3 CSIF Codec (`core/script_codec.py`)

Covers **`AUD-01` (P1)** (+ lightweight `AUD-23` sparse/seg_texts hardening if clean).

1. **`AUD-01` — Indented `@@` Body-Line Escape Symmetry:**
   - **Problem:** `CSIF_BODY_ESCAPE_RE = re.compile(r"^\\*@@")` misses leading spaces/tabs, whereas `_parse_csif()` does `header_line = line.lstrip(" \t")` before header recognition -> `"  @@Injected"` splits into a fake dialogue/metadata block on round-trip.
   - **Design:**
     - Update `CSIF_BODY_ESCAPE_RE = re.compile(r"^([ \t]*)(\\*@@)")` and in `serialize()` escape matching body lines as `f"{m.group(1)}\\{m.group(2)}{bl[m.end():]}"` (inserting one `\` right after leading horizontal whitespace, preserving indentation verbatim!).
     - Update `CSIF_BODY_UNESCAPE_RE = re.compile(r"^([ \t]*)\\(\\*@@)")` and in `_parse_csif()` check `CSIF_BODY_UNESCAPE_RE` **before** `header_line.startswith(HEADER_PREFIX)`: strip exactly one `\` after leading whitespace and append as ordinary body text!
     - Legitimate unescaped indented directives (`"  @@Speaker"`, `"  @@!title"`) still parse as headers because they do NOT have a leading `\`, while serialized indented body lines (`"  \@@Injected"`) round-trip losslessly to `"  @@Injected"` (and `"  \@@foo"` serializes to `"  \\@@foo"` and unescapes back to `"  \@@foo"`!).

---

### 2.4 Bundle I/O & Subtitle Undo (`core/bundle_io.py`, `core/subtitle_session.py`)

Covers **`AUD-19` (P2)**.

1. **`AUD-19b` — In-Memory Rollback on `save_bundle_story()` Verification Failure (`core/bundle_io.py`):**
   - Before mutating `d.m_Script` / `d.script` and calling `d.save()`, capture original raw script bytes/string (`orig_script = ...`).
   - If temp write, reopen verification, or `os.replace` raises, restore `d` back to `orig_script` and call `d.save()` inside `except:` (mirroring `core/monobehaviour_io.py:_rollback_target`) so the caller's live `env` never diverges silently from disk.
2. **`AUD-19c` — TextAsset Disambiguation & Non-Swallowed Read Errors (`core/bundle_io.py`):**
   - In `load_bundle_story_with_fingerprint()`, collect all candidate `TextAsset` objects matching `storydata*` (priority 1) or `*story*` (priority 2) instead of silent last-match-wins overwrite; record `obj.read()` failures rather than swallowing them silently, raising `BundleIOError` if a readable target cannot be selected unambiguously (matching `core/story_bundle.py`'s strictness while checking no existing multi-asset test breaks).
3. **`AUD-19d` — Negative-Timing Subtitle Undo (`core/subtitle_session.py`):**
   - In `SubtitleSession.replay()` for `SubtitleEditDelta`, restore `(old_start_time, old_end_time)` via canonical float32 assignment (or internal restore helper on `SubtitleDocument` that enforces finiteness + `canonical_f32` without rejecting pre-existing negative CDN timings), so undoing a text-only edit on a negative-timing CDN cue never raises `ValueError`.

---

### 2.5 Destination Inject Reparse TOCTOU & Path Parity (`core/inject_workflow.py`, `misora.py`)

Covers **`AUD-08` (P1)** (+ `S3-07` / `F-12` parity).

1. **`core/inject_workflow.py:validate_inject_destination_dir()`:**
   - Reuse `core/story_files.py` reserved Windows device-name check (`CON`, `NUL`, `AUX`, `PRN`, `COM1-9`, `LPT1-9`) and trailing-dot/trailing-space segment rejection for full parity with `normalize_cli_absolute_path()`.
2. **`misora.py:_inject_document_entry()` (Branch B — Separate Destination):**
   - Keep early validation before `XU003` guard (fail fast on bad input).
   - **After** `_guard_save_story_xu003()` passes and **after** `dest_path.parent.mkdir(parents=True, exist_ok=True)`:
     - Immediately re-validate `assert_no_reparse_in_path(dest_path.parent, must_exist=True)` AND `assert_no_reparse_in_path(dest_path, must_exist=False)` (closing the post-validation symlink-swap window reproduced in GPT Seg1 F-01!).
     - Check `dest_path.parent.resolve(strict=True)` matches the non-reparse expected path before creating `.bak` or invoking `_save_bundle_for_doc()`.

---

### 2.6 Transactional Auto Word Wrap, `_apply_delta()` Atomicity & Undo Batch Isolation (`misora.py`, `core/undo_journal.py`)

Covers **`AUD-09` (P1)**, **`AUD-10` (P1)**, and **`AUD-06` (P2)**.

1. **`AUD-09` — Unconditional Transactionality in `MisoraApp.apply_auto_word_wrap()` (`misora.py`):**
   - Capture pre-operation rollback snapshot (`old_records = copy.deepcopy(doc.records)`, `old_removed = set(doc.removed_records)`, `old_modified_uids = set(self._modified_box_uids)`, `old_selected = set(self._selected_boxes)`) for **BOTH** `effective_auto_insert=True` AND `effective_auto_insert=False` (for `StoryDocument` / structural docs; for `LipSyncOthersDocument`, snapshot editable box texts).
   - On any exception inside the wrap loop, restore the snapshot cleanly (`doc.records`, `doc.removed_records`, `doc._rebuild_boxes()`, `_modified_box_uids`, `_selected_boxes`) before surfacing toast/status and returning zeroed stats — guaranteeing zero unjournaled partial edits!

2. **`AUD-10` — Per-Delta Atomicity in `MisoraApp._apply_delta()` (`misora.py`):**
   - Inside `BoxStructuralDelta` branch: before applying multi-insert/delete operations, snapshot `(copy.deepcopy(doc.records), set(doc.removed_records), doc_meta_backup)` (plus `current_box_idx`, `is_box0_active`, `_locked_box_uids`, `_modified_box_uids`, `_original_jp_by_uid`). On any exception, restore the snapshot + `_rebuild_boxes()` cleanly before returning `False`!
   - Inside `DocumentRecordsDelta` branch: wrap the `doc.records = ...; doc.removed_records = ...; doc._rebuild_boxes()` block in `try ... except:` restoring `(prev_records, prev_removed)` + `_rebuild_boxes()` on failure before returning `False`!
   - In `on_undo()` / `on_redo()`: if `_apply_delta()` raises or returns `False` on a delta, rollback of earlier `applied_deltas` is now genuinely complete because the failed delta left zero residual partial mutation.

3. **`AUD-06` — `MasterUndoJournal` Batch Ownership & Exception Discard (`core/undo_journal.py`):**
   - In `record(delta)`: when inside an active batch (`self._batch is not None`), if the batch has an owner `_batch_file` (normalized) and `delta.file_path` is non-empty and differs from `_batch_file` (and `not isinstance(delta, BulkFileDelta)`), raise `ValueError("Cannot mix different file paths inside a single-file undo batch")`! If `_batch_file` was `None`, bind it on the first non-empty `delta.file_path`.
   - In `batch()` context manager (`@contextmanager`):
     ```python
     self.begin_batch(label, file_path=file_path)
     try:
         yield
     except BaseException:
         self.discard_batch()  # drops partial deltas if outermost depth unwinds with error
         raise
     else:
         self.end_batch()
     ```
     *(Smart Agent to verify nested `batch()` depth semantics and audit all `with self.undo_journal.batch(...):` callers in `misora.py` so zero legitimate partial-commit callers exist.)*

---

### 2.7 MTL Engine, TagMasker & Redirect Security (`core/mtl_engine.py`, `core/ngui_tags.py`)

Covers **`AUD-02` (P1)** and **`AUD-17` (P2)**.

1. **`AUD-02` — Universal `TagMasker` Collision Protection (All Engines):**
   - **Problem:** `_MARKER_COLLISION_RE` only runs for `"ATLAS V14 (32-bit Bridge)"`; literal `__M_0__` in user text gets overwritten by `[b]` on Google/DeepL/LLM/Sugoi/Custom HTTP.
   - **Design:**
     - **Option 1 (Cleanest — Non-Colliding Dynamic Prefix in `TagMasker`, Recommended):** Keep default marker prefix `"__M_"` when the input text does **not** match `_MARKER_COLLISION_RE` (preserving 100% compatibility with existing tests and ATLAS `expected_markers`), and whenever `_MARKER_COLLISION_RE.search(text)` is truthy:
       - Either pick a guaranteed-absent sentinel namespace (e.g., `"__M{nonce}_"` verified absent from `text`, with `unmask()` matching only that instance's sentinel prefix!) so user text containing literal `__M_0__` translates cleanly **without crashing AND without corruption**;
       - Keep ATLAS's strict fail-closed check if ATLAS's CP932/bridge contract requires rejecting literal markers, OR unify both cleanly (Smart Agent to check `tests/test_pa05b_headless_contract.py` & `atlas_plugin.py`!).
     - Add an explicit test proving `engine.translate("literal __M_0__ plus [b]formatted[/b]", cfg)` preserves literal `__M_0__` untouched across Google, DeepL, LLM, Sugoi, and Custom HTTP!

2. **`AUD-17` — Safe Redirect Handler for LLM & DeepL (`core/mtl_engine.py`):**
   - Add a small `_SafeRedirectHandler(urllib.request.HTTPRedirectHandler)` used by a module-level/per-request opener for DeepL & LLM calls:
     - Rejects any `https -> http` scheme downgrade (`URLError`).
     - Re-validates the redirect target via `_validate_llm_endpoint_url(newurl, api_key)` (for LLM) or enforces `https://` on trusted DeepL host (for DeepL).
     - Strips `Authorization` and `DeepL-Auth-Key` headers whenever `(scheme, host, port)` changes across a redirect!

---

### 2.8 XUAT Sync SHA-256 Freshness, Containment & Empty-Delete TOCTOU (`core/xunity_sync.py`, `core/xuat_cleanup.py`)

Covers **`AUD-16` (P2)** (+ `S3-05` containment parity).

1. **`core/xunity_sync.py`:**
   - Add `sha256: str` to `FileSnapshot` (computed from exact raw bytes at Stage 1 read).
   - In `batch_sync()` Stage 4 pre-write freshness check: compare **both** stat metadata AND live file `sha256` against `snap.sha256` immediately before backup/atomic write; on mismatch, abort file into `freshness_failed_tokens`.
   - In `find_and_update()` (preserving exact `DEC-20` public signature & return contract): capture `sha256` at read time, re-hash right before backup/`write_atomic_encoded`, and skip + record error in `last_scan_errors` if modified concurrently.
   - Replace `root.rglob("*.txt")` in `find_and_update()` and `preview_matches()` with `os.walk(root, followlinks=False)` plus `assert_no_reparse_in_path(path, must_exist=True)` (skipping symlinks/junctions cleanly, matching `core/xuat_index.py`).
2. **`core/xuat_cleanup.py:delete_empty_xuat_files()`:**
   - Before `lp.unlink()`, re-check `lp.is_file()` AND re-verify `is_xuat_file_meaningfully_empty(lp)` (plus optional `expected_sha256` match if passed/cached) — if the file was repopulated since Step 6, skip deletion and record a clear conflict/error instead of destroying new entries!
   - Append `lp` to `deleted` **only** when `lp.is_file()` was `True` and `lp.unlink()` actually succeeded (never reporting already-absent files as deleted).

---

### 2.9 Logger Shutdown Drain, Workspace Validation & Win32 Clipboard Alloc Order (`core/logger.py`, `core/workspace.py`, `core/win_clipboard.py`)

Covers **`AUD-15` (P2)** and **`AUD-18` (P2)**.

1. **`AUD-15` — `MisoraLogger.close()` Drain Semantics (`core/logger.py`):**
   - **Caution:** Preserve the `v1.5.0` Release Cut fix for `test_v15_s01::test_probe_6_logger_close_idempotent_full_queue_and_post_close_log` (which failed earlier when `close()` left an orphaned `None` sentinel in `_file_queue`!).
   - **Design:**
     - Mark `self._closed = True` under lock so no new entries are enqueued after `close()` starts.
     - Keep `_file_writer_loop()` exiting on `entry is None` (sentinel-only — do NOT discard a real dequeued `LogEntry` just because `_stop_event` was set!).
     - In `close()`: enqueue the `None` sentinel (if queue is full, wait briefly or prioritize drain during `flush(timeout=...)`), join the writer thread for the remaining budget, and ONLY if the writer actually timed out while stuck (still alive after deadline), set `_stop_event` and record a diagnostic warning/counter (`dropped_on_close_count`) rather than silently pretending all records were flushed. When the writer finishes cleanly via sentinel, drain any orphaned `None` sentinel only.

2. **`AUD-18a` — Strict Type Validation in `WorkspaceSession.from_dict()` (`core/workspace.py`):**
   - Validate `type(schema_version) is int and schema_version == 1` (reject `bool` `True`!).
   - Validate `isinstance(is_box0_active, bool)` (reject `"false"` string coercion!).
   - Check `isinstance(view_mode, str)` and `isinstance(search_scope, str)` before set membership (raise `WorkspaceError` on non-string/unhashable list/dict values instead of leaking `TypeError`).

3. **`AUD-18b` — Allocate Before `EmptyClipboard()` in `win32_clipboard_set()` (`core/win_clipboard.py`):**
   - Move `GlobalAlloc(GMEM_MOVEABLE, len(raw))`, `GlobalLock`, `ctypes.memmove`, and `GlobalUnlock` **before** `OpenClipboard()` / `EmptyClipboard()`.
   - If allocation or lock fails, free `hmem` (if allocated) and return `False` without ever touching or clearing the user's pre-existing system clipboard!
   - Once prepared, open clipboard, call `EmptyClipboard()`, call `SetClipboardData(CF_UNICODETEXT, hmem)`. Transfer ownership to OS only on `SetClipboardData` success; free `hmem` on any error or after exhausting all retries!

---

## 3. Test Placement Matrix (Keep Hosted CI Pinned at 43 Suites)

All new pure-Python headless tests go inside existing registered CI suites (zero 44th suite churn):

| Registered CI Suite | New Regression Coverage |
|---|---|
| `tests/test_script_codec.py` | `AUD-01`: indented `@@Injected`, `\t@@Speaker`, indented `@@!title`, indented `\@@escaped`, sparse & non-sparse round-trips |
| `tests/test_stab_w1_04_v2_empty_and_inject_contract.py` | `AUD-11` (`insert_box` / `clone_boxes` preceding same-speaker guard + UID return), `AUD-12` (literal `\n`-only doc `break_char == r"\n"` + no-op & real edit parity), `AUD-19a` (malformed Base64 `!` fail-closed) |
| `tests/test_sub01_subtitle_io_and_search.py` | `AUD-19d` (Undo text-only edit on negative-timing CDN cue succeeds cleanly without `ValueError`) |
| `tests/test_bugfix_w1b_replace_undo_save_kernel.py` | `AUD-06` (cross-file batch rejection + exception discard), `AUD-08` (post-`mkdir` reparse TOCTOU rejection + reserved device-name parity), `AUD-09` (Auto Word Wrap failure rollback with `auto_insert_boxes=False`), `AUD-10` (per-delta `_apply_delta` rollback on `BoxStructuralDelta` & `DocumentRecordsDelta`), `AUD-19b/c` (`save_bundle_story` in-memory rollback & TextAsset disambiguation) |
| `tests/test_bugfix_w3b_audit_hardening.py` | `AUD-02` (`TagMasker` literal `__M_0__` preserved across Google/DeepL/LLM/Sugoi/Custom HTTP), `AUD-17` (mock HTTP 302 redirect strips `Authorization` cross-origin & blocks `https -> http`), `AUD-15` (slow-writer `logger.close()` drain without silent drop) |
| `tests/test_stab_w1_06_xuat_mixed_eol_safety.py` | `AUD-16` (`batch_sync` same-size/same-mtime SHA-256 freshness abort, `find_and_update` freshness + symlink skip, `delete_empty_xuat_files` repopulated-file refusal & absent-file reporting) |
| `tests/test_bugfix_w3a_ui_shell_codec.py` | `AUD-18a` (`WorkspaceSession.from_dict` rejects `schema_version=True`, `is_box0_active="false"`, `view_mode=[]` with `WorkspaceError`), `AUD-18b` (`win32_clipboard_set` mock `GlobalAlloc` failure leaves prior clipboard untouched) |

**Live Windows Verification After Wave A Coding:**
- All **43/43** Hosted CI Step D suites + Live Windows Tk regression suites (`test_v15_s01_stability_remediation`, `test_v15_s06_tools_word_wrap`, `test_v15_s11b2_xuat_batch_sync`, `test_v15_s07_xuat_cleanup_archive`, `test_v15_track1_core_bugfixes`, `test_pa04_live_tk`) + scratch real-bundle `UnityPy` round-trip on `5012006.unity3d` confirming literal `\n` preservation on a real multi-line edit!

---

## 4. Open Questions & Critique Prompts for Senior Smart Agent

1. **Split vs Single PR:** Is delivering all 13 items as one `v1.5.1` Wave A PR cleaner, or would splitting into `v1.5.1` (AST/Codec/Bundle/Inject/Undo) + `v1.5.2` (MTL/XUAT/Logger/Workspace/Clipboard) reduce blast radius and match the `+1`-per-merge cadence even better?
2. **`AUD-12` Literal `\n` Impact on Existing Tests:** Inspect all tests referencing `doc.break_char` or `xuat_to_game` on disk to confirm whether any existing fixture breaks when `r"\n"` is detected as `doc.break_char`.
3. **`AUD-02` Sentinel Strategy:** Compare dynamic non-colliding sentinel prefix in `TagMasker` (allows translating dialogue that literally mentions `__M_0__`) vs strict fail-closed rejection across all engines (simpler, matches ATLAS). Which is cleaner and safer with `atlas_plugin.py`?
4. **`AUD-15` Logger Shutdown Contract:** Check `tests/test_v15_s01_stability_remediation.py::test_probe_6_logger_close_idempotent_full_queue_and_post_close_log` and `tests/test_p3_s12_lifecycle_security.py` verbatim so the drain fix passes both slow-writer preservation AND full-queue idempotent close!
5. **`AUD-19a` Strict Base64 vs Real Bundles:** Check if any test or real story bundle uses unpadded or whitespace-containing Base64 in ADV records.
6. **`DEC-31` Governance Locks:** Verify whether any doc-governance test checks `DEC-30` wording or `CHANGELOG.md` / `PROJECT_STATE.md` / `AGENTS.md` size caps.
