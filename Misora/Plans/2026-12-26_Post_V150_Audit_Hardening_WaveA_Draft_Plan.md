# Draft Implementation Plan — Post-`v1.5.0` Audit Hardening Wave A (Core Data Integrity, Atomicity & Security)

- **Status:** Lead Web AI Draft (for Senior Smart Agent local codebase audit, critique, expansion, and finalization)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `v1.5.0` (`main@bc064248a3daf9fddd31206830be6dfd473ef36f`, `ai-slices@a66f02c62db51d28d914803d46cb7a230b184591`)
- **Authoritative Audit Inputs:**
  - Dual-AI Consolidated Synthesis: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_V150_Dual_AI_Consolidated_Synthesis.md` (`aaad138f`)
  - Windows Real-Asset `UnityPy` Verification: `ImaterialC/A` `Misora/Reviews/v150_audit/2026-12-26_Real_UnityPy_Windows_Verification.md` (`56688eeb`)
- **Versioning Policy Notice (Owner Decision Required Before Merge — `+1` per Merge):**
  - Project Lead directed that **every code merge increments `__version__` by +1** (serving as a visible build marker in the window title bar) rather than holding `__version__` flat at `"1.5.0"` under `DEC-30`.
  - **Target Version for Wave A Merge (Owner to lock before coding):**
    - **Option A (4-segment stabilization on `1.5.0`, matching `DEC-16`):** Wave A = **`1.5.0.1`**, Wave B (GUI audit fixes) = **`1.5.0.2`**, leaving `1.5.1` (or `1.6.0`) clean for the next public release / Misora Auto Story. *(All 5 CI contract tests already accept `^\d+\.\d+\.\d+(?:\.\d+)?$`!)*
    - **Option B (Strict 3-segment SemVer `+1` per merge):** Wave A = **`1.5.1`**, Wave B = **`1.5.2`**, Misora Auto Story = **`1.5.3`** (or **`1.6.0`** minor bump for feature release).
  - Include a concise `DEC-30` amendment (or `DEC-31`) in `docs/project/DECISIONS.md` recording the owner's chosen `+1` per-merge rule.
- **CI Policy:** Keep Hosted CI pinned at **43 suites** (add all new headless regressions inside existing registered suites).

---

## 1. Scope — Wave A: Core Data Integrity, Atomicity & Security (`AUD-01`, `AUD-02`, `AUD-06`, `AUD-08..12`, `AUD-15..19`)

*(Note: GUI selection/focus/modal/WCAG items `AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21` are scoped to Wave B; Story CLI crash-receipt / held-slot retry `AUD-05`, `AUD-20`, `AUD-22` are scoped to the Misora Auto Story track.)*

### 1.1 Confirmed P1 Core Data-Safety Fixes

1. **`AUD-01` — CSIF Indented `@@` Header Leak (`core/script_codec.py` — Convergent GPT + Qwen):**
   - **Problem:** `CSIF_BODY_ESCAPE_RE` (`^\\*@@`) only escapes column-0 `@@`, whereas parser applies `lstrip(" \t")` before matching `@@`/`@@!`. Any body line like `"  @@Injected"` splits into a fake dialogue/metadata block on round-trip.
   - **Fix Direction:** Escape header-like body lines after optional leading horizontal whitespace (`^[ \t]*\\*@@`), preserving leading whitespace, and unescape exactly one leading backslash after optional leading horizontal whitespace during parse while still accepting legitimate unescaped indented CSIF directives.

2. **`AUD-02` — `TagMasker` `__M_n__` Namespace Collision Across All MTL Engines (`core/mtl_engine.py`, `core/ngui_tags.py` — Convergent GPT + Qwen):**
   - **Problem:** `_MARKER_COLLISION_RE` guard currently runs ONLY when `engine_name == "ATLAS V14 (32-bit Bridge)"`. On Google, DeepL, LLM, Sugoi, and Custom Offline HTTP, literal `__M_0__` in dialogue gets silently replaced by `[b]` during `TagMasker.unmask()`.
   - **Fix Direction:** Enforce marker collision safety for ALL engines whenever `protect_tags=True` (either generate per-call collision-free sentinels / nonce or reject/escape pre-existing marker-shaped text before masking, and verify exact marker multiplicity before unmasking so literal input tokens are never overwritten).

3. **`AUD-08` — Destination Inject Reparse-Point TOCTOU (`misora.py:_inject_document_entry`, `core/inject_workflow.py` — GPT Seg1):**
   - **Problem:** `validate_inject_destination_dir()` runs before `_guard_save_story_xu003()` and before `dest_path.parent.mkdir(...)` with `must_exist=False`, leaving a window where a symlink/junction introduced after validation is followed on `mkdir`/write.
   - **Fix Direction:** Create/ensure destination directory before final validation, re-validate `dest_path.parent` (`must_exist=True`) and `dest_path` (no symlink/reparse) immediately before backup/write, and use `core/story_files.py` reserved-name / trailing-dot-space parity (`validate_inject_destination_dir`).

4. **`AUD-09` — Auto Word Wrap Unjournaled Partial Mutation When `auto_insert_boxes=False` (`misora.py:apply_auto_word_wrap` — GPT Seg2):**
   - **Problem:** Pre-operation `old_records`/`old_removed` rollback snapshot is captured only when `effective_auto_insert=True`; a mid-loop exception with `auto_insert_boxes=False` leaves earlier boxes mutated with `undo_depth == 0` and `wrapped == 0`.
   - **Fix Direction:** Make `apply_auto_word_wrap()` unconditionally transactional across both modes (stage all computed box edits before mutating, or snapshot/restore `records`, `removed_records`, modified/selected UIDs on any exception before committing stats and undo batch).

5. **`AUD-10` — Per-Delta Atomicity in `_apply_delta()` (`misora.py:_apply_delta`, `on_undo`, `on_redo` — GPT Seg2):**
   - **Problem:** Multi-insert `BoxStructuralDelta` and `DocumentRecordsDelta` (if `_rebuild_boxes()` raises) mutate `current_doc` before raising, and the outer undo/redo loop omits the throwing delta from `applied_deltas` while reporting `"batch was rolled back"`.
   - **Fix Direction:** Snapshot local AST/provenance/selection state inside `BoxStructuralDelta` and `DocumentRecordsDelta` branches of `_apply_delta()` and restore cleanly on any exception before returning `False` / re-raising.

6. **`AUD-11` — `StoryDocument.insert_box()` / `clone_boxes()` Preceding Same-Speaker Merge & Wrong Return Identity (`core/story_ast.py` — Qwen Seg1):**
   - **Problem:** `insert_box()` only inserts a trailing breaker and returns a clamped ordinal index; inserting/cloning a box immediately after a same-speaker box with no intervening breaker merges their text (`'aaa'` -> `'aaaaaa'`) and returns the next box instead of the inserted box.
   - **Fix Direction:** Mirror `replace_box()`'s QW-B01 preceding-neighbor guard in `insert_box()` (insert a leading empty `touch#10` when preceding active text shares `(kind, speaker)` with no breaker between them) and return the newly inserted box located via `new_records[0].uid`.

7. **`AUD-12` — Real ADV Literal `\n` Break Convention Preservation (`core/story_ast.py`, `core/story_apply.py` — Qwen Seg1/5 + CONFIRMED on Real `5012006.unity3d`):**
   - **Live Windows Confirmation (`56688eeb`):** Real CDN bundle `5012006.unity3d` (68 boxes, 1,103 records) contains **60 literal `\n` sequences, 0 real LF, 0 CR**, yet `BREAK_RE` only counts real control characters so `doc.break_char` defaults to real LF `"\n"`.
   - **Fix Direction:** Count literal `\n` (`r"\n"`) alongside `BREAK_RE` in `_rebuild_boxes()` when determining `doc.break_char` (or preserve per-segment break style cleanly on edit while keeping existing real-LF bundles returning `"\n"`). Verify zero regression on existing tests (`test_p3_s03`, `test_stab_w1_04`, `test_story_workflow_headless_contract`, `test_v15_s06`) and verify a real multi-line box edit on `5012006.unity3d` preserves literal `\n`!

---

### 1.2 Confirmed P2 Core Reliability, Security & Data-Safety Fixes

8. **`AUD-06` — `MasterUndoJournal` Batch Ownership & Exception Discard (`core/undo_journal.py` — Convergent GPT + Qwen):**
   - Reject cross-file child deltas inside a file-owned batch (non-`BulkFileDelta`) instead of silently attributing File B's edit to File A's stack.
   - Add exception-aware discard in `batch()` context manager (`if exc_type is not None: discard pending batch`) so failed operations never commit half-built undo operations.

9. **`AUD-15` — `MisoraLogger.close()` Drain Semantics (`core/logger.py` — GPT Seg3):**
   - Stop exiting `_file_writer_loop()` on `self._stop_event.is_set()` after dequeuing a real log entry; exit strictly on the `None` sentinel after draining, and surface timeout status cleanly if a slow writer fails to drain within the flush window instead of silently discarding queued entries.

10. **`AUD-16` — XUAT Sync SHA-256 Freshness & Delete-Empty TOCTOU (`core/xunity_sync.py`, `core/xuat_cleanup.py` — GPT + Qwen Seg3):**
    - Upgrade `batch_sync` Stage 4 freshness check from stat-only to SHA-256 digest verification (matching `xuat_cleanup.py`).
    - Add internal pre-write SHA-256 freshness check to `find_and_update()` (keeping `DEC-20` signature unchanged).
    - Re-verify `is_xuat_file_meaningfully_empty()` (and optional expected SHA-256) immediately before unlink in `delete_empty_xuat_files()`, and only append to `deleted` when unlink actually occurred.
    - Replace `rglob` in `find_and_update()` / `preview_matches()` with symlink-safe `os.walk(followlinks=False)` + reparse check matching `xuat_index.py`.

11. **`AUD-17` — `urllib` Redirect Credential Leak Guard (`core/mtl_engine.py` — Qwen Seg3):**
    - Replace bare `urllib.request.urlopen()` on DeepL/LLM with a dedicated `urllib.request.build_opener(...)` redirect handler that refuses `https -> http` downgrades, re-runs endpoint validation on redirects, and strips `Authorization` / `DeepL-Auth-Key` headers on any cross-origin redirect.

12. **`AUD-18` — `.misora` Workspace Type Validation & Win32 Clipboard Alloc Order (`core/workspace.py`, `core/win_clipboard.py` — GPT Seg2):**
    - In `WorkspaceSession.from_dict()`: require `type(schema_version) is int` (reject `bool`), require `isinstance(is_box0_active, bool)`, check `isinstance(view_mode, str)` / `isinstance(search_scope, str)` before set membership (raise `WorkspaceError` on malformed non-scalar types).
    - In `win32_clipboard_set()`: allocate, lock, populate, and unlock `HGLOBAL` **before** calling `OpenClipboard` / `EmptyClipboard`, freeing `hmem` on any failure before `SetClipboardData` succeeds so pre-existing clipboard contents are never destroyed on allocation failure.

13. **`AUD-19` — Bundle I/O Rollback, Subtitle Negative-Timing Undo & Strict Base64 (`core/bundle_io.py`, `core/subtitle_session.py`, `core/story_ast.py` — Qwen + GPT Seg1):**
    - `save_bundle_story()`: restore original in-memory `TextAsset` bytes on verification failure (matching `monobehaviour_io._rollback_target`).
    - `SubtitleSession.replay()`: restore historical `(old_start_time, old_end_time)` on `SubtitleEditDelta` without triggering `set_row_timing()`'s negative-value rejection (so Undo of text-only edits on negative-timing CDN cues never raises `ValueError`).
    - `core/story_ast.py:decode_arg()`: fail closed (or preserve raw opaque bytes) on invalid non-whitespace Base64 characters instead of silently discarding bytes via permissive fallback.
    - `load_bundle_story_with_fingerprint()`: prefer exact `storydata*` match, fail closed on genuinely ambiguous multi-TextAsset bundles, and surface `obj.read()` exceptions instead of swallowing them as `NoTextAssetBundleError`.

---

## 2. Open Audit Points for Senior Smart Agent to Critique & Finalize

1. **`AUD-12` Backward-Compatibility Check:** Inspect `core/story_ast.py` (`xuat_to_game`, `game_to_xuat`, `_rebuild_boxes`, `inject_box`) and `tests/test_p3_s03_binary_v2.py` / `tests/test_stab_w1_04_*` / `tests/test_story_workflow_headless_contract.py` to confirm how counting literal `\n` vs real LF interacts with existing tests and `story_apply.py` word-wrap!
2. **`AUD-19` Base64 Strictness vs Real CDN Bundles:** Verify whether any real Priconne CDN story bundle or existing test relies on non-strict Base64 padding/whitespace in `decode_arg()` before tightening strict mode (keep valid ASCII whitespace tolerance if needed while rejecting arbitrary non-Base64 bytes like `!`).
3. **`AUD-06` `MasterUndoJournal.batch()` Exception Behavior:** Audit every caller of `with self.undo_journal.batch(...):` in `misora.py` to confirm discarding partial deltas on unhandled exception does not break any test expecting partial commit.
4. **`AUD-15` Logger Teardown Test Compatibility:** Check `tests/test_v15_s01_stability_remediation.py::test_probe_6_logger_close_idempotent_full_queue_and_post_close_log` (which was just touched in the `v1.5.0` Release Cut!) so fixing slow-writer log loss does NOT reintroduce the full-queue shutdown hang or orphaned sentinel race!
5. **Single PR vs Split Recommendation:** Evaluate whether all 13 Wave A items fit cleanly in one focused PR (`Wave A`) or should split cleanly into `A1` (`story_ast` / `script_codec` / `bundle_io` / `subtitle_session` / `inject_workflow` / `undo_journal` / `workspace` / `win_clipboard`) and `A2` (`mtl_engine` / `xunity_sync` / `xuat_cleanup` / `logger`).
