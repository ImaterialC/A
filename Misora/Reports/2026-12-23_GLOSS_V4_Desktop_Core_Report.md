# GLOSS V4 Desktop cutover · 2026-12-23

**Ready for testing and chores.** Production edits are unstaged in `D:\Misora-Editor-gloss-v4-desktop` on `feat/gloss-v4-desktop-cutover`, created from `ImaterialC/Misora-Editor origin/main@87da197257870a1ebc8f5e1abcf00a0627de8866`. The two additions are untracked. No source commit, push or PR. The primary checkout has no source edits. [Approved plan](../Plans/2026-12-23_Glossary_v4_Native_Integration_Plan.md).

## Changes

- Added `core/glossary_v4/desktop.py` for configuration, read-only v4 loading, per-document nonce and snapshot retention, bounded prompt hints, sparse CSIF export and response verification. It uses the shared masking engine directly for multiline dialogue. ADV files are unchanged.
- Added `core/glossary_v4/desktop_story.py` for live record snapshots, XU003 scans and private DEC-17 staging. `misora.py` owns clipboard publication, revalidation, one undo transaction and consumption of changed boxes only.
- Changed `ui/dialogs/options_modal.py`, `ui/ai_prompt_panel.py` and `ui/dialogs/glossary_preview.py` for folder selection, status and review. Labels and voice cues cannot establish speaker identity. Desktop withholds speaker-specific guidance and exemptions and flags unconfirmed context.
- Changed `ui/subtitle_editor.py` to guard rendered script export. Host guards also cover bulk replacement, bulk undo/redo and CSIF file export.
- Deleted `core/story_glossary.py` and all of `core/glossary_plugin/` (`__init__.py`, `config.py`, `context.py`, `engine.py`, `guardrails.py`, `loader.py`, `models.py`, `prompt_builder.py`, `session.py`, `spans.py`, `validation.py`). No v3 loader or forwarding modules remain. Old tests and CI pins still require migration.

## Preferences

Default off. The next preferences write stores only `enabled` and `glossary_dir` under `glossary`. An old `glossary_path` key, including mixed old/new settings, disarms the feature and discards the path without opening it or inferring a folder. Select the absolute local directory containing `manifest.json` and the nine domains, then explicitly enable. Enabled settings saves and armed copies validate the folder. A failed load during copy leaves guards armed and the previous export intact. A committed settings change invalidates sessions.

## Verification boundary

Windows x64, CPython 3.12.10. One in-memory syntax check passed for 7/7 files with zero syntax failures. No bytecode emitted.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; import sys; print(sys.version); paths = [Path(p) for p in sys.argv[1:]]; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in paths]; print('Compiled', len(paths), 'files in memory')" misora.py core/glossary_v4/desktop.py core/glossary_v4/desktop_story.py ui/ai_prompt_panel.py ui/dialogs/glossary_preview.py ui/dialogs/options_modal.py ui/subtitle_editor.py
```

All tests, lint, live Tk, CI and N-4 are **UNVERIFIED**. No test counts are claimed.

## Single Chores Agent pass

1. Replace `test_glossary_v3_headless_contract.py` and `test_glossary_v3_dynamic_prompt_contract.py` with Desktop v4 coverage. Sync `ci-headless.yml` and check for remaining executable v3 references. Exercise defaults, mixed/invalid preferences, missing domains, read-only inputs, failed/cancelled settings and clipboard publication, and a directory revision change between copy and paste.
2. Cover cross-document, stale, duplicate and replayed responses, sparse subsets, no-ops, locks, continuations, metadata, tokens and slots, ruby, variables, wrap and soft-flag review. Check `dec17_flat_first` with leading blank segments, trailing breaks and extra arguments. Inject staging and journal failures and verify rollback, undo/redo and nonce retention.
3. Exercise armed and off XU003 paths with disposable files. Include plain text, v2, bundles, secondary XUAT, movie subtitles, script exports and bulk writes. Verify rejected writes leave original bytes intact. Smoke-test Windows Tk Options, copy, preview, apply, undo and reopen.
4. Update DEC-27, Architecture and Technical Spec. Regenerate N-4 and run its `--check`. Run focused and full headless suites and lint. Check Rule 22, the nine-mixin MRO and `test_mod_*` locks, five Options categories, version `1.4.15.38`, and path hygiene. Record counts and skips.
5. Include both new modules and all deletions when staging. Commit and push the source branch after gates pass and verify CI at the pushed SHA. For rollback before publication, preserve this worktree and use the pinned base in a separate checkout.
