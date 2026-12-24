# Story CLI core handoff | 2026-12-24

[HANDOFF: READY FOR TESTING & CHORES]

Local only in `D:\Misora-Editor-mimi-ux` on `feat/story-cli-mimi-ux-lore`, based on [8ac706bf](https://github.com/ImaterialC/Misora-Editor/commit/8ac706bf5d72b952fe1b53a1a6b877edf5575e8b). Uncommitted. No source push or PR. The original checkout, version 1.4.15.38, GUI, shared glossary and bundle codecs were left alone. Roll back by using the original checkout and setting the isolated worktree aside.

## Changes

- `story.bat` and `core/story_workflow.py` provide the persistent launcher, path discovery and native picker, shared selectors, three transports, inbox collection, offline replay, completion and receipt selection. An absent DB defaults to no-DB interactively. A stale configured DB blocks first dispatch unless explicitly disabled.
- New `core/story_dashboard.py` renders an offline snapshot under `dashboards/<run>/` outside the exchange. Browser and clipboard are optional via `--no-open`. Copy buttons and manual selection cover clipboard failure.
- `core/story_packet.py` projects ordered slots, read-only nameplates, voice, term rules, episode metadata and same-arc titles. Replay reconstructs the enriched packet from private state and checks hashes. Earlier opaque v4 packets retain their original projection.
- `core/story_worker.py` implements the standalone JSONL batch/step loop, hash and directory checks, retry, holds, checkpoints and host audit. `core/story_apply.py` adds an optional local Nunito font fallback only.

## Decisions and corrections to [00800e81](../Plans/2026-12-24_Story_CLI_Mimi_UX_Lore_Implementation_Plan.md)

1. Accept unique active individual nameplates including prose-gated characters. Limit nickname inference to automatic, unhinted personal nicknames such as シュテッヒパルム. Live ユキ is automatic, 雪 is gated. Kururu uses glossary ID 1009, not arc 1419.
2. Count competing entities before filtering, including hinted aliases and qualified crossover names. リン and マホ stay unvoiced without SHA-bound line attribution. The starring unit cannot identify a cameo. マホ needs a veto from the qualified ガルパン name.
3. The Agent stops inside the exchange. Host Option 2 revalidates and installs complete episodes. Resume keeps checkpoints. Explicit resend restarts unfinished episodes and retains completed results.
4. Keep verbatim v4 masks with a per-window legend. The host delegates count waivers and review flags to `Assignment.finish`. Mixed self-reference needs a first-person pronoun for a clean waiver. Structured counts remain exact. The Story adapter escapes equals signs in recognized markup during glossary processing and checks literal tags after restoration.

## Evidence

One Windows PowerShell invocation exited 0 and printed `Compiled 5`. No imports, tests, lint, pilot, index generation or runtime checks were run. The check used no bytecode writes. All behavior remains **UNVERIFIED**.

```powershell
py -3.12 -B -W error::SyntaxWarning -c "from pathlib import Path; files = [Path('core') / ('story_' + name + '.py') for name in ('workflow','packet','worker','apply','dashboard')]; [compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec') for p in files]; print('Compiled', len(files))"
```

## Test Focus and Remaining Chores | one consolidated verification pass

- [ ] Extend `tests/test_story_workflow_headless_contract.py` for the new packet contract, date-independent run discovery, legacy replay, path precedence and ambiguity, stale DB, picker cancellation, menu, dashboard escaping, clipboard fallback, ranges, collisions, interrupted and partial runs. Use `--no-open` in automation. Exercise the real Windows launcher separately.
- [ ] Use disposable work, DB and output copies with live inputs read-only. Pilot Kururu `1419001-1419004`. Inspect クルル, ミミ, イロハ profiles and address masks, unvoiced ミミ・イロハ and ヒーローさん？, metadata, arc and mixed "I". Cover ambiguous names and explicit evidence. Check bad tags, ruby, variables, JP, avoid, masks, collapse, exit 5 retry, exact/conflicting replay, holds to zero remaining, tampering and stray scripts. Apply, reopen DEF-01, refuse overwrite, undo twice and refuse edited-output undo.
- [ ] Pilot M.I.C `--arc 5222` and `5222000-5222007`, ordered chunks, three previous lines, partial collection and offline apply after removing only the disposable DB. Verify undo.
- [ ] Pilot LipSync `love_1812` mixed break bytes and dummy `home_1001` exclusion, Movie `movie_900672401` exact float32 timing and cue review. Exercise dashboard, worker, apply and undo, explicit no-DB, direct and worker ZIP returns, inbox archiving and isolated Web routing. Direct v4 returns lack a run token. Check wrong-run handling and retain operator confirmation for unmatched ZIP names.
- [ ] Update canonical source docs, regenerate N-4 and run its `--check`. Run the exact 43-suite headless CI command with unchanged pins, tracked Python BOM-safe compile, Rule 22 imports of core, workflow and dashboard, scoped lint, personal-path and private-slug scan and zero-bytecode check. Record commands, counts and blockers. After gates pass, commit and push the feature branch, verify CI on that head and publish `Misora/Reports/2026-12-24_Story_CLI_Mimi_UX_Lore_Verification_Report.md`.
