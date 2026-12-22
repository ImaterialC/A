# Option B CLI-First Recursive `RedirectedResources/` & UX — PR #62 Exact-HEAD Lead Audit (`b6ebbb68`)

- **Date:** 2026-12-22 (WIB)
- **Repository:** `ImaterialC/Misora-Editor`
- **PR:** `#62` (`fix/option-b-cli-subfolder-ux` -> `main`)
- **Base SHA:** `3922b784082ec11037dc8e9fa183c5d8ee0b0d66`
- **Audited Exact HEAD SHA:** `b6ebbb6893b54bdd51c33f89f54f0baac47fc96b`
- **Commits in PR:**
  1. `f9edc68eba4d522e7677640f15d0a8e9b48318b5` (`fix(story-workflow): recursive RedirectedResources scanning, Auto/Misora target, and zero-friction CLI UX`)
  2. `b6ebbb6893b54bdd51c33f89f54f0baac47fc96b` (`docs: regenerate Misora N-4 symbol index`)
- **Verdict:** **PASS — READY TO SQUASH-MERGE** (Hard Gate satisfied on exact HEAD `b6ebbb68`).

---

## 1. Diff & Scope Audit (7 Changed Files)

1. **`core/story_workflow.py` (+991 / -397):**
   - **Recursive `RedirectedResources/` indexing (`_scan_redirected_resources`, `_classify_resource_path`):** drops all `!!Index.md` and `.gitignore` `##CR ignore` requirements; walks `RedirectedResources/**` with `followlinks=False`, skipping dot-dirs, `_disabled`, `_backup`, symlinks/reparse points, non-7-digit bundles (excluding `storydata_movie_*`), and isolating 0-byte bundles into `zero_byte_warnings`. Ranks matches per `PrincessRedirector 2.0.0` default priority (`., Manual, Global, *, Auto` + `(depth, rel_path.casefold())`), classifies `Legacy_Global/` & `Global/` as `Global`, `Manual/**` as `Manual`, configured `output_subdir` (`Auto/Misora`) as `Misora`, other `Auto/` as `Auto`, and root/`*` as `Custom`, surfacing shadowed duplicates in `Story.detail` and `Inventory.duplicate_count`.
   - **Subfolder install & collision guards (`validate_output_subdir`, `_resolve_target_path`, `_eligible_reason`, `_install_episode`):** rejects empty, `.`, rooted `/...`, drive-letter, traversal, dot-prefixed, and ignored-folder `output_subdir` values (`rstrip("/")` preserves rooted-path rejection); re-scans live `RedirectedResources/` right before `rebuild_bundles(..., out_path=target, overwrite=False)` to write `RedirectedResources/Auto/Misora/storydata_<ID>.unity3d` with zero index writes, skipping already-installed episodes anywhere in the tree and refusing to collide with 0-byte files.
   - **Zero-friction CLI config & auto-discovery (`load_misora_config`, `save_workflow_config`, `discover_workflow_paths`, `resolve_workflow_paths`):** implements `CLI > MISORA_* env > saved misora_config.json > safe auto-discovery > defaults` (`story_work/`, `Auto/Misora`) with `--config` and `--no-config` for hermetic runs; preserves unrelated `misora_config.json` keys atomically; never auto-guesses `web_repo_dir`, `web_repo`, or ambiguous sibling directories; zero hardcoded personal paths or private slugs.
   - **Consolidated API & CLI UX (`_emit_batch_outcome`, `_print_inventory`, `_run_launcher`, `main`):** routes CLI `send`/`install` directly through `send_stories()`/`install_stories()`, adds `config` subcommand (`--show`, `--save-detected`, `--clear`), replaces 9,500-row wall default `scan` with compact actionable output + `--all`/`--status`/`--origin`/`--search`/`--limit`/`--summary`, and adds a 4-option interactive TTY launcher on no-arg `story.bat`.
2. **`story.bat` (+2):** adds UTF-8 console init (`chcp 65001 >nul 2>&1`, `set "PYTHONUTF8=1"`).
3. **`.gitignore` (+1):** ignores local `story_work/`.
4. **`ui/dialogs/story_workflow.py` (+44 / -9):** minimal sync — inherits auto-discovered paths + default `work_dir` + `output_subdir`, removes retired `Translated / Not installed`, adds `Auto`/`Custom` origins and duplicate/0-byte counters, and fixes PR #61 audit nit restoring `ttk.Combobox` widgets to `state="readonly"` in `_set_busy(False)`.
5. **`tests/test_story_workflow_headless_contract.py` (+272 / -219):** updates contract coverage to recursive `RedirectedResources/`, `Auto/Misora/`, duplicate/0-byte/ignored-dir guards, config/auto-discovery precedence, `config` subcommand, compact `scan` filters, and consolidated API while keeping 40 CI suites, `GIT_CONFIG_*` isolation, zero Tk/UnityPy, and zero personal paths.
6. **`docs/architecture/ARCHITECTURE.md` (+2 / -2):** updates Option B CLI-first & Slice 4 ownership descriptions.
7. **`docs/architecture/MISORA_SYMBOL_INDEX.md` (+110 / -98):** regenerated N-4 index (`--check` PASS on `b6ebbb68`).

---

## 2. Governance & Hygiene Checks

- `__init__.py` (`__version__ = "1.4.15.38"`), `misora.py`, `core/story_batch/`, `core/glossary_plugin/`, and Hosted CI 40-suite count untouched.
- Zero hardcoded personal paths or private repo slugs in any committed file (`test_committed_source_has_no_personal_paths` covers `core/story_workflow.py`, `story.bat`, `.gitignore`, `ui/dialogs/story_workflow.py`).
- Zero tracked `.pyc` files.

---

## 3. Verification Matrix (Exact HEAD `b6ebbb68`)

- **Hosted CI — 3/3 SUCCESS:**
  - `Headless tests / ubuntu-latest / Python 3.12` (Run `#50936507899`, Job `#157241634090`): **PASS**
  - `Headless tests / windows-latest / Python 3.12` (Run `#50936507899`, Job `#157241633359`): **PASS**
  - `publish / publish` (Run `#50936508750`, Job `#157241635825`): **PASS**
- **Local Windows 11 / Python 3.12 (`ImaterialC/A@6671374e`):**
  - Live read-only CLI (`D:\CDN` + `C:\[Gacha]\PriconneRe-TL`, zero flags, zero `!!Index.md`): **PASS** (`9,542` total = `2,367` Global, `4` Manual, `7,163` Untranslated, `8` Source missing in `952 ms`; `PriconneRe-TL` clean).
  - Disposable `7023000.unity3d` 3-route E2E (`local`, `zip`, bare-git `web`, zero `!!Index.md`/`.gitignore`): **PASS** (`Auto/Misora/storydata_7023000.unity3d` `8,528 B`, protection & duplicate shadowing verified).
  - Full 40-suite headless CI: **PASS** (`433` tests: `432 PASS, 1 SKIP, 0 FAIL, 0 ERROR`), BOM-safe compile `214` tracked `.py` files **PASS**, N-4 `--check` **PASS**.

---

## 4. Transparent Unverified Items (Manual QA, Non-Blocking)

- Live Windows terminal interactive check of `story.bat` TTY menu and native Windows Light/Dark 125% DPI visual check of `Tools -> Story Translation...`.
- Live in-game playback verification of a rebuilt `RedirectedResources/Auto/Misora/storydata_*.unity3d` bundle under `PrincessRedirector 2.0.0`.
- Outside Misora (optional): renaming `Legacy_Global/` -> `Global/` in `PriconneRe-TL` or adding `Legacy_Global` to `PrincessRedirector.cfg` `FolderPriorityOrder` if desired.

---

## 5. References (`ImaterialC/A`)

- Plan: `Misora/Plans/2026-12-22_OPTION_B_CLI_Subfolder_And_UX_Plan.md` (`487ca64e`)
- Core Report: `Misora/Reports/2026-12-22_OPTION_B_CLI_Subfolder_Core_Report.md` (`22930bec`)
- Verification Report: `Misora/Reports/2026-12-22_OPTION_B_CLI_Subfolder_Verification_Report.md` (`6671374e`)
