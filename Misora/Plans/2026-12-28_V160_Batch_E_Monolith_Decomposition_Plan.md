# Implementation Plan — `v1.6.0` Batch E (Optional Post-D Structural Phase): Safe Monolith Decomposition (`core/story_workflow.py` & `misora.py`)

- **Status:** EXECUTION-READY ARCHITECTURE PLAN (Execute ONLY AFTER Batches A–D pass the unified verification gate, so correctness fixes and structural extraction never tangle!)
- **Governance Alignment:** Fully complies with `DEC-23` (Strangler Fig, zero module-scope `import misora` in `ui/**`, dynamic `ui/legacy_seam.py` lookups so legacy `mock.patch.object(misora, ...)` keeps working, zero behavior change, zero dead-code deletion under `DEC-20`) AND preserves **exact 9-mixin MRO & callable counts** across `test_mod_01..13` and `test_bugfix_w2a::test_14`!

---

## 1. Zero-Risk Delegation Pattern (Why Existing MOD & Mock Tests Will NOT Break)

Instead of altering `MisoraApp`'s 9-mixin MRO or adding callables to `ChromeMixin` / `PanelsMixin` / `SearchReplaceMixin` / `MtlDrawerMixin` / `AllScriptViewMixin`:
- **Rule 1 (Thin Host Wrappers):** Keep every existing method name on `MisoraApp` as a 2–4 line wrapper delegating to pure/kernel functions in new dedicated modules (e.g., `def on_replace_all(self, ...): return edit_undo_kernel.on_replace_all(self, ...)`).
  - Result: **0 MRO changes**, **0 MOD-01..13 callable-count changes**, **100% compatibility** with `MisoraApp.__new__` headless tests!
- **Rule 2 (`ui/legacy_seam.py` Dynamic Resolution):** Inside extracted `misora.py` kernel modules, NEVER `import misora` at module scope; resolve any test-mocked symbol (`messagebox`, `filedialog`, `shutil`, `_save_bundle_for_doc`, `_ensure_safe_directory`, etc.) via `legacy_attr("...")` from `ui/legacy_seam.py`.
- **Rule 3 (`core/story_workflow.py` Re-Export Facade):** Keep `core/story_workflow.py` re-exporting every existing public & test-referenced symbol (`WorkflowPaths`, `Library`, `main`, `partition_episodes*`, `estimate_episode_tokens`, `_git`, `_validate_web_repo`, `_read_zip`, `_load_kyouka_inventory`, `_choose_dispatch`, `_menu`, `_settings`, `_undo_latest`, etc.) and resolve mockable symbols (`opened`, `_git`, `choose`, `inspect_lipsync_bundle`) through a single seam so all `mock.patch("core.story_workflow.X")` tests stay 100% green!

---

## 2. Phase E1 — Split `core/story_workflow.py` (`3,076 L` -> `~1,000 L`, Pure Stdlib)

| New Module | Extracted Responsibility | Approx LOC |
|---|---|---:|
| **`core/story_config.py`** | `WorkflowPaths`, token budget constants/validators, `normalize_workflow_config`, `save_workflow_config`, `discover_workflow_paths`, `resolve_workflow_paths`, `_latest_manifest`, `manifest_rows`, `_scan_redirected_resources`, `_read_kyouka_inventory`/`_load_kyouka_inventory`/`_save_kyouka_inventory`, `_local_status`, `_sync_ids`, `select_targets` | ~750 |
| **`core/story_web.py`** | `_git_process`, `_git_bytes`, `_git`, `_infer_web_repo`, `_validate_web_repo`, `_sync_web_repo`, `_publish_web`, `_fetch_web_refs`, `_web_entries`, `_web_blob`, `_web_preference` | ~380 |
| **`core/story_dispatch.py`** | Prompt templates (`PROMPT`, `AGENT`, `DIRECT`, `_web_prompt`, `_batch_prompts`, `render_agents_md`), `estimate_episode_tokens`, `partition_episodes`, `partition_episodes_by_tokens`, `_dispatch_options`/`_validate_dispatch`, `_job_files`, `_write_job`, `_write_zip`, `_publish_dispatch`, `_read_zip`, `_same_reply`, durable `isolation.json` ledger (`record_isolation`, `resolve_isolation`, `open_isolations`) | ~520 |
| **`core/story_launcher.py`** | Interactive CLI UX (`choose`, `_configure`, `_settings`, `_collect_now`, `_choose_dispatch`, `_start`, `_undo_latest`, `_browse`, `_show_runs`, `_menu`, `_resolve`, `_launcher`) | ~420 |
| **`core/story_workflow.py`** | `Library` orchestrator + `main()` CLI entrypoint + compatibility re-exports (`__all__`) | ~1,000 |

- **Rule 22 guarantee:** All 5 modules remain 100% pure stdlib (zero `tkinter` or `UnityPy` at import time).

---

## 3. Phase E2 — Surgical Strangler-Fig Extraction from `misora.py` (`18,630 L` -> `~13,200 L`, `-5,400 L`)

Extract the **top bloated 230–668-line kernels** flagged in Segment 9 (strictly zero behavior change, keeping thin delegation wrappers on `MisoraApp` and zero MRO changes):

| New Module | Extracted `MisoraApp` Kernels (with Seg 9 LOC) | Approx LOC Shaved |
|---|---|---:|
| **`ui/kernels/__init__.py`** | Package init (pure marker, zero `import misora`) | — |
| **`ui/kernels/theme_style_kernel.py`** | `_apply_styles` (423 L) + `_apply_theme_and_fonts_live` (407 L) + style/color application helpers | ~950 |
| **`ui/kernels/persistence_kernel.py`** | Unify `on_save` (262 L) & `_save_document_entry` (197 L) shared core (`SEG9-O2`) + `_load_user_prefs` (199 L) + `_save_user_prefs` (154 L) + `_snapshot_and_remap_doc_metadata` (109 L) + `_reload_diverged_entry_from_disk` (125 L) + `_check_external_bundle_conflict_before_save` | ~1,350 |
| **`ui/kernels/edit_undo_kernel.py`** | `_apply_delta` (520 L — split cleanly into per-delta-type handler dict!) + `on_replace_all` (668 L — split into scan/plan/confirm/write/summary helpers!) + `on_box_paste` (299 L) + shared `_commit_box_edit` helper (`SEG9-O5`) | ~1,850 |
| **`ui/kernels/wrap_lifecycle_kernel.py`** | `_show_paste_preview_and_apply` (428 L) + `apply_auto_word_wrap` (372 L) + `_teardown_app_resources` (236 L — split into isolated cleanup phases) | ~1,250 |

- **What intentionally stays in `misora.py` for `v1.6.0`:** `__init__`, `MisoraApp` class composition (9-mixin MRO untouched!), thin delegation wrappers, top-level `tk.Tk` root lifecycle, and active event/view orchestration. Further splitting of remaining ~13k lines (e.g. `open_file`, `_update_views`, MTL/Glossary glue) can proceed in `v1.6.x` once `v1.6.0` ships cleanly.
- **Verification Gate for Batch E:**
  1. Zero module-scope `import misora` across `ui/kernels/*.py` (AST test).
  2. Exact 9-mixin MRO & all `test_mod_01..13` callable counts unchanged.
  3. Full **46-suite** local + Hosted CI (Windows + Ubuntu) + **Live Windows Tk** suites (`test_pa02b_live_tk`, `test_v154_adv_live_tk`, `test_stab_w0_02_teardown_lifecycle`, `test_stab_w1_01..11`) GREEN.
  4. Update `tools/generate_symbol_index.py` (include `ui/kernels/*.py` automatically via `ui/**/*.py` + new `core/story_*.py` via `core/*.py`) and regenerate N-4 `docs/architecture/MISORA_SYMBOL_INDEX.md` (`--check` PASS).
