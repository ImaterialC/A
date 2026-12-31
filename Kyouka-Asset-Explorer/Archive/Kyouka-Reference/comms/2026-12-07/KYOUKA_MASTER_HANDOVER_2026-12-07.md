# Kyouka Asset Explorer Beta — Master Project Handover & Memory Seed (2026-12-07)

**Purpose:** Authoritative, self-contained knowledge transfer document for migrating project leadership (Gemini Neon) to a new Google account. Read this document in full and store its durable facts, boundaries, workflow rules, and active state into the new Gemini account's memory / saved context (and/or a new Gemini Notebook).

**Verified Date:** 2026-12-07  
**Owner GitHub Account:** `ImaterialC`  
**Owner Language Preference:** Communicate with the owner in **Indonesian** (concise, grounded, peer-like); write **all** code, UI strings, tooltips, logs, comments, docs, GitHub Issues/PRs, and Antigravity / cross-AI prompts strictly in **English**.

---

## 1. Full Ecosystem & Repository Map

| Repository / Path | Role & Status |
| :--- | :--- |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` (`D:\Kyouka-Asset-Explorer-Beta`) | **Active Primary Repository.** Live `main` HEAD: `706287899d1d4ed404479ffb022872457ceb02e9` (version **`1.0.107`**, `0` open PRs). |
| `ImaterialC/Kyouka-Reference` (`D:\Kyouka-Reference`) | **Reference, Reports & External Fixtures Repo.** Holds UI screenshots (`1.png`–`6.png`), `AtlasCommon.{json,png}`, `Done1.gif`, sprint/audit reports, `comms/BOARD.md`, `Gemini_4_Neon_Coneshell_V3_Phase_A_Design_Revision.md`, and local external samples under `sample/` (NEVER committed to Beta). |
| `ImaterialC/Misora-Editor` (`D:\Misora-Editor`) | **Downstream Companion Tool (`Misora: Story Editor`).** Edits/repacks raw `.unity3d` story bundles and XUAT dictionaries; does NOT patch `master.db`. AI-split index of `misora.py` lives in `ImaterialC/Misora-Reference` (`misora_parts/00_INDEX_misora.md`). |
| `ImaterialC/Kyouka-Asset-Explorer`, `ImaterialC/priconne-asset-extractor`, `ImaterialC/PriconneAssetExtractor` | **Legacy / Prior-Art Repositories (historical only).** Do not develop active features here. |
| Google Drive Backup | `My Drive > GitHub-Backup` (fallback mirror when direct GitHub access is unavailable to invited AIs). |
| Local Windows Environment | Windows 64-bit, `D:\` workspace, local executor **Antigravity** (plus `py -3.12`, Python 3.12.10, `UnityPy 1.25.0`, `Pillow`, `lz4`). Local CDN cache under `D:\CDN\`. |

### Open GitHub Issues on `Kyouka-Asset-Explorer-Beta` (3 Total)
1. **Issue `#149`** — *CDB GUI UX Bug (3.png) & Phase C3 Expansion + Point #14*
   - Part 1 (CDB completion reporting, rerun policy, composite-PK `entry_id`, default hints) — **DONE (`1.0.102`, PR #153)**
   - Part 2A (Phase C3: 14 Probe-1-verified `0003.cdb` tables across 6 new categories; total 10 categories / 20 text tables + `unit_data`) — **DONE (`1.0.107`, PR #158)**
   - **Part 2B / Point #14 (`1.0.108`, Wave 4B)** — **IN PROGRESS (currently dispatched to Antigravity; see Section 6)**
2. **Issue `#146`** — *Stage 1 Synonym/Alias Search Catalog & Stage 2–3 Context-Aware GUI Overhaul*
   - Stage 1 (Romaji/alias catalog) & Stage 2 (context-aware Download right panels, Metadata `Export... ▾` footer, `Options` alias menu) — **DONE (`1.0.101`, PR #148)**
   - **Stage 3 (`Explorer` Tab — Virtual CDN Folder Tree)** — **NEXT AFTER WAVE 4B (`1.0.109`, Wave 4C)**
3. **Issue `#96`** — *Build a source-aware Master DB -> CDN datamining map* (long-running research tracking issue).

### Closed Issues Completed in Waves 1–3
- **Issue `#150`** — Closed by **PR #154 (`1.0.103`)**: Spine `.skel` binary detection, derivative-only flatten/prefix + pre-write `preclaim_batch`, NGUI `UIAtlas` `.atlas.json` Schema v1, and `Elements.SubtitleData` `.subtitle.json` Schema v1.
- **Issue `#152`** — Closed by **PR #156 (`1.0.105`)**: Delta panel alignment with shared `Filter by Bundle Content` + `Download Options`, Settings `Audio Codec`/`Video Codec` + `Auto-Detect`, explicit per-widget Settings tooltips, Quick Guide scroll fix & Preset-First 1:1 rewrite, and 5 Probe-3-verified built-in presets (`consttext`, `atlasngui`, `storydata_movie_`, `icon`, `unit`).
- **Issue `#151`** — Closed by **PR #157 (`1.0.106`)**: PR A (`1.0.104`, PR #155) 3-stage streaming producer-consumer pipeline + PR B (`1.0.106`, PR #157) `DownloadCompleteDialog` (`assets/Done1.gif` 429,614 bytes), header `Open Folder` removal + `Options` entries, optional lazy `pystray` `TrayController` + safe `X` close state machine + deferred minimized modal dialog.

---

## 2. Strategic Mission & Hard Scope Boundaries

- **Core Product Mission:** Kyouka Asset Explorer Beta is strictly the most complete, independent *Princess Connect! Re:Dive* (JP) **dataminer, catalog explorer, and read-only inspector**, capable of extracting everything other dataminers miss with exact cryptographic provenance and zero raw-file corruption.
- **Permanently OUT OF SCOPE (never reintroduce):**
  - Asset-swap / bundle repacking, CAT translation editors, translation carry-over, `master_patched.db` re-injection (`reinject-db`), BepInEx `RedirectedResources` renaming/redirection logic (`asset_registry.py`), CDB writer/signer/repacker, and game deployment.
- **Misora-Editor Handoff Contract (`D1`, `C1`, `C2`):** RAW `.unity3d` bundles ONLY, preserving exact CDN filenames (zero renaming or redirection). Downstream `master.db` patching remains a parked workflow gap outside Kyouka.

---

## 3. Verified Domain & Technical Ground Truth (JP `TruthVersion 10071800` / Unity 6)

- **Unity Runtime:** `UnityPy>=1.25.0`, `FALLBACK_UNITY_VERSION = "6000.0.58f2"`.
- **CDN 2-Hash Manifest Format (verified across `AssetBundles`, `Sound`, `Movie`):**
  - Manifest rows follow: `logical_path, col1(32-hex), col2(16-hex), group, size`.
  - `col1` (32-hex, field 2) = exact content MD5 checksum of downloaded bytes.
  - `col2` (16-hex, field 3) = Akamai CDN pool URL token (`dl/pool/<Pool>/{col2[:2]}/{col2}`).
  - Keep field-2 content MD5, field-3 pool token, and local SHA-256 strictly separate.
- **Story & Subtitle Paths:**
  - Story bundles live at `a/storydata_<id>.unity3d` (NOT `storydata_storydata_`).
  - Movie subtitles live in `storydata2_assetmanifest` (`storydata_movie_<id>.unity3d`, containing `Elements.SubtitleData` `MonoBehaviour` with `recordList`), NOT in `movie2manifest`.
  - `consttext_consttext.unity3d` (10,092 UI/system strings) lives in `consttext2_assetmanifest` (its own CDN preset, NOT inside `0003.cdb`).
- **Cygames Developer Codename Reference (also embedded in `src/glossary.py`):**
  - `hatsune` = Monthly Story Events; `shiori` = Side Stories; `storydata` = ADV binary script; `room` = Guildhouse; `mypage` = Home Screen; `still` = Story/Bond CG; `telop` = Title Card; `emblem` = Player Titles; `dear` = Trust/Affection Mode; `tower` = Luna Tower; `tdf` = Dimension Fault; `abyss` = Abyssal Zone; `spine` = Spine2D Chibi Rig.
  - Unit IDs (6 digits): `1xxxxx` playable, `3xxxxx` enemy/boss, `5xxxxx` story NPC.
  - Story IDs (7 digits): `0000xxx` prologue/tutorial, `1xxxxxx` bond, `2xxxxxx` main, `3xxxxxx` guild, `4xxxxxx` extra/birthday, `5xxxxxx` event/side.
- **Coneshell V3 CDB (`masterdata_master_0003.cdb`, magic `0x03007ADA` / `DA 7A 00 03`):**
  - M4A Windows JP `10071800` input SHA-256: `6d93bf48b4c8ef28bff14045c92fc056f99f786df27d6ae3d39c80f938b2a473`; decoded SQLite SHA-256: `e953afdb6397498226d1aacc4b8f8e22e09fca8f5661ca3be0250e901c2a2c8d` (`2,024` obfuscated `v1_<hash>` twin tables).
  - V3 AES-GCM key derivation does NOT require tally material. The 472-byte certificate inside the 524-byte tally is only for the separate RSA-2048 signature verification stage (precomputed 20-byte SHA-1 digest).
  - Never label `skip_signature=True` as RSA-verified: always distinguish `rsa_signature: skipped_by_config` from `aes_gcm: authenticated`.
  - `masterdata_master_0004.cdb` (magic `76 4E 6F B8`, SHA-256 `7411135d...`), V2, and detached `.sig` (`2830bebd...`) remain strictly `unsupported` and never enter `UnityPy`.
  - All SQLite opens on `master.db` and decoded `0003.cdb` MUST use `?mode=ro&immutable=1` + `PRAGMA query_only = ON` + bounded `set_progress_handler` (zero `-wal`/`-shm` sidecars, zero input mutation).

---

## 4. Orchestration Workflow, Engineering Locks & Tool Prompting Hygiene

### Mandatory Delivery Pipeline
1. **Adjudicate contracts** on the relevant GitHub Issue (`ImaterialC/Kyouka-Asset-Explorer-Beta`).
2. **Dispatch scoped task prompt** to **Antigravity** (local Windows executor on `D:\`). Antigravity branches from `origin/main` and NEVER edits `main` or merges directly.
3. **Lead Diff Audit & Draft PR:** Gemini inspects pushed commits via `@GitHub MCP Server`, opens a **Draft PR** (documenting any Lead pre-tempering notes), and triggers GitHub Actions CI (`Validate (windows-latest)` & `Validate (ubuntu-latest)`).
4. **Independent Cross-AI Tempering:** Owner runs a Read-Write reviewer (ChatGPT/fresh AI commenting directly on the PR) and a Read-Only auditor (Qwen returning a Markdown report archived by Lead onto the PR).
5. **Final Polish & Merge Gate:** Lead adjudicates all findings into ONE final polish commit for Antigravity, verifies exact-head CI is green on **both** Windows and Ubuntu, marks PR Ready for Review, merges to `main`, and updates/closes the linked Issue.

### Hard Engineering & GUI Safety Locks (`G-01..G-12`)
- **Versioning:** Every merged PR increments `1.0.x` sequentially and synchronizes `src/__init__.py`, `README.md`, and `LEDGER.md` (plus `IMPLEMENTATION_STATUS.md` and `docs/ledger/*.md`).
- **Zero Copyrighted Text / Binaries:** Never commit game binaries (`.unity3d`, `.cdb`, `.sig`, `.db`, `.dll`) or raw Japanese dialogue/descriptions in `src/` or `tests/`. All CDB anchors use deterministic SHA-256 digests (`test_default_anchor_specs_contain_zero_japanese_dialogue`).
- **GUI Safety (`G-01..G-12`):**
  - Never mix `pack()` and `grid()` among sibling widgets.
  - Never pass tuple `pady=(a, b)` to classic `tk.Label(...)` constructor (use scalar `pady=0` on widget and tuple `pady` only on `.pack()`/`.grid()`).
  - `src/ui/` and `assets/` modules MUST NEVER import `src/gui.py`.
  - Never call Tkinter widgets from worker or tray threads (marshal strictly via `_ui_control_queue`).
  - Optional desktop dependencies (like `pystray`) MUST remain lazy-imported with graceful fallback so headless CI never breaks.
  - Strictly English UI, tooltips, logs, comments, and docs (`tests/test_gui_localization.py`).

### Google Antigravity & GitHub Copilot Prompting Hygiene (Preserved from Notebook Playbooks)
- **Google Antigravity:**
  - `/compact` (App v2.21+ / CLI v1.2.15+) must be placed at the **very start** of a prompt if used.
  - `.agents/rules/*.md` requires YAML frontmatter with `snake_case` triggers (`always_on`, `model_decision`, `glob`, `manual`) and does not load nested subdirectories unless listed in `.agents/rules.json`.
  - **Never emit retired commands/flags:** `/planning`, `/fast`, `--permission-mode`. Use `/plan`, `Shift+Tab`, and `--mode=auto|accept-edits|plan`.
  - Distinguish `/generative_ui` (ephemeral widget) vs `/mcp-app-development` (persistent MCP Server UI) and Sidecars (`sidecar.json` / `agentapi`) behind `/automation`.
  - Support `workspace="branch"` and `type_name="research"` in `/run-workflow`, plus Integrity Modes (`development`, `demo`, `benchmark`) in `/teamwork`.
- **GitHub Copilot (if used):**
  - Five surfaces: IDEs, standalone `copilot` CLI, Copilot App (`/orchestrate`, `/pr-stack`, `/create-canvas`, `/af`), Copilot Cloud Agent (`.github/workflows/copilot-setup-steps.yml`, Agentic Workflows), Copilot SDK, plus Copilot Fusion (Standard/High/Max; note discarded drafts may leave workspace edits).
  - Six customization layers: `copilot-instructions.md`, `.instructions.md` (`applyTo`/`excludeAgent`), `.prompt.md` (user prompt), `.github/skills/<name>/SKILL.md`, `.github/agents/<name>.agent.md`, `.github/hooks/*.json`.
  - **Never emit retired syntax:** `gh copilot suggest`, Copilot Knowledge Bases (now Spaces), Copilot Workspace, `.chatmode.md` (now `.agent.md`), or Copilot Individual (now Copilot Pro).

---

## 5. Completed Release Summary (`1.0.101` -> `1.0.107` on `main`)

| Version | PR / Merge SHA | Delivered Scope |
| :--- | :--- | :--- |
| `1.0.101` | PR #148 | Stage 1 Romaji/alias catalog (`src/alias_catalog.py`), Stage 2 context-aware right panels (`src/preset_capabilities.py`, `src/ui/download_right_panel.py`), Metadata `Export... ▾` footer, top `Options` alias menu. |
| `1.0.102` | PR #153 (`ca41198e`) | Wave 1: `#149` Part 1 (truthful `DatamineSummary.cdb_post_summary`, deterministic `overwrite=False` rerun policy, SHA-256 SQLite reuse, muted default path hints, full composite-PK `entry_id`/`record_key`, English `=== SUMMARY ===`) + `#150` Part 1 (Spine `.skel` 64-byte sniff, `INDEX_FORMAT_VERSION = 4`, opt-in derivative-only `flatten_extracted_output`/`prefix_extracted_filenames` in `src/derivative_layout.py`). |
| `1.0.103` | PR #154 (`30a28980`) | Wave 2A (**Closes `#150`**): `src/monobehaviour_extractors.py` (NGUI `UIAtlas` `.atlas.json` Schema v1 verified on live `AtlasCommon` 628 sprites `2048x2048` + `Elements.SubtitleData` `.subtitle.json` verified on `movie_210800901` 31 records; zero `Texture2D.read()` on Skip reruns; per-item path-error containment) + pre-write `DerivativeLayoutSession.preclaim_batch()` cross-process claim batching. |
| `1.0.104` | PR #155 (`0ca904c3`) | Wave 2B (`#151` PR A): 3-stage streaming producer-consumer pipeline in `src/dataminer.py` (Download -> bounded Inspection with parent-only digest/DB commits & profile retention gate -> bounded Conversion under backpressure, cooperative `cancel_event` polling across downloaders/subprocesses/UnityPy loops, `(BrokenProcessPool, OSError, RuntimeError)` recovery, `_IN_PROCESS_UNITYPY_LOCK` thread-fallback serialization, case-insensitive Windows extended-UNC normalization, interleaved GUI telemetry). |
| `1.0.105` | PR #156 (`81cf3392`) | Wave 3A (**Closes `#152`**): Delta panel aligned with shared `Filter by Bundle Content` + `Download Options` (`changed` targets force `REDOWNLOAD`, content-filtered targets remain pending in `.kyouka_delta_state.json`, non-destructive legacy `delta_scope` badge), Settings `Audio Codec`/`Video Codec` + `Auto-Detect` (`Auto-detected (unsaved):`), explicit per-widget Settings tooltips, Quick Guide dialog-scoped bindtag scroll fix & Preset-First 1:1 rewrite, + 5 Probe-3-verified presets (`consttext`, `atlasngui`, `storydata_movie_`, `icon`, `unit`). |
| `1.0.106` | PR #157 (`1ab61777`) | Wave 3B (**Closes `#151`**): Optimized `assets/Done1.gif` (`429,614` bytes, native `240x130`, `26` frames), unified `DownloadCompleteDialog` (`src/ui/completion_dialog.py`), header `Open Folder` removed + `Options -> Open Output Folder...` & `Exit Kyouka`, optional lazy `pystray` `TrayController` (`src/ui/tray_controller.py`) with `iconify()` fallback, safe `X` close state machine, and deferred completion dialog while in tray or taskbar-minimized (`<Map>` restore). |
| `1.0.107` | PR #158 (`70628789`) | Wave 4A (`#149` Part 2A — Phase C3): Expanded `src/cdb_anchor_map.py` across all 14 Probe-1-verified `0003.cdb` tables in 6 new categories (total 10 categories / 20 text tables + `unit_data`), composite-PK permutation anchoring on `room_item_detail` (`(room_item_id, level)`), `optional_missing` / `"partial"` isolation for version-gated tables (`ex_equipment_data`, `ex_equipment_category`, `caravan_dish`) while failing closed on genuine ambiguity, category-scoped resolution, legacy 4-category `user_presets.json` compatibility, and 4x3 CDB GUI category grid with `Select All` / `C2 Core` / `None`. |

---

## 6. Active Work & Immediate Next Steps

### 1. Wave 4B (`1.0.108` — Issue `#149` Part 2B / Point #14 — CURRENTLY DISPATCHED TO ANTIGRAVITY)
- Adjudication is already posted on **Issue `#149`** (`#issuecomment-7472887707`), and Antigravity is implementing branch `feat/wave4b-cdb-master-provider-1.0.108` from `70628789`.
- **Binding Locks to Audit When Antigravity Delivers `WAVE4B_1.0.108_REPORT_2026-12-07.md`:**
  - **`149-F8` (Derived Real-Table Cache — NOT `VIEW`s):** `src/cdb_master_adapter.py` MUST materialize a derived SQLite database with **REAL tables and declared `PRIMARY KEY`s** (because `delta_update.build_master_record_snapshot()` discovers `sqlite_master WHERE type='table'` and `PRAGMA table_info` PK columns). Raw `.cdb` and decoded `.sqlite` SHA-256 MUST remain unchanged; write atomic `cdb_master_provenance.json` with honest `rsa_signature` vs `aes_gcm` statuses; fail-safe degradation (`master_snapshot_available=False` without clobbering healthy cache on unresolved anchors).
  - **`149-F7` (Provider Allowlist, Non-Destructive Migration, & Cache Reset):** Add `"official_cdb"` (`Official Direct CDN (0003.cdb)`) to `RuntimeSettings` allowlist, `DatabaseUpdater.for_settings()`, and Settings Provider combobox; promote `"official_cdb"` to default for new/unconfigured setups ONLY after `validate_database_file()`, `MetadataCatalog`, `AliasCatalog`, and `Delta Update` parity tests pass; preserve explicit `"robo_ninon"` / `"custom"` entries in existing `kyouka_config.json` untouched (and avoid clobbering Robo Ninon `master.db`); invoke `Dataminer.reset_database_cache()` on provider switch.
- **Next Lead Action:** Verify pushed commit via `@GitHub MCP Server`, audit diff carefully, open Draft PR `#159` (`1.0.108`), generate Read-Write + Qwen Read-Only tempering prompts, adjudicate polish commit if needed, verify green Windows & Ubuntu CI, merge, and **close Issue `#149`**.

### 2. Wave 4C (`1.0.109` — Issue `#146` Stage 3: `Explorer` Tab — NEXT AFTER WAVE 4B)
- Extract modular `src/ui/explorer_tab.py` (zero `src/gui.py` imports) presenting a deterministic virtual CDN folder tree (`AssetBundles`, `Sound`, `Movie`) with prefix grouping (`storydata`, `still`, `bg`, `icon`, `atlasngui`, `hatsune`, `shiori`, etc.), Raw CDN Path toggle, tri-state selection checkboxes to send targets to Download, and Stage 1 alias/glossary integration -> **closes Issue `#146`**.

---

## 7. Known Local-Only Environment Notes
- On the owner's local Windows machine (`D:\`), full `unittest discover` currently reports 1 unrelated pre-existing external-fixture failure: `tests/test_story_sample_acceptance.py::test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')` because local `D:\Kyouka-Reference\sample\0000011.unity3d` on disk has SHA-256 `28ca3161...` instead of pinned `4c6e682d...` (public Windows/Ubuntu CI skips local external fixtures and stays 100% green).
- Related Companion Skills Backup: see `comms/2026-12-07/USER_SKILLS_BACKUP_2026-12-07.md` in this repository to recreate the owner's 3 custom workflow skills (`ai-meeting-invite`, `ai-self-critique`, `context-handover`) in the new Gemini account.
