# M-OPS-02: Full Autonomous End-to-End Pipeline & Direct `PriconneRe-TL` Release Plan

- **Date:** 2026-12-20
- **Source Repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`, base `main` @ `bfb2f71` + 3-file `wizard.py` `Max packs = all` revert)
- **Target Release Repo:** `C:\[Gacha]\PriconneRe-TL` (`ImaterialC/PriconneRe-TL`)
- **Upstream Derived DB:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (rebuilt `2026-12-20T12:40:34Z`, SHA-256 `19d7c6d4`, 20-slot / 7-value)
- **Related Plans:** `Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md`, `Mimi/Plans/2026-12-20_M-OPS-01_Agent_Worker_Failure_Diagnosis_And_Hardening_Plan.md`

---

## Goal Description

Design and implement a **full autonomous end-to-end localization and release pipeline** for **Leave-it-to-Mimi** (`D:\Leave-it-to-Mimi`, Python 3.12 stdlib-only) that extracts directly from Kyouka's derived MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`), translates ordinary literal MasterDB entries via autonomous Agent workers without passively skipping legacy `SEEDED` lines, validates and promotes clean translations deterministically, and releases them directly into `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\`—replacing and safely retiring superseded legacy `PriconneRe-TL` lines with hash-verified, glossary-independent LIFO undo.

This plan also:
1. Fixes the live `export --category Character` -> `Units`/`Shared` routing filter mismatch.
2. Closes the unmaterialized `v3-safe-external-1` deterministic name gap (`1,112` entries skipped from LLM workpacks with no current write path) and surfaces the `71` manual-review name entries before release.
3. Defines a zero-redesign **plug-in seam for M-SKILL-01 (Slices 1–3)** (whole-popup skill effects) so ordinary full-autonomous rollout proceeds immediately without blocking on or conflicting with M-SKILL-01.
4. Delivers concise, zero-cosmetic, execution-ready **Agent Release Prompts** for releasing verified Mimi outputs directly into `C:\[Gacha]\PriconneRe-TL`.

---

## Verified Baseline State & Live Deltas (2026-12-20)

Direct inspection of `D:\Leave-it-to-Mimi`, `D:\Kyouka-Asset-Explorer-Beta`, and `C:\[Gacha]\PriconneRe-TL` confirmed two important updates relative to the handover notes:

| Item | Handover Note | Verified Live State on Disk |
| :--- | :--- | :--- |
| **`Leave-it-to-Mimi` Git HEAD** | `69dbbcf` + 10 uncommitted hardening files | **`bfb2f71`** (`004b2b9` already committed the 10-file hardening diff; `bfb2f71` untracked stray artifacts). Only **3 files** are currently dirty (`src/mimi/ops/wizard.py`, `docs/USAGE_GUIDE.md`, `tests/test_m_ops_01_dispatch_collect.py` — reverting interactive Agent `Max packs` default back to `Enter for all`). |
| **Kyouka `master_cdb_derived.db`** | Still old 5-slot build (`5cbca361`) | **Already rebuilt on disk** (`2026-12-20T12:40:34Z`, SHA-256 `19d7c6d4...`, contract `4104ad83...`, version `10071810`, 34 tables: `skill_data=48`, `skill_action=21`, `unit_skill_data=24`). |
| **`data/mimi.db` Snapshot** | Snapshot #1 from old 5-slot DB | Confirmed Snapshot #1 (`5cbca361...`, `2026-12-19T20:46:13Z`). Re-running `extract` upgrades to Snapshot #2 (`19d7c6d4...`) while keeping unchanged `APPROVED` rows intact. |
| **Live Corpus Scale (`ACTIVE`)** | ~31.6k `SEEDED`, 8 `APPROVED` | `74,649` total active rows: **`63,718` ordinary `literal` (`44,130` unique JP keys)** across 17 categories + **`10,931` `skill_action_regex` (`871` unique)** deferred to M-SKILL-01. Literal breakdown: `8` `APPROVED` (`4` unique), `31,468` `SEEDED` (`19,064` unique), `32,242` `UNTRANSLATED` (`25,062` unique). |
| **v3 Deterministic Names** | Not previously flagged | **`1,112` `reserved_from_llm_workpack=True`** (`730` `UNTRANSLATED`, `382` `SEEDED`) have NO write path into `translations` when not seeded, and **`71` `requires_manual_review=True`** (`69` `UNTRANSLATED`, `2` `APPROVED`) hard-block export (`v3_manual_review_name_conflict`) until `APPROVED`. |
| **`C:\[Gacha]\PriconneRe-TL`** | Untouched | Clean `git status`, no `Text/0_MasterDB/` applied yet. |

---

## Non-Negotiable Constraints & Invariants

1. **Interactive Agent `Max packs` stays `all`:** `src/mimi/ops/wizard.py:_choose_agent()` MUST keep `Max packs [Enter for all, or number]` defaulting to `None` (all).
2. **Zero token/turn bloat:** No `--pretty`, no separate `validate-pack` round-trip, no verbose negative word lists in prompts.
3. **Preserved repository safety invariants:**
   - `SCHEMA_VERSION = "2"` (no SQLite schema bump).
   - `config/default_config.json` keeps `"glossary_profile": "v2"` and `"pilot_verified_modes": []` (active machine uses `local_config.json` with `v3-safe-external-1` and `ops.agent_jobs_dir = "D:/Mimi/jobs"`).
   - `mimi export --apply` keeps `--retire-duplicates none` as CLI default and refuses partial `--category`/`--unit` filters.
   - Archive backups remain strictly outside `priconne_tl_root`, with glossary-independent LIFO `mimi undo`.
   - `APPROVED` and `origin="human"` translations remain protected by `is_protected_translation()`.

---

## User Review Required

> [!IMPORTANT]
> **1. Baseline 3-file commit before M-OPS-02 changes:** Commit the existing 3-file revert (`src/mimi/ops/wizard.py`, `docs/USAGE_GUIDE.md`, `tests/test_m_ops_01_dispatch_collect.py`) as its own clean commit after confirming full `pytest -q -ra` passes, then land M-OPS-02 on top? (Recommended: yes — keeps the revert auditable and separate.)

> [!IMPORTANT]
> **2. Autonomous clean-row status policy (`REVIEWED` vs `APPROVED`):**
> - **Recommended:** `mimi collect --promote-clean` promotes 7-Gate-clean, zero-soft-flag, zero-hold agent translations to **`REVIEWED`** (which already exports cleanly at default `--min-status REVIEWED`), leaving **`APPROVED`** reserved for human-verified rows and the `71` `requires_manual_review` names (preserving `is_protected_translation()` protection).
> - **Alternative:** Add `--approve-clean` on `mimi release` to promote clean `REVIEWED` rows to `APPROVED` automatically before apply. (Note: once `APPROVED`, future re-splits skip them automatically unless manually unapproved.)

> [!WARNING]
> **3. Legacy duplicate retirement mode on live release:** For replacing old translations in `C:\[Gacha]\PriconneRe-TL`, this plan recommends explicitly passing `--retire-duplicates all` on `mimi release --apply` (retiring both identical and conflicting legacy literal lines into `data/archive/<run_id>/originals/` with full byte-for-byte `mimi undo` recovery; never touches legacy `r:`/`sr:` regexes). Confirm whether you want `--retire-duplicates all` or `--retire-duplicates identical` for the initial live waves.

> [!NOTE]
> **4. Local `pilot_verified_modes` activation:** Keep `"pilot_verified_modes": []` in tracked `config/default_config.json`, and enable `"pilot_verified_modes": ["agent"]` in machine-local `local_config.json` so autonomous `dispatch --mode agent` and `collect --promote-clean` run without `--allow-unverified` prompts.

---

## Architecture: Full Autonomous End-to-End Pipeline

```mermaid
flowchart TD
    DB["Kyouka Derived DB (19d7c6d4 / 20-slot)"] --> EXT["1. mimi extract (Snapshot #2, preserves APPROVED)"]
    EXT --> IDX["2. mimi index-tl (RO scan of PriconneRe-TL; NO seed)"]
    IDX --> MAT["3. mimi materialize-names (v3: 1,112 reserved names -> REVIEWED; lists 71 manual-review)"]
    MAT --> SPL["4. mimi split --status UNTRANSLATED,STALE,FLAGGED,SEEDED (or dispatch --prepare --include-seeded)"]
    SPL --> DSP["5. mimi dispatch --mode agent (single job folder, Enter=all default, D:/Mimi/jobs)"]
    DSP --> WRK["6. Autonomous Agent Worker Loop (worker.py next-pack -> save-pack, anti-dummy + batch-collapse guards)"]
    WRK --> COL["7. mimi collect --promote-clean (7-Gate + anti-drift: clean -> REVIEWED, hard -> FLAGGED, soft -> DRAFT)"]
    COL --> REP{"FLAGGED or held > 0?"}
    REP -- "Yes" --> RPR["mimi dispatch --mode agent --repair"] --> WRK
    REP -- "No" --> REL_S["8. mimi release (Preflight + Full-tree Stage + effective-map --staged + Coverage Report)"]
    REL_S --> REL_A["9. mimi release --apply --retire-duplicates all (Write-ahead manifest -> Text/0_MasterDB/ + Archive-first retire -> Audit)"]
    REL_A --> UNDO["Reversible LIFO Undo (mimi undo --run-id <id>, glossary-independent)"]

    MSKILL["M-SKILL-01 Slices 1-3 (In-Progress: 0_MasterDB/SkillEffects/, scope='skill_effects')"] -. "Plug-in Seam (no redesign)" .-> REL_S
```

### Why Wave-by-Wave Rollout Works Safely with Full-Tree `--apply`

- `mimi export --apply` (and `mimi release --apply`) **always writes the complete `Text/0_MasterDB/` tree** for all currently `REVIEWED`/`APPROVED` entries in `mimi.db` and retires **only** legacy literal lines whose JP keys are actually present in that `0_MasterDB/` export.
- Therefore, translating and releasing in category waves gives **zero orphan risk** and **zero untranslated regression**:
  - **Wave 0 (Immediate Pilot / Deterministic Foundation):** Re-extract against `19d7c6d4` -> `materialize-names` (`1,112` canonical names) -> resolve `71` `requires_manual_review` entries -> verify `effective-map` -> optional live pilot apply.
  - **Wave 1 (Core UI & Character — `1,859` unique keys):** `Character` (`1,419`), `Caravan` (`223`), `Tips` (`190`), `Missions` (`27`).
  - **Wave 2 (Catalog & Gear — `8,384` unique keys):** `Equipment` (`2,970`), `Items` (`2,402`), `Emblems` (`1,650`), `UniqueEquipment` (`743`), `ExEquipment` (`619`).
  - **Wave 3 (Combat & Quests — `9,775` unique keys):** `Skills` ordinary (`5,457`), `Enemies` (`2,742`), `Quests` (`1,211`), `Events` (`365`).
  - **Wave 4 (Home & Guildhouse — `14,614` unique keys):** `GuildHouse` (`9,029`), `HomeScreen` (`4,659`), `Furniture` (`926`).
  - **Wave 5 (Story Titles — `10,187` unique keys):** `StoryTitles` (`10,187`, with curated `pattern_rules.json` covering `chara_story_episode` and `tower_story_*`).
  - *(Interactive `mimi dispatch` `Max packs` default remains `all` — waves are controlled cleanly via `--category` when desired, or run all-at-once by pressing Enter.)*

---

## Proposed Changes

Changes are ordered by dependency layer and scoped strictly to closing the 6 verified pipeline gaps without altering `SCHEMA_VERSION`, `config/default_config.json` defaults, or existing safety contracts.

---

### Component 1: Ownership & Exporter Category Filter Fix + M-SKILL-01 Scope Seam

Fixes the live `export --category Character` -> `0 files` bug where unit-consolidated entries lost their source `entries.category`, and adds an explicit scope boundary for future M-SKILL-01 integration.

#### [MODIFY] `src/mimi/xuat/ownership.py`
- Extend `DriftedEntry` with `source_category: str = ""` (default preserves backward compatibility with existing callers/tests).
- Extend `RoutedItem` with `source_categories: tuple[str, ...] = ()` and `export_scope: str = "ordinary"`.
- In `resolve_corpus_ownership()`:
  - Populate `source_category=str(r["category"])` on `DriftedEntry`.
  - Populate `source_categories=tuple(sorted({str(r["category"]) for r in eligible}))` on literal and `skill_action_regex` `RoutedItem` instances (and `()` on `pattern_rule` items).
  - Keep `file_meta[rel_path] = (cat, uid)` and `RoutedItem.category = cat` (`"Units"` / `"Shared"` / catalog name) unchanged so headers, filenames, and `--category Units` / `--category Shared` remain 100% backward compatible.

#### [MODIFY] `src/mimi/xuat/exporter.py`
- Add helper `_item_matches_categories(item: RoutedItem, cat_filter: set[str]) -> bool`:
  ```python
  def _item_matches_categories(item: RoutedItem, cat_filter: set[str]) -> bool:
      return item.category in cat_filter or bool(cat_filter.intersection(item.source_categories))
  ```
- Update `build_export_plans()`:
  - Drifted-entry filter: match if `d.category in cat_filter or d.source_category in cat_filter`.
  - File selection filter (both validation-preload loop and emission loop): match if `category in cat_filter or any(_item_matches_categories(i, cat_filter) for i in items)`.
- Add `extra_plans: Sequence[ExportFilePlan] | None = None` and `managed_scope_prefix_exclusions: tuple[str, ...] = ("0_MasterDB/SkillEffects/",)` seam to `export_translations()` / `compute_managed_orphans()`:
  - **M-SKILL-01 Slice 3 plug-in guarantee:** Ordinary `compute_managed_orphans()` NEVER prunes files under `0_MasterDB/SkillEffects/` unless explicitly included in a combined export run, and `export_translations()` can merge future M-SKILL-01 `ExportFilePlan` objects into the same staging directory and write-ahead apply manifest without refactoring `exporter.py`.

---

### Component 2: v3 Deterministic Name Materialization (`materialize-names`)

Closes the gap where `1,112` `reserved_from_llm_workpack=True` entries are skipped by `v3_batching.py` and never populated when `seed` is bypassed, while surfacing the `71` `requires_manual_review=True` entries cleanly.

#### [NEW] `src/mimi/workpack/materialize.py`
- Implement `materialize_v3_reserved_names(*, store, glossary: GlossarySnapshot, val_config: ValidationConfig, dry_run: bool = False) -> MaterializeNamesResult`:
  - Requires `GlossarySnapshot` (`v3-safe-external-1`) and matching active snapshot (`require_workspace_snapshot_profile`).
  - Queries all `ACTIVE` entries with `LEFT JOIN translations` and parses `parse_v3_name_entry_meta(row, active_snapshot_id=snap.snapshot_id)`.
  - Partitions entries into:
    1. **Reserved candidates (`meta.reserved_from_llm_workpack is True` and `meta.candidate_en`):**
       - Skips any entry protected by `is_protected_translation(tl_status, tl_origin)` (never overwrites `APPROVED` or `human`).
       - Skips entries already at `REVIEWED` with identical `en_text`, `source_sha256`, and `origin == "glossary_v3_deterministic"` (idempotent).
       - Runs full 7-Gate `validate_translation()` against `glossary` before writing. Any entry with hard errors or unacked soft flags is blocked and reported (zero blind writes).
       - Atomically upserts passing entries as `status="REVIEWED"`, `origin="glossary_v3_deterministic"`, `origin_ref=f"snapshot:{snap.snapshot_id}"`.
    2. **Manual-review queue (`meta.requires_manual_review is True`):**
       - Never auto-writes; collects all entries whose status is not `APPROVED` (or drifted) into `manual_review_pending` with `{entry_id, category, source_table, field_path, jp, candidate_en, current_status, current_en, reason}` so the operator can inspect and approve them cleanly before release.
- Add `mimi materialize-names [--dry-run]` subcommand in `src/mimi/cli.py` (registered in `_DUAL_PROFILE_SNAPSHOT_COMMANDS`, fails cleanly with `GlossaryProfileError` under `v2`).

---

### Component 3: Fresh Full-Replacement Mode, Verified `collect --promote-clean`, and Worker Prompt Fence

Removes the `SEEDED` bypass friction and worker global-rule leakage while preserving every existing default and safety rule.

#### [MODIFY] `src/mimi/runner/pipeline.py`
- Add `no_seed: bool = False` and `split_statuses: list[str] | None = None` parameters to `run_full_pipeline()`:
  - Always runs `index_priconnere_tl()` when `tl_text_dir` exists (read-only corpus index needed by duplicate checks & audits).
  - Skips `seed_from_corpus()` when `no_seed=True`.
  - Under `v3-safe-external-1` with `no_seed=True`, calls `materialize_v3_reserved_names()` automatically BEFORE `split_workpacks()` so deterministic canonical names are populated and `chara_story_episode` pattern preflight has full dictionary coverage.
  - Passes `statuses=split_statuses` into `split_workpacks()`.

#### [MODIFY] `src/mimi/ops/wizard.py`
- Preserve `_choose_agent()` `Max packs [Enter for all, or number]` defaulting strictly to `None` (`all`).
- Add `--include-seeded` flag to `dispatch` (valid with `--prepare`): sets `statuses = ["UNTRANSLATED", "STALE", "SEEDED"]` so an already-seeded DB can transition smoothly into full Mimi replacement without wiping `data/mimi.db` (protected `APPROVED`/`human` rows are still skipped by `splitter.py`).
- Add `--promote-clean` flag to `collect` (default `False`):
  - Only permitted when `run["mode"] in cfg.ops.pilot_verified_modes` (fails closed with clear error if mode is unverified, preserving draft-only guarantee for unverified modes).
  - Passes `promote_clean=args.promote_clean` into `collector.collect(...)` -> `import_responses(..., promote_clean=promote_clean)`.

#### [MODIFY] `src/mimi/ops/collector.py`
- Accept `promote_clean: bool = False` in `collect()` and pass it to `import_responses()`.
- Behavior when `promote_clean=True`:
  - 7-Gate-clean entries with zero hard flags, zero soft flags, and zero holds -> **`REVIEWED`**.
  - Any entry with hard flags -> **`FLAGGED`** (non-zero exit code `5`, ready for `--repair`).
  - Any entry with v3 Gate 5 soft flags -> **`DRAFT`** with `warning_review.required=True` (non-zero exit code `5`).
  - Any held entry -> remains uncollected in pack until reopened/resolved.

#### [MODIFY] `src/mimi/ops/agent_job.py`
- Tighten the final sentence of `prompt()` by 7 words to fence off external/global Antigravity handoff rules without bloating tokens:
  - Before: `Report only final counts and stop reason.`
  - After: `Report only final counts and stop reason (no handoff blocks or external repo reports).`

---

### Component 4: Deterministic Release Orchestrator (`mimi release`) & CLI / Menu Integration

Replaces the error-prone 5-step manual release sequence (`approve` -> `export --stage` -> `effective-map --staged` -> `export --apply` -> `audit`) with one deterministic, fail-closed command.

#### [NEW] `src/mimi/runner/release.py`
Implement `run_release_pipeline(...)` with two explicit phases:

1. **Preflight (zero mutations to `PriconneRe-TL`):**
   - `guard_active_dispatch(cfg, output=True)` (blocks if an active dispatch is uncollected or workspace is synthetic).
   - `scan_pending_apply_manifests(archive_dir=cfg.archive_dir, store=store, tl_root=cfg.priconne_tl_root, tl_text_dir=cfg.tl_text_dir)` (blocks on any interrupted/corrupt apply manifest).
   - **DB freshness check:** Compute SHA-256 of live `cfg.derived_db_path` and compare against latest `snapshots.db_sha256` in `mimi.db`. Block with actionable message (`Run 'mimi extract' first`) if stale, unless `--allow-stale-db` is explicitly passed.
   - **Optional `--materialize-names`:** Under `v3-safe-external-1`, materialize any unmaterialized `reserved_from_llm_workpack=True` entries before coverage accounting.
   - **Optional `--approve-clean`:** Run `approve_translations(include_draft=include_draft, ack_warnings=False)` (never auto-waives soft warnings unless explicit `--ack-warnings`; blocks if `blocked > 0`).
   - **Coverage & M-SKILL-01 accounting:** Compute exact counts across active entries:
     - `literal_by_status`: `APPROVED`, `REVIEWED`, `DRAFT`, `FLAGGED`, `SEEDED`, `UNTRANSLATED`.
     - `v3_reserved_unmaterialized`: count.
     - `v3_manual_review_pending`: count + list of entry IDs.
     - `deferred_m_skill_01_entries`: count of `skill_action_regex` rows tracked cleanly outside ordinary release.
   - **Full-tree stage (`out/xuat/0_MasterDB/`)** via `export_translations(..., stage=True, apply_to_tl=False, min_status=min_status, include_skill_action_regex=False)`.
   - **Effective-map simulation (`effective-map --staged`):** Verify:
     - `managed_regexes_blocked_count == 0`
     - `removed_keys == 0` (or explicitly acknowledged via `--allow-removed-keys`)
     - Record `newly_translated_keys`, `effective_value_changes`, `winner_moved_to_managed`, `duplicate_identical_count`, `duplicate_conflicting_count`, `still_shadowed_conflicting`.
   - Write JSON preview summary to `reports/release_preview_<run_id>.json`.

2. **Apply Phase (ONLY when `--apply` is passed and all preflight gates succeeded):**
   - Execute full-tree `export_translations(..., apply_to_tl=True, retire_duplicates=retire_duplicates, force_overwrite_manual=force)`.
   - Run post-apply read-only `audit_priconnere_tl()` and write reports.
   - Emit structured result including `run_id`, `files_written`, `entries_exported`, `archive_summary`, `audit_counts`, and exact rollback command: `py -3.12 -m mimi undo --run-id <run_id>`.

#### [MODIFY] `src/mimi/cli.py` & `mimi.bat`
- Add `--no-seed` and `--status` to `mimi run`.
- Add `mimi materialize-names [--dry-run]` subcommand.
- Add `mimi release` subcommand (`--min-status`, `--apply`, `--retire-duplicates {none,identical,all}`, `--materialize-names`, `--approve-clean`, `--include-draft`, `--allow-stale-db`, `--allow-removed-keys`, `--force`), registered in `_DUAL_PROFILE_SNAPSHOT_COMMANDS` and guarded by `ops_lock` + `guard_active_dispatch(..., output=True)`.
- Add concise menu option `R. Release Preview / Apply to PriconneRe-TL` in `mimi.bat` (keeps existing options `1–9`, `D`, `P`, `C`, `0` intact).

---

## M-SKILL-01 (Slices 1–3) Plug-In Seam (In-Progress Tracking)

M-SKILL-01 remains cleanly tracked in parallel and does **not** block M-OPS-02:

| Boundary | M-OPS-02 (Ordinary Autonomous Pipeline) | M-SKILL-01 (Slices 1–3, In-Progress) |
| :--- | :--- | :--- |
| **Upstream DB** | Uses already-rebuilt 20-slot `19d7c6d4` via standard `mimi extract` (ordinary tables only). | Reads 20-slot `skill_data` (48 cols), `skill_action` (21 cols), `unit_skill_data` (24 cols) via `mimi skill inventory`. |
| **Output Paths** | `0_MasterDB/Units/*.txt`, `0_MasterDB/<Category>.txt`, `0_MasterDB/Z_Shared.txt` (`scope="ordinary"`). | `0_MasterDB/SkillEffects/<Unit>Skill_<ID>.txt`, `0_MasterDB/SkillEffects/Shared.txt` (`scope="skill_effects"`). |
| **Orphan Cleanup** | `compute_managed_orphans()` excludes `0_MasterDB/SkillEffects/` so ordinary releases never touch skill files. | Slice 3 scopes its own orphan cleanup to `0_MasterDB/SkillEffects/` and plugs into `exporter.py` `extra_plans` for combined staging. |
| **Legacy Retirement** | `retire_duplicates` ONLY matches `parsed.kind == "entry"` literal lines; **never** modifies or retires legacy `r:`/`sr:` skill regexes. | Manual, owner-selected batch retirement after offline `.NET` + representative live evidence. |
| **Worker Protocol** | Existing `mode="agent"` ordinary pack protocol (`worker.py next-pack` / `save-pack`). | Slice 2 adds versioned `job_type` for whole-popup structured JSON without altering ordinary `job_type`. |

---

## Agent Execution Prompts (`agent-delegator` Format)

### Prompt 1 — Direct Release of Verified Mimi Outputs into `C:\[Gacha]\PriconneRe-TL`

**Agent:** `Chores` | **Mode:** `Tidak perlu Plan` | **Sesi:** `New Tab`
**Catatan:** Deterministic verification, full-tree staging, effective-map check, and direct `--apply` release into `C:\[Gacha]\PriconneRe-TL` with write-ahead backup & undo verification (zero improvisation).

```text
Task: Verify current Mimi workspace outputs and release all verified translations directly into `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\`, retiring superseded legacy literal duplicates safely with reversible archive backup.

Exact inputs & targets:
- Mimi repo: `D:\Leave-it-to-Mimi` (Python `py -3.12 -m mimi`, active machine `local_config.json` with `v3-safe-external-1` and `ops.agent_jobs_dir = D:/Mimi/jobs`)
- Target release repo: `C:\[Gacha]\PriconneRe-TL` (release root `src\BepInEx\Translation\en\Text\0_MasterDB\`)
- Backup/archive root: `D:\Leave-it-to-Mimi\data\archive` (must remain strictly outside `C:\[Gacha]\PriconneRe-TL`)

Procedure (run in exact order; stop immediately on any non-zero exit or gate failure):
1. Preflight checks (read-only):
   - Verify `git -C "C:\[Gacha]\PriconneRe-TL" status --short` is clean (stop if unexpected uncommitted edits exist).
   - Run `py -3.12 -m mimi --json undo --list` and confirm `pending_interrupted_runs` is empty.
   - Run `py -3.12 -m mimi --json status` and confirm there is no active uncollected dispatch (`D:\Leave-it-to-Mimi\data\.mimi.db.ops.json` has `active: false` or absent).
   - Run `py -3.12 -m mimi --json validate --status REVIEWED,APPROVED` and confirm `flagged == 0` and `soft_flagged == 0`.
2. Stage & simulate (non-mutating on `PriconneRe-TL`):
   - If `mimi release` is available, run:
     `py -3.12 -m mimi --json release --min-status REVIEWED`
   - Otherwise run:
     `py -3.12 -m mimi --json export --stage --min-status REVIEWED`
     `py -3.12 -m mimi --json effective-map --staged`
   - Inspect simulation output and confirm:
     - `files_planned > 0` and `entries_exported > 0`
     - `removed_keys == 0`
     - `managed_regexes_blocked_count == 0`
     - `warnings` contains no `SOURCE_DRIFT` or unresolved errors.
3. Live apply to `PriconneRe-TL`:
   - If `mimi release` is available, run:
     `py -3.12 -m mimi --json release --apply --min-status REVIEWED --retire-duplicates all`
   - Otherwise run:
     `py -3.12 -m mimi --json export --apply --min-status REVIEWED --retire-duplicates all`
   - Record the returned `run_id`, `files_planned`, `entries_exported`, `archive_summary`, and verify `D:\Leave-it-to-Mimi\data\archive\<run_id>\manifest.json` has `"state": "COMMITTED"`.
4. Post-apply verification (read-only):
   - Run `py -3.12 -m mimi --json audit` (if not already run by `mimi release`) and report `counts_by_severity`.
   - Run `py -3.12 -m mimi --json undo --list` to confirm the new `run_id` is recorded as `ACTIVE` and rollback-ready.
   - Run `git -C "C:\[Gacha]\PriconneRe-TL" status --short` to summarize created `0_MasterDB/` files and modified legacy files.

Task-specific rules & preservation:
- Do NOT run `git commit` or `git push` inside `C:\[Gacha]\PriconneRe-TL`.
- Do NOT pass `--include-skill-action-regex`, `--force`, or `--ack-warnings`.
- Do NOT edit any file inside `C:\[Gacha]\PriconneRe-TL` manually; all mutations must go exclusively through Mimi's journaled exporter.
- Never write backups, temp files, or workpacks inside `C:\[Gacha]\PriconneRe-TL`.

Mismatch rule:
- On any preflight failure, `EXPORT_CONFLICT`, `EXPORT_VALIDATION_ERROR`, `INTERRUPTED_APPLY`, or `removed_keys > 0`, stop immediately without mutating `C:\[Gacha]\PriconneRe-TL` and report exact command + JSON error payload.

Acceptance & delivery:
- Return: preflight PASS/FAIL table, `effective-map` delta counts, applied `run_id`, files/entries exported, retired duplicate counts, post-apply audit severity counts, `PriconneRe-TL` `git status` summary, and the exact rollback command (`py -3.12 -m mimi undo --run-id <run_id>`).
```

---

### Prompt 2 — Autonomous Wave Prepare -> Dispatch -> Collect -> Release Cycle (Post-M-OPS-02)

**Agent:** `Chores` | **Mode:** `Tidak perlu Plan` | **Sesi:** `New Tab`
**Catatan:** Deterministic orchestration for one autonomous translation wave (operator supplies `<CATEGORIES>` e.g. `Character,Caravan,Tips,Missions`, then hands the emitted `PROMPT.txt` to the translation worker before collecting and releasing).

```text
Task: Prepare and dispatch a fresh full-replacement translation wave for categories `<CATEGORIES>` in `D:\Leave-it-to-Mimi`, then after worker completion, collect with clean promotion and release directly into `C:\[Gacha]\PriconneRe-TL`.

Exact inputs:
- Mimi repo: `D:\Leave-it-to-Mimi` (active `local_config.json`: `v3-safe-external-1`, `ops.agent_jobs_dir = D:/Mimi/jobs`)
- Target categories: `<CATEGORIES>` (or omit `--category` for all remaining entries)

Phase A — Prepare & Dispatch (run now, then pause for worker execution):
1. Run `py -3.12 -m mimi --json extract` (syncs `mimi.db` to current `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, preserving non-drifted `APPROVED` rows).
2. Run `py -3.12 -m mimi --json index-tl` (read-only index; do NOT run `seed`).
3. Run `py -3.12 -m mimi --json materialize-names` (populates `v3` deterministic reserved names as `REVIEWED`; report `manual_review_pending` count).
4. Run `py -3.12 -m mimi --json dispatch --mode agent --prepare --include-seeded --category "<CATEGORIES>"` (omit `--category` for all).
5. Return the generated `dispatch_id`, pack/entry counts, `job_dir`, `prompt_file`, and `manual_review_pending` summary, then STOP so the translation worker executes the job folder.

Phase B — Collect, Repair Check & Direct Release (run only after user confirms worker finished):
1. Run `py -3.12 -m mimi --json collect --require-all --promote-clean`.
   - If exit code != 0 or `hard_flags > 0` / `soft_flags > 0` / held entries exist: stop before release and report exact counts + failing IDs (do NOT auto-ack warnings or force-apply).
2. Run `py -3.12 -m mimi --json release --min-status REVIEWED` and verify `removed_keys == 0` and `managed_regexes_blocked_count == 0`.
3. Run `py -3.12 -m mimi --json release --apply --min-status REVIEWED --retire-duplicates all`.
4. Confirm `manifest.json` state is `COMMITTED` and return `run_id`, exported/retired counts, audit severities, and `py -3.12 -m mimi undo --run-id <run_id>`.

Task-specific rules:
- Never pass `--include-skill-action-regex` or `--force`.
- Never commit or push inside `C:\[Gacha]\PriconneRe-TL`.
- Stop immediately on any mismatch, stale binding, or non-zero exit code.
```

---

## Verification Plan

### Automated Tests
1. **Baseline confirmation (before M-OPS-02 edits):**
   - `py -3.12 -m pytest -q -ra` (full suite on `bfb2f71` + 3-file `wizard.py` revert).
   - `ruff check src tests` (0 errors).
2. **New & updated unit/integration tests for M-OPS-02:**
   - `tests/test_export_category_filter.py`: `export --stage --category Character` matches `Units/` + `Z_Shared.txt` (`files_planned > 0`), preserves `--category Units` / `Shared`, and catches `SOURCE_DRIFT` on filtered source categories.
   - `tests/test_v3_materialize_names.py`: 7-Gate validation, idempotency, `APPROVED`/`human` protection, `manual_review_pending` reporting, and `v2` `GlossaryProfileError`.
   - `tests/test_m_ops_02_autonomous_release.py`: `run --no-seed`, `dispatch --prepare --include-seeded`, `collect --promote-clean` (verified vs unverified mode), `mimi release` preflight/stage/`effective-map`/apply/undo, M-SKILL-01 `SkillEffects/` orphan exclusion seam, `wizard.py` `Max packs = all` default, and `agent_job.py` anti-handoff fence.
3. **Full verification command after implementation:**
   - `py -3.12 -m pytest -q -ra`
   - `ruff check src tests`

### Manual Verification
1. On `D:\Leave-it-to-Mimi` (with `local_config.json`), run `py -3.12 -m mimi extract` against the rebuilt 20-slot `master_cdb_derived.db` (`19d7c6d4`) and verify Snapshot #2 preserves the 8 existing `APPROVED` Akari/Akino rows.
2. Run `py -3.12 -m mimi --json materialize-names --dry-run` and inspect counts (`~1,112` reserved, `~69` pending manual review).
3. Run `py -3.12 -m mimi --json export --stage --category Character --min-status APPROVED` and confirm Akari/Akino unit files are planned (`files_planned >= 2`).
4. Run `py -3.12 -m mimi --json release --min-status REVIEWED` (stage + `effective-map` only) and review `reports/release_preview_*.json` before authorizing the first live `mimi release --apply --retire-duplicates all` into `C:\[Gacha]\PriconneRe-TL`.
