# v1.5.6 Auto Story Phase 1 Verification Report

**Disposition:** merged to `main` after all required local and Hosted CI gates passed.
**Date:** 2026-12-27 UTC.
**Repository:** `ImaterialC/Misora-Editor`.
**Task branch:** `feat/v156-autostory-kyouka-sync`.
**Base:** `main@cccd3ef6144169ee1977232aca305c800bcb26ce`.
**PR:** [#77](https://github.com/ImaterialC/Misora-Editor/pull/77), head `ee53ef1698e219b1637b374a8df5c2714df70b89`.
**Merge:** `52e933f58a0322ebc1719d9fbf41588f5926acc3`; verified `origin/main` is the same SHA.
**Environment:** Windows, Python 3.12.10. `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning` were used for Python commands.

## Scope and source state

The requested worktree started at `cccd3ef6144169ee1977232aca305c800bcb26ce` with the v1.5.6 implementation supplied as uncommitted changes. Precheck confirmed `__version__ == "1.5.6"`, nine production paths, and zero `core.*` imports in `core/story_worker.py`. The final changes comprise those nine production paths, the two authorized test modules, the five specified docs, and generated `docs/architecture/MISORA_SYMBOL_INDEX.md`. Coverage added: AUD-22a color-tag preservation and assignment replay; mocked Kyouka inventory/sync/auto-download, strict JSON, root/interpreter reparse and path validation, update-master-db, and timeout/config persistence; AUD-05 durable receipt crash recovery, collision/provenance checks, three story families, and fsync ordering; AUD-22b/AUD-12 META/nameplate and literal-newline binary round-trip; and a fresh-process Rule 22 import check. No protected production paths were edited.

The two commits were:

- Commit 1, implementation/tests/docs: `ccbd76d802a33b739f73dbed97f3018c98fdde5b`.
- Commit 2, generated N-4 index only: `ee53ef1698e219b1637b374a8df5c2714df70b89`.

## Focused and real Kyouka verification

Focused suites passed after the test-double fixes:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_glossary_v4_core tests.test_story_workflow_headless_contract
33 tests, 0 failures, 0 errors
```

The real Kyouka checkout was `D:\Kyouka-Asset-Explorer-Beta`, version `1.0.148`, initial/final `HEAD=939f8ca4fc2b9506e47e7f099f1562b11b55aa23`, and final `git status` was clean. All CDN, work, and translation paths used in smoke tests were under the disposable root `C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d`; live CDN and translation roots were not used.

Read-only check-only command:

```text
py -3.12 -B -W error::SyntaxWarning -m core.story_workflow sync --type all --check-only --cdn-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\cdn --translation-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\translation --work-dir C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\work --kyouka-root D:\Kyouka-Asset-Explorer-Beta --config C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\config.json
```

Kyouka reported `1.0.148`, TruthVersion `10071920`, and counts of ADV `missing_local=9550`, Movie `missing_local=478`, LipSync `missing_local=717`. The live TruthVersion could not be confirmed; Kyouka explicitly used its cached TruthVersion `10071920`. Before/after SHA-256 file and directory-metadata inventories were identical: 2,152 Kyouka path entries including the root (2,151 descendants) and 8 disposable-root path entries. The later disposable sync left Kyouka at the same file/path counts (1,816 files / 2,151 descendants), with clean Git status.

Pinned disposable sync:

```text
py -3.12 -B -W error::SyntaxWarning -m core.story_workflow sync --type adv --ids 0000011 --version 10071920 --cdn-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\cdn --translation-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\translation --work-dir C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\work --kyouka-root D:\Kyouka-Asset-Explorer-Beta --config C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\config.json --no-open
```

Kyouka returned one source bundle. Its `size_bytes=3148` and `content_md5=5e15c9685c0e9bbc1b97759d352d6488` matched the downloaded file's 3,148 bytes and calculated MD5. A subsequent pinned `sync --type adv --ids 0000011 --check-only --version 10071920` reported `up_to_date=1`, `missing_local=0`. The Kyouka `--list-bundles --json` inventory enumerated both `storydata2_assetmanifest` and `lipsyncothers2_assetmanifest`; the selected ADV entry was `storydata_0000011.unity3d` and referenced `storydata2_assetmanifest`.

For the manifest-free round-trip, the disposable CDN's downloaded `manifests` directory was moved outside the CDN; `.local/kyouka_inventory.json` remained the discovery source. The first attempt failed because the disposable translation root lacked its required Glossary v4 `manifest.json`; after adding the minimal valid fixture, the already-created run `20261227-797982f568` resumed. A later fresh run succeeded and created `20261227-0281231b35`:

```text
py -3.12 -B -W error::SyntaxWarning -m core.story_workflow new --type adv --ids 0000011 --auto-download --no-db --no-open --cdn-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\cdn --translation-root C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\translation --work-dir C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\work --kyouka-root D:\Kyouka-Asset-Explorer-Beta --config C:\Users\Cornelia\AppData\Local\Temp\misora-v156-kyouka-smoke-e497098d13704e8fb26870bc75e3a58d\config.json
```

A 17-line reply with unique per-line translations was applied successfully (`installed 1`, `held 0`, `failed 0`). A new-process `status --type adv --arc 0000011` reopened the installed output. The direct `undo --type adv --run 20261227-0281231b35 --yes` succeeded; a new-process status returned the episode to `backlog`, and no story output remained in the disposable translation resource directory.

## Local CI Steps A–E

The final post-index run was on commit `ee53ef1698e219b1637b374a8df5c2714df70b89`.

| Step | Command / check | Result |
|---|---|---|
| A | BOM-safe in-memory compile of `git ls-files` Python sources using `py -3.12 -B -W error::SyntaxWarning` | `COMPILE PASS: 240 tracked Python files` |
| B | Byte caps and pre-run bytecode check | `PROJECT_STATE.md 9666 <= 15360`; `AGENTS.md 5125 <= 6144`; `0 .pyc` |
| C | `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check` | `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md` |
| D | `py -3.12 -B -W error::SyntaxWarning -m unittest -v` with all 43 workflow-registered suites listed below | `Ran 561 tests in 49.974s`; `559 PASS / 2 SKIP / 0 FAIL / 0 ERROR` |
| E | Post-run recursive `.pyc` assertion | `POST-RUN PASS: 0 .pyc files in checkout` |

The two skips were the expected non-Windows persistence-only test and the optional CDN smoke test (`MISORA_CDN_ROOT not set`). The fresh-process Rule 22 check `test_dashboard_escapes_snapshot_and_rule22_imports` passed in the 43-suite run.

Exact Step D module list:

```text
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1a_core_data_safety tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_bugfix_w2a_search_engine_mixin tests.test_bugfix_w2b_mtl_concurrency_drawer tests.test_bugfix_w3a_ui_shell_codec tests.test_mod_01_ui_foundation_extract tests.test_mod_02_ui_widgets_extract tests.test_mod_03_ui_dialogs_common_extract tests.test_mod_04_ui_dialogs_mtl_extract tests.test_mod_05_ui_dialogs_xuat_extract tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_08_ui_mixins_side_drawer_extract tests.test_mod_09_ui_mixins_speaker_autocomplete_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract tests.test_mod_12_ui_mixins_mtl_drawer_extract tests.test_mod_13_ui_mixins_search_replace_extract tests.test_glossary_v4_core tests.test_script_codec tests.test_s9a_search_unicode tests.test_stab_w1_04_v2_empty_and_inject_contract tests.test_stab_w1_05_ast_voice_span tests.test_stab_w1_06_xuat_mixed_eol_safety tests.test_stab_w1_07_xuat_norm_escape_index tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy tests.test_stab_w1_11_bundle_external_fingerprint tests.test_bugfix_w3b_audit_hardening tests.test_pa01_layout_helpers tests.test_pa01_layout_contract tests.test_pa02a_headless_contract tests.test_pa02b_headless_contract tests.test_pa03_headless_contract tests.test_pa04_headless_contract tests.test_pa05a_headless_contract tests.test_pa05b_headless_contract tests.test_mecab_ruby_headless_contract tests.test_glossary_desktop tests.test_glossary_desktop_preferences tests.test_story_family tests.test_story_workflow_headless_contract tests.test_sub01_subtitle_model_and_codecs tests.test_sub01_subtitle_io_and_search
```

## Failures and corrections

No production-logic defect or failing final local/Hosted CI gate was found. These attempts were corrected before final verification:

- The first focused run was launched from the original checkout rather than the requested task worktree and was discarded as evidence. In the correct worktree, two existing workflow tests initially failed with `TypeError` because `_install` and `_fake_install` did not accept `run_id`; both doubles were updated. The focused rerun passed 33 tests.
- Initial Kyouka help output hit `UnicodeEncodeError` because the Windows console used `cp932` and Kyouka's help contains an em dash. Subsequent Python/Kyouka calls used `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8`.
- Two first metadata assertions assumed the Kyouka `raw_path` directly matched the nested output location; those verification scripts raised `FileNotFoundError`. The actual `raw_path` (`a/storydata_0000011.unity3d`) and local output (`a/storydata/assetbundle/storydata_0000011.unity3d`) were inspected, then exact filename/size/MD5 checks passed.
- The first `new --auto-download` smoke had an empty disposable translation root and failed with `Story: Expected regular domain file: manifest.json`; a valid minimal disposable Glossary v4 fixture was added and the already-created run resumed successfully. A later fresh `new --auto-download` then passed end to end.
- The first synthetic reply used identical `EN_LINE` text for all lines; review correctly held it with `duplicate translation across distinct sources`. The disposable reply was regenerated with unique line-key suffixes; apply, reopen, and undo passed.
- A post-create `gh pr view --head` query used an unsupported CLI flag after PR creation had already succeeded. It was corrected to `gh pr view 77`; no duplicate PR was created.

UnityPy emitted `UnityVersionFallbackWarning` for the small real bundle (no valid Unity version, fallback `6000.0.58f2`); extraction, apply, reopen, and undo nevertheless succeeded. Git emitted its standard LF-to-CRLF-on-next-touch warning while staging the new adapter and generated index; no mass line-ending conversion or `git add --renormalize` was run, and N-4 parity passed.

## Hosted CI, merge, and cleanup

All Hosted CI results were green on the exact PR head `ee53ef1698e219b1637b374a8df5c2714df70b89`:

- [Headless tests — ubuntu-latest / Python 3.12](https://github.com/ImaterialC/Misora-Editor/actions/runs/52054530427/job/160953100169) — PASS.
- [Headless tests — windows-latest / Python 3.12](https://github.com/ImaterialC/Misora-Editor/actions/runs/52054530427/job/160953099942) — PASS.
- [publish / publish](https://github.com/ImaterialC/Misora-Editor/actions/runs/52054530799/job/160953101100) — PASS.

PR [#77](https://github.com/ImaterialC/Misora-Editor/pull/77) merged at `2026-12-27T04:08:05Z`; `origin/main` was verified at merge SHA `52e933f58a0322ebc1719d9fbf41588f5926acc3`. The task worktree `D:\Misora-Editor-v156-autostory-kyouka-sync`, local feature branch, and remote feature branch were removed after merge. The original `D:\Misora-Editor` working tree was not edited; fetching `origin/main` updated only the shared remote-tracking ref used for merge verification.