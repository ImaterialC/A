# Kyouka Asset Explorer `v1.1.6` — Full Dual-AI Audit Manifest

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Pinned `main` SHA:** `81fcce33c4fa2f508e6f746d76a61c97ddfa2016` (`v1.1.6`, PR #216 merged & released)
- **Pinned `ai-slices` SHA (for Qwen monoliths only):** `9340f301269420edd3a54616e153ae11a5e432a0`
- **Auditors (Blind Parallel):** GPT Web (direct commit to `ImaterialC/A`) + Qwen (copy-paste text block -> Lead/Owner archive)
- **Sandbox Constraint:** Neither auditor sandbox has `UnityPy` installed; all `UnityPy.load()` runtime paths must be labeled `STATIC-VERIFIED` or `UNVERIFIED-RUNTIME`.
- **Audit Pillars:**
  1. **Real Bugs** (verifiable defects with `SANDBOX-PROVEN` / `STATIC-VERIFIED` / `UNVERIFIED-RUNTIME` tags)
  2. **Overengineered / Unpractical** (bloat, dead/excessive abstractions, redundant layers, impractical UX or maintenance burden)
  3. **Opinions / Criticisms / Suggestions** (candid senior engineering & product critique)

## Scope Tracker (11 Blind Parallel Pairs)

| Scope | Domain | GPT Direct Commit Path (`ImaterialC/A`) | Qwen Report (Text Block) | Status |
| :--- | :--- | :--- | :--- | :--- |
| **S01** | Coneshell V3, CDB Anchors, Master DB Adapter & Updater | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s01-cdb-masterdb-gpt.md` | Pending | Dispatched |
| **S02** | Master DB Browser (`M-01`) & Unit JSONL / Mimi Bridge (`M-02`) | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s02-db-browser-jsonl-gpt.md` | Pending | Dispatched |
| **S03** | CDN Pipeline, Downloader, Delta Update, Workers, Retry & Local Reuse | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s03-pipeline-delta-gpt.md` | Pending | Dispatched |
| **S04** | Unity Pipeline, Story/MonoBehaviour Extractors, TypeTree & Asset Inventory | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s04-unity-extractors-gpt.md` | Pending | Dispatched |
| **S05** | Media Converters (USM/AWB), Spine (`cysp2skel`), Atlas Utility (`M-08`) & Renamer | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s05-media-atlas-renamer-gpt.md` | Pending | Dispatched |
| **S06** | Search Intelligence, CDN Explorer Tree, Aliases, Glossary & Presets | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s06-search-explorer-presets-gpt.md` | Pending | Dispatched |
| **S07** | CLI Contracts, JSON Reports & Entrypoints | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s07-cli-contracts-gpt.md` | Pending | Dispatched |
| **S08** | GUI Core Orchestrator & App Lifecycle (`src/gui.py`, `assets/*.py`) | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s08-gui-core-gpt.md` | Pending | Dispatched |
| **S09** | UI Workflows: Explorer, Download, Telemetry, Completion (`M-05`) & Tray | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s09-ui-workflows-gpt.md` | Pending | Dispatched |
| **S10** | UI Tools, Metadata, Settings & Shared UI Infrastructure | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s10-ui-tools-infra-gpt.md` | Pending | Dispatched |
| **S11** | Windows EXE Packaging, Release Automation, Discord, CI & Doc Drift | `Kyouka-Asset-Explorer/Reviews/2027-01-01-audit-s11-release-ci-docs-gpt.md` | Pending | Dispatched |
