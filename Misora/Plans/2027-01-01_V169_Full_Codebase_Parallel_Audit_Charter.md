# Misora `v1.6.9` — Full-Codebase Parallel Blind Cross-Audit Charter (Rev 2: GPT Web Direct-Commit × Qwen Text-Block)

- **Date:** 2027-01-01
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Pinned Source Baseline:** `main @ 8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
- **Pinned AI Slices Mirror (for Qwen monoliths only):** `ai-slices @ 83794b7d0d3e3dced41b12b1842a7c2a9c6a4187`
- **Auditors (Dual-Blind Identical Scopes):**
  - **GPT Web:** Reads canonical repository files directly from `main @ 8ced16c5a67a` (or attached ZIP) — **does NOT need Riri `ai-slices`**. Has Linux/Python sandbox (no `UnityPy`). **Commits report directly to `ImaterialC/A`** at `Misora/Reviews/v169_audit/2027-01-01_Seg<NN>_*_GPT.md` and returns commit-pinned URL + compact summary.
  - **Qwen:** Has Linux/Python sandbox (no `UnityPy`). Reads canonical unsplit files at `8ced16c5a67a` and is offered **Riri `ai-slices @ 83794b7d0d3e` slices for monolith files** (optional fallback if full monolith fetch hits size limits). **Outputs its complete report as ONE single copy-pasteable fenced Markdown text block.**

---

## 1. Mandatory 3 Audit Lenses (Identical Across Every Segment)

1. **`BUG` (`P0` / `P1` / `P2`):** Confirmed defects — crashes, data loss/corruption, race conditions, silent edit drops, broken shortcuts/highlights/focus/grabs, security flaws, or contract violations.
2. **`OVERENG` (Overengineered / Unpractical):** Unnecessary complexity, dead/bloated code, fragile abstractions, impractical UX or maintenance friction, redundant layers.
3. **`OPINION` (Opini / Kritik / Saran):** Candid senior-engineer critique, architectural or UX trade-offs, and concrete practical suggestions (cleanly separated from hard bugs).

---

## 2. Anti-Hallucination & Cross-Comparison Rules

- **Strict Blind Independence:** GPT Web and Qwen audit **100% identical file scopes and sandbox probes** without reading each other's reports or prior reviews in `ImaterialC/A`.
- **Evidence Labeling (Mandatory on every `BUG` and `OVERENG` item):** `PROVEN-IN-SANDBOX` (with compact probe output) or `SOURCE-OBSERVED` (exact original `file:line`). Never fabricate `UnityPy` or Windows GUI runtime results.
- **Exact Original Line Citations:** Always cite original repository line numbers (`orig_line = slice_start + local_line - 1` when using Riri slices).

---

## 3. Master Scope Matrix (15 Parallel Segments)

| Seg | Cluster | Focus | `ImaterialC/A` Target Path (`Misora/Reviews/v169_audit/`) |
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
