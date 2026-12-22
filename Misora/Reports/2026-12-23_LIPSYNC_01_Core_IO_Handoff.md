# `LIPSYNC-01` Core MonoBehaviour & `LipSyncOthersData` I/O — Implementation Handoff Report

- **Date:** 2026-12-23
- **Baseline:** `ImaterialC/Misora-Editor` `origin/main@5ba37cd74ba579b66f415dd0230f4d36be6ed577` (`__version__ = "1.4.15.38"`, unchanged)
- **Worktree / Branch (Uncommitted for Chores Agent):** `D:\Misora-Editor-lipsync-01` on branch `feat/lipsync-01-core-io`
- **Primary Checkout Preserved:** `D:\Misora-Editor` (`fix/story-packet-voice-resolution`, uncommitted `M core/story_packet.py`) left completely untouched.
- **Plan Reference:** [`Misora/Plans/2026-12-23_LipSyncOthers_Support_Plan.md`](../Plans/2026-12-23_LipSyncOthers_Support_Plan.md) (`c6545f8`)

---

## Changes

- **`core/bundle_io.py` (MODIFIED):**
  - Added `DEFAULT_FALLBACK_UNITY_VERSION = "6000.0.58f2"` and upgraded `get_unitypy()` from `"2021.3.20f1"`.
  - Added `NoTextAssetBundleError(BundleIOError)` raised by `load_bundle_story_with_fingerprint()` when a readable bundle contains zero `TextAsset` objects.
  - Factored shared helpers `read_bundle_bytes_with_fingerprint()`, `acquire_save_slot()`, and `replace_file_with_retry()` without changing existing `load_bundle_story*` / `save_bundle_story` signatures.
- **`core/monobehaviour_io.py` (NEW):**
  - Reusable zero-Tk, lazy-UnityPy TypeTree I/O layer designed for verbatim reuse by upcoming `SUB-01` (`Elements.SubtitleData`).
  - Implements `MonoBehaviourNotFoundError`, `read_monobehaviour_header_safe()`, `read_monoscript_metadata()`, `has_embedded_game_typetree()` (supports `m_Nodes` / `m_Children` / `children`), `validate_finite_typetree()`, `load_unity_env_with_fingerprint()`, `find_unique_monobehaviour()`, and `save_monobehaviour_typetree()`.
  - `save_monobehaviour_typetree()` enforces shared `acquire_save_slot()`, optional `expected_source_sha256` preflight (`ExternalBundleModifiedError`), optional `expected_script=(namespace, class_name)` reopen parity (auto-derived when omitted), optional fail-closed `verify_tree_fn(patched_tree, reopened_tree)` callback (treats raised errors and `False` return as failure; defaults to exact equality), optional `verify_raw_noop`, composite `(sf_name, path_id)` non-target SHA-256 verification, in-memory target rollback on failure, and guarded atomic replace.
- **`core/lipsync_others.py` (NEW):**
  - Pure zero-Tk, lazy-UnityPy domain model and bundle I/O for `Elements.LipSyncOthersData` (`love`, `shiori`, `gacha`).
  - Implements `LipSyncFaceCue`, `LipSyncBundleMeta`, `LipSyncInspection`, `LipSyncRecord`, `LipSyncSeg`, `LipSyncBox`, `LipSyncOthersDocument`, `UnsupportedLipSyncBundleError`, `DummyLipSyncBundleError`, `EmptyLipSyncBundleError`.
  - Helpers: `parse_lipsync_identity()`, `is_placeholder_lines()`, `contains_japanese()`, `detect_newline_style()`, `lipsync_raw_to_display()`, `display_to_lipsync_raw()`.
  - Bundle APIs: `inspect_lipsync_bundle()`, `load_bundle_lipsync_with_fingerprint()`, `load_bundle_lipsync()`, `save_bundle_lipsync()` (passing `expected_script=("Elements", "LipSyncOthersData")`, `verify_raw_noop=True`, and refreshing baseline on success).
- **`core/__init__.py` (MODIFIED):**
  - Re-exported new public symbols from `core.bundle_io`, `core.monobehaviour_io`, and `core.lipsync_others` while preserving Rule 22 (zero `UnityPy` / `tkinter` import on `import core`).
- **`tests/test_phase3_performance_config.py` (MODIFIED):**
  - Updated `test_02_unitypy_lazy_load_under_lock` (line 52) to assert `DEFAULT_FALLBACK_UNITY_VERSION` (`"6000.0.58f2"`).

---

## Verification Run (Quick Syntax & Rule 22 Only)

- Executed once in `D:\Misora-Editor-lipsync-01`:
  ```powershell
  py -3.12 -B -W error::SyntaxWarning -c "import py_compile, sys; [py_compile.compile(p, doraise=True) for p in ('core/bundle_io.py','core/monobehaviour_io.py','core/lipsync_others.py','core/__init__.py','tests/test_phase3_performance_config.py')]; import core, core.monobehaviour_io, core.lipsync_others; assert 'UnityPy' not in sys.modules and 'tkinter' not in sys.modules; print('SYNTAX_AND_RULE22_OK')"
  ```
  Result: **`SYNTAX_AND_RULE22_OK`** (zero syntax warnings, zero `.pyc` created, `UnityPy` and `tkinter` absent from `sys.modules`).
- **Unverified (deferred to Chores Agent):** No unit test suites executed; `tests/test_lipsync_others_io.py` not yet authored; live UnityPy `save_bundle_lipsync()` round-trip and full headless regression suite not yet run; live *Princess Connect! Re:Dive* client loading remains `UNVERIFIED`.

---

## Test Focus

1. **Rule 22 & `bundle_io` compatibility:** `import core`, `import core.monobehaviour_io`, `import core.lipsync_others` never import `UnityPy` or `tkinter`; `test_phase3_performance_config.py` passes with `"6000.0.58f2"`; `NoTextAssetBundleError` subclasses `BundleIOError` and is raised only on 0-`TextAsset` bundles.
2. **`core/monobehaviour_io.py` (`SUB-01`-ready contracts):**
   - `find_unique_monobehaviour`: 0 matches (`MonoBehaviourNotFoundError`), >1 matches, wrong `m_Script`, generic 4-field TypeTree, non-int/bool `path_id`.
   - `save_monobehaviour_typetree`: exact equality default; `verify_tree_fn` pass / return `False` / raise; `m_Script` `(namespace, class_name)` mismatch on reopen; non-target object SHA-256 mismatch; in-memory rollback of `mb_obj` on failure; `ExternalBundleModifiedError` preflight; `_is_saving` reset on error; `NaN`/`Inf` rejection.
3. **`core/lipsync_others.py` edge cases:**
   - Category allowlist (`love`, `shiori`, `gacha` vs `home`, `lose`, unknown → `DummyLipSyncBundleError`).
   - `gacha` mixed filtering (`"lines"`, `"Lines"`, `"lipsync"`, `""`, `is_enable == 0`) excluded from `boxes` and preserved verbatim at original indices in `to_typetree()`.
   - Zero-translatable & empty `recordList` bundles (`EmptyLipSyncBundleError`, `allow_empty=True`, `inspect_lipsync_bundle` statuses).
   - Dual-mode `require_japanese=True` (CLI) vs `require_japanese=False` (re-opening already-translated English bundles).
   - `inject_box()` rejecting blank or placeholder-literal text, ignoring `new_speaker`, preserving untouched rows (`\\n`, `\n`, `\r\n`, trailing `\r\n`, mixed `\n`+`\\n`) bit-for-bit, serializing edited rows in homogeneous row style (default literal `\\n`), and never applying ADV `DEF-01` `" "` padding.
   - Verbatim preservation of `CommonParam`, `Params` (float32), `face`, `time`, `voice_id`, and unknown sibling keys; `replace_box()`, `snapshot_state()`/`restore_state()`, `to_checkpoint_text()`, `render_raw_view_lines()`, forbidden `copy.deepcopy(box)`.
4. **Optional local CDN smoke test (path hygiene):** Gate strictly on `os.environ.get("MISORA_CDN_ROOT")` (zero hardcoded `D:\CDN\...` paths in repo) testing real `love`/`shiori`/`gacha`/`home` inspection and scratch-dir `save_bundle_lipsync()` round-trip.

---

## Remaining Chores

- Author lean pure-Python headless unit tests in `tests/test_lipsync_others_io.py` (with `MISORA_CDN_ROOT`-gated optional live smoke test).
- Run `tests.test_phase3_performance_config`, `tests.test_lipsync_others_io`, and full headless regression suite (`-B -W error::SyntaxWarning`).
- Regenerate `docs/architecture/MISORA_SYMBOL_INDEX.md` (`py -3.12 -B tools/generate_symbol_index.py` + `--check`) and update `docs/architecture/ARCHITECTURE.md` / `docs/specs/TECHNICAL_SPEC.md` if desired for the PR.
- Commit/PR from `D:\Misora-Editor-lipsync-01` (`feat/lipsync-01-core-io`).
