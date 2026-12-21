# Option B Slice 3 — Core Implementation Report (ZIP & Web Routes)

- **Date:** 2026-12-21 (WIB)
- **Baseline:** `ImaterialC/Misora-Editor` `main@c9e77d17d8e097746432a4aaf8d638c36c145e19`
- **Working Branch (uncommitted):** `feature/option-b-slice3-zip-web` (branched cleanly off `origin/main`)
- **Plan & Review:** `Misora/Plans/2026-12-21_OPTION_B_Simple_Story_Workflow_Plan.md` (`f64bf49e`), `Misora/Reviews/2026-12-21_OPTION_B_Simple_Plan_Lead_Review.md` (`9734d13a`)
- **Status:** Core coding complete; stopped before tests/chores for Chores Agent handoff.

## Changed Files & Key Functions

- `core/story_workflow.py` (only file modified; zero edits to `__init__.py`, `misora.py`, `ui/`, or `core/story_batch/`):
  - **Shared workpack inspection & preparation:** `_PartInfo`, `_paths_overlap_resolved`, `_inspect_pack`, `_prepare_pack`, `_instructions`, `_send` (preserves Slice 2 4-arg `_send` signature and `Exported`/`Reusing` output; never overwrites existing prompts/responses).
  - **ZIP route:** `_resolve_zip_out`, `_zip_instructions`, `_build_prompt_zip`, `_read_response_zip`.
  - **Web via GitHub MCP (`git` local checkout) route:** `_git`, `_infer_web_repo`, `_validate_web_repo`, `_sync_web_repo`, `_publish_web_prompts`, `_read_web_responses`.
  - **Shared response import:** `_import_responses` (atomically writes validated response bytes into `bundles/<slug>/responses/` only after full structural + completeness validation, then delegates directly to Slice 2 `_install`).
  - **Dispatch & CLI:** `_run_episodes` (backward-compatible `getattr` defaults for existing Slice 2 `Namespace` tests) and `main` (adds `--via {local,zip,web}`, `--zip`, `--zip-out`, `--web-repo-dir` / `MISORA_STORY_WEB_DIR`, `--web-repo` / `MISORA_STORY_WEB_REPO`).

## Key Design Choices

1. **Transport choice (`git` CLI on local checkout vs `gh` CLI):** Kept the recommended `git` CLI transport against `--web-repo-dir` / `MISORA_STORY_WEB_DIR`. On this machine `gh auth status` is logged out while `git 2.51.0` works out of the box with zero embedded PATs/HTTP/DPAPI sprawl and enables 100% offline bare-git-repo E2E tests.
   - Preflight validates repo root match, initialized `HEAD`, branch `main`, clean working tree, `origin` remote, and non-overlap with `--cdn-root`, `--translation-root`, and `--work-dir`.
   - `send --via web` runs `git fetch`/`pull --ff-only` and `git push --dry-run origin main` **before** writing or committing files, checks all existing remote prompts first (byte-identical = idempotent skip; different = fail without overwrite), writes only `Misora/<ID>/part_NNN.prompt.md`, stages/commits only those explicit paths (rolling back staged/new files on add/commit error), and checks `FETCH_HEAD..HEAD` to complete any previously unpushed commit.
   - `scan` remains strictly offline/local-only (zero `git`/network calls even when `MISORA_STORY_WEB_DIR` is set in env).
2. **ZIP export layout & leak prevention:**
   - Default output: `<work-dir>/zips/<ID>.prompts.zip` (single episode) or `<work-dir>/zips/<firstID>_<N>ep.prompts.zip` (multi-episode); explicit `--zip-out` must end with `.zip`, have no reparse points, and must not overlap `--cdn-root`, `--translation-root`, or any `<work-dir>/<7-digit-ID>/` workpack directory.
   - Exported ZIP contains **only** `INSTRUCTIONS.txt` (with zero local machine paths) and `<ID>/part_NNN.prompt.md` files; never includes `manifest.json`, `batch_manifest.json`, `glossary_snapshot*.json`, `part_NNN.input.csif.txt`, or `.unity3d`.
3. **Fail-closed import (ZIP & Web) + intact reusable workpacks:**
   - `_read_response_zip` inspects every central-directory `ZipInfo` (`zf.infolist()`) and rejects encrypted entries, symlinks/special Unix file types, backslashes/traversal/reserved names (`validate_safe_relative_path`), duplicate entries, unexpected/extra files or directories, non-empty directory entries, entry count > `1024`, and both header-declared and actual decompressed sizes exceeding `MAX_AGGREGATE_RESPONSE_BYTES` (1 MiB).
   - `_read_web_responses` rejects symlinks/reparse points, subdirectories/non-regular entries, unexpected files in `Misora/<ID>/responses/`, and files exceeding `MAX_AGGREGATE_RESPONSE_BYTES`.
   - `_import_responses` verifies non-empty route input and full part completeness (combining incoming parts + already-present local parts) **before** writing any file atomically via `write_bytes_atomic`, so an incomplete ZIP, bad archive, or unavailable Web repo leaves the local workpack completely untouched and reusable for any other route.
   - Every imported episode runs the exact Slice 2 `_install` pipeline (Option A `verify_workpacks`, pre-unmasking `_all_dialogue_masked_unchanged`, soft-flag/`review_sha256` gating, `_eligible` recheck, `rebuild_bundles(..., overwrite=False)`, atomic `!!Index.md` splice).
4. **Hygiene & Architecture Locks:** Zero Tk / UnityPy / `misora` / `ui` imports; zero hardcoded personal paths or private repo slugs in committed source; zero `git` execution inside `--translation-root`.

## Verification Status

- **Run:** One BOM-safe in-memory syntax check only:
  - `py -3.12 -B -W error::SyntaxWarning -c "import pathlib; p = pathlib.Path('core/story_workflow.py'); compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec'); print('COMPILE_OK')"` → `COMPILE_OK` (zero `.pyc` generated).
- **Unverified (left for Chores Agent):**
  - Existing headless suite `tests/test_story_workflow_headless_contract.py` and full headless CI suite.
  - New Slice 3 pure-stdlib contract tests (ZIP + Web + CLI validation + hygiene).
  - Real-sample E2E proof across all 3 routes (`local`, `zip`, `web` via local bare git repo) into separate scratch translation destinations.
  - Symbol index regeneration (`MISORA_SYMBOL_INDEX.md`) and `--check` parity.
  - Live remote GitHub MCP write/read smoke test with a harmless sample before declaring live Web ready.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:** `core/story_workflow.py` — added ZIP route (`_resolve_zip_out`, `_zip_instructions`, `_build_prompt_zip`, `_read_response_zip`), Web `git`-checkout route (`_git`, `_infer_web_repo`, `_validate_web_repo`, `_sync_web_repo`, `_publish_web_prompts`, `_read_web_responses`), shared pack/import helpers (`_PartInfo`, `_inspect_pack`, `_prepare_pack`, `_import_responses`), and CLI dispatch in `_run_episodes` / `main`.
- **Test Focus:**
  1. **Same sample answer across all 3 routes** (`local`, `zip`, `web` against a local bare git repo) in three separate scratch `--translation-root` destinations: confirm identical rebuilt/installed `storydata_<ID>.unity3d`, `!!Index.md` `- storydata_<ID> (Misora)` marker, and repeat-install skip.
  2. **ZIP security & strictness:** reject path traversal (`../`, `\`, absolute), Unix symlink entry (`0o120777 << 16`), duplicate central-directory entry, unexpected/extra file or dir (`extra.txt`, `part_001.prompt.md`, `manifest.json`), oversized entry (`> MAX_AGGREGATE_RESPONSE_BYTES`, both header and spoofed-header stream), encrypted entry, and incomplete ZIP (verify local workpack stays untouched & reusable). Confirm exported prompt ZIP contains only `INSTRUCTIONS.txt` (no local paths) and `<ID>/part_NNN.prompt.md`.
  3. **Web bare-git-repo E2E & guardrails:** publish prompts to `Misora/<ID>/part_NNN.prompt.md` on `main`, idempotent re-send without duplicate commit, conflict rejection when remote prompt differs, offline/unreachable remote failure leaving local workpack intact & reusable for `local`/`zip`, dirty worktree / non-`main` branch / overlapping `--web-repo-dir` rejection, `scan` strictly offline (zero `git` invocations even with `MISORA_STORY_WEB_DIR` set), `install --via web` on-demand pull + unexpected/symlink/oversized/missing response rejection + review-retry flow.
  4. **CLI & compatibility:** existing Slice 1–2 tests in `tests/test_story_workflow_headless_contract.py` pass unchanged, CLI mutual exclusion (`--zip` vs `--via`, `--zip-out` only on `send --via zip`, `scan` rejecting route flags), fresh-process zero-Tk/zero-UnityPy import check, and zero personal path / private repo slug hygiene check.
- **Remaining Chores:**
  - Extend `tests/test_story_workflow_headless_contract.py` with pure-stdlib Slice 3 ZIP + Web + bare-git-repo contract tests and run full headless suite (`-B -W error::SyntaxWarning`).
  - Run 3-route scratch E2E proof with the real sample bundle (`7023000.unity3d`) in scratch directories (clean up scratch outputs outside repo).
  - Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` and run its `--check` mode.
  - Verify zero `.pyc` files and clean hygiene, then commit/PR on `feature/option-b-slice3-zip-web` when ready (and separately verify live GitHub MCP access with a harmless sample before declaring live Web ready).
