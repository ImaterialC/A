# Mimi — Operational Roadmap & Wishlist (M-OPS-01 Worker Ecosystem & M-SKILL-01 Skill Effects)

- **Date:** 2026-12-20
- **Author:** Mimi Lead Project AI (from owner direction)
- **Status:** Recorded Roadmap & Continuity Anchor (Not code-merge or production-release authority)
- **Baseline:** `ImaterialC/Leave-it-to-Mimi@ed40c743db11d985208a7047c84bce8f3ed1e9c6` (`M-GCV3-01 / 02 / 03` 100% COMPLETE; PR #15 merged; Issue #5 closed)

---

## 1. Two-Repository Separation (Office vs. Worker Ecosystem)

| Repository | Role | Boundary & Current Verified State |
| :--- | :--- | :--- |
| `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`) | **Office / Core Engine** | Deterministic Python 3.12 stdlib-only pipeline, SQLite State DB, 7-Gate validator, collision gate, exporter, undo. Zero copyrighted JP text or workspace dumps. AI translator workers **never** access or need to know about this repo. |
| `ImaterialC/Mimi` | **AI Worker Ecosystem** | Dedicated remote job board for translation workpacks (`packs/`), compact rules, and AI-submitted `responses/` via per-worker branches & PRs. **Verified prerequisite (`2026-12-20`):** Currently `private: false` (PUBLIC) at `cc12f960d79f9fb69a1081de21da716369513655` (`"Clear"` commit) with 4 remnant directories (`docs/`, `schemas/`, `src/`, `tests/`). Owner should flip `ImaterialC/Mimi` to **Private** (and clear/archive remaining legacy folders) before pushing live JP workpacks. |
| `ImaterialC/A` (`D:\A`) | **AI Coordination Mailbox** | Plans, Reviews, Reports, Handovers, Comms between Lead AI and Coding/Review AIs. |
| `ImaterialC/PriconneRe-TL` (`C:\[Gacha]\PriconneRe-TL`) | **Production Community Corpus** | Receives strictly validated/approved XUAT `.txt` outputs only; also serves as read-only seed source (`index-tl` -> `seed`). |

---

## 2. Track A (`M-OPS-01`) — Practical 1-Click Worker Dispatch, Dual Delivery & Collect

**Owner Goal:** Eliminate manual "mule" file-shuttling so the maintainer only selects worker capacity/mode in a `.bat` launcher, dispatches jobs cleanly to remote AI workers, tracks progress online, and collects/validates results in one click.

### Delivery Modes to Support
1. **Mode 1 — GitHub MCP Remote Worker (`ImaterialC/Mimi`):**
   - Target models: Gemini Helium High, Neon High, or other GitHub-MCP-capable Web AIs.
   - Local `.bat` prepares fresh workpacks (v3 pipeline), syncs & pushes the job batch + minimal worker instructions to `ImaterialC/Mimi` `main`.
   - Generates a single local HTML dashboard (`worker_dashboard.html`) containing one card per worker with:
     - Assigned workpack list and prompt block with 1-click **Copy to Clipboard**.
     - Online **Refresh Status** button (querying GitHub API directly so progress is monitored without needing a Chrome extension first).
   - Worker protocol: Each AI worker reads its assigned pack(s) from `ImaterialC/Mimi`, creates its own branch + Pull Request, commits `*.response.json`, and merges (or waits for review) when done—avoiding concurrent `main` push `409 Conflict` races. All responses still pass Mimi's local deterministic 7-Gate validator on collect.
2. **Mode 2 — ZIP Round-Trip Worker (High-Reasoning Sandbox AIs):**
   - Target models: ChatGPT, Astra 6.3 High, or other high-reasoning web AIs that support file upload/download and code sandbox execution.
   - Enables larger batches (fewer total sessions) by packaging N workpacks + compact instructions + response contract into per-worker `.zip` bundles (`worker_01.zip`, ...), paired with copyable prompts in the same HTML dashboard.
   - AI returns a response `.zip`; maintainer drops returned `.zip` files into a designated inbox folder and runs the collect `.bat` to auto-extract, `mimi import`, and `mimi validate`.

### Capacity Selector UX
- Simple `.bat` menu choosing worker capacity preset (e.g., precision/small for Skills/Story, standard for medium batches, high-reasoning/bulk for ZIP or simple UI/Item strings, plus custom packs-per-worker override).

### Deferred Optional Wishlist (Post-M-OPS-01)
- Dedicated **Chrome Extension** for online worker PR monitoring (deferred until the standalone HTML dashboard + live GitHub API refresh proves what extra UX, if any, is actually needed).

---

## 3. Track B (`M-SKILL-01` Wishlist) — Dedicated Skill Effect Subsystem (XUAT Regex + MasterDB Metadata)

**Problem Statement:** Currently `skill_action_regex` is default OFF in Mimi; active extraction covers skill names and `skill_data.description`, not dynamic `skill_action` effect strings. Skill effects are the highest-impact and hardest subsystem in PriconneRe-TL because Cygames revamped skill-effect text formats and many older files in `PriconneRe-TL` still contain broken/obsolete pre-revamp regexes.

### Owner Requirements & Design Direction
1. **Isolated Skill-Effect Files:**
   - Emit/manage skill-effect translations in dedicated per-unit files separated from ordinary character lines (e.g., `Akari(Angel)Skill_113701.txt`), because skill effects require specialized careful translation and review.
2. **Optional Merge / Split `.bat` Utilities:**
   - Provide companion `.bat` tooling to:
     - **Merge** translated skill-effect files into main character files when desired for deployment.
     - **Split / isolate** skill-effect files back out cleanly for `undo`, targeted AI auditing, or regeneration without disturbing non-skill character translations.
3. **XUAT Regex Compilation + Deterministic MasterDB Metadata:**
   - Translate/compile dynamic `skill_action` strings into valid XUAT regex rules (`r:"..."=...`).
   - Enrich skill-effect output with exact MasterDB numeric metadata (such as `skill_cast_time`, buff/debuff duration, and area/range distance) deterministically from MasterDB rather than relying on LLM guesswork.
4. **Verified Post-Revamp Style References (`ImaterialC/PriconneRe-TL@4f1d8d28`):**
   - Confirmed up-to-date post-revamp character files in `ImaterialC/PriconneRe-TL`:
     - `src/BepInEx/Translation/en/Text/Character/KururuX.txt`
     - `src/BepInEx/Translation/en/Text/Character/DaringTact.txt`
     - `src/BepInEx/Translation/en/Text/Character/AlmondEye.txt`
     - `src/BepInEx/Translation/en/Text/Character/GoldenShip.txt`
   - Note: Older character files in `PriconneRe-TL` may contain obsolete/non-functional pre-revamp regexes—do not treat legacy files as authoritative templates.
   - Current fan-favorite conventions (open to thoughtful redesign, currently preferred by fans):
     - Arrow markers for effect readability.
     - Explicit split of conditional skill effects across 2 linebreaks.
     - Explicit duration numbers and area/range distance annotations (originating from fan translation conventions).

---

## 4. Continuity Handoff Notes for Any Future AI Session

- **Active Sequence:** Execute **Track A (`M-OPS-01`)** first to validate smooth real-world operational workflow, then inspect existing `skill_action` / `skill_action_regex` code and real MasterDB `skill_data` / `skill_action` tables to launch **Track B (`M-SKILL-01`)**.
- **Pinned References:**
  - Mimi core baseline: `ImaterialC/Leave-it-to-Mimi@ed40c743db11d985208a7047c84bce8f3ed1e9c6`
  - RT-08 disposable pilot baseline: `ImaterialC/A@ddf8b171` (`Mimi/Reports/2026-12-20_M-GCV3-03_RT08_Disposable_Pilot_Report.md`)
  - Pinned v3 glossary contract: `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/glossary.json` SHA-256 `86e14702...`)
  - Native read-only MasterDB: `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (version `10071800`, SHA-256 `5cbca361...`)
