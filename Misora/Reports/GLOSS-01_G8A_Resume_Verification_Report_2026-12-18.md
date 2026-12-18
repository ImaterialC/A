# GLOSS-01 G8A Resume Verification Report (2026-12-18)

**Verdict:** `FAIL` (Blocking regressions in existing 37-suite CI on dirty implementation; GLOSS-01 pure-core conformance, benchmarks, and live Windows GUI QA passed)  
**Date:** 2026-12-18  
**Workspace:** `D:\Misora-Editor` (uncommitted, dirty)  
**Baseline HEAD:** `ef5d709f58e1c1b2cdff9a0296ccb3707942077b` (`__version__ = "1.4.15.38"`)  
**Upstream Contract Pin:** `PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (Schema 3, Contract rev 1, profile `misora-gloss01-1`)  
**Directive:** [GLOSS-01_G8A_Resume_2026-12-18.md](https://github.com/ImaterialC/A/blob/b0250e33eb5d2f3129cd15e1f103d1bf158845f0/Misora/Comms/GLOSS-01_G8A_Resume_2026-12-18.md)

---

## 1. Executive Summary

Independent G8A verification resumed after all required authority documents (`GLOSS-01_Approved_Execution_Pack_2026-12-18.md`, `GLOSS-01_G7_Implementation_Report_2026-12-18.md`, `GLOSS-01_G8A_Verification_Report_2026-12-18.md`, Issue #49, and pinned upstream `CONTRACT.md` / `conformance_vectors.json`) were verified present and integrity-checked.

- **GLOSS-01 New Contract Suite (`tests.test_glossary_v3_headless_contract`):** **22/22 tests PASS** (`0.355s`), including all **134** pinned conformance expectations (`127 PASS`, `7 SUPERSEDED`, `0 FAIL`, `0 SKIPPED`, `0 UNSUPPORTED`), isolated subprocess import (`80` exports, zero `core`/`misora`/`tkinter` imports), DL-02 bounds/path/reparse/mid-read checks, DL-03 identity/tie abstention, DL-07 ruby/bracket rules, explicit sparse CSIF, clipboard `True` + drift hook, no-op/partial/replay/Undo semantics, atomic `DocumentRecordsDelta` rollback hooks, ordinary ingress guards, 7-writer XU003 guards, and governance locks (`1.4.15.38`, 5 Options categories, `55/26/13` mixin callables, `37` CI suites).
- **Full 37-Suite Headless CI (`py -3.12 -B -W error::SyntaxWarning`):** **`FAILED`** (`392` tests run in `32.926s`: `388 PASS`, `1 SKIP`, **`2 FAIL`**, **`1 ERROR`**). All 3 failures are **new regressions introduced by the uncommitted GLOSS-01 host edits in `misora.py`** against `SimpleNamespace` / `MisoraApp.__new__` test harnesses (confirmed passing `100%` on clean detached baseline `ef5d709f`):
  1. **P0 — `MisoraApp._get_glossary_config()` / `_new_doc_lifetime_id()` trigger `RecursionError` on `MisoraApp.__new__`** (observed in `tests.test_bugfix_w1b_replace_undo_save_kernel` `test_02` and `test_06`, where `test_06` also popped a real Windows `Save Failed` messagebox because `on_save` catches `Exception` and `test_06` does not mock `messagebox.showerror`).
  2. **P0 — `MisoraApp.on_copy_ai_prompt()` calls `self._is_glossary_armed()` unconditionally**, raising `AttributeError` on `SimpleNamespace` stubs in `tests.test_pa03_headless_contract::test_copy_matrix_no_doc_empty_meta_only_dialogue_empty_preset_and_clipboard_errors`.
- **Benchmarks & Production Smoke:** **PASS** (1,000-box realistic chapter on pinned 348-entry production catalogue: `542.2 ms` substitute, `346.0 ms` verify, `4.79%` of 32M work budget, `8.57%` of 16 MiB session payload budget).
- **Live Windows GUI QA:** **PASS** (native Windows Unicode clipboard round-trip, multi-doc open/switch/reload/close/disable lifecycle, `GlossaryResponsePreviewDialog` render/destroy, Light/Dark at 100% & 125% Tk scaling with screenshots, and `weakref.ref(app)() is None` teardown). Note: native OS DPI was `96 DPI (100%)`; 125% scale was tested via `tk scaling 1.6667`.

Per directive, **no production code was modified**, **no existing test assertions were weakened**, **Misora was not committed/pushed**, and **N-4 symbol index regeneration was deferred** until indexed Python source is clean and committed.

---

## 2. Prioritized Defect List (Requiring Lead Resolution / Implementation Fix)

### P0-1: `RecursionError` in `MisoraApp._get_glossary_config()` and `MisoraApp._new_doc_lifetime_id()` on `MisoraApp.__new__` (causes `test_02` and `test_06` failures + unmocked modal popup)
- **Severity:** **P0** (blocks `ci-headless.yml` and triggers unhandled `Save Failed: maximum recursion depth exceeded` dialog in minimal host instances missing `tk`).
- **Source pointers:**
  - [misora.py:13317-13319](file:///d:/Misora-Editor/misora.py#L13317-L13319): `_get_glossary_config()` calls `getattr(self, "glossary_config", None)`.
  - [misora.py:13310-13315](file:///d:/Misora-Editor/misora.py#L13310-L13315): `_new_doc_lifetime_id()` calls `getattr(self, "_doc_lifetime_seq", None)`.
  - [misora.py:13343,13376,13438,13532,13587,13591,13754,13949,14011](file:///d:/Misora-Editor/misora.py#L13310-L14020): same pattern (`getattr(self, ...)` on `MisoraApp` subclassing `tk.Tk`).
- **Root cause:** `MisoraApp` inherits from `tkinter.Tk`. In Python's `tkinter.Misc.__getattr__` (`Lib/tkinter/__init__.py:2433`), any `getattr(self, name)` on an uninitialized `MisoraApp.__new__` instance where `name` is absent from `self.__dict__` AND `self.tk` has not been set delegates to `getattr(self.tk, name)`, which recurses into `__getattr__("tk")` until `RecursionError` (`maximum recursion depth exceeded`).
- **Minimal reproduction:**
  1. `test_06_on_save_uses_canonical_matched_key_for_case_variant_open_documents` (`tests/test_bugfix_w1b_replace_undo_save_kernel.py:341-372`): calls `app.on_save()` on `MisoraApp.__new__`; `on_save()` calls `self._guard_save_plain_text_xu003()` -> `self._is_glossary_armed()` -> `self._get_glossary_config()` -> `getattr(self, "glossary_config", None)` -> `RecursionError`, caught at `misora.py:9845` which calls `messagebox.showerror("Save Failed", "Failed to repack or save:\nmaximum recursion depth exceeded")` (leaving `entry["dirty"] == True`).
  2. `test_02_replace_all_open_v2_script_reparses_doc_and_preserves_dirty_on_parse_failure` (`tests/test_bugfix_w1b_replace_undo_save_kernel.py:164-216`): `on_replace_all()` calls `_sync_open_text_after_disk_restore()` -> `misora.py:11394` calls `self._new_doc_lifetime_id()` -> `getattr(self, "_doc_lifetime_seq", None)` -> `RecursionError`, caught at `misora.py:11410` (`except Exception as ex_v2:`) logging `Failed parsing v2 script cache for 'chapter.v2.txt': maximum recursion depth exceeded` and returning `(False, True)` before `self.current_doc = v2_doc`.
- **Clean-baseline differential:** Both `test_02` and `test_06` (and all 7 tests in `tests.test_bugfix_w1b_replace_undo_save_kernel`) **PASS in `0.040s`** on detached baseline `ef5d709f58e1c1b2cdff9a0296ccb3707942077b`.
- **Note for implementation fix:** Use `vars(self).get(...)` (or check `"tk" in vars(self)`) instead of `getattr(self, ...)` across `MisoraApp` GLOSS-01 helpers, matching the safe idiom already used at [misora.py:1255,1261](file:///d:/Misora-Editor/misora.py#L1255-L1261).

### P0-2: `AttributeError: 'types.SimpleNamespace' object has no attribute '_is_glossary_armed'` in `on_copy_ai_prompt()`
- **Severity:** **P0** (blocks `ci-headless.yml` in `tests.test_pa03_headless_contract`).
- **Source pointers:**
  - [misora.py:13572-13575](file:///d:/Misora-Editor/misora.py#L13572-L13575): `MisoraApp.on_copy_ai_prompt(self)` calls `self._is_glossary_armed()` directly.
  - [tests/test_pa03_headless_contract.py:276-306](file:///d:/Misora-Editor/tests/test_pa03_headless_contract.py#L276-L306): constructs `types.SimpleNamespace` and invokes `misora.MisoraApp.on_copy_ai_prompt(app_none)`.
- **Minimal reproduction:** Run `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_pa03_headless_contract`. Fails at line 305 with `AttributeError: 'types.SimpleNamespace' object has no attribute '_is_glossary_armed'`.
- **Clean-baseline differential:** All 11 tests in `tests.test_pa03_headless_contract` **PASS in `0.075s`** on detached baseline `ef5d709f`.
- **Note for implementation fix:** Either check `callable(getattr(self, "_is_glossary_armed", None))` / `isinstance(vars(self).get("glossary_config"), GlossaryConfig) and vars(self)["glossary_config"].is_armed` inside `on_copy_ai_prompt` (falling back to `MisoraApp.on_copy_ordinary_script(self)` when not armed, without requiring `_is_glossary_armed` or `on_copy_ordinary_script` bound on `SimpleNamespace` — i.e., `MisoraApp.on_copy_ordinary_script(self)` when `not armed`), so PA-03's `SimpleNamespace` contract passes unmodified. (Also check `self.safe_clipboard_set(...) is False` vs `None` — `on_copy_ordinary_script` already preserves PA-03's mocked `None` behavior at line 13556.)

### P2-1 (Advisory / Pre-existing Observation): Options `MeCab` Trust Checkbox Label Right-Edge Clip at `760x520`
- **Observation:** In the `760x520` Options `MTL & XUAT Settings` screenshots (`options_mtl_glossary_{light,dark}_{100,125}pct.png`), the `Glossary v3 Plugin — Read-Only` section fits completely within bounds with zero clipping, while the pre-existing `MeCab Furigana (Render-Only)` trust checkbox label above it clips at the right edge of the scrollable frame at width 760. Not a GLOSS-01 defect; recorded for completeness.

---

## 3. Pinned Conformance Accounting (134 Expectations)

**Manifest:** `PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b/docs/glossary/conformance_vectors.json`  
**SHA-256:** `589e5de4a5adaf3e6727b10f4de9c7081d279c46249635d0ad20f9a0f3534bec`  
**Execution:** Independent adapter `evaluate_pinned_conformance()` in `tests/test_glossary_v3_headless_contract.py` (`Test06PinnedConformanceVectors`). All 56 `verify` cases explicitly validated their `expected_substitution` prerequisites (`ledger` and `active_unmasked_ids`). `gated-active` explicitly used `ReferentEvidence(authority="verified")` (never roster alone).

### Summary Counts

| Category | Total | PASS | FAIL | SUPERSEDED | SKIPPED | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| `v3-reference-1` (115 cases; 7 superseded by consumer/safe profiles) | 115 | 108 | 0 | 7 | 0 | 0 |
| `v3-safe-external-1` (3 case overrides + 10 policy cases) | 13 | 13 | 0 | 0 | 0 | 0 |
| `misora-gloss01-1` (4 case overrides + 1 policy case) | 5 | 5 | 0 | 0 | 0 | 0 |
| `lifecycle-policy` (1 policy case: `replacement-cycle`) | 1 | 1 | 0 | 0 | 0 | 0 |
| **Total Expectations** | **134** | **127** | **0** | **7** | **0** | **0** |

### Profile Override, Intentional Divergence & Policy Expectation Ledger (All Non-Baseline / Overridden Rows)

| Profile | Case ID | Op | Status | Active Profile / Reason |
|---|---|---|---|---|
| `v3-reference-1` | `ruby` | `substitute` | `SUPERSEDED` | Overridden by `misora-gloss01-1` |
| `misora-gloss01-1` | `ruby` | `substitute` | `PASS` | `[rub:ミラ]ミラ[/rub]` protected whole (`ledger=[]`) |
| `v3-reference-1` | `ruby-empty` | `substitute` | `SUPERSEDED` | Overridden by `misora-gloss01-1` |
| `misora-gloss01-1` | `ruby-empty` | `substitute` | `PASS` | `[rub:]ミラ[/rub]` protected whole (`ledger=[]`) |
| `v3-reference-1` | `ruby-multiline` | `substitute` | `SUPERSEDED` | Overridden by `misora-gloss01-1` |
| `misora-gloss01-1` | `ruby-multiline` | `substitute` | `PASS` | `[rub:ミラ]\nミラ[/rub]` protected whole (`ledger=[]`) |
| `v3-reference-1` | `default-style` | `verify` | `SUPERSEDED` | Overridden by `v3-safe-external-1` |
| `v3-safe-external-1` | `default-style` | `verify` | `PASS` | Absent `self_ref_style` -> `soft_flag`, `restored_en="The door closed."` |
| `v3-reference-1` | `bracket-adjacency` | `verify` | `SUPERSEDED` | Overridden by `misora-gloss01-1` |
| `misora-gloss01-1` | `bracket-adjacency` | `verify` | `PASS` | **Intentional DL-07 divergence:** `review_required: true` strengthened to `hard_reject` (`restored_en=None`) on `[[[G_F_1901]]]` |
| `v3-reference-1` | `gated-tie` | `substitute` | `SUPERSEDED` | Overridden by `v3-safe-external-1` |
| `v3-safe-external-1` | `gated-tie` | `substitute` | `PASS` | `GlossaryValidationError`: conflicting equal-priority candidates `1908` and `1911` for `'リン'` |
| `v3-reference-1` | `gated-tie-reversed` | `substitute` | `SUPERSEDED` | Overridden by `v3-safe-external-1` |
| `v3-safe-external-1` | `gated-tie-reversed` | `substitute` | `PASS` | `GlossaryValidationError`: conflicting equal-priority candidates `1911` and `1908` for `'リン'` |
| `v3-safe-external-1` | `occurrence-abstain` | `policy` | `PASS` | `masked_jp='リン、[[G_M_1902]]'`, no identity hint for `1908` despite `chapter_roster=[1908]` |
| `v3-safe-external-1` | `display-is-not-identity` | `policy` | `PASS` | `speaker_entity_id=None`, `voice_allowed=False` |
| `v3-safe-external-1` | `unknown-rule` | `policy` | `PASS` | `GlossaryValidationError`: fixed `TL_NOTE_LEAK` required |
| `v3-safe-external-1` | `changed-rule` | `policy` | `PASS` | `GlossaryValidationError`: fixed `TL_NOTE_LEAK` required |
| `v3-safe-external-1` | `missing-rule` | `policy` | `PASS` | `GlossaryValidationError`: fixed `TL_NOTE_LEAK` required |
| `v3-safe-external-1` | `duplicate-rule` | `policy` | `PASS` | `GlossaryValidationError`: fixed `TL_NOTE_LEAK` required |
| `v3-safe-external-1` | `changed-meta` | `policy` | `PASS` | `GlossaryValidationError`: unsupported `meta.placeholder.leak_regex` |
| `v3-safe-external-1` | `duplicate-key` | `policy` | `PASS` | `GlossaryLoadError`: duplicate JSON object key `'schema_version'` rejected |
| `v3-safe-external-1` | `snapshot-drift` | `policy` | `PASS` | `original_status='soft_flag'`, reload changes SHA-256 digest |
| `v3-safe-external-1` | `token-free-session-mismatch` | `policy` | `PASS` | `session_reject=True` on nonce mismatch for token-free response |
| `misora-gloss01-1` | `bracket-skip` | `policy` | `PASS` | `[ミラ]` -> `masked_jp='[ミラ]'`, `ledger=[]` |
| `lifecycle-policy` | `replacement-cycle` | `policy` | `PASS` | `GlossaryValidationError`: entry `4902` replacement cycle rejected |

All remaining **108** `v3-reference-1` cases (`40` substitute, `53` verify + prereqs, `12` scan via `scan_xuat_mapping_lines`, `3` compose via `UnitNameComposer`) executed and **PASSED** (`0` failures, `0` skipped).

---

## 4. Test Runs & Baseline Differential Reproduction

Environment: Windows 11, Python `3.12.10` (`py -3.12 -B -W error::SyntaxWarning`).

| Scope / Command | Exit | Counts & Duration | Outcome |
|---|---:|---|---|
| `py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_glossary_v3_headless_contract` | 0 | 22 PASS (`0.355s`) | **PASS** |
| Full 37-suite `.github/workflows/ci-headless.yml` manifest | 1 | 392 run (`388 PASS, 1 SKIP, 2 FAIL, 1 ERROR`, `32.926s`) | **FAIL** (P0-1, P0-2) |
| Targeted G7 regressions (`test_pa03_headless_contract`, `test_script_codec`, `test_stab_w1_03_speaker_paste_undo`, `test_p3_s06_doc_state_save`, `test_v15_s11b2_xuat_batch_sync`) | 1 | 41 run (`40 PASS, 1 ERROR`, `56.294s`) | **FAIL** (P0-2 in `test_pa03_headless_contract`) |
| Clean detached worktree `ef5d709f` (`tests.test_bugfix_w1b_replace_undo_save_kernel`) | 0 | 7 PASS (`0.040s`) | **PASS** (baseline clean) |
| Clean detached worktree `ef5d709f` (`tests.test_pa03_headless_contract`) | 0 | 11 PASS (`0.075s`) | **PASS** (baseline clean) |
| Dirty worktree `tests.test_bugfix_w1b_replace_undo_save_kernel` (30s bound) | timeout | `test_02` FAIL, `test_01/03/04/05` ok, `test_06` hung on unmocked `Save Failed` dialog | **FAIL** (P0-1 confirmed regression) |
| In-memory `utf-8-sig` compile across all 20 modified/new `.py` files + `git diff --check` + `.pyc` scan | 0 | 20 compiled, 0 diff errors, 0 `.pyc` | **PASS** |

---

## 5. Realistic Chapter Benchmarks & Production Smoke

Executed against pinned upstream `glossary.json` (`150,543` bytes, SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`, `348` entries, `27` voices, `373` indexed surfaces) loaded strictly from scratch memory/temp without vendoring:

- **Load & engine init:** `load = 63.3 ms`, `engine_init = 1.3 ms`, `tracemalloc` current `3.68 MiB`, peak `4.70 MiB`.
- **100-box chapter:** substitute `53.2 ms`, verify/restore `41.2 ms` (`ok=True`), work `153,160 / 32,000,000` (`0.48%`), `200` ledger items, retained `686,656 / 16,777,216 B` (`4.09%`).
- **300-box chapter:** substitute `130.2 ms`, verify/restore `85.7 ms` (`ok=True`), work `459,480 / 32,000,000` (`1.44%`), `600` ledger items, retained `853,576 / 16,777,216 B` (`5.09%`).
- **1,000-box max chapter (`MAX_EXPORT_TARGETS`):** substitute `542.2 ms`, verify/restore `346.0 ms` (`ok=True`), work `1,531,600 / 32,000,000` (`4.79%`), `2,000` ledger items, retained `1,437,796 / 16,777,216 B` (`8.57%`).

All measured realistic workloads remain well below DL-02's 32M character-inspection budget and 16 MiB aggregate session payload budget.

---

## 6. Native Windows GUI, Clipboard & Lifecycle QA

Executed in an isolated temporary `CONFIG_PATH` with disposable v2 scripts and synthetic glossary fixture:

- **Native Windows OS Clipboard Unicode round-trip:** **PASS** (`safe_clipboard_set` returned explicit `True`; `safe_clipboard_get()` returned exact 67-char Unicode + emoji + CSIF string).
- **Multi-document lifecycle:** **PASS** (open `doc1` & `doc2`, export independent sessions `lt1 != lt2`, reload `doc1` invalidates `lt1` while preserving `lt2`, close `doc2` invalidates `lt2`, disable clears store to `()`).
- **Live `GlossaryResponsePreviewDialog` render & destroy:** **PASS**.
- **Light & Dark Themes x 100% (`tk scaling 1.3333`) & 125% (`tk scaling 1.6667`) Tk Scaling:** **PASS** across main Right Drawer `AI Prompt` panel (`1200x760`) and `OptionsSettingsModal` (`760x520`, `MTL & XUAT Settings` scrolled to `Glossary v3 Plugin — Read-Only`).
  - *Environment note:* Host Windows OS DPI reported by `GetDpiForSystem()` is `96 DPI (100%)`; 125% scaling was verified via Tk `tk scaling 1.6667`. Native OS-level 125% display scaling remains unverified on a 125% Windows display.
  - Screenshots saved in `ImaterialC/A` under `Misora/Reports/gloss01_g8a_screenshots/`:
    - `main_ai_panel_light_100pct.png`, `main_ai_panel_dark_100pct.png`
    - `main_ai_panel_light_125pct.png`, `main_ai_panel_dark_125pct.png`
    - `options_mtl_glossary_light_100pct.png`, `options_mtl_glossary_dark_100pct.png`
    - `options_mtl_glossary_light_125pct.png`, `options_mtl_glossary_dark_125pct.png`
- **Teardown leak check (`weakref.ref(app)() is None` after `_teardown_app_resources()`, `destroy()`, `gc.collect()`):** **PASS**.

---

## 7. Changed Paths, Git Status, `.pyc` Audit & Rollback

- **New / modified files in `D:\Misora-Editor` by this G8A verification:**
  - `tests/test_glossary_v3_headless_contract.py` (new, 16 test classes, 22 tests, embedded pinned synthetic manifest)
  - `.github/workflows/ci-headless.yml` (appended `tests.test_glossary_v3_headless_contract`, 37th suite)
  - `tests/test_pa04_headless_contract.py` (exact count pin `36 -> 37`, stale comment updated)
  - `tests/test_pa05b_headless_contract.py` (exact count pin `36 -> 37`)
  - `tests/test_mecab_ruby_headless_contract.py` (both exact count pins `36 -> 37`)
- **Preserved pre-existing dirty implementation & untracked files (untouched):**
  - `core/glossary_plugin/*`, `core/script_codec.py`, `misora.py`, `ui/ai_prompt_panel.py`, `ui/dialogs/options_modal.py`, `ui/dialogs/glossary_preview.py`, `PA-05a_Walkthrough.md`.
- **`.pyc` count:** `0` (`fd -e pyc D:/Misora-Editor` returned empty).
- **Misora git operations:** None (`D:\Misora-Editor` remains uncommitted).
- **Rollback:** Revert the 4 modified test/CI files and delete `tests/test_glossary_v3_headless_contract.py` if reverting G8A test artifacts only.

---

## 8. Next Safe Actions (Pending Lead Authorization)

1. Authorize a focused repair in `misora.py` for **P0-1** (`vars(self).get(...)` in GLOSS-01 helpers) and **P0-2** (guard `_is_glossary_armed()` / `on_copy_ordinary_script()` in `on_copy_ai_prompt()` for `SimpleNamespace` callers).
2. Re-run `tests.test_glossary_v3_headless_contract`, `tests.test_bugfix_w1b_replace_undo_save_kernel`, `tests.test_pa03_headless_contract`, and all 37 CI suites to verify `392/392` green (with platform skip).
3. Complete `DEC-27` / `TECHNICAL_SPEC.md` / `ARCHITECTURE.md` / `FEATURES.md` / `MANUAL_QA.md` updates and regenerate `MISORA_SYMBOL_INDEX.md` (`--check`) once indexed Python source is committed cleanly, followed by exact-head GitHub Actions `windows-latest` + `ubuntu-latest` CI.
