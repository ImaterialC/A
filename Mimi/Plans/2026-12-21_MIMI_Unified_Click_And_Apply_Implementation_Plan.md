# Leave-it-to-Mimi — Unified Click-and-Apply Architecture (Deep Implementation Plan — Rev 2)

- **Date:** 2026-12-21
- **Revision:** Rev 2 (incorporating final owner architectural simplifications + edge-case refinements)
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `769e0fff8c037bff474923d51a99e8777c376ca9`
- **Builds On:** `Mimi/Plans/2026-12-21_MIMI_Unified_Click_And_Apply_Architecture.md`
- **Hard Invariants Preserved:**
  - Python 3.12 stdlib-only runtime (`$0` external LLM API budget, zero third-party deps, zero background threads).
  - `SCHEMA_VERSION = "2"` (`src/mimi/db/schema.sql` untouched — zero SQLite schema bump).
  - `config/default_config.json` defaults unchanged (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
  - `master_cdb_derived.db` strictly read-only; glossary- & profile-independent LIFO `mimi undo` / `mimi undo --recover`; zero `_legacy` literals; zero JP dumps committed.
  - All existing manual CLI commands (`extract`, `index-tl`, `seed`, `split`, `import`, `approve`, `export`, `effective-map`, `dispatch`, `collect`, `skill`) keep backward-compatible defaults for manual/advanced users and all 336+ existing tests.

---

## Goal Description

Turn `mimi.bat` into a **single-click, zero-ceremony Click-and-Apply launcher** where Ordinary Text and Skill Effects are unified end-to-end and manual `PriconneRe-TL` files outside `0_MasterDB/` are treated as nonexistent:

1. **Click `mimi.bat`** -> Mimi automatically checks `master_cdb_derived.db` for version/hash changes (with single-threaded CLI loading bars), syncs BOTH ordinary text and skill effect popups into one unified delta, bootstraps strictly from `0_MasterDB/` if local `data/` was cold-reset, and counts ONLY **Mimi-generated translations** as done (never inspecting unmanaged manual files, never running `index-tl` or `seed`, never retiring legacy lines).
2. **Option `1`: Pick Worker Mode (`Agent` / `ZIP` / `GitHub`)** -> Zero Ordinary-vs-Skill choice, zero config prompts. Mimi packs the next lean slice of the unified Mimi delta and **automatically opens `worker_dashboard.html`** with a prominent **Copy Prompt** button.
3. **Paste Prompt -> Worker Translates & Self-Audits** -> Strict `MODE: TRANSLATION ONLY` fence + job-folder script-hygiene guard prevent agents from writing code or wandering off. Built-in self-audit runs inside `worker.py save-pack` / `check_bundle.py` (IDs, placeholders, tags, glossary `avoid` rules, JP/dummy/collapse leaks, and `.NET` skill regex verification).
4. **Option `2`: Collect & Apply to Game** -> Validates & auto-promotes clean outputs (with zero-drift partial recovery), compiles ordinary `jp=en` literals + deterministic `r:"^...$"=` skill rules into the **same per-character file** (`0_MasterDB/Units/<Unit>.txt`) and shared file (`0_MasterDB/Z_Shared.txt`), writes exclusively to `0_MasterDB/` with write-ahead archive backup, and exposes one-click **Undo** (Option `3`).

---

## Critical Evaluation & Edge-Case Refinements (Rev 2 Decisions)

All owner simplifications were verified against the live codebase (`glossary_v3_candidates.py`, `patterns.py`, `ownership.py`, `exporter.py`, `indexer.py`, `manifest.py`, `metadata.py`), with **two concrete architectural pushbacks/refinements** folded cleanly into this design:

1. **Pushback #1 — Unified Dispatch with Homogeneous Typed Packs (Do NOT Mix Ordinary + Skill Objects Inside One Pack JSON):**
   - **Why:** Mixing ordinary dialogue/UI lines (`entry_id`, speaker voice, adaptive line breaks, no `►` bullets) and skill popups (`id`, `Cast time:`, `►` bullets, `{1}`/`{2}` dynamic captures, DB action arrays) inside the same JSON array causes prompt bloat, schema confusion for the AI, and unnecessary complexity in `workpack_items` / `importer.py`.
   - **Simpler Design:** Keep **ONE unified `mimi.bat` flow and ONE unified dispatch (`run_id`)**, where each pack inside the dispatch carries `pack_type: "ordinary"` OR `pack_type: "skill_effects"`.
     - Option `1` still only asks **Worker Mode** (`Agent` / `ZIP` / `GitHub`).
     - A single worker session can receive character-cohesive packs in order (e.g., Unit X ordinary pack + Unit X skill pack, or top priority delta packs), while `worker.py next-pack` serves one clean schema per pack and `README_WORKER.md` only includes the rules needed for the pack types actually present in that job (zero wasted tokens).
2. **Pushback #2 — Balance-Patch-Safe Cold-Reset Bootstrapping from `0_MasterDB/`:**
   - **Edge case:** If `data/skill_effects/state.json` is deleted and Mimi bootstraps skill rules back from `0_MasterDB/**/*.txt`, raw `r:"^...$"=` lines alone cannot detect if a hidden numeric DB field (e.g., `skill_cast_time` or `action_value_4` duration) changed in a balance patch without changing the Japanese regex text.
   - **Clean 1-Line Fix:** Emit one XUAT-ignored comment stamp right above each compiled skill rule:
     `// mimi:sk=<group_id>:<group_content_sha256[:16]>`
     On cold-reset bootstrap from `0_MasterDB/`:
     - Exact regex + matching 16-hex `group_content_sha256` stamp -> restored immediately as **`VERIFIED`** (`origin="mimi_managed_bootstrap"`).
     - Exact regex but missing/mismatched stamp -> old English restored as **`prior_en`** and marked **`STALE`** so Mimi automatically re-verifies it on the next delta pass.
3. **Zero Unmanaged Scan Verified Safe (`glossary_v3_candidates.py`, `patterns.py`, `exporter.py`):**
   - Verified `glossary_v3_candidates.py` treats empty `tl_corpus_entries` safely (`unscoped_corpus_disagreement` is informational only), `patterns.py` builds `known_literal_shas` from Mimi's own materialized/translated entries, and `exporter.py` only needs `skip_unmanaged_scan=True` (when `retire_duplicates="none"`) so `find_duplicate_lines()` never walks unmanaged folders during auto-apply.
4. **Unified Per-Character Output Eliminates Cross-Scope Orphan Complexity:**
   - Because single-unit ordinary literals AND single-unit skill rules both live in `0_MasterDB/Units/<file_stem>.txt`, and shared literals AND shared skill rules both live in `0_MasterDB/Z_Shared.txt`, there is NO separate `0_MasterDB/SkillEffects/` folder and NO multi-scope orphan-pruning logic.
   - `sync_manual_edits()` in `indexer.py:482` already safely skips `parsed.kind == "regex"` lines.
   - Unit files with ONLY skill effects (zero ordinary translations yet) are emitted cleanly using `units.file_stem` and included in `all_active_target_files` so `compute_managed_orphans()` never prunes them.
5. **Zero-Drift Partial-Pack Recovery Contract (`verify_pending()` Safety):**
   - `manifest.py:162-179` (`verify_pending()`) checks `prior_status` / `prior_en_sha256` on every remaining `OPEN` pack. Partially importing entries from an `OPEN` pack and leaving the dispatch active would cause `linked target drift` on the next run.
   - **Clean Rule:** Complete packs commit with normal `ops_receipt` (works incrementally for multi-worker ZIP/GitHub). When `auto_collect_apply()` recovers partial valid checkpoints from an Agent pack (e.g., 1 held item or session limit), it imports those valid entries, applies everything to `0_MasterDB/`, and **immediately closes the dispatch (`status="CLOSED"`, `release(cfg)`)** so unfinished/held items return cleanly to the Mimi delta for the next run—guaranteeing `verify_pending()` can never hit drift.

---

## End-to-End Architecture

```mermaid
flowchart TD
    BAT["mimi.bat (chcp 65001, PYTHONUTF8=1)"] --> LAUNCH["py -3.12 -m mimi launcher"]
    LAUNCH --> RECOVER{"Interrupted archive\nmanifest?"}
    RECOVER -- Yes --> REC_PROMPT["Offer 1-click mimi undo --recover"]
    RECOVER -- No --> SYNC["Auto-Sync & Unified Auto-Delta\n(Single-Threaded CLI Progress on stderr)"]

    subgraph SYNC_BOX ["Automatic Sync (Zero Unmanaged Reads, Never Runs index-tl or seed)"]
        SYNC --> DB_CHK{"master_cdb_derived.db\nor glossary SHA changed\nor data/ missing?"}
        DB_CHK -- "Yes (no active job)" --> EXT["extract_derived_db()\n(F-01 guard removed)"]
        EXT --> MAT["materialize_v3_reserved_names()\n(clean deterministic names only)"]
        MAT --> BOOT{"Cold reset &\n0_MasterDB/ exists?"}
        BOOT -- Yes --> B_SCAN["Bootstrap strictly from 0_MasterDB/\n(literals + // mimi:sk stamped regexes)"]
        BOOT -- No --> SK_SYNC["sync_skill_state()\n(data/skill_effects/state.json)"]
        B_SCAN --> SK_SYNC
        DB_CHK -- "Unchanged" --> FAST["Load cached summary (<0.5s)"]
        FAST --> SK_SYNC
    end

    SK_SYNC --> MENU["3-Action Menu + Unified Mimi Delta Summary"]
    MENU -- "1. Start / Resume" --> MODE["Pick Worker Mode Only\n(1. Agent | 2. ZIP | 3. GitHub)"]
    MODE --> PACK["Auto-Pack Next Lean Delta Slice\n(Unified Dispatch of Typed Packs:\npack_type='ordinary' | 'skill_effects')"]
    PACK --> HTML["Render & Auto-Open worker_dashboard.html\n(Prominent Copy Prompt + Job/ZIP Path)"]

    HTML --> WORK["Worker Session\n(MODE: TRANSLATION ONLY Fence\n+ Job-Folder Script Hygiene Guard)"]
    WORK --> AUDIT["Built-In Self-Audit\n(worker.py save-pack / check_bundle.py)\nIDs + Placeholders + Tags + Glossary + .NET"]
    AUDIT -- "Up to 5 crisp 1-line errors" --> WORK

    MENU -- "2. Collect & Apply" --> COL["Collect Complete + Partial Valid Outputs\n(Auto-Promote Clean -> REVIEWED / VERIFIED;\nAuto-Close Partial Agent Dispatch)"]
    COL --> APPLY["Unified 0_MasterDB/ Export\n(Literals + Pattern Rules + Skill Regexes\nin Units/<Unit>.txt & Z_Shared.txt;\nretire_duplicates='none', skip_unmanaged_scan=True)"]
    APPLY --> GAME["C:\[Gacha]\PriconneRe-TL\...\0_MasterDB/\n(Write-Ahead Backup -> Immediately Live)"]

    MENU -- "3. Undo Last Apply" --> UNDO["mimi undo --latest\n(Glossary-Independent LIFO Restore)"]
```

---

## Proposed Changes

### Component 1: Lean Single-Threaded CLI Progress (`src/mimi/progress.py`)

#### [NEW] `src/mimi/progress.py`
Ultra-lean (~80 lines), 100% single-threaded stdlib progress module (zero `threading`, zero stdout/JSON pollution):
- **`ProgressBar(label: str, total: int, unit: str = "items", stream=sys.stderr)`:**
  - Active ONLY when `enabled=True` (`stream.isatty()` and not `--json`).
  - Throttled single-line `\r` updates (`>= 80 ms` interval):
    `[Extracting MasterDB] [████████████░░░░░░░░] 60% (18/30 tables) 1.4s`
  - Automatic ASCII fallback `[####------]` when `stream.encoding` cannot encode Unicode blocks.
  - Clean final line on exit: `[Extracting MasterDB] Done (30/30 tables, 2.1s)` or `FAILED (2.1s)`.
- **`stage(label: str, *, enabled: bool, stream=sys.stderr)` context manager:**
  - For single blocking steps without item loops (DB SHA-256, SQLite commit, `.NET` batch verification): flushes `[Verifying .NET skill regexes]...` immediately before the call, then prints ` done (1.9s)` (or ` FAILED (1.9s)`) on exit.
- **Hooked via optional `progress=None` parameter** (default `None` = zero-cost no-op for tests & `--json`):
  - `extract_derived_db()` (per-table bar + commit stage)
  - `build_skill_inventory()` (per-popup bar)
  - `split_workpacks()` (per-batch bar)
  - `dotnet.run_batch()` (`stage("Verifying .NET skill regexes")`)
  - `export_translations()` (per-file apply bar)

---

### Component 2: Automatic Delta, Cold-Reset `0_MasterDB/` Bootstrap & "Mimi-Generated Only" State

#### [MODIFY] `src/mimi/extract/extractor.py` & `src/mimi/cli.py`
- Remove interim F-01 extract guard calls (`assert_no_extended_skill_columns` in `extractor.py:173` and `guard_ordinary_extract_against_extended_skill_db` in `cli.py:498-502`). Keep `detect_extended_skill_columns` in `skill/provenance.py` and keep `include_skill_action_regex=False` by default on ordinary `split`/`export`.
- Wire optional `progress` callback into `extract_derived_db()`.

#### [NEW] `src/mimi/workpack/materialize.py`
- `materialize_v3_reserved_names(store: WorkspaceStore, snapshot_id: int) -> MaterializeResult`:
  - Runs automatically after `extract_derived_db()` under `v3-safe-external-1` (also exposed as manual CLI `mimi materialize-names`).
  - Groups active entries by `key_collapsed_sha` first; materializes ONLY entries with `reserved_from_llm_workpack == True`, `requires_manual_review == False`, non-empty `candidate_en`, and NO sibling in the same `key_collapsed_sha` group having an unresolved `requires_manual_review == True`.
  - Never overwrites `APPROVED`, `human`, or up-to-date Mimi worker translations.
  - Writes `status="REVIEWED"`, `origin="glossary_v3_deterministic"`, `origin_ref=f"snapshot:{snapshot_id}"`.
  - Returns exact counts including `deferred_manual_review_keys` (the ~71 names surfaced concisely without blocking unrelated exports).

#### [MODIFY] `src/mimi/db/store.py` & `src/mimi/workpack/splitter.py`
- Add `compute_ordinary_mimi_delta(conn, *, is_v3: bool, active_snapshot_id: int | None) -> OrdinaryDeltaSummary`:
  - **Done by Mimi:** `ACTIVE` ordinary entry (`export_mode != 'skill_action_regex'`) with `t.status IN ('REVIEWED', 'APPROVED')`, `t.origin NOT IN ('seed', '')`, and `t.source_sha256 == e.source_sha256`.
  - **Pending Mimi Delta:** All other non-reserved `ACTIVE` ordinary entries (`UNTRANSLATED`, `STALE`, `FLAGGED`, `SEEDED`, `DRAFT`, or drifted `t.source_sha256 != e.source_sha256`), including any legacy `SEEDED` rows.
- In `splitter.py`: support `statuses=["UNTRANSLATED", "STALE", "FLAGGED", "SEEDED", "DRAFT"]` when called from auto-flow (excluding Mimi-done and `APPROVED`/`human`-protected rows). Manual `mimi split` defaults remain untouched.

#### [NEW] `src/mimi/skill/state.py` & [MODIFY] `src/mimi/skill/inventory.py`
- In `inventory.py`: add `"skill_desc_jp": str(sd.get("description") or "")` to `popup_rec` **without** modifying `popup_rec["content_sha256"]` (100% preserving Slice 1B `pilot_specs.OWNERS` pins), plus optional `progress` callback.
- In `skill/state.py`: durable `data/skill_effects/state.json` (gitignored, zero SQLite schema bump, atomic write via `write_json_atomic`):
  - Groups all `READY_FOR_1B` popups via `collisions.index(inv.popups)` into canonical lookup groups (2,452 popups -> **1,345 unique groups** on MasterDB `19d7c6d4`).
  - Computes `group_content_sha256` over sorted member `(popup_id, content_sha256, skill_desc_jp, initial_lookup_sha256, retry_lookup_sha256)` so balance patches/revamps automatically mark affected groups `STALE` (preserving previous `en_text` in `prior_en`).
  - Fast startup cache: when `last_synced_db_sha256 == derived_db_sha256`, loads cached summary in `< 50 ms` without re-scanning SQLite or writing the 38.8 MB debug `skill_inventory.json`.
  - **Cold-Reset Continuity strictly from `0_MasterDB/` (`bootstrap_from_managed_tree()`):**
    - Invoked automatically ONLY when `data/mimi.db` has zero Mimi worker translations or `data/skill_effects/state.json` is newly created AND `tl_text_dir / "0_MasterDB"` exists on disk.
    - Scans **exclusively** files under `0_MasterDB/` with a verified Mimi header (`parse_mimi_header()` != None); **never** touches any file outside `0_MasterDB/`.
    - **Ordinary literals:** Matches `trimmed_collapsed_sha` against active DB entries, runs `validate_translation()` (skipping failed/conflicting/v3-reserved mismatches), inserts clean matches as `status="REVIEWED"`, `origin="mimi_managed_bootstrap"`, and records current `managed_files` SHA-256 hashes for verified Mimi-header files so subsequent applies don't trip untracked-file guards.
    - **Skill regexes:** Parses `r:"^...$"=` lines paired with their preceding `// mimi:sk=<group_id>:<sha16>` comment stamp:
      - Matches compiled `initial_pattern`/`retry_pattern`, inverts `.NET` replacement (`${n}` -> `{n}`, `$$` -> `$`), and re-verifies via `compile_skill_en_to_rules()` + `.NET`.
      - If `sha16` matches current `group_content_sha256[:16]` -> restored as **`VERIFIED`** (`origin="mimi_managed_bootstrap"`).
      - If stamp is missing or mismatched -> restored as **`STALE`** with `prior_en` so Mimi re-checks for balance-patch drift.

---

### Component 3: Non-Pilot Skill Metadata, Flat Compiler & Unified Anti-Wandering Worker Pipeline

#### [MODIFY] `src/mimi/skill/metadata.py`
- Keep `review()` 100% untouched for Slice 1B `verify-pilot` tests.
- Add `extract_skill_group_metadata(members: list[dict[str, Any]]) -> SkillGroupFacts` for all 1,345 production groups (zero dependency on `pilot_specs.OWNERS`):
  - Applies reviewed `DURATION = {10: 4, 83: 3, 36: 5, 38: 3}` and `RADIUS = {36: 7, 38: 5}` labels when `> 0`.
  - Extracts compact non-zero raw DB action facts (`type`, non-zero `detail` from `action_detail_1..3`, non-zero `values` from `action_value_1..7`, `range`/`area` if `> 0`, `depend_slot` if `depend_action_id > 0`), stripping all zeros/nulls.
  - Computes strict **shared-group agreement intersection** across all member popups: `cast_time` and per-slot numeric params are emitted ONLY when every member agrees; disputed fields are omitted and listed in `omitted_disputed` so shared rules never hardcode unit-specific timers/cast times.

#### [MODIFY] `src/mimi/skill/compiler.py` & [NEW] `src/mimi/skill/workflow.py`
- **`compiler.py` additions** (Slice 1B `render()` untouched):
  - `build_skill_prompt_text(popup)` -> returns `(jp_popup, ["{1}", ..., f"{{{K}}}"])` replacing each dynamic `{0}` capture with its numbered capture index (respecting occurrence-scoped backrefs).
  - `compile_skill_en_to_rules(group_runtime, en_text: str)`:
    - Validates non-empty, no outer whitespace, no raw JP kana/kanji, no dummy/collapse text, no `TL Note:`/`XU003`, balanced tags, forbids raw `$1`/`${1}`, requires exact `{1}..{K}` capture coverage (no missing, no out-of-range).
    - Escapes literal `$` -> `$$`, converts `{n}` -> `${n}`, emits `initial` + eligible distinct `retry` `r:"^...$"=` lines via `serialize()`, and generates positive/negative test cases for Python `re` + `.NET` `dotnet.run_batch()`.
- **`workflow.py` (Lean Skill Pack Projection & Collection):**
  - Ultra-lean flat skill item (~350–500 B/skill vs 15.7 KB raw):
    ```json
    {
      "id": "sk_01a2b3c4d5e6",
      "unit": "Akari (Angel)",
      "slot": "main_skill_1",
      "skill_name_jp": "リトルデビルエール",
      "skill_desc_jp": "前方の味方全体の魔法攻撃力をアップさせる。",
      "cast_time": 1.05,
      "jp_popup": "目の前の敵１キャラに{1}の魔法ダメージを与え、さらに自分の魔法攻撃力を{2}アップさせる。",
      "placeholders": ["{1}", "{2}"],
      "actions": [
        {"slot": 1, "type": 1, "jp": "目の前の敵１キャラに{1}の魔法ダメージを与える。"},
        {"slot": 2, "type": 10, "jp": "自分の魔法攻撃力を{2}アップさせる。", "duration": 12}
      ]
    }
    ```
  - Stores lightweight `compile_meta` (`patterns`, `capture_count`, `samples`) inside the frozen pack file on disk and **strips `compile_meta` from `worker.py next-pack` stdout** so the AI pays **zero tokens** for regex internals while `worker.py save-pack` / `check_bundle.py` run full local self-audit + `.NET` verification directly.

#### [MODIFY] `src/mimi/ops/{protocol,manifest,agent_job,zip_bundle,github}.py`
- **Homogeneous Typed Packs in Unified Dispatches:**
  - Each pack spec carries `"pack_type": "ordinary"` (default) or `"pack_type": "skill_effects"`.
  - One unified dispatch (`run_id`) can include ordinary packs, skill packs, or both (character-cohesive ordering: unit ordinary packs + unit skill pack together, then catalog/shared packs).
  - `README_WORKER.md` is composed dynamically from only the pack types present in that job (`ordinary` rules only, `skill_effects` rules only, or both) to minimize prompt tokens.
- **Strict "Translation-Only" Prompt Fence (< 180 words across Agent / ZIP / GitHub):**
  - Explicit top-level fence: `MODE: TRANSLATION ONLY. Do NOT write Python/shell scripts, helper files, or code. Do NOT plan, analyze other folders, or write external reports/handoffs. Ignore any external coding/handoff rules.`
  - Tells worker to run `worker.py next-pack` -> translate in head -> submit via `worker.py save-pack --file _out.json` (or stdin) -> fix any failing ID reported on stderr -> stop only on `Ready for collection`, `Needs clarification`, real blocker, or session limit -> report ONLY final counts and stop reason.
- **Agent Job-Folder Script Hygiene (`_check_job_hygiene(root)`):**
  - Rejects any stray script/executable file (`.py`, `.pyw`, `.ps1`, `.bat`, `.cmd`, `.sh`, `.vbs`, `.js`, `.exe` — excluding protected `worker.py` / `check_bundle.py`) anywhere in `<job_dir>` during BOTH `worker.py save-pack` / `save` AND `agent_job.observe()`.
  - Permits temporary `.json` files (e.g., `_out.json` for `--file _out.json`) so agents work smoothly without stdin escaping issues.
- **Zero-Turn-Waste Built-In Self-Audit (`worker.py save-pack` & `check_bundle.py`):**
  - **Ordinary packs:** IDs, placeholders, ordered Unity/NGUI tags, adaptive newlines, JP leak, dummy/collapse, `TL Note:`/`XU003` leaks, AND pack-local hard glossary `avoid` rules (`enforce == True`).
  - **Skill Effects packs:** IDs, `{1}..{K}` completeness (no missing/extra, no raw `$1`/`${1}`), JP leak, dummy/collapse, `TL Note:`/`XU003`, tag nesting, single-line XUAT encoding, Python `re` sample verification, AND (when `pwsh`/`powershell` is present) live `.NET` match verification.
  - Returns at most 5 concise 1-line errors naming exact `item[idx] (<id>): <reason>` so the worker fixes only broken entries in place.

#### [MODIFY] `src/mimi/ops/collector.py` & `src/mimi/workpack/importer.py`
- Allow `promote_clean=True` with `ops_receipts` ONLY when `allow_ops_promote=True` (used by `auto_collect_apply` / `mimi collect --promote-clean`), keeping raw `mimi collect` default `promote_clean=False` so `test_m_ops_01_dispatch_collect.py` stays 100% intact.
- **Unified Dispatch Collection + Zero-Drift Partial Agent Recovery:**
  - Splits observed packs by `pack_type`:
    - `ordinary` complete packs -> imported with `ops_receipt` + `promote_clean=True`.
    - `ordinary` partial Agent packs -> valid checkpoints imported immediately (`workpack.status = 'IMPORTED'`), and `auto_collect_apply()` **immediately closes the dispatch** after apply so `verify_pending()` never runs on partially mutated packs.
    - `skill_effects` packs (complete or partial) -> every translated skill is compiled via `compile_skill_en_to_rules()`, verified via authoritative local Windows `.NET` `run_batch()` + global non-numeric skeleton overlap check (`collisions.shortlist` / `probes`) against all existing `VERIFIED` groups, and committed individually to `data/skill_effects/state.json` (`status="VERIFIED"`, `origin="worker_<mode>"`); any failing/colliding/held skill stays `PENDING`/`HELD`.

---

### Component 4: Unified Per-Character Export (`0_MasterDB/Units/<Unit>.txt` + `0_MasterDB/Z_Shared.txt`) & Safe Undo

#### [MODIFY] `src/mimi/xuat/ownership.py` & `src/mimi/xuat/exporter.py`
1. **Fix `--category Character` Filter (`ownership.py` + `exporter.py`):**
   - Preserve `source_categories: frozenset[str]` on `RoutedItem` so `--category Character` matches `Units/*.txt` and `Z_Shared.txt` items sourced from `Character` entries.
2. **Non-Blocking Manual-Review Names (`ownership.py`):**
   - Add `defer_manual_review_names: bool = False` (default `False` for strict manual `mimi export` & RT-07 tests; `True` in auto-apply): defers only unresolved `v3_manual_review_name_conflict` keys with a concise warning while genuine EN divergence & protected-human conflicts still hard-fail.
3. **Merge Verified Skill Effects Directly into `0_MasterDB/Units/<Unit>.txt` & `0_MasterDB/Z_Shared.txt` (`exporter.py`):**
   - Add optional `skill_state_path: Path | None = None` to `build_export_plans()` / `export_translations()` (passed automatically by `auto_collect_apply()`).
   - Loads all `VERIFIED` non-removed groups from `data/skill_effects/state.json`:
     - Single-unit group (`len(owner_units) == 1`) -> routes to `0_MasterDB/Units/<units.file_stem>.txt` (creating the file plan even if that unit has zero ordinary literals yet, and adding it to `all_active_target_files` so `compute_managed_orphans()` preserves it).
     - Multi-unit shared group (`len(owner_units) > 1`) -> routes to `0_MasterDB/Z_Shared.txt`.
   - Renders each file in deterministic order:
     1. Mimi header (`// === Leave-it-to-Mimi ...`)
     2. Ordinary literal sections (`key=value`)
     3. `// --- Pattern Rules (Curated) ---` (in `Z_Shared.txt`)
     4. `// --- Skill Effects (Whole-Popup Regex) ---` with `// mimi:sk=<group_id>:<sha16>` + `r:"^...$"=` line(s).
4. **Zero Unmanaged File I/O on Auto-Apply (`exporter.py`):**
   - Add `skip_unmanaged_scan: bool = False` (used by `auto_collect_apply` alongside `retire_duplicates="none"`): skips `find_duplicate_lines()` completely so Mimi NEVER reads or modifies any file outside `0_MasterDB/`.
   - Uses existing atomic write-ahead `data/archive/<run_id>/manifest.json` + `archive_runs` + `managed_files` ledger -> **Option `3` (`mimi undo --latest`)** and `mimi undo --recover` remain 100% glossary-independent and reverse unified Ordinary + Skill Effects applies cleanly in one shot.

---

### Component 5: Streamlined `mimi.bat` Auto-Flow & Upgraded `worker_dashboard.html`

#### [NEW] `src/mimi/ops/auto_flow.py`
Orchestrates `mimi launcher`, `mimi auto-sync`, `mimi auto-start`, and `mimi auto-collect-apply`:
- **`auto_sync(cfg, *, progress)`:**
  - Checks interrupted apply manifests (`scan_pending_apply_manifests`) first.
  - Hashes `cfg.derived_db_path` (<100 ms) and compares against `snapshots.db_sha256` (+ `glossary.sha256` under v3).
  - If an active dispatch exists and DB changed -> warns clearly without mutating `mimi.db` (protects in-flight worker bindings).
  - Otherwise, if DB/glossary changed or `mimi.db` absent -> runs `extract_derived_db()` + `materialize_v3_reserved_names()` (v3) + `sync_skill_state()` (NEVER `index_priconnere_tl()`, NEVER `seed`).
  - If cold reset (`mimi.db` newly created or `state.json` newly created) and `0_MasterDB/` exists -> runs `bootstrap_from_managed_tree()` strictly on `0_MasterDB/`.
  - Displays unified status banner:
    ```text
    ====================================================================
      Leave-it-to-Mimi  |  MasterDB v10071810 (19d7c6d4)  [SYNCED]
    ====================================================================
      Mimi Progress :  1,112 done  |  24,137 pending  (22,792 text + 1,345 skills)
      Active Job    :  None
      (Info: 71 v3 names need manual review — deferred from export)
    --------------------------------------------------------------------
      1. Start / Resume Translation   (pick worker mode -> opens HTML)
      2. Collect & Apply to Game      (validate + write to 0_MasterDB/)
      3. Undo Last Apply              (safe LIFO rollback)
      0. Exit
    ====================================================================
    ```
- **`auto_start(cfg, *, mode, category=None, unit_ids=None, max_packs=None, open_browser=True, progress=None)`:**
  - In `mimi.bat` Option `1`: if no active job exists, asks **ONLY Worker Mode** (`1. Agent`, `2. ZIP`, `3. GitHub`). (CLI `mimi auto-start` supports optional `--category`, `--unit`, `--only ordinary|skill`, `--max-packs` for advanced users.)
  - Smart anti-fatigue auto-batch sizes (configurable in `local_config.json` `ops.auto_batch_packs`):
    - **Agent:** 4 packs (~80–100 ordinary entries or ~32 skill popups, unit-cohesive).
    - **ZIP:** 12 packs (~320 ordinary entries or ~100 skill popups).
    - **GitHub:** 5 packs.
  - Freezes, publishes, renders & **auto-opens `worker_dashboard.html`** for ALL 3 modes, and auto-copies the prompt to Windows clipboard for single-worker Agent jobs.
- **`auto_collect_apply(cfg, *, progress=None)`:**
  - Collects complete + partial valid outputs with `promote_clean=True` and live progress bars (including `.NET` verification stage for skills).
  - Applies unified `0_MasterDB/` tree (`retire_duplicates="none"`, `skip_unmanaged_scan=True`, `defer_manual_review_names=True`, merging verified skill effects into `Units/<Unit>.txt` and `Z_Shared.txt`).
  - Auto-closes finished dispatches AND partial Agent dispatches (so unfinished/held items return cleanly to the delta with zero `verify_pending()` drift).

#### [MODIFY] `src/mimi/ops/dashboard.py`, `mimi.bat`, `docs/USAGE_GUIDE.md`
- `dashboard.py`: supports unified dispatches containing `ordinary` and/or `skill_effects` packs; places prominent **Copy Prompt** button at the top of each worker card + Copy Job/ZIP Path + pack-type summary badges + strict CSP & zero `localStorage` preserved.
- `mimi.bat`: sets `chcp 65001 >nul 2>&1` + `PYTHONUTF8=1`, keeps CLI arg passthrough (`mimi.bat <cmd>`), and launches `py -3.12 -m mimi launcher` when double-clicked.
- `docs/USAGE_GUIDE.md`: updated for the streamlined 3-action `mimi.bat` flow.

---

## Phased Delivery Plan (2 Verifiable Phases)

| Phase | Scope | Key Files | Done Signal |
| :--- | :--- | :--- | :--- |
| **Phase 1: Core Auto-Delta, Cold-Reset Bootstrap, Unified Skill/Ordinary Ops & Combined Export** | Single-threaded `progress.py`; remove F-01 guard; add `materialize.py` + `compute_ordinary_mimi_delta()`; add `skill/{state,workflow}.py`, `metadata.extract_skill_group_metadata()`, `compiler.compile_skill_en_to_rules()`; add `0_MasterDB/`-only cold-reset bootstrap with `// mimi:sk` stamps; extend `ops/{protocol,manifest,agent_job,zip_bundle,github,collector}.py` + `importer.py` with typed packs, strict translation-only fence, script-hygiene guard, built-in self-audit (incl. glossary + `.NET`), and zero-drift partial-recovery `promote_clean`; update `ownership.py`/`exporter.py` (`Character` filter fix, `defer_manual_review_names`, `skip_unmanaged_scan`, merged `Units/<Unit>.txt` + `Z_Shared.txt` output). | `src/mimi/progress.py`, `src/mimi/extract/extractor.py`, `src/mimi/cli.py`, `src/mimi/db/store.py`, `src/mimi/workpack/{materialize,splitter,importer}.py`, `src/mimi/xuat/{ownership,exporter}.py`, `src/mimi/skill/{inventory,metadata,compiler,state,workflow}.py`, `src/mimi/ops/{protocol,manifest,agent_job,zip_bundle,github,collector}.py` | Real MasterDB (`19d7c6d4`) auto-extracts & computes unified Mimi-only delta (ignoring unmanaged files & `SEEDED`), runs self-auditing Agent/ZIP jobs with script-hygiene + `.NET` checks, writes combined `Units/<Unit>.txt` + `Z_Shared.txt` to a disposable `PriconneRe-TL` copy with zero unmanaged file touches, survives cold-reset bootstrap from `0_MasterDB/`, and `undo --latest` restores cleanly. |
| **Phase 2: Streamlined `mimi.bat` Auto-Flow, Dashboard Upgrade, CLI Progress Wiring & Docs** | Add `src/mimi/ops/auto_flow.py` (`launcher`, `auto-sync`, `auto-start`, `auto-collect-apply`), wire `ProgressBar`/`stage` into sync/pack/verify/apply, upgrade `worker_dashboard.html` (unified badges + prominent Copy Prompt + auto-open for all modes), replace `mimi.bat` menu with 3-action launcher, and refresh `docs/USAGE_GUIDE.md`. | `mimi.bat`, `src/mimi/ops/{auto_flow,dashboard}.py`, `src/mimi/cli.py`, `docs/USAGE_GUIDE.md` | Clicking `mimi.bat` auto-syncs with live single-threaded progress bars, Option `1` asks only Worker Mode and auto-opens HTML with Copy Prompt, Option `2` collects & applies directly to `0_MasterDB/`, and Option `3` cleanly rolls back. |

---

## Verification Plan

### Automated Tests
```powershell
ruff check --no-cache src tests
$env:PYTHONUTF8 = "1"; py -3.12 -m pytest -q
```
1. **Existing Suite (336+ tests):** All existing tests remain green (updating `test_m_skill_01_slice1a.py` from asserting F-01 rejection to asserting native 20-slot ordinary extraction succeeds, while preserving `pilot_verified_modes = []`, `glossary_profile = "v2"`, `SCHEMA_VERSION = "2"`, Slice 1B `verify-pilot`, and raw `mimi collect` draft-only contracts).
2. **New Offline Suite (`tests/test_unified_click_and_apply.py`):**
   - **Zero Unmanaged Inspection & Mimi-Only Delta:** Verify auto-sync/auto-apply never calls `index_priconnere_tl()`, never calls `seed`, never touches files outside `0_MasterDB/`, and queues legacy `SEEDED` rows as pending Mimi delta.
   - **Cold-Reset `0_MasterDB/` Bootstrap:** Apply ordinary + skill translations to `0_MasterDB/`, delete `data/mimi.db` and `data/skill_effects/state.json`, re-run `auto_sync()` -> verify unchanged literals & matching `// mimi:sk` skill rules restore as done (`REVIEWED`/`VERIFIED`), while a modified DB param triggers `STALE` with `prior_en` and unmanaged files outside `0_MasterDB/` are ignored.
   - **Unified Dispatch with Homogeneous Typed Packs:** Dispatch one run containing both an `ordinary` pack and a `skill_effects` pack -> verify `next-pack` strips `compile_meta`, `save-pack` / `check_bundle.py` reject stray `.py`/`.ps1` scripts in `<job_dir>`, reject missing `{2}` / raw `$1` / JP leaks / dummy text / glossary `avoid` violations, and pass valid outputs through `.NET` verification.
   - **Zero-Drift Partial Agent Recovery:** Translate 2/3 items + hold 1 in an Agent pack -> run `auto_collect_apply()` -> assert the 2 valid items apply to `0_MasterDB/`, the dispatch auto-closes cleanly, and the next `auto_start()` + `collect` hits zero `linked target drift`.
   - **Combined Per-Character Export & LIFO Undo:** Verify single-unit ordinary literals + skill regexes land in the same `0_MasterDB/Units/<Unit>.txt` (including a skill-only unit with zero ordinary rows), shared items land in `0_MasterDB/Z_Shared.txt`, `--category Character` works, unresolved v3 manual-review names defer without blocking export, and `mimi undo --latest` cleanly restores disk & DB.
   - **Single-Threaded CLI Progress:** Verify `ProgressBar` and `stage()` emit zero bytes to `stdout` (never breaking `--json`) and degrade cleanly to ASCII on non-UTF-8 streams.

### Manual Verification (Disposable Real-Data Dry-Run)
1. Copy `C:\[Gacha]\PriconneRe-TL` into a Python `tempfile.TemporaryDirectory()` copy and point `MIMI_TL_ROOT` at it.
2. Run `mimi.bat` against real `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`19d7c6d4`):
   - Verify startup auto-sync shows live progress bars and second startup finishes in `< 1s`.
   - Click Option `1` -> pick Worker Mode -> confirm `worker_dashboard.html` opens automatically with Copy Prompt.
   - Complete 1 small batch (covering ordinary + skill packs), click Option `2` -> confirm combined `0_MasterDB/Units/<Unit>.txt` + `Z_Shared.txt` appear with zero touches outside `0_MasterDB/`.
   - Click Option `3` -> confirm clean LIFO rollback.
