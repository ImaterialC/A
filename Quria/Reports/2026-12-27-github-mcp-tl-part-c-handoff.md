# Part C handoff — GitHub MCP Serif translations

**Ready for consolidated testing and chores.** The clean local worktree `D:\Quria-Texture-Studio-gui-ux-pr-a` on `feat/gui-usability-and-db-switch` is three commits ahead of `origin/main` at `6386a41c6e34d87e95b01668f85d262f033166cf` (v0.1.10). No source push, PR or version edits.

| Checkpoint | Local commit |
| --- | --- |
| 1 · GUI interactions and JP database switching | `6fde0dfe88300205a949723371adbac85edc8002` |
| 2 · Incremental local Serif OCR | `c6ebc4c0aa3922b807b40abbf939335ac5edd69e` |
| 3 · GitHub MCP translation loop | `b3d107a214c7e29f9da07e4c5517e0cc2f364691` |

## Changes

- `src/quria/core/config.py`, `src/quria/defaults/default_config.json` and `config.example.json` round-trip allowlisted GitHub settings. Startup checks default off.
- `src/quria/core/github_tl.py` uses urllib for anonymous conditional reads and optional create-only uploads. Only upload attempts resolve runtime credentials. Errors exclude helper output and HTTP bodies.
- `src/quria/modules/serif/tl_sync.py` and `src/quria/modules/serif/dictionary.py` export deterministic batches, validate translations and reuse Part B’s locked atomic merge. The scoped ledger keeps pending CSV content so a preview followed by HTTP 304 still permits import. Changed blobs invalidate stale selections.
- `src/quria/cli/main.py` adds `serif tl-export`, `tl-check` and `tl-sync`. Upload requires `--push`. Missing credentials or failed uploads fall back to inline CSV. Inline requests take 100 rows at a time with a warning. Import each batch before requesting the next, or select IDs. Sync previews by default. Only `--apply --force` replaces populated dictionary English. Exact overrides remain protected.
- `src/quria/gui/main_window.py` and `src/quria/gui/serif_tl.py` add settings, a background check, optional OCR, clipboard prompt, one-click remote import, CSV picker and Serif-only drop preview. Import clears stale Serif reviews. Run Pipeline refreshes drafts.
- `tests/test_serif_tl.py` adds eight offline tests. **Only** `py -3.12 -m py_compile` ran on the eight changed Python files, including tests, and exited 0. Runtime behavior and hosted CI remain unverified.

## Test Focus

Check both prompt modes and the exact output header `filename,en_text,lore_notes`. Verify pending imports across 304, changed blobs, repeated sync and concurrent OCR. Mixed batches can apply valid rows while reporting rejected rows and returning CLI exit 1. Check an empty or inaccessible directory separately since a GitHub 404 is treated as no batches.

## Remaining Chores

### Remaining Verification

- [ ] Run mocked tests, full compileall, pytest, offscreen PySide6 unittest discovery, lint and docs review across A–C.
- [ ] Exercise Part A drag/drop and DB mismatch recovery, then Part B incremental OCR, cancellation/error cases and protected paths on disposable inputs.
- [ ] Verify CLI JSON and UTF-8, secret redaction, malformed/empty/Japanese/conflicting rows, alias and metadata preservation, force, stale local previews and lock contention.
- [ ] Verify startup checks, config changes and close during requests, both import paths, clipboard, Name/Serif isolation, QC invalidation and draft regeneration on Windows.
- [ ] In an authorized disposable target, verify token upload and pinned URL, zero-auth prompt, MCP output commit, public check, apply and zero new rows on recheck. Confirm protected inputs are unchanged. Leave source delivery and exact-head CI to the consolidated pass.

[Part C plan](https://github.com/ImaterialC/A/blob/b0602b577c2a4289f44d19128f021d4a8f1313c5/Quria/Plans/2026-12-27-part-c-github-mcp-translation-loop-plan.md) · [Part B handoff](https://github.com/ImaterialC/A/blob/4233ce907e0b3a5e654d820a8e1ff8c329a25a0e/Quria/Reports/2026-12-27-serif-ocr-part-b-handoff.md)
