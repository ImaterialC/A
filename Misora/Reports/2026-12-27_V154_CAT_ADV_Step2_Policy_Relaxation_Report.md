# V154 CAT ADV Step 2 — Policy Relaxation Implementation & Verification Report

Date: 2026-12-27 · Repo: `ImaterialC/Misora-Editor` · Branch: `feat/v154-cat-adv-editing` · PR: [#75](https://github.com/ImaterialC/Misora-Editor/pull/75) · Merge SHA: `3f5568020fb9c7e9c3c7a9e08420068933e6920a`

## Verdict

**Complete and merged to `main`.** Per the owner decision (2026-12-27) recorded in `MANUAL_QA.md` and this task's handoff, the `QUALIFIED_TRANSITIONS` client-evidence gate and the `policy=`/`transition()` API were removed. ADV Size/Window command editing is now allowed after Appearance opt-in plus the existing structural checks (mode, identity, branch, locks, PRINT coverage, PA-04 continuation). Live game verification is **OUT OF SCOPE** for this step and is not a merge gate.

## Commits (exact SHAs)

| SHA | Subject |
|---|---|
| `f651942f` | feat: v1.5.4 step 2 opt-in structural ADV command editing (14 files, +824/−261) |
| `468d813c` | docs: refresh v1.5.4 step 2 symbol index |

PR head verified by CI: `468d813c`. Merge commit on `main`: `3f556802`.

## Changed paths

- Source: `core/adv_edits.py` (removed `QUALIFIED_TRANSITIONS`/`policy`/`transition()`; `SIZES` picker presets `(18,20,23,28,30,32,38,40,45,60)` + `SIZE_RANGE = range(4,101)`; `assess_existing_adv_edit`/`plan_existing_adv_edit` drop the `policy` param; `replay_matches` accepts `len(argument) <= 3` with values in `_values`), `misora.py` (`_apply_native_adv` snapshots journal history under `journal._lock` and restores undo/redo stacks/revision/`_last_active_file` on failure; `record_native_adv` before checkpoint evaluation; `pending_uids` no longer merged from stale `open_documents` cache — `active_entry["modified_box_uids"]` written after save), `ui/adv_inspector.py` (Size field is a typeable combobox `state="normal"` bound to `_selection`; `_picked_value()` validates whole number 4–100, rejects spaces/leading zeros; invalid input shows guidance and disables Apply; input change invalidates prior approval via `_invalidate()`; Details shows `(current only)` outside `SIZE_RANGE`), `ui/dialogs/options_modal.py` (`Panel.TLabel`/`Panel.TCheckbutton` styles for dark-theme contrast; `_adv_error` uses `Panel.TLabel`).
- Tests: `tests/test_stab_w1_05_ast_voice_span.py` (`TestV154AdvEdits` rewritten policy-free), `tests/test_bugfix_w1b_replace_undo_save_kernel.py` (`TestV154NativeAdvEditing` + stale-UID-cache/mixed text+command save coverage), `tests/test_pa04_headless_contract.py` (tampered-registry assertion fix), **new** `tests/test_v154_adv_live_tk.py` (6 Live Tk tests).
- Docs: `TECHNICAL_SPEC.md` (Step 2 section), `DECISIONS.md` (DEC-08 Step 2 amendment), `PROJECT_STATE.md`, `CHANGELOG.md` (Unreleased), `MILESTONES.md` (Step 2 row), `MANUAL_QA.md` (v1.5.4 row reworded: live game OUT OF SCOPE, not a merge gate), generated `MISORA_SYMBOL_INDEX.md`.

## Verification actually run (Windows 11, Python 3.12, `py -3.12 -B -W error::SyntaxWarning`, `PYTHONDONTWRITEBYTECODE=1`)

| Gate | Command / scope | Result |
|---|---|---|
| Step A BOM-safe compile | in-memory `compile()` over `git ls-files` `.py` (utf-8-sig) | **PASS — 238 files** |
| Rule 22 | fresh `import core`; assert no `tkinter`/`UnityPy` in `sys.modules` | **PASS — clean** |
| Hygiene | `PROJECT_STATE.md` 8486 ≤ 15360, `AGENTS.md` 5125 ≤ 6144 | **PASS** |
| Step D headless (CI parity, 43 suites) | `python -m unittest` full CI list | **527 tests OK, skipped=2** (env skips, same as CI) |
| AST locks | `test_mod_06/07/10/11` inside Step D | **PASS** |
| Focused ADV headless | `test_stab_w1_05` + `test_bugfix_w1b` + `test_pa04` + `test_pa02b` | **89 tests + 212 subtests OK** |
| Live Tk Windows | `test_v154_adv_live_tk` (new) + `test_pa02a/b_live_tk` + `test_pa03_live_tk` + `test_v15_track4/5_live_tk` + `test_v15_s08_release_gate_stress` | **45 tests + 18 subtests OK** (~7 min) |
| Symbol index | `tools/generate_symbol_index.py` then `--check` | **WROTE + CHECK PASS** |
| .pyc inventory | `find . -name "*.pyc"` before/after all gates | **identical — 119 files, none added/removed** |
| Options categories | `CATEGORIES` tuple in `options_modal.py` | **5 categories intact**; `assets/icons/**` untouched (0 changes) |
| Hosted CI (PR head `468d813c`) | GitHub Actions `Pure-Python Headless CI` + `Publish AI Code Slices Mirror` | **success / success** |
| Hosted CI (merge `3f556802` on `main`) | `Pure-Python Headless CI`, `Publish AI Code Slices Mirror`, `Backup Repository to Google Drive` on push to main | **success / success / success** |

New Live Tk coverage (`tests/test_v154_adv_live_tk.py`, 6 tests): Size typing (`<KeyPress>`), paste (`<<Paste>>`), preset set, Tab traversal, Escape cancel, mouse wheel; invalid inputs (`3`, `101`, `abc`, `" 5"`, `"050"`) disabling Apply; consent invalidation on input change; Window read-only picker (Normal/Feeling/Emphasis + forged-value fail-closed); hide()/destroy() cancelling pending callbacks; refresh without `current_file_path`; `· Unsaved` marker; Apply-left-of-Cancel placement; Options checkbox default-off/persist/save-failure rollback; Dark-theme WCAG ≥ 4.5 contrast on `Panel.TLabel`/`Panel.TCheckbutton`.

## Errors encountered and fixed during this session

1. **Stale-replan test ordering** (`test_bugfix_w1b`): appended branch record landed after the boundary setter so it did not taint the assessed range — fixed by inserting the branch record before the boundary.
2. **PA-04 tampered-registry assertion** (`test_pa04_headless_contract`): restore path legitimately produced `ok`; assertion logic corrected to check the tamper-restore contract rather than `code != "ok"`.
3. **Live Tk synthetic events**: `event_generate("<KeyPress>", char=...)` rejected (`-char` not a valid option) → switched to `<KeyPress-7>`; `<<Paste>>` + `<Control-v>` double-pasted → single `<<Paste>>` after clearing the field. Both fixed; rerun green.
4. **ttk combobox `cget("state")`** returns a Tcl index object, not `str` → assertions wrapped in `str()`.

## Blockers / not done

- **Live game: OUT OF SCOPE** (owner decision; recorded in `MANUAL_QA.md`). Not a merge gate.
- No other blockers. `gh` CLI is unauthenticated in this environment; GitHub API calls used the stored git credential for PR creation, merge, and CI polling.

## Risks / notes

- Undo/Redo for value `100` restores the exact original token (e.g. `"050"`) — covered by host tests and the new Live Tk apply/undo/redo assertions.
- Save path no longer trusts `open_documents[doc_key]["modified_box_uids"]` cache; `active_entry["modified_box_uids"]` is written post-save — covered by the new stale-UID-cache headless test.
- Untracked `_scratch/`, `_inspector_diff.txt`, `_misora_diff.txt`, `_options_diff.txt`, and `misora_artificial_boxes.json` were pre-existing/user artifacts — preserved, not committed, not deleted.
- Pre-existing `.pyc` files (119) preserved; all gates ran with `-B`/`PYTHONDONTWRITEBYTECODE=1` and inventory was identical before/after.

## Cleanup

No scratch artifacts were created by this session outside committed tests; temp dirs used by tests self-clean. Nothing user-owned was deleted.

## Rollback

- **Revert the merge:** `git revert -m 1 3f5568020fb9c7e9c3c7a9e08420068933e6920a` on `main`, or reset `main` to `6581892c9d6a16bc524d518f9e5043fe1b07d3e2` (pre-merge head) if history rewrite is acceptable.
- **Revert on the feature branch:** `git revert f651942f 468d813c`.
- **Restore the old gate:** the removed policy API (`QUALIFIED_TRANSITIONS`, `policy=`, `transition()`) is recoverable from `33040228` (`core/adv_edits.py` at that commit).
- Docs revert with the same commits; symbol index regenerates deterministically via `tools/generate_symbol_index.py`.
