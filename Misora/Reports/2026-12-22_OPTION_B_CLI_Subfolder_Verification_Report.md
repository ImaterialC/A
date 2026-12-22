# Option B CLI-First Recursive `RedirectedResources/` & UX — Verification Report

- **Date:** 2026-12-22
- **Target Repo / Branch:** `ImaterialC/Misora-Editor` (`fix/option-b-cli-subfolder-ux`, base `origin/main` @ `3922b784082ec11037dc8e9fa183c5d8ee0b0d66`)
- **Pushed HEAD SHA:** `b6ebbb6893b54bdd51c33f89f54f0baac47fc96b`
  - `f9edc68eba4d522e7677640f15d0a8e9b48318b5` — `fix(story-workflow): recursive RedirectedResources scanning, Auto/Misora target, and zero-friction CLI UX`
  - `b6ebbb6893b54bdd51c33f89f54f0baac47fc96b` — `docs: regenerate Misora N-4 symbol index`
- **Core Handoff Report:** `Misora/Reports/2026-12-22_OPTION_B_CLI_Subfolder_Core_Report.md`
- **Status:** **PASS — PUSHED TO `origin/fix/option-b-cli-subfolder-ux`** (ready for PR review; no PR opened or merged).

## 1. Real-Program Live Read-Only CLI Proof (`D:\CDN` + `C:\[Gacha]\PriconneRe-TL`)

- `py -3.12 -B -W error::SyntaxWarning -m core.story_workflow config` (zero flags/env vars):
  - `cdn_root           [auto   ] D:\CDN [ok]`
  - `translation_root   [auto   ] C:\[Gacha]\PriconneRe-TL [ok]`
  - `manifest           [unset  ] (unset)`
  - `work_dir           [default] D:\Misora-Editor\story_work [will create on send]`
  - `output_subdir      [default] Auto/Misora`
  - `web_repo_dir       [unset  ] (unset)`
  - `web_repo           [unset  ] (unset)`
- `py -3.12 -B -W error::SyntaxWarning -m core.story_workflow scan` (zero `!!Index.md`, zero flags):
  - `Manifest: D:\CDN\manifests\10071810\storydata2_assetmanifest`
  - `Install target: src/BepInEx/Translation/en/RedirectedResources/Auto/Misora/`
  - `Total: 9542`
  - `Local sources: 9533`
  - `Installed [Global]: 2367` (`Legacy_Global/`)
  - `Installed [Manual]: 4` (`Manual/KururuX/`)
  - `Source missing [-]: 8`
  - `Untranslated [-]: 7163`
  - Runtime: `952 ms`
- `scan --status Untranslated --search 7023000`: returned `7023000	Untranslated	-	present`.
- **Write isolation:** `git -C "C:/[Gacha]/PriconneRe-TL" status -sb` clean (`## master...origin/master`) before and after all runs.

## 2. Disposable `7023000.unity3d` 3-Route E2E Proof (`story.bat` + live `glossary.json`)

All runs executed inside isolated temporary directories containing `Legacy_Global/storydata_0000011.unity3d` and `Manual/KururuX/storydata_1419001.unity3d`, with **no** `!!Index.md` and **no** `.gitignore`:

- `PASS [protection]`: `0000011` (`Legacy_Global/`) and `1419001` (`Manual/KururuX/`) skipped cleanly without overwriting.
- `PASS [local]`: `send 7023000 --via local` -> translated response -> `install 7023000` -> rebuilt `Auto/Misora/storydata_7023000.unity3d` (`8528 B`), zero `!!Index.md`/`.gitignore` created, repeat install skipped as `Installed [Misora]`, post-workpack-deletion `scan` still reported `Installed [Misora]`.
- `PASS [duplicate]`: adding `Manual/KururuX/storydata_7023000.unity3d` caused `scan` to report `Manual` winning with `(duplicates: Auto/Misora/storydata_7023000.unity3d)`.
- `PASS [zip]`: `send 7023000 --via zip` -> returned response ZIP -> `install 7023000 --zip` -> rebuilt `Auto/Misora/storydata_7023000.unity3d` (`8528 B`), repeat skip & post-delete scan OK.
- `PASS [web]`: `send 7023000 --via web` against local bare git repo -> committed worker responses to `main` -> `install 7023000 --via web` -> rebuilt `Auto/Misora/storydata_7023000.unity3d` (`8528 B`), repeat skip & post-delete scan OK.

## 3. One-Line Fix Caught by Contract Suite

- `core/story_workflow.py` (`validate_output_subdir`): changed `.strip("/")` to `.rstrip("/")` so rooted absolute paths like `"/abs"` are rejected instead of normalized to `"abs"` (while trailing slashes like `"Auto/Misora/"` remain accepted).
- `tests/test_story_workflow_headless_contract.py`: updated for recursive `RedirectedResources/`, `Auto/Misora/`, duplicate/0-byte/ignored-dir rules, config/auto-discovery precedence, `config` subcommand, compact `scan` filters, and consolidated `send_stories()`/`install_stories()` (`16/16` PASS). Preserved Git `GIT_CONFIG_*` isolation and zero personal paths.
- `docs/architecture/ARCHITECTURE.md`: updated Option B CLI-first and Slice 4 dialog rows.

## 4. Verification Matrix (Committed HEAD `b6ebbb68`)

- **Step A (BOM-safe in-memory compile):** `COMPILE PASS: 214 tracked Python files`
- **Step B (Hygiene size guards):** `HYGIENE_SIZE_OK` (`PROJECT_STATE.md` <= 15,360 B, `AGENTS.md` <= 6,144 B); `0` tracked `.pyc` files (`87` pre-existing gitignored local `.pyc` files in working folder; all commands run with `-B`).
- **Step C (N-4 symbol index parity):** `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md`
- **Step D (Full 40-suite headless CI):** `Ran 433 tests in 18.503s — OK (skipped=1)` (`432 PASS, 1 SKIP, 0 FAIL, 0 ERROR`).
- **Invariants:** `__init__.py` untouched (`1.4.15.38`), `core/story_batch/` untouched, `core/glossary_plugin/__init__.py` untouched, Hosted CI suite count remains `40`.

## 5. Remaining Manual / Non-Blocking Items

- Hosted GitHub Actions run after PR is opened (`ubuntu-latest` + `windows-latest`).
- Native Windows visual check of `Tools -> Story Translation...` (Light/Dark, 125% DPI) and in-game playback of a rebuilt `Auto/Misora/storydata_*.unity3d` bundle under `PrincessRedirector 2.0.0`.
- Optional follow-up outside Misora: rename `Legacy_Global/` -> `Global/` in `PriconneRe-TL` or add `Legacy_Global` to `FolderPriorityOrder` in `PrincessRedirector.cfg`.
