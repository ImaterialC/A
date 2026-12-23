# Track 2 Story CLI core handoff · 2026-12-24

[HANDOFF: READY FOR TESTING & CHORES]

**Changes**

Worktree `D:\Misora-Editor-cli-track2`, branch `feat/cli-v4-lipsync-subtitle`, approved [#70 base](https://github.com/ImaterialC/Misora-Editor/commit/7d846ed3ac771b50e908e53350f3036463a248b6). Changes are unstaged and uncommitted. No source push or PR. The original checkout was left alone.

- Added `core/story_family.py` for validated IDs, manifest names, source aliases and install names.
- Updated `core/story_workflow.py` for family inventories, JP inspection, run selection, conflict scans and private movie reviews.
- Updated `core/story_packet.py` for fingerprinted opens and original row addresses. Attribution uses the canonical ID below and zero-based `recordList index.line offset` under matching bundle SHA. No inferred voices.
- Updated `core/story_apply.py` for raw LipSync separator preservation, movie text-only edits, model diagnostics, verified saves and family-aware receipt destinations. ADV alone uses word wrap. The existing `story.bat` forwards arguments and the stdlib worker retains the v4 wire format.

## CLI

One family per run. ADV remains the default for discovery and older jobs. Existing runs infer their family from local state. Use a family-specific file if overriding `--manifest`.

```bat
story.bat status --type lipsync --arc love
story.bat new --type lipsync --ids love_1812 --via agent --no-db
story.bat new --type movie --ids movie_900672401,movie_513700401 --via zip --no-db
story.bat collect --run RUN_ID --zip RESULTS.zip
story.bat apply --run RUN_ID
story.bat undo --run RUN_ID --yes
```

Use `--master-db PATH` in place of `--no-db` and optional `--attribution PATH` on first dispatch. Full LipSync status inspects available unoccupied candidates. Explicit new IDs limit inspection. Movie review data lives in `jobs/<run>/<id>.review.json`. Each repeated cue retains its own ID and shares a source-based group index. Review divergent translations manually.

**Test Focus**

Run one consolidated verification pass. All runtime checks below are **UNVERIFIED**.

- [ ] Add focused fixtures and regressions for ADV and pre-existing jobs, isolated manifests, new/backlog/changed, partial results, agent/ZIP/web, DB/no-DB, explicit and unknown speakers, masks, private replay after DB removal, and rejection of source, glossary, address, packet or state drift.
- [ ] Pilot on disposable copies only. Check `love_1812` mixed literal and physical breaks, shiori, mixed gacha, disabled/placeholder/non-JP rows, zero-JP bundles and dummy home. Compare every untouched field and non-target object. Reopen translated LipSync with `require_japanese=False`.
- [ ] Pilot movies `900672401` and `513700401`. Compare cue order, repeats, non-JP cues, timing anomalies, float32 bytes, extra fields and non-target bytes. Check translated length, CPS and repeat flags.
- [ ] Confirm redirector lookup under `RedirectedResources/Auto/Misora/` with flat `lipsyncothers_lipsync_<category>_<id>.unity3d` and `storydata_movie_<9 digits>.unity3d`. Full CDN names take precedence over stripped aliases. Verify both source forms, Legacy_Global/Manual duplicates, zero-byte conflicts, publication races, pending receipts and edited-output undo refusal.

**Remaining Chores**

Only the following BOM-safe in-memory check ran on Windows CPython 3.12.10 x64. Four files compiled, exit 0. No tests, pilot, lint, or CI ran.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; import sys; print(sys.version); files = [Path('core') / ('story_' + n + '.py') for n in ('family','packet','apply','workflow')]; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in files]; print(len(files), 'compiled in memory')"
```

- [ ] Complete tests and pilot above, Rule 22 and isolated worker checks, full gates, lint, CI pin sync, docs and N-4 generation plus `--check`. Keep 1.4.15.38. Commit and push the feature branch and verify exact-head CI.

Rollback before commit by saving the diff and new file, then reverting only these four paths in the isolated worktree. Use guarded receipt undo for pilot installs.
