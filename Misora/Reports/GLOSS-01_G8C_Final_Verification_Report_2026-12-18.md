# GLOSS-01 — G8C Final Verification Report

**Date:** 2026-12-18  
**Result:** PARTIAL — headless, targeted, synthetic boundary, and several native Tk checks passed. Native bundle-save/XU003 integration and 125% OS-DPI checks remain unverified.  
**Provenance:** Owner-supplied local Agent report, transcribed by Lead with formatting normalized; no independent local execution by Lead.  
**Scope:** Verification only. No production or test source was edited; no commit, push, PR, merge, release, or symbol-index generation was performed. Lead publishes this record to the A mailbox.

## Source identity and local state

The checkout remained at baseline `ef5d709f58e1c1b2cdff9a0296ccb3707942077b` on main.

- `misora.py` SHA-256: `599A04C14D417992B82F74B40A8E49B3E47EACC9E2C6E7A730026D900AD27923`.
- Glossary suite SHA-256: `A862595D9B0B9C0BA9E173FDAFE71CCE00E84BC00919E5568BED3CD42D4D69FE`.
- Modified: `.github/workflows/ci-headless.yml`, `core/script_codec.py`, `misora.py`, `tests/test_mecab_ruby_headless_contract.py`, `tests/test_pa04_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `ui/ai_prompt_panel.py`, `ui/dialogs/options_modal.py`.
- Untracked: `PA-05a_Walkthrough.md`, `core/glossary_plugin/`, `tests/test_glossary_v3_headless_contract.py`, `ui/dialogs/glossary_preview.py`.

Pre-existing dirty paths remained unchanged. Exact repair-only delta cannot be reconstructed (pre-repair source snapshot unavailable).

## Preserved and recovered verification

Source identity checked before reuse. The previously successful 40-test trio and 37-suite workflow remain applicable to this same reported source hash:

- Trio: 40 passed, 0 failures/errors/skips.
- Workflow manifest: 392 tests, 0 failures/errors, 1 skip; exit 0.
- Skip: `tests.test_pa05b_headless_contract.TestLoopbackTransport.test_non_windows_token_is_not_persisted`, intentionally skipped on Windows (`skipIf(sys.platform == "win32", "non-Windows persistence is session-only")`).
- Pinned conformance recovered using `evaluate_pinned_conformance()`: 134 total = 127 PASS + 7 SUPERSEDED, zero FAIL/SKIPPED/UNSUPPORTED.

No full regression suite was repeated.

## Missing targeted G7 modules

Ran only three modules absent from earlier workflow using `py -3.12 -B -W error::SyntaxWarning -m unittest -v <module>`.

| Module | Result |
|---|---|
| `tests.test_stab_w1_03_speaker_paste_undo` | 6 passed |
| `tests.test_p3_s06_doc_state_save` | 5 passed |
| `tests.test_v15_s11b2_xuat_batch_sync` | 5 passed |
| `tests.test_stab_w0_02_teardown_lifecycle` | 9 passed, including weak-reference release and five create/destroy cycles |

`tests.test_script_codec` was already included in successful 37-suite workflow and was not repeated.

## Native Tk and targeted probes

- Copy dispatch and clipboard: on real Tk root with disposable fixture data, default-OFF Copy produced ordinary CSIF without a GLOSS-SESSION envelope. Armed Copy produced glossary envelope using real Tk clipboard path; explicit success result accepted. Post-publication source mutation rejected and previous generation remained same object.
- Clipboard incident: initial synthetic drift-hook attempt raised TypeError because probe omitted required `new_speaker` argument. Clipboard cleared immediately after failed probe. Corrected run passed and restored clipboard to empty state present at start of corrected run. Previous clipboard content from before failed probe could not be recovered.
- Configuration cancel/failure: on real Tk root with temp configuration and synthetic active generation, cancel and simulated preference-write failure preserved committed armed configuration and active generation.
- MeCab/glossary teardown: real Tk root with actual MeCab runtime and synthetic generation; teardown cleared runtime and store; after destroy/GC weakref released.
- `_safe_host_attr`: standalone probe confirmed uninitialized tk.Misc missing attribute returns default; unrelated RuntimeError propagates; initialized Tk root method dispatch callable.
- 1,024/1,025 Copy boundary: disposable application-host probe created 1,024 and 1,025 distinct eligible StoryDocument boxes and exercised `on_copy_ai_prompt()`. At 1,024, generation with 1,024 targets published. At 1,025, failed before clipboard publication; prior generation identical and no replacement/partial publication. Clipboard operation stubbed: verifies host dispatch and generation atomicity, not OS clipboard behavior at that scale.
- Save/reload: native Tk G7 runs exercised plain-text save, v2 save, multi-document state, inactive save and reload with temporary documents. Glossary tests in preserved workflow covered armed plain-text, v2 and bundle XU003 save guards with temporary files and asserted writes blocked. Separate native bundle/XU003 run not performed.

## DPI and bytecode cleanup

Win32 DPI remained 96 DPI for foreground window and system. Real OS 125% Light/Dark evidence unavailable. No global display setting changed, Tk scaling not substituted for native DPI.

19 discovered bytecode files were all untracked CPython 3.12 .pyc under core/__pycache__ or core/mtl_plugins/__pycache__; none tracked. Only those files removed after checking paths and tracked status. Final recursive inventory: zero .pyc.

Removed core/mtl_plugins/__init__.cpython-312.pyc and atlas_supervisor.cpython-312.pyc, plus 17 .cpython-312.pyc files under core/__pycache__ for __init__, bundle_io, font_manager, logger, mtl_engine, ngui_tags, script_codec, search_engine, security, story_ast, text_encoding, undo_journal, word_wrap, workspace, xuat_cleanup, xuat_index, xunity_sync.

## Source evidence (local pointers reported by Agent)

- misora.py:429 — `_safe_host_attr` handles uninitialized Tk lookup catching AttributeError only; other exceptions propagate.
- misora.py:1851 and 1903 — `_save_user_prefs` accepts glossary override and persists either override or current config.
- misora.py:1184 — teardown shuts down/clears MeCab independently, then clears glossary store if present.
- misora.py:13605 — `on_copy_ai_prompt` dispatches ordinary Copy when not armed; armed path requires `safe_clipboard_set(...) is True`, revalidates document/config state before publishing generation.
- core/glossary_plugin/session.py:307 — `build_export_generation` rejects counts above 1,024 before generation construction.

## Final hygiene and limitations

`git diff --check` passed; BOM-safe in-memory AST compilation passed for 20 modified/new Python files. Version remains 1.4.15.38. Final dirty status and misora.py hash unchanged.

Still unverified: native bundle Save with XU003, real OS 125% Light/Dark capture, and actual OS clipboard behavior at 1,024/1,025 UI boundary. Boundary app-dispatch probe used clipboard stub; separate native Copy passed at ordinary size. Agent did not publish report.

## Lead disposition

- Accept the reported regression and atomicity evidence for progression: all originally failing tests resolved, skip identified; prior native Unicode clipboard and current native ordinary/armed Copy evidence are separate from the deterministic cap probe. Do not add maximum-cap OS clipboard exercise as a new mandatory gate. That specific behavior remains unverified.
- Native bundle Save/XU003 integration and OS 125% DPI remain open; no waiver. Do not repeat passing tests or clipboard operations absent source change or missing material evidence.
- Clipboard data loss during the initial test is an acknowledged test incident; avoid further clipboard modification unless clearly necessary and safely isolated.
- Lead verified remote main still identical to approved baseline, not the dirty local source. Local results are reported evidence. Documentation, N-4, exact-head hosted CI and delivery remain later gates; no product repository change authorized by this record.
