# v1.5.5 CAT ADV Step 3 — Verification & Delivery Report

**Date:** 2026-12-27  
**Version:** `1.5.5` (`__init__.py`)  
**PR:** [#76](https://github.com/ImaterialC/Misora-Editor/pull/76) (`feat/v155-cat-adv-local-override` → `main`)  
**Branch Head SHA (tested & merged):** `10b82ebaebe2a41512b1b2324246cbb1d134ae5a`  
**Main Merge SHA:** `cccd3ef6144169ee1977232aca305c800bcb26ce`  
**Initial Baseline Confirmed:** `3f5568020fb9c7e9c3c7a9e08420068933e6920a` (`origin/main` drift `0 0`; 5 modified implementation files preserved untouched: `__init__.py`, `core/adv_edits.py`, `core/undo_journal.py`, `misora.py`, `ui/adv_inspector.py`).

---

## 1. Local & Hosted Verification Summary

| Gate / Suite | Environment | Command | Result |
|---|---|---|---|
| **Focused headless (3 modules)** | Windows 11, Python 3.12 (`-B -W error::SyntaxWarning`) | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_stab_w1_05_ast_voice_span tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_pa04_headless_contract` | **92 PASS / 0 SKIP / 0 FAIL / 0 ERROR** (25.384s) |
| **Post-fix `w1b` rerun** (on `10b82eba`) | Windows 11, Python 3.12 (`-B -W error::SyntaxWarning`) | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1b_replace_undo_save_kernel` | **50 PASS / 0 SKIP / 0 FAIL / 0 ERROR** (0.629s) |
| **8 JP bundle cases (`7023000`, `9000003`, `4015001`)** | Windows 11, Python 3.12, disposable copies + actual `save_bundle_story` / `load_bundle_story` / `to_v2_text` / `from_v2_text` | `py -3.12 -B -W error::SyntaxWarning .../scratch/jp_verify.py` | **8/8 PASS**; pre/post input SHA-256 unchanged |
| **Live Windows Tk (`tests.test_v154_adv_live_tk`)** | Native Windows 11 (`dpi=90.0`, `scaling=1.25`, `win=1366x768`) | `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v154_adv_live_tk` | **8 PASS / 0 SKIP / 0 FAIL / 0 ERROR** (43.885s) |
| **Rule 22 (`core.adv_edits`)** | Fresh Python 3.12 process | `py -3.12 -B -W error::SyntaxWarning -c "import sys; from core import adv_edits; ..."` | **PASS** (zero `tkinter`, `UnityPy`, `misora`, `ui`) |
| **N-4 Symbol Index** | Windows 11, Python 3.12 | `py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py` + `--check` | **CHECK PASS** (`docs/architecture/MISORA_SYMBOL_INDEX.md`) |
| **Local `ci-headless` Steps A–E (43 suites)** | Windows 11, Python 3.12 | Step A (239 tracked `.py`), Step B (`PROJECT_STATE.md` 8,893 B ≤ 15,360 B, `AGENTS.md` 5,125 B ≤ 6,144 B, 0 `.pyc`), Step D (batch 1: 219 PASS; batch 2: 329 PASS / 2 SKIP), Step E (0 `.pyc`) | **548 PASS / 2 SKIP / 0 FAIL / 0 ERROR** (split across 2 batches) |
| **Hosted CI (`ubuntu-latest` / Python 3.12.16)** on `10b82eba` | GitHub Actions (`run 52044991143`) | `.github/workflows/ci-headless.yml` (43 suites) | **PASS** (34s) |
| **Hosted CI (`windows-latest` / Python 3.12)** on `10b82eba` | GitHub Actions (`run 52044991143`) | `.github/workflows/ci-headless.yml` (43 suites) | **PASS** (59s) |
| **Hosted CI (`publish / publish`)** on `10b82eba` | GitHub Actions (`run 52044991608`) | Workflow check on PR #76 | **PASS** (42s) |

### JP Bundle Input SHA-256 Fingerprints (Verified Pre & Post)
- `7023000`: `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2`
- `9000003`: `a4db1b0cc3991d3b06346ea26c7f0dcca58de77f658084f63e3a587c0bf92bd6`
- `4015001`: `70ddc276de3262749bb911d6061cfffcc1a8cda03822b08dbbb44a72c43dbefd`

### Live Windows Tk Measurements (`test_08_narrow_dual_view_125_768p_dark_light_spacer_clipping_and_contrast`)
- `Misora Classic (Dark)`: `dpi=90.0`, `scaling=1.25`, `win=1366x768`, `inspector=927x159`, WCAG contrast ≥ 4.5:1, zero clipping.
- `Misora Purple & White`: `dpi=90.0`, `scaling=1.25`, `win=1366x768`, `inspector=927x155`, WCAG contrast ≥ 4.5:1, zero clipping.

---

## 2. All Failures Encountered (Including Fixed)

1. **Test authoring issues during headless extension (fixed before commit):**
   - `TestV155LocalAdvHostKernel` initially referenced `TestV154AdvHostKernel` instead of `TestV154NativeAdvEditing` (`NameError`).
   - `test_pa04_headless_contract.py` called `build_artificial_box_descriptors(doc, bundle=False)` instead of `is_bundle=False`, expected `owner_uid` in box descriptors, called `delete_continuation_box` instead of `delete_artificial_box`, and asserted `len(reopened.boxes) == len(records)` (`5` instead of `3`).
   - `test_stab_w1_05_ast_voice_span.py` compared raw UIDs across binary/v2 round-trips (UIDs are runtime-only and reassigned on parse), used `"101"` for `85` instead of `"36"` / `"02"`, and used `"999"` (valid integer for `36` in `_parse`) instead of `"abc"` for malformed `command_only` test.
   - `test_bugfix_w1b_replace_undo_save_kernel.py` patched non-existent `misora.atomic_write_text` instead of `misora.write_atomic_encoded`, mocked `save_bundle_story` returning `bytes` instead of `int` byte count, and forgot `doc._rebuild_boxes()` before `on_undo()`.
2. **Existing live Tk tests on Step 3 default-Local UI (updated per plan §4–5):**
   - Initial `tests.test_v154_adv_live_tk` failed 2/6 (`test_01` expected `confirm` mapped immediately without selecting `shared_radio`; `test_02` expected current value `Feeling` in `picker` dropdown values). Updated both to select `shared_radio` explicitly and assert current-value exclusion.
3. **Hosted CI `ubuntu-latest` failure on `d9db0648` (fixed in `10b82eba`):**
   - `test_05_eof_plus_one_save_inactive_inject_and_write_failure` failed on `ubuntu-latest` (`run 52042739171`, `548 tests, errors=1, skipped=7`) with `_tkinter.TclError: no display name and no $DISPLAY environment variable` because `misora.py:12079` calls `messagebox.showerror` inside `on_save` when `write_atomic_encoded` raises `OSError("disk full")`. Fixed by patching `misora.messagebox.showerror` in that test; re-pushed as `10b82eba`, after which all 3 hosted CI jobs passed.

---

## 3. Unverified Items

- **Live game-client runtime verification:** Out of scope per owner decision (2026-12-27) and `MANUAL_QA.md`.
- **Native Windows 125% OS display scaling (`GetDpiForWindow == 120`):** Automated live Tk ran with `tk scaling 1.25` at system `dpi=90.0`; native OS 125% DPI remains an optional manual check in `docs/project/MANUAL_QA.md`.
- **Post-merge `main` push CI:** `cccd3ef6144169ee1977232aca305c800bcb26ce` was verified via `git rev-parse origin/main` after PR #76 merge; all hosted CI gates passed on the exact PR head `10b82ebaebe2a41512b1b2324246cbb1d134ae5a`.

---

## 4. Cleanup & Rollback

- **Cleanup completed:** Removed task worktree `D:\Misora-Editor-v155-cat-adv`, deleted local and remote branch `feat/v155-cat-adv-local-override`, and protected all other worktrees and original JP bundle inputs.
- **Rollback:** Disable `adv_command_editing` in Options -> Appearance for immediate containment; use session Undo before closing to remove exact inserted records; restore verified backups with matching artificial-box registry entries for persisted data; or revert merge `cccd3ef6144169ee1977232aca305c800bcb26ce` on `main` if needed. Never infer or delete presumed setter pairs after reopen (D10).
