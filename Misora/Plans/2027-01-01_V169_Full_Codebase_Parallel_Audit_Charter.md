# Misora `v1.6.9` — Full-Codebase Parallel Blind Cross-Audit Charter (GPT Web × Qwen + Local Windows Track 0)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Source Baseline:** `main @ 6ec7f0ab5e1ea1d9d7e9cc518c96e659440fe4e6` (`v1.6.9`, PR #86)
- **Pinned AI Slices Mirror:** `ai-slices @ 8fea486e0229e4f18552f510f2e388ee3b08af86` (220 mapped files, 72 split folders)
- **Auditors (Dual-Blind Identical Scopes):**
  - **GPT Web** (Linux/Python sandbox, no `UnityPy`, reads uploaded `6ec7f0ab5e1e` repo ZIP or exact pinned GitHub raw files)
  - **Qwen** (Linux/Python sandbox, no `UnityPy`, reads exact pinned raw GitHub `ai-slices @ 8fea486e0229` & `6ec7f0ab5e1e` URLs — zero Google Drive)
- **Complementary Local Hardware Track:** **Track 0 (Chores Agent on Windows 11, `D:\Misora-Editor`)** — runs Live Windows Tk (`v1.6.9` NumLock/CapsLock/Ctrl+F/Highlight/Focus/DarkMenuBar), full Tier 1–2 headless suites, and real `UnityPy` 4-bundle probes.

---

## 1. Mandatory 3 Audit Lenses (Identical Across Every Segment)

Every auditor (GPT Web and Qwen) MUST evaluate their assigned segment strictly through these **3 separate lenses**:

1. **`BUG` (`P0` / `P1` / `P2`):** Confirmed defects — crashes, data loss/corruption, race conditions, silent edit drops, broken shortcuts/highlights/focus/grabs, security flaws, or contract violations.
2. **`OVERENG` (Overengineered / Unpractical):** Unnecessary complexity, dead/bloated code, fragile abstractions, impractical UX or developer-workflow friction, redundant layers that increase bug surface without proportional safety value.
3. **`OPINION` (Opini / Kritik / Saran):** Candid senior-engineer critique, architectural or UX trade-offs, and concrete actionable suggestions (kept cleanly separate from hard bugs).

---

## 2. Anti-Hallucination & Cross-Comparison Rules

- **Strict Blind Independence:** GPT Web and Qwen run on **100% identical file scopes and sandbox probes** without reading each other's reports or prior audit reviews in `ImaterialC/A`.
- **Evidence Labeling (Mandatory on every `BUG` and `OVERENG` item):**
  - `PROVEN-IN-SANDBOX` — reproduced with an executed Python/Git/AST/HTML probe in the auditor's sandbox (include compact observed output).
  - `SOURCE-OBSERVED` — verified directly from exact code lines (e.g., Windows-only Win32/Tk runtime behavior or `UnityPy` boundary that cannot execute in Linux headless sandbox).
- **No `UnityPy` Fabrication:** Neither GPT Web nor Qwen has `UnityPy`. Never claim real `.unity3d` SerializedFile extraction/repacking succeeded; test pure-Python models, synthetic `StoryDocument`/`LipSyncOthersDocument`/`SubtitleDocument` TypeTrees, and mocked I/O boundaries honestly, and label UnityPy runtime checks as out-of-sandbox (covered by Track 0).
- **Exact Original Line Citations:** Always cite **original repository line numbers** (`orig_line = slice_start + local_line - 1`), never slice-local line `1`.
- **Reconciliation Policy (Lead AI):** When GPT Web and Qwen reports return, Lead AI cross-checks every finding directly against live `ai-slices @ 8fea486e0229`, categorizes into `DUAL-CONFIRMED`, `SINGLE-AUDITOR VERIFIED`, or `DISPROVEN / FALSE POSITIVE`, and synthesizes a unified remediation plan before any code is modified.

---

## 3. Master Scope Matrix (15 Parallel Segments + Track 0)

| Seg | Cluster | Focus | Output Report Basenames (`ImaterialC/A/Misora/Reviews/v169_audit/`) |
|---|---|---|---|
| **01** | A (GUI) | Shortcuts, NumLock/AltGr, Focus & Grab Lifecycle (`v1.6.9` Hotspot) | `2027-01-01_Seg01_Shortcuts_Focus_Grabs_{GPT\|Qwen}.md` |
| **02** | A (GUI) | UI Highlight/Selection, WCAG, Ruler, Preview & Ruby | `2027-01-01_Seg02_Highlights_Ruler_Preview_Ruby_{GPT\|Qwen}.md` |
| **03** | A (GUI) | Workspace Mixins (Panels, Chrome, Dock, All Script, Dual, Subtitle, Log) | `2027-01-01_Seg03_Workspace_Mixins_Dual_Subtitle_{GPT\|Qwen}.md` |
| **04** | A (GUI) | Desktop Core Kernels (Doc I/O, Persistence, Undo, Clipboard/Raw, Replace, Wrap) | `2027-01-01_Seg04_Desktop_Core_Kernels_Search_{GPT\|Qwen}.md` |
| **05** | A (GUI) | Options Modal, Bundle Integrity/Inspector UI, Tier-2 Restore UI & Lifecycle | `2027-01-01_Seg05_Dialogs_Options_Integrity_Lifecycle_{GPT\|Qwen}.md` |
| **06** | A (GUI) | MTL Drawer, XUAT Dialogs & Host Kernels | `2027-01-01_Seg06_MTL_XUAT_Glossary_UI_Hosts_{GPT\|Qwen}.md` |
| **07** | B (Core) | Story AST, Binary/v2 Codec, PA-04, Auto Word Wrap & Revert Unwrap | `2027-01-01_Seg07_Story_AST_Wrap_PA04_Codec_{GPT\|Qwen}.md` |
| **08** | B (Core) | Bundle I/O, Integrity/Health, Translation Inspector, Tier-2, LipSync & Subtitle Core | `2027-01-01_Seg08_Bundle_Integrity_Tier2_Media_Core_{GPT\|Qwen}.md` |
| **09** | B (Core) | CAT ADV State Machine, Local Overrides & Calibrated Ruler | `2027-01-01_Seg09_CAT_ADV_Commands_Edits_Ruler_{GPT\|Qwen}.md` |
| **10** | B (Core) | XUAT Stack, Search Engine & Glossary v4 Core/Desktop | `2027-01-01_Seg10_XUAT_Search_GlossaryV4_Core_{GPT\|Qwen}.md` |
| **11** | B (Core) | MTL Engine, Offline Plugins, MeCab Supervisor & Security/Win32 | `2027-01-01_Seg11_MTL_Plugins_MeCab_Security_Win32_{GPT\|Qwen}.md` |
| **12** | C (CLI/CI) | Auto Story: Worker, Stage-0 Autofix, 2-Gate QC & Extraction/Apply | `2027-01-01_Seg12_AutoStory_Worker_QC_Apply_{GPT\|Qwen}.md` |
| **13** | C (CLI/CI) | Auto Story: Dispatch, Parallel, Git-First Web/Reset & Workflow Lifecycle | `2027-01-01_Seg13_AutoStory_Workflow_Dispatch_Web_{GPT\|Qwen}.md` |
| **14** | C (CLI/CI) | Auto Story: Config, Kyouka Inventory, Interactive Launcher & HTML Dashboard | `2027-01-01_Seg14_AutoStory_Config_Launcher_Dashboard_{GPT\|Qwen}.md` |
| **15** | C (CLI/CI) | CI, Tier 0–3 Runner, Windows EXE Release Pipeline & Repo Hygiene | `2027-01-01_Seg15_CI_Tests_Release_Repo_Hygiene_{GPT\|Qwen}.md` |
| **Track 0** | Local Win | Live Windows Tk `v1.6.9` + Real `UnityPy` 4-Bundle Probe + Tier 1–2 Gate | `2027-01-01_Track0_Windows_LiveTk_UnityPy_Report.md` |

---

## 4. Prompt Pack Reference
All 30 copy-pasteable prompts (15 GPT Web + 15 Qwen) and the Track 0 local prompt live in:
- `Misora/Plans/2027-01-01_V169_Audit_Prompt_Pack_Seg01_to_Seg15.md`
