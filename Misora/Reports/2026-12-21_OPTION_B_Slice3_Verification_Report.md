# Option B Slice 3 — Verification Report (Escalated: 1 Production Bug in `_read_response_zip`)

- **Date:** 2026-12-22 (WIB)
- **Source Repo:** `D:\Misora-Editor` on `feature/option-b-slice3-zip-web` (`HEAD` = `c9e77d17d8e097746432a4aaf8d638c36c145e19`, **uncommitted & NOT pushed** per mismatch rule)
- **Core Handoff Report:** `Misora/Reports/2026-12-21_OPTION_B_Slice3_Core_Implementation_Report.md` (`1828de9bd0d37ba5885de32a5e5473619a00b317`)
- **Verdict:** **BLOCKED — 1 genuine production-logic bug found in `core/story_workflow.py` (`_read_response_zip`).** Stopped without committing/pushing `ImaterialC/Misora-Editor`.

## Root Cause (1-Line Fix Needed for Smart Agent)

In `core/story_workflow.py:413`, `_read_response_zip()` reads:

```python
raw_name = info.filename
```

On Windows Python 3.12, `zipfile.ZipFile` silently normalizes backslashes (`\`) to forward slashes (`/`) in `ZipInfo.filename` when parsing the central directory, while preserving the raw archive header string in `ZipInfo.orig_filename`:

```text
filename: 'a/b.txt' orig: 'a\\b.txt'
```

As a result, a ZIP archive containing literal backslashes (`0000005\responses\part_001.response.txt`) bypasses `validate_safe_relative_path(raw_name)` on Windows and is accepted instead of raising `ValueError`.

**Minimal fix:** check `info.orig_filename` (e.g., `raw_name = info.orig_filename` or reject if `"\\" in info.orig_filename` / `info.orig_filename != info.filename`).

## Real-Program 3-Route Disposable UnityPy E2E (`PASS`)

Executed via `story.bat` (`py -3.12 -B -m core.story_workflow`) inside a disposable temp directory (cleaned up afterward) using read-only fixtures `D:\A\Misora\sample\7023000.unity3d` and `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json` (`156725` bytes), with three separate scratch translation roots (`tl_local/`, `tl_zip/`, `tl_web/`) and a local bare git remote + publisher/worker clones:

- **Source bundle SHA-256 unchanged:** `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2` (before == after).
- **Local route:** `send 7023000 --via local` -> place `5174`-byte EN translated `part_001.response.txt` (slug `7023000_cd57039e`) -> `install 7023000` -> `Installed [Misora]`; repeat install -> `Skipped: Installed [Misora]`.
- **ZIP route:** `send 7023000 --via zip` exported **only** `['7023000/part_001.prompt.md', 'INSTRUCTIONS.txt']` (`leak_free=True`, zero local paths, zero manifests/glossary/inputs/`.unity3d`). Empty ZIP rejected with workpack intact. Valid response ZIP -> `install 7023000 --zip result.zip` -> `Installed [Misora]`; repeat install -> `Skipped: Installed [Misora]`.
- **Web route (local bare git repo):** `send 7023000 --via web` committed `Misora/7023000/part_001.prompt.md` on `main` (`57a52066`). Repeat `send --via web` created no duplicate commit. `scan` succeeded offline with `MISORA_STORY_WEB_DIR` set and an unreachable `origin`. Unreachable `install --via web` failed cleanly leaving the local workpack intact. Worker clone committed `Misora/7023000/responses/part_001.response.txt` -> `install 7023000 --via web` -> `Installed [Misora]`; repeat install -> `Skipped: Installed [Misora]`.
- **3-route output parity:** Reopening all three installed `storydata_7023000.unity3d` bundles with UnityPy confirmed identical content (`33` boxes) and **identical SHA-256 prefix** `50a224bddaab` (`sha_local=50a224bddaab sha_zip=50a224bddaab sha_web=50a224bddaab`), plus single `- storydata_7023000 (Misora)` under `## Misora` in each `!!Index.md`.

## Unit / Contract Tests (`tests.test_story_workflow_headless_contract`)

Command: `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_story_workflow_headless_contract` (Python 3.12, Windows):

- **Result:** `Ran 16 tests in 2.346s — FAILED (failures=1)`
- **15 PASS:** All existing Slice 1–2 tests, plus new Slice 3 tests for:
  - leak-free prompt ZIP & `--zip-out` validation/overlap
  - ZIP rejection of `../` traversal, absolute `/`, Unix symlink (`0o120777 << 16`), duplicate central-directory entry, unexpected file & directory, non-empty directory, encrypted central-header entry, header-oversized (`> 1 MiB`), spoofed-header streamed-oversized (`> 1 MiB`), and incomplete multi-part ZIP leaving workpack intact
  - bare-git-repo Web lifecycle (`Misora/<ID>/` publish on `main`, idempotent re-send, conflict rejection without overwrite, missing/unexpected/oversized response rejection, dirty worktree / non-`main` / overlapping `--web-repo-dir` rejection, unreachable remote leaving workpack intact, offline `scan` with `MISORA_STORY_WEB_DIR` set)
  - CLI route flag mutual exclusion
- **1 FAIL (reproduces the real bug above):** `test_read_response_zip_rejects_unsafe_duplicate_extra_encrypted_and_oversized` — `AssertionError: ValueError not raised : backslash`.

## Not Run / Deferred Due to Stop Rule

- `tools/generate_symbol_index.py` refused to run while `core/story_workflow.py` has uncommitted edits (`exit 2`), as expected before commit.
- Full 40-suite headless CI was paused after the failure in `tests.test_story_workflow_headless_contract`.
- `D:\Misora-Editor` remains uncommitted on `feature/option-b-slice3-zip-web` (`M core/story_workflow.py`, `M docs/architecture/ARCHITECTURE.md`, `M tests/test_story_workflow_headless_contract.py`).
- Pre-existing `.pyc` count check reported `78` `.pyc` files already present in the checkout (all runs in this pass used `-B`).

## Next Step (Smart Agent)

Fix `raw_name = info.orig_filename` in `core/story_workflow.py:413` (rejecting literal backslashes on Windows as well as POSIX), then re-run `tests.test_story_workflow_headless_contract`, commit, run `tools/generate_symbol_index.py` + `--check`, run the full 40-suite headless CI, and push `feature/option-b-slice3-zip-web`.
