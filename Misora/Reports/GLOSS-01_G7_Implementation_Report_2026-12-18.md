Created loader.py
Created context.py
Created validation.py
Used MCP tool: fastsh/run
Created spans.py
Created engine.py
Created prompt_builder.py
Edited script_codec.py
Edited script_codec.py
Created session.py
Created __init__.py
Analyzed continuation_warning.py:L1-120
Created glossary_preview.py
Used MCP tool: fastsh/run
Analyzed misora.py:L890-930
Analyzed misora.py:L1185-1215
Edited ai_prompt_panel.py
Edited ai_prompt_panel.py
Edited ai_prompt_panel.py
Edited ai_prompt_panel.py
Edited ai_prompt_panel.py
Edited ai_prompt_panel.py
Edited options_modal.py
Edited options_modal.py
Edited options_modal.py
Edited options_modal.py
Edited options_modal.py
Edited options_modal.py
Analyzed misora.py:L1-60
Analyzed misora.py:L11215-11265
Analyzed misora.py:L9475-9515
Analyzed misora.py:L9265-9310
Analyzed misora.py:L7210-7265
Analyzed misora.py:L11785-11840
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Analyzed misora.py:L4795-4950
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Analyzed misora.py:L4815-4955
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Analyzed misora.py:L9555-9710
Analyzed misora.py:L9840-9960
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Edited misora.py
Analyzed misora.py:L13200-13345
Analyzed misora.py:L13345-13425
Edited misora.py
Edited misora.py
Edited misora.py
Analyzed misora.py:L14180-14300
Used MCP tool: fastsh/run
Used MCP tool: fastsh/run_batch
Used MCP tool: fastsh/run_batch
Used MCP tool: fastsh/run_batch
Used MCP tool: fastsh/run_batch
Used MCP tool: fastsh/run

**Verdict:** `CODING COMPLETE — REMAINING TESTS`

G1–G6 are implemented locally in `D:\Misora-Editor` under `GLOSS-01_Approved_Execution_Pack.md` and the binding Lead addendum (DL-01 through DL-07). Behavior, conformance vectors, regressions, and native GUI checks are **unverified** until G8.

---

### 1. Baseline, Worktree Status, and Changed/New Paths

- **Baseline:** `main@ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`)
- **Pre-existing unrelated file (untouched):** `PA-05a_Walkthrough.md` (`?? PA-05a_Walkthrough.md`)
- **New pure-stdlib package (`core/glossary_plugin/`):**
  - [__init__.py](file:///d:/Misora-Editor/core/glossary_plugin/__init__.py) — 80 public exports; no eager initialization, no Tk/Misora dependencies.
  - [config.py](file:///d:/Misora-Editor/core/glossary_plugin/config.py) — `GlossaryConfig` (`from_dict`, `to_dict`, `is_armed`, `runtime_state`).
  - [models.py](file:///d:/Misora-Editor/core/glossary_plugin/models.py) — Approved DL-02 consumer bounds (`MAX_EXTERNAL_JSON_BYTES = 2 MiB`, `MAX_ENTRIES = 4096`, `MAX_VOICES = 512`, `MAX_INDEXED_SURFACES = 16384`, `MAX_EXPORT_TARGETS = 1024`, `MAX_AGGREGATE_SOURCE_BYTES = 1 MiB`, `MAX_AGGREGATE_RESPONSE_BYTES = 1 MiB`, `MAX_WORK_CHAR_INSPECTIONS = 32_000_000`, `MAX_MICRO_PROMPT_CHARS = 8192`, `MAX_SESSION_PAYLOAD_BYTES = 16 MiB`), frozen catalogue/evidence/ledger/report types, and exceptions (`GlossaryError`, `GlossaryPathError`, `GlossaryLoadError`, `GlossaryLimitError`, `GlossaryValidationError`, `GlossarySessionError`).
  - [guardrails.py](file:///d:/Misora-Editor/core/glossary_plugin/guardrails.py) — Fixed `XU003_LEAK_RE`, `TL_NOTE_LEAK_RE`, `TOKEN_RE`, `ANY_BRACKET_TOKEN_RE`, `scan_plain_text_xu003`, `scan_story_doc_xu003`, `scan_xuat_batch_targets_xu003`, `scan_xuat_mapping_lines`, `check_tl_note_leak`, `check_avoid_terms`, `collect_avoid_audit_ids`.
  - [loader.py](file:///d:/Misora-Editor/core/glossary_plugin/loader.py) — `validate_external_glossary_path` (pre-resolve component walk rejecting UNC/device/ADS/reparse/symlinks/directories), `acquire_glossary_bytes` (`max_bytes + 1` bounded read + before/after `fstat`/`GetFinalPathNameByHandleW`/`ChangeTime` identity verification), `decode_strict_json_bytes` (strict UTF-8, BOM rejection, duplicate-key & non-finite rejection, depth/node caps), `load_glossary_file` (SHA-256 cache reuse only after fresh bounded read).
  - [context.py](file:///d:/Misora-Editor/core/glossary_plugin/context.py) — `UnitNameComposer`, `normalize_jp_key`, `normalize_variant_jp`, `resolve_speaker_evidence`, `resolve_referent_evidence`.
  - [validation.py](file:///d:/Misora-Editor/core/glossary_plugin/validation.py) — `build_validated_catalogue` (schema v3 closed-object & type checks, bool-as-int rejection, fixed `meta.placeholder` & `TL_NOTE_LEAK` declaration checks, `gender_status` gate, replacement chain & cycle validation, deprecation referential safety, candidate & normalized display conflict rejection).
  - [spans.py](file:///d:/Misora-Editor/core/glossary_plugin/spans.py) — `compute_protected_spans`, `find_malformed_ruby_error`, `is_unexplained_bracket_adjacent`, `build_shadow_view`, `shadow_exclude_intervals`, `compute_protected_signature`, `validate_protected_output`.
  - [engine.py](file:///d:/Misora-Editor/core/glossary_plugin/engine.py) — `GlossaryEngine` (`substitute`, `verify_and_restore`, `compute_source_signature`) with indexed first-char dispatch, work-budget accounting, runtime equal-priority tie abstention, DL-07 bracket/ruby protection, and safe-profile `has_explicit_self_ref_style` handling.
  - [prompt_builder.py](file:///d:/Misora-Editor/core/glossary_plugin/prompt_builder.py) — `build_glossary_micro_prompt` (bounded 8,192-char guidance with directive sanitization and visible omission counts).
  - [session.py](file:///d:/Misora-Editor/core/glossary_plugin/session.py) — `ExportTarget`, `ExportGeneration`, `GlossarySessionStore`, `has_glossary_envelope`, `extract_glossary_envelope`, `parse_canonical_sparse_csif`, `verify_and_restore_response` (no-op retention, pre-wrap & post-wrap rescan, 16 MiB non-evicting aggregate budget).
- **Modified / New Host & UI paths:**
  - [script_codec.py](file:///d:/Misora-Editor/core/script_codec.py#L343-L450) — Added `explicit_sparse: bool = False` and `body_overrides: Optional[Dict[int, str]] = None` to `serialize()` (default behavior unchanged).
  - [glossary_preview.py](file:///d:/Misora-Editor/ui/dialogs/glossary_preview.py) — `GlossaryResponsePreviewDialog` and `ask_glossary_or_ordinary_route`.
  - [ai_prompt_panel.py](file:///d:/Misora-Editor/ui/ai_prompt_panel.py#L210-L285) — Compact `Glossary v3` toggle, status label, `Paste Glossary`, `Paste Ordinary`, `Copy Ordinary`, `refresh_glossary_status()`, theming, and teardown cleanup.
  - [options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py#L1600-L1718) — `_build_glossary_section` inside `MTL & XUAT Settings` (5 categories preserved, zero file read when disabled).
  - [misora.py](file:///d:/Misora-Editor/misora.py#L13307-L14305) — Host lifecycle (`glossary_config`, `_glossary_store`, `_active_doc_lifetime_id`), `_commit_glossary_config`, `_on_toggle_glossary_from_panel`, `on_copy_ordinary_script`, armed `on_copy_ai_prompt` (with `clip_res is True` + post-publication revalidation), `on_paste_ordinary_script`, `on_paste_glossary_response`, `_apply_glossary_candidates_atomically` (staged `StoryDocument`, single `DocumentRecordsDelta`, full journal/dirty/UID rollback), `_show_paste_preview_and_apply`, `_handle_editor_csif_paste`, `on_box_paste`, `_on_card_paste_caret`, `_sync_modified_boxes_to_xuat`, `on_save`, `_save_document_entry`, `_prune_document_caches`, `open_file`, `close_file`, `on_apply_raw_commands`, `_teardown_app_resources`.

---

### 2. Core API & Host Seam Map (for Test Authoring)

- **Pure Core Entry Points (`core.glossary_plugin`):**
  - Config & loading: `GlossaryConfig.from_dict(raw)`, `load_glossary_file(path, cached_catalogue=...)`, `decode_strict_json_bytes(raw_bytes)`, `build_validated_catalogue(data)`.
  - Matching & verification: `GlossaryEngine(catalogue).substitute(jp_text, context=..., referent_evidence=..., active_entity_ids=..., work_budget_remaining=...)` and `.verify_and_restore(en_text, ledger, context=..., speaker_evidence=..., speaker_id=..., active_unmasked_terms=..., stutter_skips=..., source_signature=...)`.
  - Session & envelope: `GlossarySessionStore.publish_generation(gen)` / `.consume_targets(doc_id, nonce, committed_uids)`, `has_glossary_envelope(text)`, `extract_glossary_envelope(text)`, `parse_canonical_sparse_csif(csif_body)`, `verify_and_restore_response(response_text, generation=..., active_document_lifetime_id=..., active_configuration_epoch=..., live_targets_by_uid=..., live_box_count=..., wrap_fn=...)`.
  - Scanners: `scan_plain_text_xu003`, `scan_story_doc_xu003`, `scan_xuat_batch_targets_xu003`, `scan_xuat_mapping_lines` (raw XUnity line adapter for conformance `scan` vectors).
- **Host Failure-Injection Hook (`misora.py`):**
  - `app._glossary_test_hook(stage, *args)` is invoked at:
    - `"after_clipboard_set"` `(gen)` — simulate document/config drift between `safe_clipboard_set()` (`update_idletasks()`) and post-publication revalidation.
    - `"after_target_mutate"` `(idx, cand, staged_doc)` — simulate mid-staging failure (e.g. second-target mutation error).
    - `"before_journal_record"` `(delta)` — simulate failure before `undo_journal.record`.
    - `"after_journal_record"` `(delta)` — simulate journal/publication failure after `undo_journal.record`.
- **Transaction Boundaries:**
  - Config change: `_commit_glossary_config()` warns on outstanding sessions -> `_save_user_prefs(glossary_config_override=...)` -> commits `self.glossary_config`, bumps `configuration_epoch`, clears invalidated sessions only after save succeeds.
  - Export: validate/load external file -> build `ExportTarget`s & `ExportGeneration` -> sparse CSIF round-trip preflight -> `safe_clipboard_set()` must return `True` (`clip_res is True`) -> revalidate live doc/config/UIDs -> `store.publish_generation(gen)`.
  - Apply: pre-review `verify_and_restore_response` -> preview/affirmative soft-flag review -> pre-commit `verify_and_restore_response` -> reject if `undo_journal._batch` active -> stage on private `StoryDocument` (`new_speaker=None`) -> post-stage structural diff check -> single `DocumentRecordsDelta` -> publish doc + dirty state -> `store.consume_targets()` only after commit; any exception restores `records`, `removed_records`, `_modified_boxes`, `_modified_box_uids`, `is_dirty`, `open_documents[k]`, and `undo_journal` (`undo_stack`, `redo_stack`, `revision`, `saved_revision`).

---

### 3. Checks Actually Executed vs. Unverified Claims

- **Executed (coding-local sanity checks):**
  - `git diff --check` -> clean (0 whitespace errors).
  - `git status -sb` -> only scoped modified/new files plus untouched `PA-05a_Walkthrough.md`.
  - `python -B -W error::SyntaxWarning` in-memory `compile(..., 'exec')` + zero-BOM check across all 16 modified/new `.py` files -> `OK`.
  - Isolated package import via `importlib.util.spec_from_file_location` on `core/glossary_plugin/__init__.py` -> `Isolated package import OK: 80 exports`, confirming `misora`, `tkinter`, and `core` were not imported.
  - AST callable/category/version lock check: `AllScriptViewMixin: 55`, `MtlDrawerMixin: 26`, `SideDrawerMixin: 13`, `OptionsSettingsModal CATEGORIES: 5`, `__version__: 1.4.15.38`.
  - Module-scope `import misora` check across `ui/ai_prompt_panel.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/glossary_preview.py` -> `OK`.
  - `pyc_count: 0` (12 pre-existing `__pycache__` directories, 0 `.pyc` files).
- **Not Executed (unverified):**
  - No unit tests, conformance vectors, regression suites, performance benchmarks, symbol index regeneration, or live Windows Tk/DPI QA were run.

---

### 4. Remaining Tests Checklist (for Lead & Chores Agent / G8)

1. **[Local/Remote] Author `tests/test_glossary_v3_headless_contract.py` (16 test classes per Plan §11):**
   - Config totality & dormant zero-IO/zero-catalogue parity; isolated interpreter subprocess import of `core/glossary_plugin`.
   - Bounded external loader (`2 MiB`, depth `16`, nodes `100_000`, BOM/duplicate-key/nonfinite rejection, UNC/device/ADS/reparse/symlink/directory rejection, mid-read file swap, SHA-256 reuse).
   - Full schema/semantic validation, replacement cycles/terminals, deprecation refs, candidate & normalized display ties, fixed `TL_NOTE_LEAK` / `meta.placeholder` enforcement.
   - **Pinned Conformance Accounting (134 expectations from `conformance_vectors.json` rev 1):** Execute all 115 reference cases + 19 non-reference expectations (`13 v3-safe-external-1`, `5 misora-gloss01-1`, `1 lifecycle-policy`); record every expectation explicitly as `PASS` / `FAIL` / `SUPERSEDED` / `SKIPPED` / `UNSUPPORTED` with profile (`ruby`, `ruby-empty`, `ruby-multiline`, `default-style`, `bracket-adjacency`, `gated-tie`, `gated-tie-reversed` overrides). Verify `gated-active` requires explicit `ReferentEvidence(authority="verified")` (roster alone abstains).
   - Independent evidence & Maho/Rin abstention; runtime equal-priority tie abstention without shorter-span fallback.
   - DL-07 protected spans, malformed ruby fail-closed, `[Name]` skip vs `[FF0000]Name[-]`/`[url=...]Name[/url]` masking, `[[[G_F_1901]]]` hard reject, layout wrap newline vs markup drift.
   - Explicit sparse CSIF round-trip preflight (newlines, trailing blanks, `\@@`, Unicode speakers, narration).
   - Clipboard `False`/`None` rejection & `_glossary_test_hook("after_clipboard_set")` drift preservation of prior session.
   - Session drift, nonce mismatch, token-free route prompt, partial paste, no-op retention (mixed & wholly-unchanged), replay rejection, Undo-never-revives-consumed.
   - Atomic rollback via `_glossary_test_hook` (`after_target_mutate`, `before_journal_record`, `after_journal_record`), active-batch rejection, soft-flag affirmative review even with `confirm=False`.
   - Ordinary ingress guards (`_show_paste_preview_and_apply` including metadata-only early return, `_handle_editor_csif_paste`, `on_box_paste`, `_on_card_paste_caret`) & all 7 armed persistence guards (active/inactive plain-text, bundle incl. post-DEC-18 recheck, v2, and secondary XUAT batch abort preserving primary Save `True`).
2. **[Local/Remote] Update CI registration & exact 4 count pins:**
   - Append `tests.test_glossary_v3_headless_contract` as the 37th suite in `.github/workflows/ci-headless.yml`.
   - Update exact counts `36 -> 37` in `tests/test_pa04_headless_contract.py:491`, `tests/test_pa05b_headless_contract.py:770`, and `tests/test_mecab_ruby_headless_contract.py:1228,1233`.
   - Run `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_glossary_v3_headless_contract` and all 37 registered headless suites + `test_pa03_headless_contract.py`, `test_script_codec.py`, `test_stab_w1_03_speaker_paste_undo.py`, `test_p3_s06_doc_state_save.py`, `test_v15_s11b2_xuat_batch_sync.py`.
3. **[Local-Only Windows] Benchmarks, Production Smoke, and Native GUI QA:**
   - Benchmark realistic chapter workloads against `MAX_WORK_CHAR_INSPECTIONS` (32M) and `MAX_SESSION_PAYLOAD_BYTES` (16 MiB).
   - Run read-only local production-catalogue smoke test (without vendoring/committing production `glossary.json`).
   - Verify Light/Dark UI at native 100% and 125% Windows DPI (`760x520` `AIPromptPanel` & `OptionsSettingsModal`), native Windows clipboard Unicode round-trip, multi-doc lifecycle, and `weakref.ref(app)() is None` teardown.
4. **[Docs & Post-Clean Index]:**
   - Record `DEC-27`, update `TECHNICAL_SPEC.md`, `ARCHITECTURE.md`, `FEATURES.md`, `MANUAL_QA.md`.
   - After indexed Python source is committed/clean, run `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` and `--check`.
   - Run clean exact-head `ci-headless.yml` on `windows-latest` and `ubuntu-latest`.

---

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: `core/glossary_plugin/{__init__.py,config.py,models.py,guardrails.py,loader.py,context.py,validation.py,spans.py,engine.py,prompt_builder.py,session.py}`, [core/script_codec.py](file:///d:/Misora-Editor/core/script_codec.py#L343-L450), [ui/dialogs/glossary_preview.py](file:///d:/Misora-Editor/ui/dialogs/glossary_preview.py), [ui/ai_prompt_panel.py](file:///d:/Misora-Editor/ui/ai_prompt_panel.py#L210-L285), [ui/dialogs/options_modal.py](file:///d:/Misora-Editor/ui/dialogs/options_modal.py#L1600-L1718), [misora.py](file:///d:/Misora-Editor/misora.py#L13307-L14305)
- Test Focus: 134-expectation conformance manifest accounting (`v3-reference-1`, `v3-safe-external-1`, `misora-gloss01-1`, `lifecycle-policy`), DL-02 bounds/path checks, DL-03/DL-07 ruby & bracket rules, clipboard `True` + post-publication revalidation, atomic `DocumentRecordsDelta` rollback, no-op/consumption policy, ordinary ingress & 7-writer XU003 guards.
- Remaining Chores: Author `tests/test_glossary_v3_headless_contract.py`, update CI workflow + 4 count pins (`36 -> 37`), run 37-suite regression + dormant checks, run realistic chapter benchmarks & local Windows native QA/production smoke, update docs (`DEC-27`) & regenerate `MISORA_SYMBOL_INDEX.md` on clean committed source, run Windows/Ubuntu CI.