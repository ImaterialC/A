# Misora Editor `v1.5.0` — Dual-AI Segmented Audit Charter (`GPT` vs `Qwen`)

- **Date:** 2026-12-26
- **Audited Release Baseline:**
  - Main Repo & Tag: `ImaterialC/Misora-Editor` @ `v1.5.0` (`main@bc064248a3daf9fddd31206830be6dfd473ef36f`)
  - Sliced Mirror (for Qwen / low-context readers): `ImaterialC/Misora-Editor` branch `ai-slices` (`a66f02c62db51d28d914803d46cb7a230b184591`, index at `ai-code-slices/00_MAP.md`)
  - Release Verification Closeout: `ImaterialC/A` `Misora/Reports/2026-12-25_V150_Release_Cut_Verification_Report.md` (`4838f9cbad18409312c0acedb7f3223e5d208efd`)
- **Uploaded Sandbox Pack (Provided to Both Auditors):**
  - Full `Misora-Editor` `v1.5.0` repo + `master.db` + Native Glossary v4 folder + real sample `.unity3d` edit targets:
    - `storydata_*.unity3d` (ADV Story)
    - `storydata_movie_*.unity3d` (Movie Subtitle)
    - `lipsyncothers_lipsync_gacha_*.unity3d` (LipSyncOthers mixed/gacha)
    - `lipsyncothers_lipsync_love_*.unity3d` (LipSyncOthers mandatory/love)

---

## Methodology (Anti-Bias Paired Comparison)

- **Same Segment, Two Independent Auditors:** Both **ChatGPT (GPT)** and **Qwen** audit each of the **5 segments independently** so Lead Web AI (Gemini) can cross-compare findings, filter false positives, and verify true defects without single-model confirmation bias.
- **Output Collection Paths:**
  - **ChatGPT (direct GitHub push):** Commit Markdown report directly to `ImaterialC/A` under `Misora/Reviews/v150_audit/2026-12-26_Seg<N>_<Slug>_GPT.md` (fallback: downloadable `.md` if GitHub write is unavailable).
  - **Qwen (single code block):** Output entire report in one unnested copy-pasteable code block; owner forwards it to Lead Web AI for archival under `Misora/Reviews/v150_audit/2026-12-26_Seg<N>_<Slug>_Qwen.md` and cross-audit synthesis.

---

## Audit Segments & Collection Registry

| Segment | Focus Area | Primary Files / `ai-code-slices/` | GPT Target Path (`ImaterialC/A`) | Qwen Archive Path (`ImaterialC/A`) |
|---|---|---|---|---|
| **Seg 1** | Bundle I/O, AST, Serialization, `PA-04`, Cross-Bundle Import & Destination Inject (Live Sandbox Stress on all 4 `.unity3d` samples) | `core/story_ast.py`, `bundle_io.py`, `monobehaviour_io.py`, `lipsync_others.py`, `subtitle_*.py`, `continuation_box.py`, `bundle_import.py`, `inject_workflow.py` (`core__story_ast`, `core__lipsync_others`, `core__subtitle_doc`) | `Misora/Reviews/v150_audit/2026-12-26_Seg1_Bundle_AST_Inject_GPT.md` | `Misora/Reviews/v150_audit/2026-12-26_Seg1_Bundle_AST_Inject_Qwen.md` |
| **Seg 2** | Editor Core State, Cross-Box Undo/Redo, Clipboard, Multi-Tier Ruler, Smart Auto Word Wrap & CSIF Codec | `core/undo_journal.py`, `win_clipboard.py`, `ruler_tiers.py`, `word_wrap.py`, `ngui_tags.py`, `script_codec.py`, `raw_text_snapshot.py`, `workspace.py`, `text_encoding.py` (`misora/`, `ui__mixins__all_script_view`) | `Misora/Reviews/v150_audit/2026-12-26_Seg2_Undo_Ruler_Wrap_Codec_GPT.md` | `Misora/Reviews/v150_audit/2026-12-26_Seg2_Undo_Ruler_Wrap_Codec_Qwen.md` |
| **Seg 3** | XUAT Provenance, MTL Engines, Offline Plugins (`DEC-25`), MeCab (`DEC-26`), Setup Wizard & Security/Path Containment | `core/xuat_index.py`, `xuat_cleanup.py`, `xunity_sync.py`, `mtl_engine.py`, `mtl_plugins/*`, `mecab/*`, `security.py`, `setup_wizard.py`, `search_engine.py`, `logger.py`, `boot_guard.py` (`core__xuat_*`, `core__xunity_sync`, `core__mtl_plugins__atlas_supervisor`, `core__mecab__supervisor`) | `Misora/Reviews/v150_audit/2026-12-26_Seg3_XUAT_MTL_MeCab_Security_GPT.md` | `Misora/Reviews/v150_audit/2026-12-26_Seg3_XUAT_MTL_MeCab_Security_Qwen.md` |
| **Seg 4** | GUI Host Wiring, All Script Excel Selection, Dark Chrome/Scrollbars, Dialogs, Shortcuts & Lifecycle Safety | `misora.py`, `core/win_chrome.py`, `ui/pa01_layout.py`, `ui/theme_utils.py`, `ui/dual_view.py`, `ui/subtitle_editor.py`, `ui/mixins/*`, `ui/dialogs/*` (`misora/`, `ui__mixins__*`, `ui__dialogs__*`, `ui__pa01_layout`, `ui__dual_view`, `ui__subtitle_editor`) | `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_GPT.md` | `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_Qwen.md` |
| **Seg 5** | Native Glossary v4 & Misora Auto Story CLI (`story.bat`, `master.db`, Glossary v4 + 4 `.unity3d` samples — Pre-`v1.5.1` Audit) | `core/glossary_v4/*`, `story_workflow.py`, `story_packet.py`, `story_worker.py`, `story_apply.py`, `story_bundle.py`, `story_family.py`, `story_files.py`, `story_dashboard.py`, `story.bat` (`core__glossary_v4__masking`, `core__story_workflow`) | `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_GPT.md` | `Misora/Reviews/v150_audit/2026-12-26_Seg5_GlossaryV4_StoryCLI_Qwen.md` |

---

## Shared Reporting Standard (Enforced on Both GPT & Qwen)

Every reported issue MUST include:
1. **Severity:** `P0` (data corruption / game freeze / crash / silent data loss), `P1` (functional bug / security / contract break), `P2` (edge case / UX defect), `P3` (minor hygiene — keep sparse).
2. **Evidence Tag:** `[SANDBOX-REPRODUCED]` (executed against uploaded code/samples with exact command + output), `[CODE-VERIFIED]` (exact file + symbol/line + concrete trigger path), or `[HYPOTHESIS]` (requires native Windows Tk/client verification).
3. **Concrete Fix Direction:** Root cause + minimal safe fix (do NOT flag intentional contracts such as `DEF-01` single-space binary empty sentinel, `DEC-25`/`DEC-26` explicit non-sandbox disclosure, or `DEC-04` icon freeze).
4. **Sandbox Experiment Log:** Exact read-only / scratch-copy scripts executed on the uploaded files and observed results.
