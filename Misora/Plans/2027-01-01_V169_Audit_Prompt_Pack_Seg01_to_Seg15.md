# Misora `v1.6.9` — Parallel Audit Scope & Probe Index (Segmen 01–15: GPT Web × Qwen + Track 0)

- **Pinned Source Baseline:** `ImaterialC/Misora-Editor` `main @ 6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6` (`v1.6.9`)
- **Pinned AI Slices Mirror:** `ai-slices @ 8fea486e0229e4f18552f510f2e388ee3b08af86`
- **Charter:** `Misora/Plans/2027-01-01_V169_Full_Codebase_Parallel_Audit_Charter.md` (`b342a141`)
- **3 Mandatory Lenses:** `1. BUG (P0/P1/P2)` · `2. OVERENG (Overengineered / Unpractical)` · `3. OPINION (Opini / Kritik / Saran)`

---

## Segment 01 — Shortcuts, NumLock/AltGr, Focus & Grab Lifecycle (`v1.6.9` Hotspot)
- **Files:** `misora.py` (L1440-2320), `ui/legacy_seam.py`, `ui/dark_menubar.py`, `ui/mixins/speaker_autocomplete.py`, `ui/ai_prompt_panel.py`, `ui/live_preview.py`, `ui/kernels/box_edit_kernel.py`
- **Slices (`8fea486e`):** `ai-code-slices/misora/04_L1489-1991.py.txt`, `05_L1992-2498.py.txt`, `ui__ai_prompt_panel/01_L1-547.py.txt`, `ui__kernels__box_edit_kernel/03_L883-1267.py.txt` + unsplit canonical files at `6ec7f0ab`.
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg01_Shortcuts_Focus_Grabs_{GPT|Qwen}.md`

## Segment 02 — UI Highlight/Selection, WCAG, Ruler, Preview & Ruby
- **Files:** `ui/theme_utils.py`, `ui/kernels/theme_style_kernel.py`, `ui/dialogue_ruler.py`, `ui/preview_ruby.py`, `ui/ruby_layout.py`, `ui/ruby_view.py`, `ui/pa01_layout.py`, `ui/geometry.py`, `ui/widgets.py`, `assets/preview_frames.py`, `assets/icon.py`, `assets/splash.py`
- **Slices (`8fea486e`):** `ui__kernels__theme_style_kernel/01..04`, `ui__pa01_layout/01..03`, `ui__widgets/01..02` + unsplit files at `6ec7f0ab`.
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg02_Highlights_Ruler_Preview_Ruby_{GPT|Qwen}.md`

## Segment 03 — Workspace Mixins: Panels, Chrome, Bottom Dock, All Script, Dual & Subtitle UI
- **Files:** `ui/mixins/{panels,chrome,bottom_dock,all_script_view,side_drawer}.py`, `ui/dual_view.py`, `ui/subtitle_editor.py`, `ui/dialogs/debug_console.py`
- **Slices (`8fea486e`):** `ui__mixins__panels/01..04`, `chrome/01..02`, `bottom_dock/01..02`, `all_script_view/01..04`, `ui__dual_view/01..03`, `ui__subtitle_editor/01..02` + unsplit files at `6ec7f0ab`.
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg03_Workspace_Mixins_Dual_Subtitle_{GPT|Qwen}.md`

## Segment 04 — Desktop Core Kernels: Doc I/O, Persistence, Undo, Clipboard/Raw, Replace & Wrap
- **Files:** `ui/kernels/{document_io,persistence,undo,box_clipboard_raw,replace,word_wrap}_kernel.py`, `ui/replace_prescan_dialog.py`, `ui/mixins/{search_replace,shell_integration}.py`
- **Slices (`8fea486e`):** `document_io_kernel/01..05`, `persistence_kernel/01..03`, `undo_kernel/01..02`, `box_clipboard_raw_kernel/01..03`, `replace_kernel/01..02`, `word_wrap_kernel/01..02`, `search_replace/01..02`, `shell_integration/01..02` + unsplit `ui/replace_prescan_dialog.py`.
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg04_Desktop_Core_Kernels_Search_{GPT|Qwen}.md`

## Segment 05 — Options Modal, Bundle Integrity/Inspector UI, Tier-2 Restore UI & Lifecycle
- **Files:** `ui/dialogs/options_modal.py`, `ui/dialogs/options_tabs/*`, `ui/dialogs/{common,continuation_warning,setup_wizard,inject_dialog,bundle_audit_common,bundle_integrity_dialog,translation_inspector_dialog}.py`, `ui/tier2_restore_dialog.py`, `ui/kernels/{bundle_tools,tier2,lifecycle_prefs}_kernel.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg05_Dialogs_Options_Integrity_Lifecycle_{GPT|Qwen}.md`

## Segment 06 — MTL Drawer, XUAT Dialogs & Host Kernels
- **Files:** `ui/mixins/mtl_drawer.py`, `ui/mtl_drawer_helpers.py`, `ui/xuat_cache.py`, `ui/dialogs/mtl*.py`, `ui/dialogs/xuat*.py`, `ui/dialogs/glossary_preview.py`, `ui/kernels/{mtl,glossary,xuat}_host_kernel.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg06_MTL_XUAT_Glossary_UI_Hosts_{GPT|Qwen}.md`

## Segment 07 — Story AST, Binary/v2 Codec, PA-04, Auto Word Wrap & Revert Unwrap
- **Files:** `core/{story_ast,continuation_box,word_wrap,ngui_tags,script_codec,undo_journal,raw_text_snapshot,text_encoding,workspace}.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg07_Story_AST_Wrap_PA04_Codec_{GPT|Qwen}.md`

## Segment 08 — Bundle I/O, Integrity/Health, Translation Inspector, Tier-2, LipSync & Subtitle Core
- **Files:** `core/{bundle_io,monobehaviour_io,bundle_import,bundle_integrity,installed_bundles,translation_inspector,tier2_backup,inject_workflow,lipsync_others}.py`, `core/subtitle_{doc,io,codec,scripts,session}.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg08_Bundle_Integrity_Tier2_Media_Core_{GPT|Qwen}.md`

## Segment 09 — CAT ADV State Machine, Local Overrides & Calibrated Ruler
- **Files:** `core/{adv_commands,adv_edits,ruler_tiers}.py`, `ui/adv_inspector.py`, `ui/kernels/adv_host_kernel.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg09_CAT_ADV_Commands_Edits_Ruler_{GPT|Qwen}.md`

## Segment 10 — XUAT Stack, Search Engine & Glossary v4 Core/Desktop
- **Files:** `core/{xuat_index,xunity_sync,xuat_cleanup,search_engine}.py`, `core/glossary_v4/*`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg10_XUAT_Search_GlossaryV4_Core_{GPT|Qwen}.md`

## Segment 11 — MTL Engine, Offline Plugins, MeCab Supervisor & Security/Win32
- **Files:** `core/mtl_engine.py`, `core/mtl_plugins/*`, `core/mecab/*`, `core/{security,ai_prompt_presets,win32_process,win_chrome,win_clipboard,boot_guard,logger,font_manager,setup_wizard}.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg11_MTL_Plugins_MeCab_Security_Win32_{GPT|Qwen}.md`

## Segment 12 — Auto Story: Worker, Stage-0 Autofix, 2-Gate QC & Extraction/Apply
- **Files:** `core/story_{worker,qc,family,packet,apply,bundle,files,holds}.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg12_AutoStory_Worker_QC_Apply_{GPT|Qwen}.md`

## Segment 13 — Auto Story: Dispatch, Parallel, Git-First Web/Reset & Workflow Lifecycle
- **Files:** `core/story_{workflow,dispatch,web,parallel,reset,resilience,progress}.py`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg13_AutoStory_Workflow_Dispatch_Web_{GPT|Qwen}.md`

## Segment 14 — Auto Story: Config, Kyouka Inventory, Interactive Launcher & HTML Dashboard
- **Files:** `core/story_{config,kyouka,launcher,dashboard}.py`, `story.bat`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg14_AutoStory_Config_Launcher_Dashboard_{GPT|Qwen}.md`

## Segment 15 — CI, Tier 0–3 Runner, Windows EXE Release Pipeline & Repo Hygiene
- **Files:** `.github/workflows/*`, `.github/scripts/build_gemini_index.py`, `tests/{run_tier,test_architecture_guard,test_release}.py`, `tools/generate_symbol_index.py`, `tools/release/*`, `misora*.bat`, `PROJECT_STATE.md`, `AGENTS.md`, `__init__.py`, `requirements.txt`, `.gitignore`
- **Outputs:** `Misora/Reviews/v169_audit/2027-01-01_Seg15_CI_Tests_Release_Repo_Hygiene_{GPT|Qwen}.md`
