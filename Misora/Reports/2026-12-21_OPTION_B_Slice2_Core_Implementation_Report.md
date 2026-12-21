# Option B Slice 2 — Local Agent core implementation

[HANDOFF: READY FOR TESTING & CHORES]

## Changes

- Base `origin/main@427888a0de4ae034572e6e5c87327f67050efa17`. Local branch `feature/option-b-slice2-local-e2e` has uncommitted changes only in `core/story_workflow.py`. The existing launcher forwards arguments. No source commit, push, release version change or Option A edits.
- `_run_episodes` processes explicit seven-digit IDs serially with a shared failure exit code. Send and install require a separate work root. `_eligible` refreshes Global rules, installed files and index labels before action and again before export/rebuild. Protected IDs skip. Missing eligible sources fail.
- `_send` uses Option A extraction for sanitized Box 0 context, then exports with 250 boxes / 40,000 characters per part and the translation repository's docs/glossary/glossary.json. Large episodes can still split. Existing directories are reused after layout checks or reported broken, never regenerated automatically. `_instructions` prints manifest paths and included/omitted voice, cast and hint counts. Option A prompt_stats does not persist per-speaker omissions. Reuse checks layout, with content verification deferred to install.
- `_install` preflights through verify_workpacks. Hard failures block. Unchanged nonempty dialogue needs `--allow-unchanged`. Soft findings need `--accept-soft-flag-codes CODE[,CODE]` and `--review-sha256 DIGEST`. Use one ID for approvals. Rebuild targets the exact storydata filename with overwrite disabled. Only a rebuilt result triggers `_record_install`, preserving UTF-8 BOM presence and existing lines, using the first newline style for inserted text. Index failure leaves the bundle protected and prints the manual repair line. Use one installer at a time. Atomic replacement does not serialize concurrent writers.

## Test Focus

- Use disposable, non-overlapping CDN, translation and work roots only. Copy 7023000.unity3d to the expected CDN layout and supply the manifest, glossary, CR rules, index and resources in the copies. Point MISORA_CDN_ROOT, MISORA_TRANSLATION_ROOT and MISORA_STORY_WORK_DIR at those roots. Never install into the live translation repository for this check.
- Run `story.bat scan`, `story.bat send 7023000 --via local`, repeat send and compare pack bytes. Inspect the part count, lore/voice guidance, context and exact response paths. Supply a genuine changed response preserving the session and requested directives. Run `story.bat install 7023000`, scan, repeat install and send. Confirm Installed [Misora], one marker, unchanged installed bytes on repeats and intact source.
- Cover missing parts, malformed packs, changed source, hard rejects, stale review digest, matching approvals, unchanged dialogue versus metadata-only, mixed-ID success/failure, overlapping paths, Global/Manual/index skips, index failure recovery and context injection.

## Remaining Chores

- Only one Windows in-memory syntax check ran, exit 0, Syntax OK.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; p=Path('core/story_workflow.py'); compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec'); print('Syntax OK')"
```

- All runtime results remain unverified. Run the disposable E2E above and extend the pure-stdlib headless contract suite with mocked Option A boundaries. Include leading zeros, BOM/CRLF preservation, missing Misora section, path hygiene and fresh-process import/scan isolation from Tk and UnityPy.
- Finish relevant docs, N-4 regeneration/check and full headless CI before source delivery under owner authorization. To roll back before commit, remove only the Slice 2 working-tree edits after preserving any later work.
