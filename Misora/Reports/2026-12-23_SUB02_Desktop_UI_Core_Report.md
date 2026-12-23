# SUB-02 · Movie subtitle workspace · 2026-12-23

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: Dedicated SubtitleData editor, script interchange, drop preview, discovery preference, search, undo and bundle save.
- Test Focus: Switch between movies, ADV and LipSyncOthers with pending edits. Verify one-step import undo and repack on disposable copies.
- Remaining Chores: Tests, live Tk smoke, lint, N-4, documentation, source commit, push and CI.

## Source handoff

Use `D:\Misora-Editor-sub-02` on `feat/sub-02-desktop-ui`, created clean from `origin/main@acfb750bb773f22784c252c1565a51e88c890f25`. Seven local files are unstaged, including three new files. No source commit, push or PR. The original checkout at `D:\Misora-Editor` was left alone. Version stays at `1.4.15.38`.

| Path | Responsibility |
| --- | --- |
| `ui/subtitle_editor.py` (new) | `SubtitleWorkspaceController` mounts in the existing panes. Cue list, original and editable text, diagnostics, filters, locks, repeats, timing, shift, structural actions, raw tree, preview and tip. |
| `core/subtitle_session.py` (new) | `SubtitleSession` stages edits and imports, maintains original and saved snapshots, records and replays cue and row deltas. |
| `core/subtitle_scripts.py` (new) | `read_script`, `render_script` and `write_script` handle SRT, ASS, SSA, WebVTT and subtitle JSON. |
| `core/subtitle_doc.py` | Share immutable repeat groups to avoid quadratic storage on repeated lines. |
| `misora.py` | Story-first load, per-file session, view and preference lifecycle, shortcut routing, replacement, undo, project locks, conflict checks and verified-save dispatch. |
| `ui/mixins/search_replace.py` | Snapshot unsaved cues for search and route hits to the current cue with stale-result checks. |
| `ui/mixins/shell_integration.py` | Bind a delayed drop to its movie and reject mixed, multiple or stale script drops. |

## Design and trade-offs

The workspace keeps movie rows separate from story boxes, so the existing nine-mixin host can reuse its journal and file lifecycle. The nonmodal tip appears once per app session. Checking **Do not show again** saves the preference on dismissal.

File menu, toolbar and single-file drop share a paged preview. Equal counts default to text by order, preserving float32 timings and skipping locked cues. Review drift before applying since order alone cannot identify reordered translations. Full replacement requires unlocked timing and cues. A count change creates fresh identities and is blocked if it would lose extra row fields.

ASS/SSA import keeps dialogue and line breaks, strips override blocks, skips comments and rejects vector drawings. External styling is not preserved. ASS/SSA use centiseconds, SRT/VTT milliseconds and JSON retains exact bundle times. Replacement edits the current movie only. Folder/project bulk replacement skips movies. Slice 3 and Glossary v4 CLI remain out of scope.

## Evidence

Windows PowerShell, Python 3.12. One `py -3.12 -B -W error::SyntaxWarning -` invocation ran `compile(Path(name).read_text(encoding="utf-8-sig"), name, "exec")` for each file above. All seven compiled in memory, exit 0. No tests executed. Runtime behavior and CI are **UNVERIFIED**.

## Remaining Verification for Chores Agent

- [ ] Add focused codec, session and host tests. Cover malformed input, encodings, ASS commas and escapes, drift, metadata, locks, cancel, undo/redo across saves, empty tracks and external conflicts.
- [ ] Run live Windows Tk with disposable real CDN copies. Check menu, toolbar, drop races, preference restart, high DPI, search/replace, switching, Save All, backup, repack and reopen. Compare unchanged fields and neighboring assets.
- [ ] Run ADV and LipSyncOthers regressions, legacy loader patch tests, `test_mod_*`, MRO and structural counts, 85 exports, Rule 22, lint and full suite.
- [ ] Update canonical docs as appropriate, regenerate N-4 and run its `--check`. Include all three new modules when committing, push the source branch and verify hosted CI on the pushed SHA.

For rollback, preserve any later work and discard only this isolated seven-file change. No source commit needs reverting.
