# GLOSS-01 — G8B Focused Host Repair Implementation Report (2026-12-18)

- **Directive:** [GLOSS-01_G8B_Focused_Repair_2026-12-18.md](https://github.com/ImaterialC/A/blob/9c4431c183628398b9dba5e3fc0b6b2dd3c4cc49/Misora/Comms/GLOSS-01_G8B_Focused_Repair_2026-12-18.md)
- **Prior Verification Evidence:** [GLOSS-01_G8A_Resume_Verification_Report_2026-12-18.md](https://github.com/ImaterialC/A/blob/d0c79845922a56fe382d51610a61dc7caa34604c/Misora/Reports/GLOSS-01_G8A_Resume_Verification_Report_2026-12-18.md)
- **Workspace:** `D:\Misora-Editor` (dirty, uncommitted; zero git state/history mutations performed)
- **Baseline HEAD:** `ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`)
- **Production Edit Scope:** `misora.py` only (zero edits to `core/glossary_plugin/`, `core/script_codec.py`, `ui/`, `tests/`, `.github/workflows/ci-headless.yml`, docs, or `PA-05a_Walkthrough.md`)
- **Status:** Coding complete — **STOPPED after coding** per directive & global quota rule. Runtime test suites and native GUI checks are **UNVERIFIED** and handed off below for a separate Chores Agent.

---

## 1. Root Cause & Concise Rationale

### P0-1: `RecursionError` on uninitialized `MisoraApp.__new__` instances (`test_02` & `test_06` in `tests/test_bugfix_w1b_replace_undo_save_kernel.py`)
- **Root cause:** `MisoraApp` subclasses `tkinter.Tk` (`tkinter.Misc`). `tkinter.Misc.__getattr__(self, attr)` delegates any attribute missing from `self.__dict__` and the class MRO to `getattr(self.tk, attr)`. When headless unit tests construct `MisoraApp.__new__(MisoraApp)` without running `tk.Tk.__init__`, `"tk"` is absent from `self.__dict__`; consequently, any `getattr(self, name, default)` or `hasattr(self, name)` lookup for a missing instance attribute recurses infinitely into `Misc.__getattr__("tk")` and raises `RecursionError` (which neither `getattr(..., default)` nor `hasattr(...)` catches).
- **Trigger paths observed in G8A:**
  1. `test_06`: `on_save()` -> `_guard_save_plain_text_xu003()` -> `_is_glossary_armed()` -> `_get_glossary_config()` -> `getattr(self, "glossary_config", None)` -> `RecursionError` (caught in `on_save`, popping unmocked `Save Failed` dialog and leaving `entry["dirty"] == True`).
  2. `test_02`: `on_replace_all()` -> `_sync_open_text_after_disk_restore()` -> `_new_doc_lifetime_id()` -> `getattr(self, "_doc_lifetime_seq", None)` -> `RecursionError` (caught in the v2 reload exception handler before updating `self.current_doc`).
- **Additional newly introduced host-state lookups found during audit:**
  - `_save_user_prefs` (`hasattr(self, "glossary_config")`)
  - `_sync_modified_boxes_to_xuat` (`getattr(self, "set_status", None)` / `self.logger`)
  - All GLOSS-01 host helpers (`_get_glossary_store`, `_invalidate_doc_glossary_by_path`, `_has_active_glossary_session`, `_refresh_glossary_ui_surfaces`, `_commit_glossary_config`, `_guard_save_plain_text_xu003`, `_guard_save_story_xu003`, `on_copy_ordinary_script`, `on_copy_ai_prompt`, `on_paste_glossary_response`, `_apply_glossary_candidates_atomically`, `_show_paste_preview_and_apply`) using `getattr(self, ...)` / `hasattr(self, ...)` on optional instance attributes.
  - `_teardown_app_resources`: GLOSS-01 had accidentally spliced the `_glossary_store.clear_all()` block between `mecab_rt.shutdown()` and `self._mecab_runtime = None`, causing `self._mecab_runtime = None` to execute inside `if glossary_store is not None:` instead of `if mecab_rt is not None:`.
- **Fix:** Added a bounded module-level helper `_safe_host_attr(obj, name, default=None)` in `misora.py` (lines 429–441). Only when `isinstance(obj, tk.Misc)` and `"tk"` is absent from `obj.__dict__`, it uses `object.__getattribute__(obj, name)` (catching only `AttributeError` and returning `default`), bypassing `tk.Misc.__getattr__` without globally altering Tk behavior or suppressing unrelated exceptions. For fully initialized Tk instances (`"tk"` present in `__dict__`) and non-Tk objects (`SimpleNamespace`, `Mock`, etc.), it delegates to standard `getattr(obj, name, default)`. Replaced all newly introduced GLOSS-01 `getattr(self, ...)` / `hasattr(self, ...)` host-state lookups with `_safe_host_attr(...)`, and restored `self._mecab_runtime = None` to the `if mecab_rt is not None:` block in `_teardown_app_resources`.

### P0-2: `AttributeError` on `types.SimpleNamespace` unbound calls in `MisoraApp.on_copy_ai_prompt()` (`tests/test_pa03_headless_contract.py`)
- **Root cause:** `TestPA03HeadlessCopyMatrix` invokes `misora.MisoraApp.on_copy_ai_prompt(app_stub)` unbound on lightweight `types.SimpleNamespace` objects that do not define `_is_glossary_armed`, `_get_glossary_config`, or `on_copy_ordinary_script`. Calling `self._is_glossary_armed()` directly (and `self.on_copy_ordinary_script()` on the default-OFF branch) raised `AttributeError`.
- **Fix:**
  - In `MisoraApp._is_glossary_armed(self)`: resolve `_get_glossary_config` via `_safe_host_attr(self, "_get_glossary_config", None)`, falling back to `MisoraApp._get_glossary_config(self)` when unbound on a `SimpleNamespace` stub.
  - In `MisoraApp.on_copy_ai_prompt(self)`: resolve `_is_glossary_armed` via `_safe_host_attr(self, "_is_glossary_armed", None)` (falling back to `MisoraApp._is_glossary_armed(self)`). When not armed, dispatch to `self.on_copy_ordinary_script` if callable, otherwise `MisoraApp.on_copy_ordinary_script(self)`. Applied the same safe dispatch for the two explicit user-confirmed ordinary-CSIF fallback prompts inside the armed branch (metadata-only / zero eligible targets).
  - Preserved `on_copy_ordinary_script`'s legacy `safe_clipboard_set(...) is False` contract (mocked `None` succeeds) while strictly preserving the armed glossary path's explicit `clip_res is not True` gate, post-publication revalidation, generation ownership, atomic rollback, and no silent fallback on armed failure.

---

## 2. Changed Files & Exact Symbol Locations

Only **`misora.py`** was modified in this repair (`+209 / -146` lines relative to pre-repair dirty `misora.py`, all within `misora.py`; total `misora.py` length `15,564` lines):

| File | Symbol / Region | Current Line(s) | Change Summary |
|---|---|---:|---|
| `misora.py` | `_safe_host_attr` | `L429-L441` | Added module-level uninitialized-`tk.Misc`-safe attribute reader (no global Tk override, `AttributeError`-only catch). |
| `misora.py` | `MisoraApp._teardown_app_resources` | `L1268-L1281` | Restored `self._mecab_runtime = None` under `if mecab_rt is not None:`; kept `glossary_store.clear_all()` right after without nulling `_glossary_store`. |
| `misora.py` | `MisoraApp._save_user_prefs` | `L1902-L1907` | Replaced `hasattr(self, "glossary_config")` with `MisoraApp._get_glossary_config(self).to_dict()`. |
| `misora.py` | `MisoraApp._sync_modified_boxes_to_xuat` | `L9143-L9156` | Used `_safe_host_attr` for `logger` and `set_status` in armed XU003 abort path. |
| `misora.py` | `MisoraApp._new_doc_lifetime_id`, `_get_glossary_config`, `_is_glossary_armed`, `_get_glossary_store`, `_invalidate_doc_glossary_by_path`, `_has_active_glossary_session`, `_refresh_glossary_ui_surfaces`, `_commit_glossary_config`, `_guard_save_plain_text_xu003`, `_guard_save_story_xu003` | `L13328-L13525` | Switched all newly introduced host-state lookups to `_safe_host_attr`; made `_is_glossary_armed` safe for unbound `SimpleNamespace` callers. |
| `misora.py` | `MisoraApp.on_copy_ordinary_script` | `L13549-L13603` | Used `_safe_host_attr` for optional host attributes (`current_doc`, `_flush_quick_edit_session`, `_commit_widget_edit`, `_ai_prompt_panel`, `_ai_prompt_presets`, `set_status`, `lbl_status`); preserved legacy mocked `None` clipboard success (`is False`). |
| `misora.py` | `MisoraApp.on_copy_ai_prompt` | `L13605-L13936` | Guarded `_is_glossary_armed` and `on_copy_ordinary_script` dispatch for `SimpleNamespace` + `MisoraApp.__new__`; switched internal host-state lookups to `_safe_host_attr`; preserved explicit `clip_res is not True` and post-publication revalidation. |
| `misora.py` | `MisoraApp.on_paste_glossary_response`, `_apply_glossary_candidates_atomically`, `_show_paste_preview_and_apply` | `L13964-L14320` | Switched all newly introduced `getattr(self, ...)` / `hasattr(self, ...)` host-state lookups to `_safe_host_attr`. |

Preserved untouched: `core/glossary_plugin/*`, `core/script_codec.py`, `ui/ai_prompt_panel.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/glossary_preview.py`, `.github/workflows/ci-headless.yml`, `tests/test_glossary_v3_headless_contract.py`, `tests/test_pa04_headless_contract.py`, `tests/test_pa05b_headless_contract.py`, `tests/test_mecab_ruby_headless_contract.py`, and untracked `PA-05a_Walkthrough.md`.

---

## 3. Source-Integrity Checks Actually Run

Executed once after editing `misora.py` (Windows 11, `D:\Misora-Editor`):

1. **Audit for remaining `getattr(self` / `hasattr(self` in GLOSS-01 section (`misora.py:13305-14350`):**
   - Command: `slice misora.py:13305-14350 | rg -n -F -e "getattr(self" -e "hasattr(self"`
   - Result: **PASS** — `0` matches inside GLOSS-01 methods (only 2 pre-existing lines in `_poll_mtl_queue` at `L13312`/`L13314` immediately above the GLOSS-01 header).
2. **BOM-safe in-memory compilation (`utf-8-sig`, zero `.pyc`, `SyntaxWarning` as error):**
   - Command: `py -3.12 -B -W error::SyntaxWarning -c "import pathlib; src = pathlib.Path('misora.py').read_text(encoding='utf-8-sig'); compile(src, 'misora.py', 'exec'); print('COMPILE_OK', len(src.splitlines()))"`
   - Result: **PASS** — `COMPILE_OK 15564` (exit `0`).
3. **Whitespace / conflict diff check & dirty-tree scope check:**
   - Command: `git diff --check misora.py && git status --short`
   - Result: **PASS** — `0` diff issues; dirty file list unchanged (exact pre-existing dirty/untracked set preserved).
4. **Zero `.pyc` hygiene check:**
   - Command: `fd -e pyc .`
   - Result: **PASS** — `0` `.pyc` files in `D:\Misora-Editor`.

**Explicitly NOT run (UNVERIFIED — stopped after coding per directive):**
- No `unittest` suites were executed.
- No native Windows GUI, clipboard, or DPI QA was executed.
- No documentation edits or N-4 symbol index regeneration were performed.

---

## 4. Remaining Tests & Verification Checklist (For Chores Agent)

All items below are **PENDING / UNVERIFIED** and must be executed by a separate Chores Agent after Lead reviews the diff:

1. **Repaired regression trio (bounded execution timeout to catch any unexpected modal):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_pa03_headless_contract tests.test_glossary_v3_headless_contract
   ```
   - Require `0 FAIL` / `0 ERROR`; confirm `test_02` and `test_06` pass without spawning any `Save Failed` dialog, all PA-03 Copy matrix cases (including mocked clipboard `None` and `False`) pass, and all `22/22` GLOSS-01 contract tests + pinned `134` conformance expectations (`127 PASS`, `7 SUPERSEDED`, `0 FAIL/SKIPPED/UNSUPPORTED`) pass.
2. **Full 37-module `.github/workflows/ci-headless.yml` manifest (bounded execution):**
   - Run the exact 37-suite manifest with `py -3.12 -B -W error::SyntaxWarning`.
   - Require `0 FAIL` / `0 ERROR`; report exact pass/skip/fail/error counts and justify any platform-only skips. Preserve pinned synthetic conformance accounting and all current `37`-suite equality assertions.
3. **Targeted G7 regression modules (no missing evidence):**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_script_codec tests.test_stab_w1_03_speaker_paste_undo tests.test_p3_s06_doc_state_save tests.test_v15_s11b2_xuat_batch_sync tests.test_pa03_headless_contract
   ```
4. **1,024-target hard cap (`MAX_EXPORT_TARGETS`) & cap+1 rejection verification:**
   - Explicitly verify exact cap (`1,024`) acceptance and `1,025` (`cap+1`) rejection in the test suite / verification evidence (do not relabel the earlier 1,000-box stress sample). Record actual tested limits.
5. **Focused native Windows checks of repaired paths (local Windows host):**
   - Ordinary Copy (default-OFF) and Armed Glossary Copy (explicit clipboard `True` + post-publication drift rejection without clobbering prior valid generation).
   - Plain-text, v2, and bundle Save (default-OFF and armed XU003 guard).
   - Multi-document Replace All / reload / document lifetime invalidation.
   - Teardown (`_teardown_app_resources()` clearing `_glossary_store` AND nulling `_mecab_runtime`, plus `weakref.ref(app)() is None`).
   - *Note:* Native Windows OS DPI 125% remains **UNVERIFIED** (requires a real 125% Windows display setting rather than `tk scaling` approximation).
6. **Hygiene & full-tree compile check:**
   - BOM-safe in-memory `utf-8-sig` compilation across all modified/new `.py` files, `git diff --check`, and `0` `.pyc` files.
7. **Post-verification documentation & delivery (only under separate Lead authorization):**
   - Complete required `DEC-27`, `TECHNICAL_SPEC.md`, `ARCHITECTURE.md`, `FEATURES.md`, and `MANUAL_QA.md` updates.
   - Regenerate and `--check` `MISORA_SYMBOL_INDEX.md` (N-4) only after indexed Python source is committed cleanly.
   - Run exact-head GitHub Actions CI (`windows-latest` + `ubuntu-latest`).

---

## 5. Handoff

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: misora.py (_safe_host_attr; _teardown_app_resources; _save_user_prefs; _sync_modified_boxes_to_xuat; _new_doc_lifetime_id; _get_glossary_config; _is_glossary_armed; _get_glossary_store; _invalidate_doc_glossary_by_path; _has_active_glossary_session; _refresh_glossary_ui_surfaces; _commit_glossary_config; _guard_save_plain_text_xu003; _guard_save_story_xu003; on_copy_ordinary_script; on_copy_ai_prompt; on_paste_glossary_response; _apply_glossary_candidates_atomically; _show_paste_preview_and_apply)
- Test Focus: MisoraApp.__new__ uninitialized-Tk paths (test_bugfix_w1b_replace_undo_save_kernel test_02/test_06, no modal popup); SimpleNamespace unbound on_copy_ai_prompt Copy matrix incl. legacy mocked clipboard None (test_pa03_headless_contract); armed Glossary Copy explicit-True clipboard & post-publication drift revalidation, atomic rollback, 7-writer XU003 guards, _teardown_app_resources MeCab+Glossary cleanup, 1,024-target hard cap & cap+1 rejection, and full 37-suite CI manifest.
- Remaining Chores: Bounded execution of targeted regression trio + 37-suite CI manifest + targeted G7 modules; focused native Windows QA on repaired paths & native 125% OS DPI verification; full BOM-safe compile/diff/.pyc check; DEC-27/spec/architecture/features/manual QA docs and N-4 symbol index sync under separate delivery authorization.
```
