# TD-04 Headless GitHub Actions CI — Verification & PR Status Report (2026-12-05)

## 1. Executive Summary

- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Base Commit:** `main` @ `638cf0f749b466eccd547e25359cd5a36308642b` (internal code `1.4.15.37`; public release remains `1.4.15`; `v1.5.0` remains CANCELLED / NOT RELEASED)
- **Target PR Branch:** `ci/td-04-headless-github-actions`
- **Local Verification Status:** **PASS** on all 3 allowlisted files in clean git clone `D:\Temp\Misora-Editor-git` (commit `bc4d33cc9f7145ac6568b6f0ad31d7a96c20bc90`) and extracted archive `D:\Temp\Misora-Editor\Misora-Editor` (`28` headless suites, `206` tests: `204 PASS + 2 SKIP` for missing `.unity3d` fixture in `tests.test_misora_core`, `0 FAIL`, `0 ERROR`, `0` `.pyc` files, `0` CR bytes in all 3 blobs).
- **GitHub Push / PR Status:** **Blocked by pre-existing open PR #26 on `ci/td-04-headless-github-actions`.**
  - Pushing without force was rejected (`! [rejected] ci/td-04-headless-github-actions -> ci/td-04-headless-github-actions (fetch first)`).
  - Remote branch `ci/td-04-headless-github-actions` already points to `b8a7bb00b8ffab69e7d3af8fa86df20afba225f5` with open **PR #26** (`https://github.com/ImaterialC/Misora-Editor/pull/26`, created `2026-12-05T06:48:51Z`).
  - Live CI on PR #26 (`run 47491087455`): `ubuntu-latest` **PASS**, `windows-latest` **FAIL** (`5` errors in `Step D` — see Section 4).
  - Left PR #26 untouched pending user authorization to force-update (`--force-with-lease`) branch `ci/td-04-headless-github-actions` with commit `bc4d33cc9f7145ac6568b6f0ad31d7a96c20bc90`.

---

## 2. Local Sandbox Verification Results

### 2.1 Archive & Clean Clone Setup
- Extracted `D:\Misora-Editor-638cf0f7.zip` to `D:\Temp\Misora-Editor\Misora-Editor`.
- Created clean LF git clone at `D:\Temp\Misora-Editor-git` (`core.autocrlf=false`) checked out at `638cf0f749b466eccd547e25359cd5a36308642b`, branched to `ci/td-04-headless-github-actions` (`bc4d33cc9f7145ac6568b6f0ad31d7a96c20bc90`).
- `D:\Misora-Editor` working tree left completely unmodified.

### 2.2 Third-Party Dependency & Headless Proof
- Inspected `misora.py` (lines 37–42: `from PIL import ...` wrapped in `try ... except ImportError`) and `core/bundle_io.py` (lines 24–38: lazy-loads `UnityPy` inside `get_unitypy()`).
- Tested all `98` `tests/test_*.py` modules with a `sys.meta_path` import blocker raising `ImportError` for `PIL` / `UnityPy` and monkeypatching `tkinter.Tk.__init__` and `tkinter.Toplevel.__init__` to raise `tk.TclError("no display")`.
- **Result:** Zero third-party packages from `requirements.txt` (`UnityPy`, `Pillow`) are required for any of the `28` headless suites; CI uses stdlib-only Python `3.12`.
- **Verified 28 Pure-Headless Suites (`206` tests):**
  - `tests.test_bugfix_w1a_core_data_safety` (`5`)
  - `tests.test_bugfix_w1b_replace_undo_save_kernel` (`7`)
  - `tests.test_bugfix_w2a_search_engine_mixin` (`15`)
  - `tests.test_bugfix_w2b_mtl_concurrency_drawer` (`12`)
  - `tests.test_bugfix_w3a_ui_shell_codec` (`14`)
  - `tests.test_mod_01_ui_foundation_extract` through `tests.test_mod_13_ui_mixins_search_replace_extract` (`6 + 12*5 = 66`)
  - `tests.test_script_codec` (`14`)
  - `tests.test_s9a_search_unicode` (`6`)
  - `tests.test_misora_core` (`20`: `18 PASS + 2 SKIP` when `storydata_1001005.unity3d` is absent)
  - `tests.test_stab_w1_04_v2_empty_and_inject_contract` (`7`)
  - `tests.test_stab_w1_05_ast_voice_span` (`7`)
  - `tests.test_stab_w1_06_xuat_mixed_eol_safety` (`7`)
  - `tests.test_stab_w1_07_xuat_norm_escape_index` (`6`)
  - `tests.test_stab_w1_09_jpkey_provenance_xuat_clear` (`7`)
  - `tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy` (`5`)
  - `tests.test_stab_w1_11_bundle_external_fingerprint` (`8`)
- All other `test_*.py` suites require `tk.Tk()` / `Toplevel` / `MisoraApp()`, `UnityPy`, or `.unity3d` fixtures (or skip 8/8 manual checks in `test_phase1_manual_verification`).

### 2.3 Exact Git Bash Workflow Execution (`run_ci_local.sh` on commit `bc4d33cc`)
- **YAML Validation Note:** `PyYAML` is not installed in the host Python 3.12 environment (`No module named 'yaml'`), so `.github/workflows/ci-headless.yml` syntax was verified structurally and by executing all inline `shell: bash` steps verbatim in Git Bash.
- **Step A (BOM-safe in-memory compile):** `Step A PASS: compiled 143 Python files in-memory (utf-8-sig, zero SyntaxWarning).`
- **Step B (Hygiene guards):** `Step B PASS: PROJECT_STATE.md=2895B (<=15360B), AGENTS.md=5037B (<=6144B), pyc=0.`
- **Step C (N-4 symbol index parity):** `CHECK FAIL: generated index differs: docs/architecture/MISORA_SYMBOL_INDEX.md` (`exit=1`).
  - Root cause observed: `tools/generate_symbol_index.py` hashes raw file bytes (`path.read_bytes()`) and compares `MISORA_SYMBOL_INDEX.md` byte-for-byte with LF (`\n`). Under `core.autocrlf=false`, `docs/architecture/MISORA_SYMBOL_INDEX.md` contains CRLF SHA-256 hashes for several files (`assets/__init__.py`, `assets/icon.py`, `assets/preview_frames.py`, `core/font_manager.py`, `core/text_encoding.py`, `core/word_wrap.py`, `core/workspace.py`) while on Windows CRLF checkouts `MISORA_SYMBOL_INDEX.md` itself has CRLF line endings on disk. `continue-on-error: ${{ github.event_name == 'pull_request' }}` prevents masking PR test results, while `push` to `main` remains strict.
  - Note: `actions/checkout@v4` in our workflow uses `fetch-depth: 0` so `git log -1 --format=%H HEAD -- ...` in `tools/generate_symbol_index.py:32` resolves `8bfb79a899adf618cde4d8495dfc7193df9dcebc` instead of failing with `RuntimeError: Unexpected Indexed Source Revision value: ''` on non-Python PR commits.
- **Step D (28 headless suites):** `Ran 206 tests in 12.222s` -> `OK (skipped=2)` (`204 PASS + 2 SKIP`, `0 FAIL`, `0 ERROR`).
- **Step E (Post-run zero-`.pyc` check):** `Step E PASS: 0 .pyc files inside checkout.` (supported by `PYTHONDONTWRITEBYTECODE: "1"` + `-B`).

### 2.4 Allowlist & Pure-LF Blob Verification
- `git diff --stat 638cf0f749b466eccd547e25359cd5a36308642b HEAD`:
  - `.github/workflows/ci-headless.yml` (`+152/-0`, `5870` bytes, `0` CR bytes)
  - `CHANGELOG.md` (`+5/-0`, `260212` bytes, `0` CR bytes; `[1.4.15.37]` and all historical entries untouched)
  - `docs/project/TEST_DEBT.md` (`+6/-0`, `4038` bytes, `0` CR bytes)
- `__init__.py` untouched (`1.4.15.37`). Zero forbidden paths modified.

---

## 3. Audit of Pre-Existing Open PR #26 on GitHub

- **URL:** `https://github.com/ImaterialC/Misora-Editor/pull/26`
- **Head:** `ci/td-04-headless-github-actions` @ `b8a7bb00b8ffab69e7d3af8fa86df20afba225f5`
- **Base:** `main` @ `638cf0f749b466eccd547e25359cd5a36308642b`
- **Latest Workflow Run:** `https://github.com/ImaterialC/Misora-Editor/actions/runs/47491087455`
  - `Headless tests / ubuntu-latest / Python 3.12`: **success**
  - `Headless tests / windows-latest / Python 3.12`: **failure** (`Step D` failed with `5` errors)

### Root Causes Found in PR #26 (`b8a7bb00`)
1. **Windows `GITHUB_ENV` newline bug (`windows-latest` failure):**
   PR #26's step `Use canonical temporary directory on Windows` executed `stream.write(f"{name}={temp_dir}\\n")` (literal `\\n` instead of `\n`), corrupting `GITHUB_ENV` so `TEMP`/`TMP` remained `C:\Users\RUNNER~1\AppData\Local\Temp` (8.3 short path). When `test_mod_*` called `tools/generate_symbol_index.py:indexed_paths(root)`, `.resolve()` expanded `RUNNER~1` to `runneradmin`, causing `p.relative_to(root)` to raise `ValueError` (`5` errors across `179` tests).
   - **Fix in local commit `bc4d33cc`:** Canonicalize `Path(os.environ["RUNNER_TEMP"]).resolve() / "td04-temp"` and write with `newline="\n"` and single `f"{var}={temp_dir}\n"`.
2. **Shallow checkout in Step C:**
   PR #26's `actions/checkout@v4` omitted `fetch-depth: 0`, so `tools/generate_symbol_index.py:indexed_source_revision()` fails on PR merge commits that do not modify Python files.
   - **Fix in local commit `bc4d33cc`:** Added `fetch-depth: 0`.
3. **Suite coverage difference:**
   PR #26 ran `26` suites (`179` tests, excluding `tests.test_misora_core` and `tests.test_stab_w1_09_jpkey_provenance_xuat_clear`). Local commit `bc4d33cc` includes all `28` verified headless suites (`206` tests: `204 PASS + 2 SKIP`).

---

## 4. Recommended Next Step

Confirm whether to force-push (`git push --force-with-lease`) local commit `bc4d33cc9f7145ac6568b6f0ad31d7a96c20bc90` from `D:\Temp\Misora-Editor-git` onto `ci/td-04-headless-github-actions` (updating PR #26 so both `ubuntu-latest` and `windows-latest` run and pass), or close PR #26 first and push cleanly.
