# Kyouka Asset Explorer `v1.1.6` — Full Dual-AI Audit Manifest

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Pinned `main` SHA:** `81fcce33c4fa2f508e6f746d76a61c97ddfa2016` (`v1.1.6`, PR #216 merged & released)
- **Pinned `ai-slices` SHA:** `9340f301269420edd3a54616e153ae11a5e432a0`
- **Total Raw Audit Corpus:** **22 / 22 files (627,138 bytes)** — 11 GPT Web (`322,322 B`, `70` raw bugs / `55` OE) + 11 Qwen (`304,816 B`, `145` raw bugs / `56` OE) = **`215` raw bug claims (`37` dual-confirmed, `0` confirmed Critical after source adjudication) + `111` OE observations**
- **Recapitulation & Adjudication Status:** **100% COMPLETE — Sharpened Rev 2 Master Synthesis & 6-PR Remediation Plan (`v1.1.7`–`v1.1.12`) published**

## Scope & File Mapping (22 / 22 Complete)

| Scope | Domain | GPT File (`Size` · Bugs) | Qwen File (`Size` · Bugs) | Qwen Depth | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S01** | Coneshell V3, CDB Anchors, Master DB Adapter & Updater | `2027-01-01-audit-s01-cdb-masterdb-gpt.md` (36.7 KB · 9) | `Qwen_text_20270101_cpjvmm2xb.txt` (33.3 KB · 15) | Partial static | **Stage 1 DONE** |
| **S02** | Master DB Browser (`M-01`) & Unit JSONL / Mimi Bridge (`M-02`) | `2027-01-01-audit-s02-db-browser-jsonl-gpt.md` (28.2 KB · 8) | `Qwen_text_20270101_9x6wc72ru.txt` (31.6 KB · 12) | Full sandbox + static | **Stage 1 DONE** |
| **S03** | CDN Pipeline, Downloader, Delta Update, Workers, Retry & Local Reuse | `2027-01-01-audit-s03-pipeline-delta-gpt.md` (40.8 KB · 7) | `Qwen_text_20270101_751m5rw73.txt` (43.5 KB · 16) | Partial static | **Stage 1 DONE** |
| **S04** | Unity Pipeline, Story/MonoBehaviour Extractors, TypeTree & Asset Inventory | `2027-01-01-audit-s04-unity-extractors-gpt.md` (31.6 KB · 6) | `Qwen_text_20270101_7e15qp973.txt` (32.1 KB · 16) | Full sandbox + static | **Stage 2 DONE** |
| **S05** | Media Converters (USM/AWB), Spine (`cysp2skel`), Atlas Utility (`M-08`) & Renamer | `2027-01-01-audit-s05-media-atlas-renamer-gpt.md` (18.5 KB · 7) | `Qwen_markdown_20270101_eraez1sf3.md` (7.7 KB · 4*) | Brief (**2 FP rejected, 1 by-design**) | **Stage 2 DONE** |
| **S06** | Search Intelligence, CDN Explorer Tree, Aliases, Glossary & Presets | `2027-01-01-audit-s06-search-explorer-presets-gpt.md` (34.5 KB · 5) | `Qwen_text_20270101_nclkvqh9f.txt` (23.7 KB · 14) | Partial static | **Stage 2 DONE** |
| **S07** | CLI Contracts, JSON Reports & Entrypoints | `2027-01-01-audit-s07-cli-contracts-gpt.md` (26.6 KB · 7) | `Qwen_text_20270101_aext0ayu7.txt` (26.4 KB · 15) | Full static | **Stage 3 DONE** |
| **S08** | GUI Core Orchestrator & App Lifecycle (`src/gui.py`, `assets/*.py`) | `2027-01-01-audit-s08-gui-core-gpt.md` (20.9 KB · 5) | `Qwen_text_20270101_5fwyymgy5.txt` (33.0 KB · 12) | Deep static + AST | **Stage 3 DONE** |
| **S09** | UI Workflows: Explorer, Download, Telemetry, Completion (`M-05`) & Tray | `2027-01-01-audit-s09-ui-workflows-gpt.md` (26.9 KB · 4) | `Qwen_text_20270101_sn8dewuqg.txt` (21.2 KB · 11) | Partial + WebP/G-09 | **Stage 3 DONE** |
| **S10** | UI Tools, Metadata, Settings & Shared UI Infrastructure | `2027-01-01-audit-s10-ui-tools-infra-gpt.md` (30.8 KB · 4) | `Qwen_text_20270101_tsau3q6j1.txt` (21.0 KB · 6) | Structural/AST (~15% body) | **Stage 4 DONE** |
| **S11** | Windows EXE Packaging, Release Automation, Discord, CI & Doc Drift | `2027-01-01-audit-s11-release-ci-docs-gpt.md` (26.8 KB · 8) | `Qwen_text_20270101_leplkayfn.txt` (31.3 KB · 24) | Full sandbox + live API | **Stage 4 DONE** |

## Published Recap & Master Synthesis Artifacts (`ImaterialC/A`)
- **Stage 1 (S01–S03):** `Kyouka-Asset-Explorer/Reviews/2027-01-01-recap-stage1-s01-s03.md` (`758ccf0d`)
- **Stage 2 (S04–S06):** `Kyouka-Asset-Explorer/Reviews/2027-01-01-recap-stage2-s04-s06.md` (`3e960cfb`)
- **Stage 3 (S07–S09):** `Kyouka-Asset-Explorer/Reviews/2027-01-01-recap-stage3-s07-s09.md` (`a110d1e4`)
- **Stage 4 (S10–S11):** `Kyouka-Asset-Explorer/Reviews/2027-01-01-recap-stage4-s10-s11.md` (`1c16e483`)
- **Master Synthesis & Adjudication (Rev 2 — Sharpened):** `Kyouka-Asset-Explorer/Reviews/2027-01-01-master-dual-ai-audit-synthesis-v1-1-6.md`
