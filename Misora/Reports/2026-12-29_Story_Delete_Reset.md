# Auto Story Delete / Reset

2026-12-29 · Misora Editor v1.6.3 · Windows 11 build 26300 · Python 3.12.10

Implemented directly in the local main checkout at `D:\Misora-Editor` from `4f20ee8f0124a0388b8df3567e343700a7d00cda`. Feature commit `234fa5552297e133fe80cfcaa856de5a3f44552e` and generated symbol index commit `4985237dcd0084d72b50ceda1cf118462d99a666` are local. No source push or PR.

## Operation

Run `story.bat` and choose 11, or run `story.bat reset --scope all --dry-run`. Use full option names. Scripted deletion requires `--yes`. Dry run always takes precedence. Interactive previews over 30 paths offer D for details. The workflow lock protects a second comparison of the plan before deletion.

- **active** deletes one selected run (`--run`) or all active runs and their jobs. Partial installs retain their undo journals.
- **work** removes managed Story work, inbox, caches and receipts. Installed files remain, but clearing receipts loses edit detection. Unrelated top-level files and the persistent lock remain.
- **installed** calls `story_apply.undo` for verified ADV, LipSync and Movie receipts. Remaining visible .unity3d files under RedirectedResources/Auto/Misora are treated as owned, excluding hidden, _backup and _disabled directories. Edited receipted files are preserved with a warning and a nonzero result.
- **all** requires RESET interactively. A disputed installation blocks deletion. Uninstall runs before work cleanup. I/O failures can leave partial progress.

## Verification

With `PYTHONDONTWRITEBYTECODE=1` on the final local head, 71 passed in 17.137 s, including eight new reset cases. Zero skipped, failed or errored. Symbol index generation and both checks passed.

```powershell
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract tests.test_v162_integrity_and_translation_inspection
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
```

Fresh-process `import core; import core.story_reset` loaded neither tkinter nor UnityPy. AST inspection found zero core imports in story_worker.py. A temporary workspace passed story.bat Back, dry run, --yes and interactive RESET with no cache recreation. Live reset checks used dry run only.

One added story_holds bytecode file predating the reset module was backed up outside the checkout. The rerun added zero .pyc paths. The original and final 164-path inventory hashes match (`3fc37ec6cda9cd92771bc34f167a43cc36763901`). SHA-256 remained unchanged for misora_config.json (`E96907F228BD107D3A2B22F531EEC7F78DD5307C624D8A9844C56D0E2126C2F5`) and AtlasAdv [48D3C5B6AD].png (`1184FFF1070F5A4D522622214C1EE8FE70299EA3EE5F66730134BDCD29D7D267`).

Rollback by reverting the index commit then the feature commit and regenerating the index. Git cannot recover deleted local work or installs.

[HANDOFF: READY FOR TESTING & CHORES]
- Changes: core/story_reset.py preview_reset and execute_reset, core/story_launcher.py reset_action and menu, core/story_workflow.py CLI, tests/test_story_workflow_headless_contract.py and docs/architecture/MISORA_SYMBOL_INDEX.md.
- Test Focus: Locked preview consistency, path confinement, family receipts, edited bundles, CLI and confirmation behavior.
- Remaining Chores: Requested checks complete. Full suite, lint and live deletion were outside scope.
