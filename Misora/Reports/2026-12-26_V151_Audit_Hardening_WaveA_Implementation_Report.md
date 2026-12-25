# Implementation Report — `v1.5.1`: Post-`v1.5.0` Audit Hardening Wave A (Full 13-ID Implementation + Test Preparation)

- **Date:** 2026-12-26
- **Repo & Baseline:** `D:\Misora-Editor` (`ImaterialC/Misora-Editor` @ `main@bc064248a3daf9fddd31206830be6dfd473ef36f`, uncommitted working tree ready for Chores Agent)
- **Plan Executed:** `ImaterialC/A` `Misora/Plans/2026-12-26_V151_Audit_Hardening_WaveA_Final_Plan.md` (`37a9e2a6`)
- **Target Version:** **`1.5.1`** (`DEC-31` codified in `docs/project/DECISIONS.md`)
- **Quick Verification Executed:** In-memory `utf-8-sig` syntax compile (`py -3.12 -B -W error::SyntaxWarning`) — **`SYNTAX PASS: 25 modified Python files`**.
- **Unverified (Handed Off to Chores Agent):** Full 43-suite Hosted CI Step D run, Live Windows Tk regression suites, real Windows `UnityPy` scratch round-trip on `5012006.unity3d`, Rule 22 lazy-import check, N-4 symbol index regeneration (`tools/generate_symbol_index.py` + `--check`), and git commit/merge/push/cleanup.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **Version & Governance:**
  - `__init__.py`: bumped `__version__ = "1.5.1"`.
  - `docs/project/DECISIONS.md`: added `DEC-31` (compact 3-segment `+1` per code merge; docs-only/N-4 excluded) and cross-referenced from `DEC-30`.
- **Track A1 — Document Model, Serialization, Inject & Undo Atomicity:**
  - `core/story_ast.py`:
    - `AUD-19a`: strict Base64 validation (`_B64_WS_RE` + `validate=True`) in `decode_arg()`.
    - `AUD-12`: fixed `re.sub` backslash expansion bug in `xuat_to_game()` (`BREAK_RE.sub(lambda _m: br, s)`), added `LITERAL_BREAK_RE` detection into `StoryDocument._rebuild_boxes()` under key `"\\n"`, and added literal-`\n` trailing break preservation in `inject_box()` multi-segment fallback.
    - `AUD-11`: added preceding same-speaker/same-kind breaker check in `insert_box()` and switched return lookup to `first_text_uid` (safe for voiced boxes & prepended breakers).
  - `core/script_codec.py` (`AUD-01`): symmetric `_escape_csif_body_line()` / `_unescape_csif_body_line()` preserving leading horizontal whitespace across all 4 `serialize()` sites and both `_parse_csif()` unescape sites.
  - `core/bundle_io.py` (`AUD-19b/c`): priority-tiered `TextAsset` selection (`storydata*` > `*story*` > single fallback) failing closed with `BundleIOError` on read errors or ties while keeping `NoTextAssetBundleError` strictly for zero-`TextAsset` bundles; full post-`d.save()` in-memory rollback in `save_bundle_story()` + `replace_file_with_retry()` reuse.
  - `core/subtitle_doc.py` & `core/subtitle_session.py` (`AUD-19d`): added `SubtitleDocument.restore_row_timing()` (finite `canonical_f32` without `< 0.0` rejection) and routed `SubtitleSession.replay()` through it.
  - `core/story_files.py`, `core/inject_workflow.py`, `misora.py` (`AUD-08`): exported `is_windows_reserved_name()`, added Windows reserved-name and trailing space/dot rejection to `validate_inject_destination_dir()`, and hardened `MisoraApp._inject_document_entry()` post-`XU003` with `_ensure_safe_directory()` + post-`mkdir` reparse/resolve verification.
  - `core/undo_journal.py` (`AUD-06`): single-file batch ownership enforcement on `begin_batch()` and `record()`, nested `_batch_checkpoints` stack + `discard_batch()`, and exception-discarding `batch()` context manager.
  - `misora.py` (`AUD-09`, `AUD-10`): unconditional pre-wrap snapshot/restore in `apply_auto_word_wrap()` (supporting both `StoryDocument` and `LipSyncOthersDocument` + `pending_deltas` journal-failure rollback); per-delta rollback atomicity in `_apply_delta()` for `DocumentRecordsDelta` and `BoxStructuralDelta` (with deferred `sync_manager` updates).
- **Track A2 — MTL Security, XUAT Freshness, Logger, Workspace & Clipboard:**
  - `core/ngui_tags.py` (`AUD-02`): `TagMasker.mask()` skips pre-existing `__M_<n>__` IDs in input text; `TagMasker.unmask()` uses single-pass compiled regex substitution (ATLAS strict collision check retained in `core/mtl_engine.py`).
  - `core/mtl_engine.py` (`AUD-17`): added `_SafeRedirectHandler` + `_open_url_safe()` across `_translate_google`, `_translate_deepl`, `_test_deepl_usage`, and `_translate_llm` (blocks `https -> http` downgrade, re-validates targets, strips `Authorization`/`Proxy-Authorization`/`Cookie` cross-origin, preserves legacy `urllib.request.urlopen` mocks).
  - `core/xunity_sync.py` & `core/xuat_cleanup.py` (`AUD-16`): added `sha256` to `FileSnapshot`, `_iter_safe_txt_files()` (`os.walk(followlinks=False)` + `assert_no_reparse_in_path`), single-FD scan + Stage 4 SHA-256/reparse freshness checks in `batch_sync()` and `find_and_update()`; hardened `delete_empty_xuat_files()` to reject symlinks/absent files/repopulated files/stale SHA-256 before unlink.
  - `core/logger.py` (`AUD-15`): added `dropped_on_close_count` and two-phase loss-aware `close(timeout=2.0) -> bool` (graceful drain before `_stop_event`, explicit drop accounting + null-safe stderr diagnostic on timeout).
  - `core/workspace.py` (`AUD-18a`): strict `type(schema_ver) is int`, `bool` check for `is_box0_active`, and `str` check for `view_mode`/`search_scope` in `WorkspaceSession.from_dict()`.
  - `core/win_clipboard.py` (`AUD-18b`): moved `GlobalAlloc`/`GlobalLock`/`memmove`/`GlobalUnlock` before `OpenClipboard`/`EmptyClipboard` with leak-free `HGLOBAL` ownership cleanup.
- **Prepared Regression Tests (8 Registered Suites — Hosted CI Remains Pinned at 43 Suites):**
  - `tests/test_script_codec.py` (`AUD-01`)
  - `tests/test_stab_w1_04_v2_empty_and_inject_contract.py` (`AUD-11`, `AUD-12`, `AUD-19a`)
  - `tests/test_sub01_subtitle_io_and_search.py` (`AUD-19d`)
  - `tests/test_stab_w1_08_state_undo_lifecycle_safety.py` (`AUD-06` cross-doc test alignment)
  - `tests/test_bugfix_w1b_replace_undo_save_kernel.py` (`AUD-06`, `AUD-08`, `AUD-09`, `AUD-10`, `AUD-19b/c`)
  - `tests/test_bugfix_w3b_audit_hardening.py` (`AUD-02`, `AUD-15`, `AUD-17`)
  - `tests/test_stab_w1_06_xuat_mixed_eol_safety.py` (`AUD-16`)
  - `tests/test_bugfix_w3a_ui_shell_codec.py` (`AUD-18a`, `AUD-18b`)

### Test Focus
- All 43 Hosted CI headless suites (Step A compile, Step B hygiene, Step D 43 suites, Step E 0 `.pyc`).
- Rule 22 lazy-import check (`import core` loads neither `tkinter` nor `UnityPy`) and 4-module `__version__ == "1.5.1"` parity.
- Live Windows Tk suites (`test_v15_s01_stability_remediation`, `test_v15_s06_tools_word_wrap`, `test_v15_s11b2_xuat_batch_sync`, `test_v15_s07_xuat_cleanup_archive`, `test_v15_track1_core_bugfixes`, `test_stab_w1_02_singlefile_replace_undo`, `test_stab_w1_03_speaker_paste_undo`, `test_stab_w1_08_state_undo_lifecycle_safety`, `test_p3_s12_lifecycle_security`).
- Real Windows `UnityPy` scratch round-trip on `D:\CDN\a\storydata\assetbundle\5012006.unity3d` verifying `doc.break_char == "\\n"`, multi-line `inject_box()` preserving literal `\n` with 0 physical LF bytes, and clean reopen.

### Remaining Chores
- Execute all headless CI suites, Live Windows Tk suites, Rule 22 / version parity, and real-bundle `UnityPy` scratch verification.
- Regenerate N-4 symbol index (`py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check`).
- Update `PROJECT_STATE.md` / `docs/project/MILESTONES.md` if desired (keeping `PROJECT_STATE.md <= 15,360 B`), confirm 0 `.pyc` files and clean hygiene.
- If all checks pass cleanly: commit, merge/push to `ImaterialC/Misora-Editor` (per owner authorization), clean up any temporary/scratch artifacts, and publish final verification report to `ImaterialC/A`.
