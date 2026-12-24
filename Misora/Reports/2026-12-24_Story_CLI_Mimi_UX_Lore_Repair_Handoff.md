# Story CLI repair handoff | 2026-12-24

[HANDOFF: READY FOR TESTING & CHORES]

Use the existing **uncommitted** worktree `D:\Misora-Editor-mimi-ux` on `feat/story-cli-mimi-ux-lore` at [8ac706bf](https://github.com/ImaterialC/Misora-Editor/commit/8ac706bf5d72b952fe1b53a1a6b877edf5575e8b). Keep the [core handoff](2026-12-24_Story_CLI_Mimi_UX_Lore_Core_Report.md) for the four design decisions and detailed acceptance cases. No source commit, push or PR in this repair pass. The original checkout remains available for rollback.

## What interrupted verification

The full-suite Git fixture reported `missing config value GIT_CONFIG_VALUE_0`. Changing branch initialization did not fix the incomplete environment. The test helper then needed an `os` import. The last pre-repair headless log recorded 435 run, 433 passed, 2 skipped, 0 failures and 0 errors. The 293 findings came from a separate Ruff `--select E,F` pass with extra style checks. Do not count those as test failures.

The earlier tester logged apply and undo for Kururu (4 episodes, 20 batches), M.I.C (8 episodes, 38 batches, disposable DB removed), LipSync and Movie (one installed each). These results predate subsequent edits. **All runtime gates remain unverified for the current tree.**

## Changes

- `core/story_family.py` retains the tester's M.I.C discovery fix using the shared prefixed and bare filename lookup. `core/story_workflow.py` checks DB availability before reserving a new run and at dispatch. Offline apply still replays stored evidence.
- `core/story_apply.py` shares receipt state, filename and SHA checks between repeated apply and undo. The workflow reports conflicting or edited outputs as held on the dashboard and returns failure without overwriting them. `core/story_worker.py` handles malformed checkpoints and temporary-file cleanup.
- `tests/test_story_workflow_headless_contract.py` isolates subprocess Git settings, validates a local checkout, discovers runs independently of month, uses a valid legacy ID and suppresses browser/clipboard actions. SQLite replaces the forced no-DB mock. Assertions cover missing DB reservations, offline reapply, and edited-output refusal.
- Retain prior edits to `story.bat`, `core/story_packet.py`, `tests/test_story_family.py`, both draft spec/architecture updates and **untracked** `core/story_dashboard.py`. Keep version 1.4.15.38, GUI, shared codecs and glossary unchanged.

Only the following Windows PowerShell syntax pass ran after repair. It exited 0 with `Compiled 8`, without importing the modules or writing bytecode.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; files = [Path('core') / ('story_' + n + '.py') for n in ('workflow','packet','worker','apply','dashboard','family')] + [Path('tests/test_story_family.py'), Path('tests/test_story_workflow_headless_contract.py')]; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in files]; print('Compiled', len(files))"
```

## Test Focus and Remaining Chores

Use fresh disposable jobs, copies of DB and output, read-only originals and `--no-open` in automation. Capture failures with stderr and isolate their cause before retrying.

- [ ] Finish the focused contracts from the core handoff. Check a stale DB leaves no reservation, valid legacy rejection, unchanged and edited receipt replay, duplicate/empty destinations, undo twice, real SQLite removal and isolated Web validation. Check discovery precedence, picker cancellation, persistent menu, browser and clipboard fallback, dashboard escaping, and the actual Windows launcher separately.
- [ ] **Kururu 1419001–1419004** — verify speaker identities, ambiguous and composite labels, read-only nameplates, metadata, arc, mask waivers and strict structured counts. Exercise worker retries, exact/conflicting replay, holds, tamper rejection, DEF-01 reopen, collision and undo.
- [ ] **M.I.C 5222000–5222007** — compare `--arc 5222` with the range, prefixed and bare caches, ordered batches and three-line context. Collect partially, remove only the disposable DB, apply offline, reopen and undo.
- [ ] **LipSync** — check `love_1812` mixed break bytes and exclusion of dummy `home_1001`. **Movie** — check `movie_900672401` float32 timing bytes and cue review. Exercise worker, dashboard, apply, reopen and undo for each. Include explicit no-DB, direct and worker ZIP returns, wrong-run handling and inbox archiving.
- [ ] Run the exact 43-module headless CI command with unchanged pins, tracked Python BOM-safe compile, fresh Rule 22 imports, scoped Ruff, path/private-slug and bytecode checks. Record commands, counts and skips. Finish canonical docs. Include the new dashboard in the source commit. Generate N-4 from committed indexed Python, run its `--check`, then commit the index/docs. Push the feature branch after gates pass and verify hosted CI on the pushed head. Publish `Misora/Reports/2026-12-24_Story_CLI_Mimi_UX_Lore_Verification_Report.md` in A.
