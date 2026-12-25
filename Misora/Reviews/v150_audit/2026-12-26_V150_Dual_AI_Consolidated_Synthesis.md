# Misora Editor `v1.5.0` — Consolidated Dual-AI Cross-Audit Synthesis & Remediation Triage (`GPT` vs `Qwen`)

- **Date:** 2026-12-26
- **Lead Synthesis Authority:** Gemini (Lead Project AI)
- **Audited Baseline:** `ImaterialC/Misora-Editor` `v1.5.0` (`main@bc064248a3daf9fddd31206830be6dfd473ef36f`, `ai-slices@a66f02c62db51d28d914803d46cb7a230b184591`)
- **Audit Charter:** `ImaterialC/A` `Misora/Plans/2026-12-26_V150_Dual_AI_Audit_Charter.md` (`4cf756c8`)
- **Input Reports Synthesized (10 Independent Audits — 5 Paired Segments):**
  - **Seg 1:** GPT (`1ea34215`) · Qwen (`7928ad98`)
  - **Seg 2:** GPT (`60b8147b`) · Qwen (`7928ad98`)
  - **Seg 3:** GPT (`f490de2a`) · Qwen (`7928ad98`)
  - **Seg 4:** GPT (`7394dade`) · Qwen (archived in this commit)
  - **Seg 5:** GPT (`0e907a07`) · Qwen (archived in this commit)

---

## 1. Audit Quality & Environment Gap Disclosure

Both auditors demonstrated strong discipline and zero hallucination:
- **Zero P0 catastrophes** were reproduced anywhere in `v1.5.0`.
- **PA-04 Continuation Box & Artificial-Box Delete passed clean on BOTH auditors** (GPT: 738 randomized property trials + 81 headless tests; Qwen: targeted B1–B7 & registry R–R6 stress — zero original-box deletion, byte-exact nested unwind, `DEF-01` `" "` parity confirmed).
- **Multi-Tier Auto-Resize Ruler (`54/59/66/74/75+` + 4L/5L coupling) & Word-Wrap losslessness passed clean on BOTH auditors** (Qwen: 8,000 adversarial fuzz trials = 0 visible-content failures; GPT: exact tier/tolerance/NGUI carry-over verification).
- **Dark Chrome & Scrollbar Migration passed clean on BOTH auditors** (0 raw `tk.Scrollbar` in app code, 40+ `ttk.Scrollbar` sites, safe DWM HWND PID + `wm_overrideredirect()` guards).
- **Critical Unexecuted Gap (Shared Across Both Linux Web Sandboxes):**
  1. Neither ChatGPT nor Qwen had `UnityPy` installed (no PyPI egress), so **none of the 4 real `.unity3d` samples** (`storydata_5012006.unity3d`, `storydata_movie_501200601.unity3d`, `lipsyncothers_lipsync_gacha_1810.unity3d`, `lipsyncothers_lipsync_love_1810.unity3d`) were parsed or saved via `UnityPy`!
  2. The uploaded zip contained `master_cdb_derived.db` (valid SQLite, 467 `unit_data` rows) and `masterdata_master_0003.cdb`, but did **not** contain a separate production Glossary v4 data directory or file named `master.db`, and Qwen's sandbox had no uploads at all (Qwen cloned `bc064248` from GitHub directly).
  3. **Action Required:** Run one fast local **Windows Python 3.12 (`py -3.12 -B`) Chores Agent** real-bundle & Glossary v4 smoke check on scratch copies of the 4 real `.unity3d` files + real `master.db` + real Glossary v4 to close this final verification axis (especially verifying `AUD-12` newline convention on real `storydata_5012006.unity3d`!).

---

## 2. Tier 1 — High-Confidence CONVERGENT Bugs (Independently Caught by BOTH GPT & Qwen)

Every item in Tier 1 was discovered independently by both auditors. **Zero doubt — all 7 are real defects.**

| Audit ID | Sev | Caught By | Evidence | Affected Files / Symbols | Summary & Fix Direction |
|---|---|---|---|---|---|
| **`AUD-01`** | **P1** | GPT Seg2 S2-01 + Qwen Seg2 S2-01 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `core/script_codec.py:34-35, 215-220, 278-284, 435-446` | **CSIF indented `@@` header injection:** Serializer escapes only column-0 `^\\*@@`, while parser does `lstrip(" \t")` before matching `@@`/`@@!`. Body line `"  @@Injected"` splits dialogue into a fake block on round-trip. **Fix:** Escape leading-whitespace `@@` lines (`^[ \t]*\\*@@`) preserving whitespace, and unescape symmetrically on parse. |
| **`AUD-02`** | **P1** | GPT Seg3 S3-01 + Qwen Seg3 S3-01 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `core/mtl_engine.py:45, 302-310, 336-338`; `core/ngui_tags.py:136-160` | **`TagMasker` `__M_n__` collision guard is ATLAS-only:** Literal `__M_0__` in dialogue gets silently replaced by `[b]` on Google/DeepL/LLM/Sugoi/Custom HTTP when `protect_tags=True`. **Fix:** Enforce collision pre-check (or per-request non-colliding sentinel + multiplicity check) across ALL engines whenever `protect_tags=True`. |
| **`AUD-03`** | **P1** | Qwen Seg4 S4-01 + GPT Seg4 S4-02 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `misora.py`: `on_box_cut` (L7851), `on_box_new` (L7268), `on_box_paste` insert (L8137), `_apply_delta(BoxStructuralDelta)` (L13501) | **Stale `_selected_boxes` & `_as_selection_anchor` after structural edits:** Cut/Insert/New/`BoxStructuralDelta` undo fail to remap `_selected_boxes` by UID and reset `_as_selection_anchor`/`_as_shift_range`, causing subsequent Copy/Cut/Replace/Shift+Arrow to target **wrong boxes**. **Fix:** Lift/remap selection by UID + `_reset_as_selection_anchor()` atomically across all 4 paths (matching `DocumentRecordsDelta` / `on_delete_artificial_box`). |
| **`AUD-04`** | **P2** | GPT Seg4 S4-03 + Qwen Seg4 S4-02 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `misora.py:13849-13867` (`_on_opened_files_activate`) | **Opened Files `<Enter>` focuses hidden `txt_continuous` + typo `ent_box0_title`:** In virtualized All Script, `txt_continuous` is unmapped so `<Enter>` strands focus; in Box 0, `ent_box0_title` does not exist (actual widgets: `entry_box0_title` / `txt_box0_summary` / `_as_box0_card.txt_summary`). **Fix:** Resolve visible mapped editor centrally (active card body / Box 0 summary / Subtitle text / `txt_dialogue`). |
| **`AUD-05`** | **P2** | GPT Seg5 S5-01 + Qwen Seg5 F4 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `core/story_apply.py:110-143`; `core/story_workflow.py:745, 1078, 1335` | **Interrupted Story CLI `install()` strands output behind `"pending"` receipt:** Crash between `publish_file_atomic()` and writing `state="installed"` leaves a valid hash-matching bundle that `owned_output()`, `undo()`, and re-`apply` all reject (`ValueError: ownership uncertain`). **Fix:** Add deterministic crash reconciliation (promote if dest name+SHA match pending receipt; clear if absent; stay fail-closed if mismatched) + embed `run`/`sid`/`source_sha`. |
| **`AUD-06`** | **P2** | GPT Seg2 S2-05 + Qwen Seg2 S2-03 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `core/undo_journal.py:215-265` | **Undo batch ownership & partial-commit gap:** `begin_batch(..., file_path='A')` silently accepts `file_path='B'` deltas onto A's stack, and `batch()` commits partial deltas on mid-batch exception instead of discarding. **Fix:** Enforce single-file ownership inside non-`BulkFileDelta` batches and discard partial batch on unhandled exception (unless caller explicitly commits). |
| **`AUD-07`** | **P2** | GPT Seg4 S4-05 + Qwen Seg4 S4-04 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `ui/theme_utils.py`, `ui/mixins/all_script_view.py:1161-1251`, `ui/mixins/bottom_dock.py` | **Custom theme WCAG AA contrast bypass:** `best_contrast_fg(bg_editor, fg_text, "#ffffff")` outputs `3.54:1` on `#888888` (`< 4.5:1`), and card header badge/seg/voice/muted/selection colors bypass `_ensure_wcag_fg`/`_wcag_muted_fg` on custom themes. **Fix:** Route normal editor/card text through `_ensure_wcag_fg(..., "#14141a", "#ffffff", min_ratio=4.5)` and muted labels through `_wcag_muted_fg`. |

---

## 3. Tier 2 — Confirmed Unique High-Impact Findings (Caught by One Auditor)

| Audit ID | Sev | Caught By | Evidence | Location | Summary & Fix Direction |
|---|---|---|---|---|---|
| **`AUD-08`** | **P1** | GPT Seg1 F-01 | `[SANDBOX-REPRODUCED]` | `misora.py:11048-11075`; `core/inject_workflow.py:141-154` | **Destination Inject reparse-point TOCTOU escape:** Validates nonexistent `dest_dir` before `_guard_save_story_xu003()`, then `mkdir()`/writes later without re-validating; symlink introduced in between escapes destination folder. **Fix:** Create/open destination directory first, re-validate post-`mkdir` with `must_exist=True` immediately before backup/write (plus no-follow handle checks where available). |
| **`AUD-09`** | **P1** | GPT Seg2 S2-02 | `[SANDBOX-REPRODUCED]` | `misora.py:17333-17580` (`apply_auto_word_wrap`) | **Unjournaled partial mutation when Auto Word Wrap fails with `auto_insert_boxes=False`:** `old_records`/`old_removed` rollback snapshot is only captured when `effective_auto_insert=True`; failure on box 2 leaves box 1 mutated with `undo_depth=0` and `wrapped=0`. **Fix:** Snapshot/restore `records` & `removed_records` (or stage all outputs before mutating) unconditionally for both modes. |
| **`AUD-10`** | **P1** | GPT Seg2 S2-03 | `[SANDBOX-REPRODUCED]` | `misora.py:12932-13534` (`_apply_delta`, `on_undo`, `on_redo`) | **Failed `_apply_delta` leaves partial AST mutation while Undo reports rollback success:** Multi-insert `BoxStructuralDelta` and `DocumentRecordsDelta` (if `_rebuild_boxes()` raises) mutate document state before raising, and outer loop omits the throwing delta from `applied_deltas`. **Fix:** Make every `_apply_delta` branch locally transactional (snapshot & restore on exception before re-raising/returning `False`). |
| **`AUD-11`** | **P1** | Qwen Seg1 F-02 | `[SANDBOX-REPRODUCED]` | `core/story_ast.py:762-814, 999-1017` (`insert_box`, `clone_boxes`) | **`insert_box` / `clone_boxes` silent merge & wrong return object:** Missing preceding same-speaker breaker guard (unlike `replace_box` QW-B01); cloning box 0 (`Y/'aaa'`) after itself merges into `Y/'aaaaaa'` and returns `Z/'bbb'`. **Fix:** Insert leading `touch#10` when preceding active text matches `(kind, speaker)` with no intervening breaker, and locate returned box by `new_records[0].uid`. |
| **`AUD-12`** | **P1*** | Qwen Seg1 F-01 + Seg5 F1 | `[SANDBOX-REPRODUCED]` (synthetic) / `[HYPOTHESIS]` (real ADV) | `core/story_ast.py:27, 356-400, 685`; `core/story_apply.py` | **`StoryDocument.break_char` cannot detect literal `\n`:** `BREAK_RE` only matches real control chars, so literal-`\n`-only ADV scripts default to real LF `"\n"` and silently change bytes on `inject_box()` / CLI word-wrap. **Verify first** on real `storydata_5012006.unity3d` via Windows `UnityPy` (downgrade to P2/P3 if real Priconne ADV uses real LF natively, or fix by detecting literal `\n` convention). |
| **`AUD-13`** | **P2** | GPT Seg4 S4-01 | `[SANDBOX-REPRODUCED]` | `ui/mixins/all_script_view.py:1568`; `misora.py:6984` | **`Shift+Click` checkbox endpoint diverges from `Shift+Arrow` cursor:** Shift-clicking Box 3 while pointer is Box 1 selects `[0,1,2]`, then `Shift+Down` steps from pointer `0 -> 1` and **shrinks** selection to `[0,1]`. **Fix:** Track independent `_as_shift_cursor` updated on Shift+Click and Shift+Arrow. |
| **`AUD-14`** | **P2** | GPT Seg4 S4-04 | `[SANDBOX-REPRODUCED]` | `ui/dialogs/setup_wizard.py:160, 619`; `ui/dialogs/options_modal.py:1458` | **`FirstRunSetupWizard` drops `OptionsSettingsModal` grab on close:** Closing wizard launched from Options leaves `grab_current() == None`. **Fix:** Save/restore previous grab via `_safe_previous_grab`/`_restore_grab` (matching `InjectDialog`). |
| **`AUD-15`** | **P2** | GPT Seg3 S3-03 | `[SANDBOX-REPRODUCED]` | `core/logger.py:88-146` (`MisoraLogger.close`, `_file_writer_loop`) | **`MisoraLogger.close()` drops queued log records after 1s flush timeout:** `_file_writer_loop` exits on `_stop_event.is_set()` even after dequeuing a real entry, and `close()` drains remaining entries silently. **Fix:** Exit writer loop strictly on `None` sentinel (after draining) and surface timeout explicitly if writer stalls. |
| **`AUD-16`** | **P2** | GPT Seg3 S3-02 + Qwen Seg3 S3-03, S3-04 | `[SANDBOX-REPRODUCED]` (GPT) + `[CODE-VERIFIED]` (Qwen) | `core/xunity_sync.py:502-735, 325-431`; `core/xuat_cleanup.py:1144-1175` | **XUAT sync & empty-delete staleness/TOCTOU:** Upgrade `batch_sync` Stage 4 freshness from stat-only to SHA-256 (matching `xuat_cleanup`); add internal pre-write freshness check to `find_and_update` (`DEC-20` signature preserved); re-verify emptiness + SHA-256 before unlink in `delete_empty_xuat_files` and do not log absent files as deleted. |
| **`AUD-17`** | **P2** | Qwen Seg3 S3-02 | `[CODE-VERIFIED]` | `core/mtl_engine.py:91-122, 396, 439-440` | **`urllib` auto-redirect forwards `Authorization` cross-origin / `https -> http`:** Custom opener needed for LLM/DeepL blocking `https -> http` downgrade, re-validating redirect target, and stripping `Authorization` on cross-origin redirect. |
| **`AUD-18`** | **P2** | GPT Seg2 S2-04, S2-06 | `[SANDBOX-REPRODUCED]` | `core/workspace.py:127-167`; `core/win_clipboard.py:99-117` | **Workspace validation & Win32 clipboard alloc order:** Validate `schema_version` (`int` not `bool`), `is_box0_active` (`bool`), `view_mode`/`search_scope` (`str`) in `WorkspaceSession.from_dict`; move `GlobalAlloc`/`GlobalLock`/`memmove`/`GlobalUnlock` BEFORE `OpenClipboard`/`EmptyClipboard` in `win32_clipboard_set`. |
| **`AUD-19`** | **P2** | Qwen Seg1 F-05/F-06/F-08 + GPT Seg1 F-02 | `[CODE-VERIFIED]` / `[SANDBOX-REPRODUCED]` | `core/bundle_io.py:266-275, 422-491`; `core/subtitle_session.py:101-110`; `core/story_ast.py:93-100` | **Bundle I/O, Subtitle Undo & Strict Base64:** Add in-memory rollback on `save_bundle_story` verify failure; restore negative-timing cues in `SubtitleSession.replay` without triggering `set_row_timing` negative rejection; fail closed on invalid non-whitespace Base64 in `decode_arg()`; fail closed on ambiguous TextAsset selection / non-swallowed read errors. |

---

## 4. Tier 3 — `v1.5.1` Misora Auto Story Enhancements & Remaining P2/P3 Backlog

- **`AUD-20` (`P2` — GPT Seg5 S5-02 `[SANDBOX-REPRODUCED]`):** **Held worker slot in-place retry** (`core/story_worker.py`, `core/story_workflow.py`) — allow retrying only `hold` slots without invalidating already-accepted `t` translations when re-dispatching.
- **`AUD-21` (`P2` — GPT Seg3 S3-04 `[SANDBOX-REPRODUCED]`):** **Regex catastrophic backtracking guard** (`core/search_engine.py:186-204`) — pattern length/complexity guard or deadline-bounded matching so `(a+)+$` cannot pin search worker.
- **`AUD-22` (`P2` — Qwen Seg5 F2/F3 + GPT Seg5 §6):** Add `[color=...]` to `PROTECTED_SPAN_RE` & `ATTR_TAG`; add numeric guard to META extraction in `story_packet.py`; fix `re.split(..., maxsplit=1)` deprecation warning at `core/story_packet.py:107`; surface unresolved speaker/attribution summary in Story dashboard.
- **`AUD-23` (`P2/P3` — Qwen Seg1/2/3/4):**
  - All Script `<Shift-B1-Motion>` text-selection guard (`ui/mixins/all_script_view.py`).
  - `_is_point_in_editor_workspace` explicit `saw_v_paned` ancestry check (`misora.py:16630`).
  - Defense-in-depth `subtitle_session` guards on `on_box_cut` / `on_box_copy` and `_dnd_after_job` cancel in `_cleanup_drag_and_drop`.
  - `core/script_codec.py:apply_to_document` fail-closed sparse UID lookup & `seg_texts` mismatch warning.
  - `core/word_wrap.py:iter_graphemes` regional-indicator flag pair support (`🇯🇵`).
  - `core/subtitle_codec.py` SRT blank-line & prompt-script `#N` edge hardening; `core/monobehaviour_io.py` float32 overflow range check; backup filename collision uniqueness (`%Y%m%d_%H%M%S_%f`).
  - `core/xunity_sync.py` symlink/junction containment parity (`os.walk(followlinks=False)` + reparse check) and `validate_inject_destination_dir` reserved device name parity.

---

## 5. Recommended Execution Roadmap (Post-`v1.5.0` -> `v1.5.1`)

1. **Immediate Step 0 (5 min, Local Windows Chores Agent — 0 Smart Agent quota):**
   - Run a read-only/scratch-copy Windows `UnityPy` verification script on the 4 real `.unity3d` samples (`storydata_5012006.unity3d`, `storydata_movie_501200601.unity3d`, `lipsyncothers_lipsync_gacha_1810.unity3d`, `lipsyncothers_lipsync_love_1810.unity3d`) + real `master.db` + real Glossary v4 to close the Linux sandbox blind spot and verify `AUD-12` (real ADV newline convention) on disk!
2. **Hardening Wave A (`v1.5.0.1` or `v1.5.1` Part 1 — Core Data Integrity & Safety, `AUD-01`, `AUD-02`, `AUD-06`, `AUD-08`, `AUD-09`, `AUD-10`, `AUD-11`, `AUD-12` [if confirmed], `AUD-15..19`):**
   - Fixes every confirmed P1 data/security bug (CSIF indented `@@`, `TagMasker` `__M_n__` collision, Destination Inject TOCTOU, Auto Word Wrap & `_apply_delta` rollback atomicity, `insert_box`/`clone_boxes` merge + return identity, `urllib` redirect auth leak, XUAT SHA-256 freshness, logger flush drain, workspace validation, Win32 clipboard alloc order, bundle rollback & subtitle negative-timing Undo).
3. **Hardening Wave B (`v1.5.1` Part 2 — GUI Selection/Focus/Modal Polish, `AUD-03`, `AUD-04`, `AUD-07`, `AUD-13`, `AUD-14`, `AUD-21`, `AUD-23`):**
   - Fixes All Script structural selection/anchor remap + `Shift+Click -> Shift+Arrow` cursor continuity + `Shift-B1-Motion`, Opened Files `<Enter>` target resolution, Setup Wizard nested grab restoration, custom-theme WCAG 4.5:1 floor, and search regex bounds.
4. **`v1.5.1` Misora Auto Story Feature & Reliability Track (`AUD-05`, `AUD-20`, `AUD-22` + user's planned `v1.5.1` Story CLI features):**
   - Pending-receipt crash reconciliation, in-place retry for held worker slots, `[color=...]` & META guards, dashboard attribution summary, real-data acceptance fixtures, and new `v1.5.1` Misora Auto Story enhancements.
