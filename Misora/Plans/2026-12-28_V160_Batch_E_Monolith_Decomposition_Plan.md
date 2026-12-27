# Implementation Plan — `v1.6.0` Batch E (Full 3-Wave Monolith Decomposition & 3-Checkpoint Strategy)

- **Status:** UPGRADED EXECUTION-READY ARCHITECTURE PLAN (v2 — Full Decomposition: `misora.py` `18,630 L` -> `~3,500 L`, `core/story_workflow.py` `3,076 L` -> `~900 L`, Win32 Supervisor Deduplication `-550 L`)
- **Why Upgraded:** Leaving `misora.py` at 13,200 lines still leaves a monolith that overflows AI context windows, requires 37 Riri slices, slows auditors, and breeds duplicated logic (`on_save` vs `_save_document_entry`, 4x box-edit commit paths). Taking `misora.py` down to `~3,500` lines of thin host orchestration makes every subsystem small enough (`500–2,400 L`) to read, test, and audit in a single pass.
- **Governance Alignment (`DEC-20`, `DEC-23`, `MOD-01..13`):**
  - **Zero behavior changes & zero dead-code deletion (`DEC-20`).**
  - **Zero changes to `MisoraApp`'s 9-mixin MRO** and **zero callable-count changes** on any existing `ui/mixins/*` class (`MOD-01..13`).
  - **Thin Delegation Wrappers on `MisoraApp`:** Every existing method name remains on `MisoraApp` as a 2–4 line wrapper delegating to `ui/kernels/*.py`, preserving 100% compatibility with `MisoraApp.__new__` headless tests and external callers.
  - **Zero module-scope `import misora` inside `ui/kernels/*`:** All mockable host/module symbols (`messagebox`, `filedialog`, `shutil`, `_save_bundle_for_doc`, `_ensure_safe_directory`, etc.) are resolved dynamically via `ui/legacy_seam.py` (`legacy_attr(...)`), so `mock.patch.object(misora, ...)` continues to intercept cleanly.

---

## 1. Full Target Footprint After Batch E (`v1.6.0`)

| Area | Current Size (`v1.5.9`) | Target Size (`v1.6.0`) | Reduction |
|---|---:|---:|---:|
| **`misora.py`** | 18,630 L (886 KB · 37 slices) | **~3,500 L** (~165 KB · ~7 slices) | **-81% (-15,100 L)** |
| **`core/story_workflow.py`** | 3,076 L (146 KB · 7 slices) | **~900 L** (~42 KB · 2 slices) | **-71% (-2,176 L)** |
| **Win32 Supervisors (`atlas` + `mecab`)** | 2,806 L (duplicated Win32/PE/Job code) | **~2,250 L** (+ shared `core/win32_process.py`) | **-550 L duplicated code** |

*(Note: `ui/dual_view.py` [63 KB], `ui/xuat_cache.py` [50 KB], `core/story_ast.py` [50 KB], `core/xuat_cleanup.py` [48 KB], `core/search_engine.py` [45 KB] are ~1,000–1,400 L each — already within single-module auditability and do NOT need risky splits for `v1.6.0`.)*

---

## 2. Three-Checkpoint Test Strategy (Minimum Friction, Zero Blind Risk)

To avoid both testing after every tiny edit (slow) AND moving 17,000 lines before running a single test (un-debuggable):

| Checkpoint | Runs Immediately After | What It Verifies | Why This Checkpoint Matters |
|---|---|---|---|
| **Checkpoint 1** *(Functional Lock)* | **Batch A + B + C + D** *(all bug fixes complete, zero monolith refactoring yet)* | Full **46-suite** headless CI + new audit regression tests + **real Windows `UnityPy` 4-bundle round-trip** (`storydata`, `love`, `gacha`, `movie`) | Proves 100% of audit fixes are green BEFORE moving a single line of monolith code. Any later failure is guaranteed to be a pure wiring/seam issue. |
| **Checkpoint 2** *(Seam Proof)* | **Wave E1 + Wave E2** (`story_workflow.py` split + `win32_process.py` + first `-6,500 L` of `misora.py`) | Full **46-suite** headless CI + AST zero-`import misora` check + `test_mod_01..13` + `test_bugfix_w1b_replace_undo_save_kernel` + `test_stab_w0_02_teardown_lifecycle` | Proves the `ui/kernels/` + `ui/legacy_seam.py` + `story_workflow` facade pattern passes every `mock.patch` and MRO test before extracting the remaining `-8,600 L`. |
| **Checkpoint 3** *(Final `v1.6.0` Release Gate)* | **Wave E3** (final `-8,600 L` of `misora.py` + `Audit_2026-12-27/` deleted + `__version__ = "1.6.0"`) | Full **46-suite** local + **Hosted CI (Windows + Ubuntu)** + **Live Windows Tk** suites + N-4 symbol index regen (`--check` PASS) + Docs sync + 1 PR -> Merge **`v1.6.0`** | Final release certification with clean repo, small modules, and zero regressions. |

---

## 3. Detailed 3-Wave Extraction Map

### Wave E1 — Core Pipeline & Win32 Supervisor Split (`-2,700 L` monolith/duplication)
1. **Split `core/story_workflow.py` (`3,076 L` -> `~900 L`, 100% Pure Stdlib / Rule 22):**
   - `core/story_config.py` (~750 L): `WorkflowPaths`, token budget validators, config normalize/save/discover/resolve, manifest & Kyouka inventory cache helpers, `_scan_redirected_resources`, `_local_status`, `_sync_ids`, `select_targets`.
   - `core/story_web.py` (~380 L): `_git_process`, `_git_bytes`, `_git`, `_infer_web_repo`, `_validate_web_repo`, `_sync_web_repo`, `_publish_web`, `_fetch_web_refs`, `_web_entries`, `_web_blob`, `_web_preference`.
   - `core/story_dispatch.py` (~520 L): prompt builders (`PROMPT`, `AGENT`, `DIRECT`, `_web_prompt`, `_batch_prompts`, `render_agents_md`), token estimator & partitioners, `_dispatch_options`, `_job_files`, `_write_job`, `_write_zip`, `_publish_dispatch`, `_read_zip`, `_same_reply`, durable `isolation.json` ledger.
   - `core/story_launcher.py` (~420 L): `choose`, `_configure`, `_settings`, `_collect_now`, `_choose_dispatch`, `_start`, `_undo_latest`, `_browse`, `_show_runs`, `_menu`, `_resolve`, `_launcher`.
   - `core/story_workflow.py` (~900 L): `Library` orchestrator + `main()` + full backward-compatible re-exports + seam routing so `mock.patch("core.story_workflow.opened|_git|choose|inspect_lipsync_bundle")` continues working seamlessly.
2. **Extract Shared Win32 Process Containment (`core/win32_process.py`, ~350 L):**
   - Consolidate identical Win32 ctypes structures (`_SECURITY_ATTRIBUTES`, `_STARTUPINFOW`/`EXW`, `_JOBOBJECT_*`, `_load_kernel32`), suspended `CreateProcessW` + `PROC_THREAD_ATTRIBUTE_HANDLE_LIST` + `KILL_ON_JOB_CLOSE` Job Object assignment, and PE header inspection shared by `core/mtl_plugins/atlas_supervisor.py` and `core/mecab/supervisor.py`. Both supervisors import from `core/win32_process.py`, preventing future security/concurrency drift!

### Wave E2 — `misora.py` Shell, Theme, Document I/O & Persistence (`-6,500 L`, `18,630 L` -> `~12,100 L`)
Create `ui/kernels/__init__.py` (pure marker, zero `import misora`) + 4 focused kernel modules:
1. **`ui/kernels/lifecycle_prefs_kernel.py` (~1,600 L):**
   - `_load_user_prefs`, `_save_user_prefs`, `_teardown_app_resources` (isolated cleanup phases), `_on_app_exit`, MeCab runtime init/polling/shutdown, geometry persistence & boot/window helpers.
2. **`ui/kernels/theme_style_kernel.py` (~1,200 L):**
   - `_apply_styles`, `_apply_theme_and_fonts_live`, DPI/font scaling helpers, theme preset switching & live WCAG refresh.
3. **`ui/kernels/document_io_kernel.py` (~2,200 L):**
   - `open_file`, folder/project/workspace loading, `_update_views`, subtitle/LipSync mode transitions, `_inject_document_entry`, `_snapshot_and_remap_doc_metadata`, `_reload_diverged_entry_from_disk`, `_check_external_bundle_conflict_before_save`.
4. **`ui/kernels/persistence_kernel.py` (~1,500 L):**
   - Unified `_persist_document_core()` shared by `on_save` and `_save_document_entry` (eliminating `SEG9-O2` twin-pipeline drift!), `_sync_active_doc_from_widgets`, `on_reload`, backup/checkpoint/XUAT save hooks.

*-> Run **Checkpoint 2** right here (46-suite CI + MOD-01..13 + AST zero-`import misora` check).*

### Wave E3 — `misora.py` Editing, Undo, Replace, CAT ADV, MTL, Glossary & XUAT (`-8,600 L`, `~12,100 L` -> `~3,500 L`)
Extract the remaining 5 domain kernels into `ui/kernels/`:
5. **`ui/kernels/box_edit_kernel.py` (~2,400 L):**
   - Shared `_commit_box_edit()` helper (`SEG9-O5`), `_on_dialogue_edited`, `_commit_speaker_edit`, `on_box_paste` (Insert/Replace atomic transactions), `on_delete_artificial_box`, PA-04 continuation UI handlers, box copy/cut/select, raw/v2 view apply.
6. **`ui/kernels/undo_replace_kernel.py` (~2,100 L):**
   - `on_undo`, `on_redo`, `_apply_delta` (decomposed into clean per-delta-type handler functions!), `_restore_failed_undo_op`, `_evaluate_checkpoints_for_op`, `on_replace_next`, `on_replace_all` (decomposed into scan/plan/confirm/write/summary), `apply_auto_word_wrap`.
7. **`ui/kernels/adv_host_kernel.py` (~1,100 L):**
   - `_adv_flush`, `_adv_propose`, `_commit_adv_change`, `_apply_native_adv`, `_measure_clean_dialogue`, CAT ADV saved baselines & calibrated Dialogue ruler host glue.
8. **`ui/kernels/mtl_host_kernel.py` (~1,300 L):**
   - `_on_mtl_all_script_translate_all`, `_poll_mtl_queue`, single-box MTL dispatch, offline/online provider & drawer host glue.
9. **`ui/kernels/glossary_xuat_kernel.py` (~1,700 L):**
   - Desktop Glossary v4 copy/paste & `_show_paste_preview_and_apply`, armed `XU003` save/export guards, `_poll_xuat_index_queue`, `_build_xuat_batch_targets`, XUAT sync/cleanup dialog host glue.

*-> Run **Checkpoint 3** (Final `v1.6.0` Release Gate: 46-suite local + Hosted CI Windows/Ubuntu + Live Windows Tk + N-4 + Docs + Merge `v1.6.0`!).*

---

## 4. What Remains in `misora.py` (~3,500 L)
- Clean, scannable `MisoraApp` class definition (9-mixin MRO untouched!), `__init__` layout/widget bootstrap, thin 2–4 line delegation wrappers for all extracted methods, and core Tk root bindings.
- Every single file in `core/` and `ui/kernels/` stays under **~2,400 lines** (most under **1,500 lines**), slashing Riri slices, eliminating AI context fatigue, and making future feature work and audits dramatically faster and less error-prone.
