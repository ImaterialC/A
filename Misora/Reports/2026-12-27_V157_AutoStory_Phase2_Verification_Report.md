# v1.5.7 Auto Story Phase 2 Verification Report

Date: 2026-12-27  
Repository: `ImaterialC/Misora-Editor`  
Branch: `feat/v157-autostory-worker-isolation`  
Base: `main` at `52e933f58a0322ebc1719d9fbf41588f5926acc3`  
PR: [#78](https://github.com/ImaterialC/Misora-Editor/pull/78)

## Result

The focused worker isolation regression coverage and documentation updates passed the local `ci-headless` Steps A–E. All 43 registered headless suites completed with **569 tests: 567 passed, 2 skipped, 0 failures, 0 errors**. Hosted Ubuntu, Windows, and publish checks passed on the exact PR head `212503ab66bef802b2e05376adce48388867f955`. PR #78 was merged. `origin/main` is now `4c00e48b367c52f0d9a282b9ffc1e299f5ef13cc`.

## Changes

Commit 1 (source, tests, docs): `364f8eefd9972a0191a4946422b3585d9dcdc59d`  
Commit 2 (generated N-4 symbol index): `212503ab66bef802b2e05376adce48388867f955`

Changed paths:

- `core/story_apply.py`, `core/story_worker.py`, `core/story_workflow.py`
- `tests/test_story_workflow_headless_contract.py`
- `CHANGELOG.md`, `PROJECT_STATE.md`, `docs/project/MILESTONES.md`, `docs/specs/TECHNICAL_SPEC.md`, `docs/architecture/ARCHITECTURE.md`
- `docs/architecture/MISORA_SYMBOL_INDEX.md` (generated in commit 2)

The version remains `1.5.7`. The v1.5.6 changelog wording was corrected from LipSync META rows to ADV META rows. `PROJECT_STATE.md` is 9,652 bytes (limit 15,360); `AGENTS.md` is 5,125 bytes (limit 6,144).

## Regression coverage

New cases were added inside the existing `tests/test_story_workflow_headless_contract.py` module so the registered suite count stayed at 43. Coverage includes block syntax and escaping, malformed input, legacy JSON steps and replay, mixed valid and defective entries, echo leak detection, hold and collapse behavior, mixed episode install, ZIP/Web salvage boundaries, durable isolation ledger records, sparse retries, preceding context and hints, stale source handling and resolution, agent-file hygiene, launcher Option 6, ADV wrap overrides and font lookup order, and fresh-process Rule 22 checks across `core`, `core.story_worker`, and `core.story_workflow`.

The partial ZIP salvage path is directly covered. The Web transport path is covered through the shared salvage contract, but there is no dedicated end-to-end Web transport partial-collect test in this change; that remains a coverage limitation.

## Local verification

Environment: Windows, Python 3.12. Commands used `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning` throughout. The pre-existing `.pyc` count was preserved; zero new `.pyc` files were created.

Steps A–E were run on final SHA `212503ab66bef802b2e05376adce48388867f955`:

- **A, BOM-safe compile:** passed for 240 tracked Python files using in-memory compilation.
- **B, hygiene and byte caps:** passed; project state and agent instruction file stayed under their caps, with zero new bytecode files.
- **C, all headless suites:** passed; 43 registered suites, 569 tests, 567 passed, 2 skipped, 0 failures, 0 errors.
- **D, Rule 22:** passed, including the fresh-process import check.
- **E, symbol index:** `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` completed, followed by `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check` with `CHECK PASS`.

Full local suite command:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
py -3.12 -B -W error::SyntaxWarning -m unittest -v `
  tests.test_bugfix_w1a_core_data_safety `
  tests.test_bugfix_w1b_replace_undo_save_kernel `
  tests.test_bugfix_w2a_search_engine_mixin `
  tests.test_bugfix_w2b_mtl_concurrency_drawer `
  tests.test_bugfix_w3a_ui_shell_codec `
  tests.test_mod_01_ui_foundation_extract `
  tests.test_mod_02_ui_widgets_extract `
  tests.test_mod_03_ui_dialogs_common_extract `
  tests.test_mod_04_ui_dialogs_mtl_extract `
  tests.test_mod_05_ui_dialogs_xuat_extract `
  tests.test_mod_06_ui_mixins_chrome_extract `
  tests.test_mod_07_ui_mixins_panels_extract `
  tests.test_mod_08_ui_mixins_side_drawer_extract `
  tests.test_mod_09_ui_mixins_speaker_autocomplete_extract `
  tests.test_mod_10_ui_mixins_all_script_view_extract `
  tests.test_mod_11_ui_mixins_shell_integration_extract `
  tests.test_mod_12_ui_mixins_mtl_drawer_extract `
  tests.test_mod_13_ui_mixins_search_replace_extract `
  tests.test_glossary_v4_core `
  tests.test_script_codec `
  tests.test_s9a_search_unicode `
  tests.test_stab_w1_04_v2_empty_and_inject_contract `
  tests.test_stab_w1_05_ast_voice_span `
  tests.test_stab_w1_06_xuat_mixed_eol_safety `
  tests.test_stab_w1_07_xuat_norm_escape_index `
  tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy `
  tests.test_stab_w1_11_bundle_external_fingerprint `
  tests.test_bugfix_w3b_audit_hardening `
  tests.test_pa01_layout_helpers `
  tests.test_pa01_layout_contract `
  tests.test_pa02a_headless_contract `
  tests.test_pa02b_headless_contract `
  tests.test_pa03_headless_contract `
  tests.test_pa04_headless_contract `
  tests.test_pa05a_headless_contract `
  tests.test_pa05b_headless_contract `
  tests.test_mecab_ruby_headless_contract `
  tests.test_glossary_desktop `
  tests.test_glossary_desktop_preferences `
  tests.test_story_family `
  tests.test_story_workflow_headless_contract `
  tests.test_sub01_subtitle_model_and_codecs `
  tests.test_sub01_subtitle_io_and_search
```

Lint command:

```powershell
ruff check __init__.py core/story_apply.py core/story_worker.py core/story_workflow.py tests/test_story_workflow_headless_contract.py
```

Ruff reported 11 findings, all existing import/style findings outside the new regression coverage. No lint findings were introduced by this change. `git diff --check` passed.

## Issues encountered and resolved

- The first local compile harness split the null-delimited tracked-file list incorrectly and reported zero files. The harness was corrected to split on a NUL byte, then the compile step passed for all 240 tracked Python files.
- Initial new test assertions referenced unavailable `doc`/`root` locals and had an incorrect expected preceding-context count. The test setup and expectations were corrected; the full 43-suite run then passed.
- `gh` CLI authentication was unavailable. PR and CI state were verified through GitHub in the browser; no verification was inferred from the missing CLI result.
- Hosted runs emitted the repository's Node 20 deprecation warning, but all required checks completed successfully.

## Hosted CI and merge

All checks passed on PR head `212503ab66bef802b2e05376adce48388867f955`:

- [Ubuntu headless tests](https://github.com/ImaterialC/Misora-Editor/actions/runs/52064189581/job/160983902569)
- [Windows headless tests](https://github.com/ImaterialC/Misora-Editor/actions/runs/52064189581/job/160983902848)
- [Publish](https://github.com/ImaterialC/Misora-Editor/actions/runs/52064189973/job/160983903272)

Merged PR [#78](https://github.com/ImaterialC/Misora-Editor/pull/78). Verified `origin/main` at `4c00e48b367c52f0d9a282b9ffc1e299f5ef13cc` after merge.

## Cleanup

Removed only the authorized `D:\Misora-Editor-v157` worktree and local `feat/v157-autostory-worker-isolation` branch after verifying the merge. GitHub had already removed the remote feature branch. The local branch deletion command warned that it was not merged into the currently checked-out `feat/v154` branch; the branch had already been verified merged into `origin/main`, and deletion succeeded. The original `D:\Misora-Editor` worktree and unrelated worktrees were preserved.
