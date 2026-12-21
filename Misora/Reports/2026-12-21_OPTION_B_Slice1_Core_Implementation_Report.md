# Option B Slice 1 core implementation — 2026-12-21

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

- Misora-Editor branch `feature/option-b-story-workflow` was created from fetched `origin/main` at `55c5174db5169f1f5e5d0846c23a511071d5bba8`. Both files are new and deliberately uncommitted. No source push or PR. [Approved plan](../Plans/2026-12-21_OPTION_B_Simple_Story_Workflow_Plan.md) and [Lead review](../Reviews/2026-12-21_OPTION_B_Simple_Plan_Lead_Review.md).
- `core/story_workflow.py` exposes `scan()` and immutable inventory rows. It combines manifest, source and installed filenames, exact Global rules, completed index entries and optional local episode packs. Global wins, unmarked installed files default to Manual and the Misora suffix survives pack removal. Missing CDN sources are visible separately. `_progress()` uses Option A schema readers and fixed manifest paths. It checks response filenames only. Ready indicates presence, with content verification deferred to Slice 2.
- `story.bat` runs Python 3.12 with `-B` from the project directory and propagates the exit code. Use absolute paths when launching from another directory. No arguments defaults to scan. No new config file, machine defaults, Git calls, GUI changes, version bump, send or install.

## Test Focus

Run `story.bat scan --summary` and the full list with local paths configured. CLI flags override environment values.

| Flag | Environment | Purpose |
| --- | --- | --- |
| `--cdn-root` | `MISORA_CDN_ROOT` | Required CDN root |
| `--translation-root` | `MISORA_TRANSLATION_ROOT` | Required translation repository root |
| `--manifest` | `MISORA_STORY_MANIFEST` | Override latest numeric version with a story manifest |
| `--work-dir` | `MISORA_STORY_WORK_DIR` | Optional parent of per-ID pack directories. Without it, queue detection is skipped with a warning. |

- Compare the plan's 10071810 snapshot against actual local data. Check Global 0000011, Manual 1419001, indexed but absent 5222000 and available 7023000. Inventory totals include IDs outside the manifest. Confirm leading zeros, movie exclusion, new numeric version selection and repeat scans without writes.
- Exercise CLI and launcher diagnostics, paths containing spaces and brackets, flag priority and exit codes. Expect 2 for missing required options and 1 for missing inputs or broken packs. Confirm an incomplete pack stays queued, complete response filenames show ready and malformed manifests cannot override installed or indexed status.
- Check fresh-process zero Tk and lazy UnityPy, no binary or response content reads, Git calls or filesystem writes. Verify actual schema-v1 pack compatibility.

## Remaining Chores

Only the following BOM-safe in-memory syntax check ran on Windows. It exited 0 with Syntax OK.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; p=Path('core/story_workflow.py'); compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec'); print('Syntax OK')"
```

All runtime behavior remains unverified. Chores Agent owns the real snapshot and launcher checks, lean pure-stdlib contract tests, all five CI count pins against actual discovery, documentation, N-4 regeneration and check, source commit and push. Keep the two new files when switching agents. Rollback before commit consists of setting aside just these two files. No game data migration is required.
