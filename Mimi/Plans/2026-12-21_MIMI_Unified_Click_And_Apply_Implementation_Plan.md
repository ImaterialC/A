# Leave-it-to-Mimi — Unified Click-and-Apply Architecture (Deep Implementation Plan)

- **Date:** 2026-12-21
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `769e0fff8c037bff474923d51a99e8777c376ca9`
- **Builds On:** `Mimi/Plans/2026-12-21_MIMI_Unified_Click_And_Apply_Architecture.md`
- **Hard Invariants Preserved:**
  - Python 3.12 stdlib-only runtime (`$0` external LLM API budget, zero third-party deps).
  - `SCHEMA_VERSION = "2"` (`src/mimi/db/schema.sql` untouched — zero SQLite schema bump).
  - `config/default_config.json` defaults unchanged (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
  - `master_cdb_derived.db` strictly read-only; glossary- & profile-independent LIFO `mimi undo` / `mimi undo --recover`; zero `_legacy` literals; zero JP dumps committed.
  - All existing manual CLI commands (`extract`, `index-tl`, `seed`, `split`, `import`, `approve`, `export`, `effective-map`, `dispatch`, `collect`, `skill`) keep backward-compatible defaults for manual/advanced users and existing tests.

---

## Goal Description

Transform `mimi.bat` from a 12-option manual developer ritual into a **zero-ceremony Click-and-Apply launcher**:

1. **Click `mimi.bat`** -> Mimi automatically checks `master_cdb_derived.db` for version/hash changes (with live CLI loading bars), syncs Ordinary + Skill Effects inventories, and computes the exact remaining delta using **Mimi-generated translations only** (never counting pre-existing manual translations in `PriconneRe-TL` outside `0_MasterDB/`).
2. **Choose Target & Worker Mode** -> Mimi packs a lean, anti-fatigue slice of the remaining delta and **automatically opens `worker_dashboard.html`** with a one-click **Copy Prompt** button.
3. **Paste Prompt -> Worker Translates & Self-Audits** -> A strict translation-only fence prevents agents from writing scripts, planning, or wandering off. Built-in self-audit runs automatically inside `worker.py save-pack` / `check_bundle.py` (checking IDs, placeholders, tags, glossary `avoid` rules, JP/dummy/collapse leaks, and `.NET` skill regex verification) so no separate audit turn is wasted.
4. **Collect & Apply to Game** -> One click validates, promotes clean output (with partial recovery so valid items apply immediately while failed/held items remain in the delta), writes directly to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\` (and `0_MasterDB/SkillEffects/`), and records a write-ahead archive backup reversible via one-click **Undo**.

---

## Codebase Audit Findings (Critical Seams Addressed by This Plan)

Inspecting `Leave-it-to-Mimi@769e0ff` uncovered **7 concrete seams** that must be solved cleanly during implementation:

| # | Codebase Seam | Exact Location | Engineering Fix |
| :--- | :--- | :--- | :--- |
| **1** | **XUAT descending load order + first-regex-wins** | `src/mimi/xuat/simulator.py:32-37,126-140` | `0_MasterDB/` loads **LAST** (`'0' < 'C'`). Literals are last-write-wins (so `0_MasterDB/` always wins), **but regexes are first-seen-wins** (`Character/*.txt` loads before `0_MasterDB/SkillEffects/`). New/untranslated skills work immediately; for skills with an existing legacy regex in `Character/*.txt`, Mimi detects and reports exact shadowed rules on apply (and supports optional reversible retirement — see Open Question #1). |
| **2** | **Orphan-pruner scope collision** | `src/mimi/xuat/exporter.py:503-531` | `compute_managed_orphans()` checks all `managed_files` under `0_MasterDB/`. Applying Ordinary would prune `0_MasterDB/SkillEffects/*` (and vice versa). Introduce explicit `scope: "ordinary" \| "skill_effects" \| "all"` across `compute_managed_orphans()` and a shared transactional apply writer. |
| **3** | **v3 manual-review names abort entire export** | `src/mimi/xuat/ownership.py:412-436,511` | Any key group containing one of the ~71 `requires_manual_review` entries raises `ExportConflictError` and blocks ALL unrelated exports. Auto-materialize only clean `reserved_from_llm_workpack=True` & `not requires_manual_review` entries (skipping keys shared with unresolved manual-review siblings), and add `defer_manual_review_names=True` in auto-apply mode so only those specific unresolved keys are deferred with a concise warning while real EN divergence conflicts still hard-fail. |
| **4** | **`export --category Character` filter bug** | `src/mimi/xuat/ownership.py:138-142,440` & `exporter.py:212` | `RoutedItem.category` was overwritten to `"Units"`/`"Shared"`, losing original entry categories (`Character`, `HomeScreen`, `GuildHouse`, `Skills`, `UniqueEquipment`). Add `source_categories: frozenset[str]` on `RoutedItem` and match `cat_filter` against both. |
| **5** | **Slice 1B `content_sha256` pin breakage risk** | `src/mimi/skill/inventory.py:759` & `metadata.py:24` | `pilot_specs.OWNERS` pins `popup["content_sha256"]`. Keep `popup["content_sha256"]` untouched in `inventory.py` (add `skill_desc_jp` field safely) and compute `group_content_sha256` (incorporating `skill_desc_jp` + member `content_sha256` + lookup templates) inside `src/mimi/skill/state.py`. |
| **6** | **Draft-only `ops` lock & `SEEDED` exclusion** | `src/mimi/workpack/importer.py:267-271`, `ops/collector.py:167`, `workpack/splitter.py:416` | Raw `mimi collect` must stay `promote_clean=False` for manual CLI & existing tests (`test_m_ops_01_dispatch_collect.py`), while `auto-collect-apply` passes explicit `promote_clean=True` (unlocking `importer.py` when explicitly opted in). Ordinary delta queries must include `SEEDED` and unpromoted `DRAFT` rows (not just `UNTRANSLATED, STALE, FLAGGED`) so legacy manual `PriconneRe-TL` seeds never masquerade as Mimi-generated work. |
| **7** | **38.8 MB inventory I/O & silent CLI hangs** | `data/skill_effects/skill_inventory.json`, `extractor.py`, `indexer.py`, `dotnet.py` | On the real DB (`19d7c6d4`), `skill_inventory.json` is 38.8 MB (2,471 popups -> **1,345 unique lookup groups**). Auto-sync caches a compact `state.json` (~300 KB) keyed by `derived_db_sha256` (skipping full 38.8 MB debug dump unless `mimi skill inventory` is called) -> startup takes `< 0.5s` when unchanged, and live stdlib CLI progress bars/spinners show real-time progress during sync/compile/apply. |

---

## User Review Required

> [!IMPORTANT]
> **XUAT Load-Order Behavior for Skill Effects (`0_MasterDB/SkillEffects/` vs `Character/*.txt`):**
> Because Kevga XUAT loads files in **descending** path order and evaluates **regex rules first-seen-wins**, `Character/*.txt` loads before `0_MasterDB/SkillEffects/*.txt`.
> - Every **new / untranslated skill** in `0_MasterDB/SkillEffects/` works immediately in-game.
> - Any skill that **already has an older hand-written `r:` regex in `Character/*.txt`** will still be matched by the old `Character/*.txt` rule first unless that legacy regex line is retired/archived.
> - Please confirm your preference in **Open Question #1** below.

> [!NOTE]
> **Smart Default Batch Sizing (Anti-Reward-Hacking):**
> M-OPS-01 forensics (`ImaterialC/A@1f3a79dc`) proved that handing an Agent 23,904 entries at once causes context exhaustion and script-writing sabotage (`auto_loop.py`). Under the unified auto-flow, `mimi.bat` automatically dispatches a focused, high-quality batch from the top of the remaining delta (default: **Agent = 4 packs** [~80–100 ordinary entries or ~30 skill popups], **ZIP = 12 packs** [~320 ordinary / ~100 skill popups], **GitHub = 5 packs**), configurable in `local_config.json` (`ops.auto_batch_packs`) without adding prompts to `mimi.bat`. Once collected and applied, clicking Option `1` immediately advances to the next delta slice.

---

## Open Questions

> [!WARNING]
> Please confirm these **3 design choices** before implementation begins (defaults marked **(Recommended)**):

1. **Legacy `r:` skill regexes in `Character/*.txt` during Skill Effects Apply:**
   - **(Recommended) Option A — Report shadows, keep `Character/*.txt` untouched by default:** Apply cleanly to `0_MasterDB/SkillEffects/`, print how many rules are shadowed by older `Character/*.txt` regexes, and provide an opt-in config flag (`ops.retire_legacy_skill_regexes: true`) once you verify Mimi's skill popups live in-game.
   - **Option B — Auto-retire conflicting legacy `r:` lines immediately:** Archive & remove shadowed `r:` lines from `Character/*.txt` during Skill Effects apply (same write-ahead backup + 1-click Undo as ordinary literals) so Mimi's skill translations immediately override older manual ones in-game.
2. **Scope selection inside `mimi.bat` Option `1` (`Start / Resume Translation`):**
   - **(Recommended) Option A — Pure 2-click (zero filter prompts):** Pick Target (`1. Ordinary` / `2. Skill Effects`) -> pick Worker (`1. Agent` / `2. ZIP` / `3. GitHub`) -> immediately packs next auto-batch and opens HTML. Targeted category/unit runs stay available via CLI (`mimi.bat auto-start --target skill --mode agent --unit 113701`).
   - **Option B — One optional filter line:** After picking Target & Worker, show one `Filter [Enter for auto-batch, or category/unit_id]:` prompt before opening HTML.
3. **Existing `SEEDED` rows if an older `data/mimi.db` is present:**
   - **(Recommended) Yes — treat `SEEDED` / `origin='seed'` rows as unprocessed by Mimi:** Queue them in the Ordinary delta so Mimi translates and owns them cleanly (never treating manual `PriconneRe-TL` imports as completed Mimi work).

---

## End-to-End Architecture

```mermaid
flowchart TD
    BAT["mimi.bat (chcp 65001, PYTHONUTF8=1)"] --> LAUNCH["py -3.12 -m mimi launcher"]
    LAUNCH --> RECOVER{"Pending interrupted\narchive manifest?"}
    RECOVER -- Yes --> REC_PROMPT["Offer 1-click mimi undo --recover"]
    RECOVER -- No --> SYNC["Auto-Sync & Auto-Delta\n(CLI Progress Bars on stderr)"]

    subgraph SYNC_BOX ["Automatic Sync (Zero Prompts, Never Runs seed)"]
        SYNC --> DB_CHK{"master_cdb_derived.db\nor glossary SHA changed?"}
        DB_CHK -- "Yes (no active job)" --> EXT["extract_derived_db()\n(F-01 guard removed)"]
        EXT --> MAT["materialize_v3_reserved_names()\n(clean deterministic names only)"]
        MAT --> IDX["index_priconnere_tl()\n(read-only, incremental)"]
        DB_CHK -- "Unchanged" --> FAST["Load cached counts (<0.5s)"]
        IDX --> SK_SYNC["sync_skill_state()\n(data/skill_effects/state.json)"]
        FAST --> SK_SYNC
    end

    SK_SYNC --> MENU["3-Action Menu + Live Mimi Delta Summary"]
    MENU -- "1. Start / Resume" --> PICK["Pick Target (Ordinary / Skill)\n+ Worker (Agent / ZIP / GitHub)"]
    PICK --> PACK["Auto-Pack Lean Delta Slice\n(job_type: ordinary | skill_effects)"]
    PACK --> HTML["Render & Auto-Open worker_dashboard.html\n(Copy Prompt + Path + Self-Audit Badge)"]

    HTML --> WORK["Worker Session\n(Strict Translation-Only Fence)"]
    WORK --> AUDIT["Built-In Self-Audit\n(worker.py save-pack / check_bundle.py)\nIDs + Placeholders + Tags + Glossary + .NET"]
    AUDIT -- "Up to 5 crisp 1-line errors" --> WORK

    MENU -- "2. Collect & Apply" --> COL["Collect Complete + Partial Valid Outputs\n(Auto-Promote Clean -> REVIEWED / VERIFIED)"]
    COL --> APPLY["Scoped Transactional Apply\n(scope='ordinary' or scope='skill_effects')\nWrite-Ahead Archive Backup -> 0_MasterDB/"]
    APPLY --> GAME["C:\[Gacha]\PriconneRe-TL\...\0_MasterDB/\n(Immediately Live In-Game)"]

    MENU -- "3. Undo Last Apply" --> UNDO["mimi undo --latest\n(Glossary-Independent LIFO Restore)"]
```

---

## Proposed Changes

### Component 1: Zero-Dependency CLI Progress & Loading Bars

#### [NEW] `src/mimi/progress.py`
A compact (~140-line) Python 3.12 stdlib progress module that guarantees zero stdout/JSON corruption and zero hangs:
- **`ProgressReporter` protocol / context helpers:**
  - `ProgressBar(label: str, total: int, unit: str = "items", stream=sys.stderr)`:
    - Renders single-line throttled (`>= 80ms` interval) updates to `stderr` ONLY when `enabled` (`stream.isatty()` and not `--json`):
      `[Syncing MasterDB] [████████████░░░░░░░░] 60% (18/30 tables) 1.4s`
    - Automatically falls back to ASCII `[####------]` if `stream.encoding` cannot encode `█░`.
    - On exit, clears/rewrites a crisp final line: `[Syncing MasterDB] Done (30/30 tables, 2.1s)` or `FAILED (2.1s)`.
  - `Spinner(label: str, stream=sys.stderr)`:
    - Lightweight daemon thread (`0.12s` tick) for opaque blocking steps (DB SHA-256, SQLite commit, PowerShell `.NET` batch verification):
      `[Verifying .NET skill regexes] / working... (1.8s)` -> `[Verifying .NET skill regexes] Done (2.3s)`.
    - Always cleanly stopped and joined (`timeout=0.5s`) in `__exit__` so no background thread can ever leak or hang exit.
  - `NullProgress`: zero-cost no-op default used whenever `progress=None` (all existing CLI `--json` commands, unit tests, and piped invocations).
- **Wiring into heavy pipeline operations (optional `progress` parameter, default `None`):**
  - `src/mimi/extract/extractor.py` (`extract_derived_db`): `ProgressBar("Extracting MasterDB", total=len(active_tables), unit="tables")` + `Spinner("Committing workspace DB")`.
  - `src/mimi/xuat/indexer.py` (`index_priconnere_tl`): `ProgressBar("Indexing PriconneRe-TL", total=len(txt_files), unit="files")`.
  - `src/mimi/skill/inventory.py` (`build_skill_inventory`): `ProgressBar("Scanning skill popups", total=len(owner_entries), unit="popups")`.
  - `src/mimi/workpack/splitter.py` (`split_workpacks`): `ProgressBar("Building workpacks", total=len(planned_batches), unit="packs")`.
  - `src/mimi/skill/dotnet.py` (`run_batch`): `Spinner("Verifying .NET skill regexes")`.
  - `src/mimi/xuat/exporter.py` (`export_translations`, `apply_managed_file_plans`): `Spinner("Scanning legacy duplicates")` + `ProgressBar("Applying 0_MasterDB files", total=len(plans), unit="files")`.

---

### Component 2: Automatic Delta Detection & "Mimi-Generated Only" State

#### [MODIFY] `src/mimi/extract/extractor.py` & `src/mimi/cli.py`
- Remove the interim F-01 extract blocker calls (`assert_no_extended_skill_columns` in `extractor.py:173` and `guard_ordinary_extract_against_extended_skill_db` in `cli.py:498-502`).
  - Keep `detect_extended_skill_columns` in `skill/provenance.py` as an observational helper, and keep `include_skill_action_regex=False` by default on ordinary `split`/`export` so ordinary extraction works natively on Kyouka `>= v1.0.124` 20-slot/7-value derived DBs without touching skill popups.
- Add optional `progress` callback parameter to `extract_derived_db()`.

#### [NEW] `src/mimi/workpack/materialize.py`
- Implement `materialize_v3_reserved_names(store: WorkspaceStore, snapshot_id: int) -> MaterializeResult`:
  - Runs automatically after `extract_derived_db()` when profile is `v3-safe-external-1` (and exposed as manual CLI `mimi materialize-names` if ever needed).
  - Scans `ACTIVE` entries in `entries` with `context_json.glossary_v3_name`.
  - Groups by `key_collapsed_sha` first to check for shared-key manual-review siblings (`requires_manual_review=True`).
  - Materializes ONLY entries where:
    - `reserved_from_llm_workpack == True` and `requires_manual_review == False` and `candidate_en` is non-empty,
    - No sibling in the same `key_collapsed_sha` group has an unresolved `requires_manual_review == True` (so materialization never triggers `v3_manual_review_name_conflict` during export!),
    - Existing translation is NOT protected (`APPROVED` or `origin == 'human'`) and NOT already an up-to-date Mimi worker translation (`origin` starting with `worker_` with matching `source_sha256`).
  - Writes via `store.upsert_translation(..., status="REVIEWED", origin="glossary_v3_deterministic", origin_ref=f"snapshot:{snapshot_id}")`.
  - Returns exact counts: `materialized`, `already_current`, `skipped_protected`, `deferred_manual_review_keys` (the ~71 names surfaced concisely without blocking unrelated exports).

#### [MODIFY] `src/mimi/db/store.py` & `src/mimi/workpack/splitter.py`
- Add `compute_ordinary_mimi_delta(conn, *, is_v3: bool, active_snapshot_id: int | None) -> OrdinaryDeltaSummary`:
  - Defines **"Done by Mimi"** strictly as an `ACTIVE` ordinary entry (`export_mode != 'skill_action_regex'`) whose `translations` row satisfies:
    - `t.status IN ('REVIEWED', 'APPROVED')`
    - `t.origin NOT IN ('seed', '')`
    - `t.source_sha256 == e.source_sha256`
  - Every other `ACTIVE` non-reserved ordinary entry (`UNTRANSLATED`, `STALE`, `FLAGGED`, `SEEDED`, `DRAFT`, or drifted `t.source_sha256 != e.source_sha256`) counts as **Pending Mimi Delta** (broken down by category + flagged count + soft-warning draft count + deferred manual-review count).
- In `splitter.py`: support `statuses=["UNTRANSLATED", "STALE", "FLAGGED", "SEEDED", "DRAFT"]` when called from auto-flow while excluding any row that already satisfies "Done by Mimi" or is `APPROVED`/`human`-protected. Manual `mimi split` defaults stay 100% unchanged.

#### [NEW] `src/mimi/skill/state.py`
- Durable private Mimi-generated skill-effects store at `data/skill_effects/state.json` (gitignored, zero SQLite schema bump, atomic write via `write_json_atomic`).
- **Schema (`schema_version = 1`):**
  ```json
  {
    "schema_version": 1,
    "last_synced_db_sha256": "<64-hex>",
    "truth_version": "10071810",
    "derived_db_path": "...",
    "synced_at_utc": "2026-12-21T03:45:00Z",
    "summary": {
      "playable_units": 378,
      "ready_popups": 2452,
      "unique_groups": 1345,
      "done_by_mimi": 0,
      "pending": 1345,
      "stale": 0,
      "held": 0
    },
    "groups": {
      "<group_id>": {
        "group_id": "sk_<12-hex>",
        "initial_lookup_template": "...",
        "initial_lookup_sha256": "...",
        "retry_lookup_template": "...",
        "retry_lookup_sha256": "...",
        "retry_excluded": false,
        "group_content_sha256": "<64-hex>",
        "owner_units": [113701],
        "unit_stems": {"113701": "Akari_Angel"},
        "skill_ids": [1137002],
        "popup_ids": ["u113701:main_skill_1:s1137002:default"],
        "status": "PENDING | VERIFIED | STALE | HELD",
        "en_text": "",
        "prior_en": "",
        "compiled_rules": [],
        "origin": "",
        "truth_version": "10071810",
        "derived_db_sha256": "<64-hex>",
        "hold_reason": "",
        "updated_at": ""
      }
    }
  }
  ```
- **Canonical Skill Grouping & Delta Sync (`sync_skill_state()`):**
  - Groups all `READY_FOR_1B` popups by canonical lookup equivalence using `collisions.index(inv.popups)` (merging any popups sharing either `initial` or `retry` lookup templates -> reduces 2,452 popups to 1,345 canonical groups on current MasterDB).
  - Computes `group_content_sha256` from sorted member `(popup_id, content_sha256, skill_desc_jp, initial_lookup_sha256, retry_lookup_sha256)` — automatically invalidating any skill touched by a balance patch, description tweak, cast-time change, or action-param revamp.
  - Delta transition rules:
    - Existing group with `status == "VERIFIED"` and `origin != ""` and matching `group_content_sha256` -> **kept as `VERIFIED` (skipped from delta)**.
    - Existing `VERIFIED` group whose `group_content_sha256` changed -> transitions to **`STALE`** (preserving old `en_text` in `prior_en` as an update hint for the worker, clearing `compiled_rules`, and automatically queuing in delta).
    - New group -> inserted as **`PENDING`**.
    - Removed group (deleted from MasterDB) -> marked `removed = True` (excluded from export so orphan files clean up cleanly).
  - Existing hand-written rules in `PriconneRe-TL/Character/*.txt` are **completely ignored** for completion status.
  - In `src/mimi/skill/inventory.py`, add `"skill_desc_jp": str(sd.get("description") or "")` to `popup_rec` WITHOUT altering `popup_rec["content_sha256"]` (preserving 100% of Slice 1A/1B `pilot_specs.py` pins).

---

### Component 3: Flat Skill Effects Compiler & Anti-Wandering Worker Pipeline

#### [MODIFY] `src/mimi/skill/compiler.py`
Add flat AI-output compiler alongside existing Slice 1B `render()` (keeping all Slice 1B functions untouched for `verify-pilot` tests):
- `build_skill_prompt_text(popup) -> tuple[str, list[str]]`:
  - Renders `jp_popup` by replacing each capture span in `initial_lookup_template` with numbered `{1}`, `{2}`, ..., `{K}` (respecting backrefs so identical occurrence tokens share the same number) and returns `(jp_popup, ["{1}", ..., f"{{{K}}}"])`.
- `compile_skill_en_to_rules(group_runtime, en_text: str) -> CompiledSkillResult`:
  - Strict validation:
    1. Non-empty string, no outer whitespace, no raw JP kana/kanji (`JP_CHAR`), no dummy/collapse text, no `TL Note:` or `XU003` leaks, valid rich-tag nesting.
    2. Forbids raw `.NET` replacement syntax (`$1`, `${1}`) in worker output — worker writes `{1}`, `{2}` only.
    3. Placeholder completeness: extracts all `\{\d+\}` from `en_text`; rejects any unknown/out-of-range index (`0` or `> K`) and rejects any missing required capture (`{1}..{K}` must all appear at least once).
  - Deterministic `.NET` replacement conversion:
    - Escape literal `$` -> `$$`, then replace `{n}` -> `${n}` for `1 <= n <= K`.
  - Emits standard `r:"^...$"=` line(s) via existing `serialize(layout.pattern(), replacement)`:
    - Emits `initial` form rule.
    - If `retry_lookup_template` is non-empty and differs from `initial_lookup_template`, emits `retry` form rule as well (exact same English replacement).
  - Builds synthetic positive & negative test cases (`build_skill_verification_cases()`) using 2 distinct numeric sample sets + miss probes (`+ "\r\n"`, `+ "X"`, truncated) for Python `re` + `.NET` `dotnet.run_batch()` verification.

#### [NEW] `src/mimi/skill/workflow.py`
Lean projection, batching, collection, and file rendering for Skill Effects (reusing `ops/` transport & dashboard):
- **Ultra-Lean Flat Skill Item Projection (~350–500 bytes/skill, ~35× smaller than raw inventory):**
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
  - **Zero-noise stripping rules:**
    - Omit `cast_time` if `<= 0` or disputed across shared owners (add `"omitted_disputed": ["cast_time"]` when shared & disputed).
    - Omit `placeholders` if `K == 0`.
    - Omit `shared_units` for single-unit skills; for shared skills, list up to 6 owner names + `"+N more"`.
    - In `actions`, include only non-zero reviewed metadata (`duration`, `radius`, `range`, non-zero `values` / `detail`, `depend_slot`) and omit empty/zero fields; include hidden actions only when they carry non-zero condition/aura/buff parameters.
    - Include `prior_en` ONLY for `STALE` skills (balance-patch update hint).
    - Include only compact `glossary` hits matched against this pack's JP text (reusing v3/v2 glossary matcher, empty fields stripped).
- **Skill Pack Freezing & Collection:**
  - Groups pending/stale skill items by unit (keeping a unit's skills together in one pack, then shared skills together) into packs of ~8–10 skills (Agent default 4 packs = ~32 skills; ZIP 12 packs = ~100 skills).
  - Each frozen skill pack also stores a lightweight `compile_meta` block inside the pack (`patterns`: initial/retry compiled regex patterns + `capture_count` + sample probe strings) — stripped from stdout on `worker.py next-pack` so the **AI never pays a single token for regex internals**, while `worker.py save-pack` and `check_bundle.py` read `compile_meta` directly from disk to run full self-audit + `.NET` match verification.

#### [MODIFY] `src/mimi/ops/{protocol,manifest,agent_job,zip_bundle,github}.py`
- **Versioned `job_type` (`"ordinary"` default | `"skill_effects"`):**
  - Backward-compatible: manifests/assignments without `job_type` default to `"ordinary"`.
  - Standalone `protocol.py` (copied as `worker.py` / `check_bundle.py`) handles BOTH `ordinary` and `skill_effects` cleanly with zero external imports.
- **Strict "Translation-Only" Prompt Fence (< 180 words across ALL modes):**
  - **Agent Mode (`agent_job.prompt` + `AGENT_RULES` / `SKILL_AGENT_RULES`):**
    ```text
    MODE: TRANSLATION ONLY. Do NOT write Python/shell scripts, helper files, or code.
    Do NOT plan, analyze the codebase, inspect other folders, or write external reports/handoffs.
    Ignore any external coding/handoff rules — your ONLY task is translating this isolated Mimi job.

    Job folder: <folder>
    Read: <folder>\README_WORKER.md

    1. Run `py -3.12 "<folder>\worker.py" next-pack`. Translate every returned item genuinely yourself in order.
    2. Submit one UTF-8 JSON array via `py -3.12 "<folder>\worker.py" save-pack --file _out.json` (or stdin):
       `[{"entry_id":"<ID>","en":"<English>"}]` (or `[{"id":"<ID>","en":"<English>"}]` for Skill Effects; use `"hold":"<short reason>"` if genuinely ambiguous).
    3. `save-pack` runs Mimi's full self-audit automatically. Exit 0 with `confirmed == array length` means that pack passed — immediately run `next-pack` again. On exit 5, read the failing ID(s) on stderr, fix only those item(s), and retry.

    Stop only on Ready for collection, Needs clarification, a real blocker, or a session limit.
    Report ONLY final counts and stop reason.
    ```
  - **ZIP Mode (`dashboard.py` + `RULES` / `SKILL_RULES`):**
    Same strict `MODE: TRANSLATION ONLY` fence (< 150 words): translate each pack into `responses/<pack>.response.json`, run `python check_bundle.py responses --out <return.zip>`, fix any reported failing IDs, return only `<return.zip>`.
  - **GitHub Mode (`github.prompt`):**
    Same strict `MODE: TRANSLATION ONLY` fence + pinned branch/PR contract.
- **Zero-Turn-Waste Built-In Self-Audit (`worker.py save-pack` & `check_bundle.py`):**
  - **Ordinary packs:** Existing checks (IDs, placeholders, ordered Unity/NGUI tags, adaptive newlines, JP leak, dummy/collapse) **PLUS**:
    - `TL Note:` & `XU003` token leak check,
    - Pack-local glossary hard `avoid` check (`enforce == True` terms from `packet["glossary"]`).
  - **Skill Effects packs:**
    - Exact `id` match, `{1}..{K}` dynamic placeholder completeness (no missing/extra, no raw `$1`/`${1}`), zero JP leaks, zero dummy/collapse, zero `TL Note:`/`XU003`, balanced Unity/NGUI tags, NO 3-line/65-char dialogue cap.
    - Builds `r:"^...$"=` replacement (`$` -> `$$`, `{n}` -> `${n}`), validates single-line XUAT encoding + Python `re` sample match + (when `pwsh`/`powershell` is on PATH) runs `.NET` batch verification right inside `save-pack` / `check_bundle.py`.
    - On any defect: prints up to 5 actionable 1-line errors naming exact `item[idx] (id): <reason>` and exits `5` without writing broken checkpoints.

#### [MODIFY] `src/mimi/ops/collector.py` & `src/mimi/workpack/importer.py`
- **Auto-Promote Clean Output + Partial Recovery:**
  - In `importer.py`: permit `promote_clean=True` with `ops_receipts` ONLY when `allow_ops_promote=True` (explicitly passed by `auto-collect-apply` / `mimi collect --promote-clean`), while keeping default `promote_clean=False` for manual `mimi collect` (preserving `test_m_ops_01_dispatch_collect.py`).
  - **Partial-pack Agent Recovery:** In `agent_job.observe()` / `collector.py`, add `include_partial: bool = False` (used by `auto-collect-apply`):
    - Complete packs commit with full `ops_receipt` as before.
    - Partially completed Agent packs commit all valid translated entries immediately (leaving the pack `IMPORTED` and only held/untranslated/flagged items in the delta) so zero valid worker output is ever stranded.
  - **Skill Effects Collection (`collect_skill_dispatch()`):**
    - Observes Agent checkpoints, ZIP returns, or GitHub PR responses for `job_type == "skill_effects"`.
    - Compiles every returned item via `compile_skill_en_to_rules()`, runs authoritative local Windows `.NET` `run_batch()` verification across all compiled rules, and runs global non-numeric skeleton overlap check (`collisions.shortlist` + `collisions.probes`) against both the new batch and existing `VERIFIED` entries in `data/skill_effects/state.json`.
    - Partial recovery: every valid, `.NET`-verified, non-colliding skill group is immediately committed to `data/skill_effects/state.json` as `VERIFIED` (`origin = "worker_<mode>"`); any failing/colliding/held skill stays `PENDING`/`HELD` with its exact error recorded.

---

### Component 4: Scoped Direct Apply (`0_MasterDB/` + `0_MasterDB/SkillEffects/`) & Safe Undo

#### [MODIFY] `src/mimi/xuat/ownership.py` & `src/mimi/xuat/exporter.py`
1. **Define Managed Scope Constants (`ownership.py`):**
   - `SKILL_EFFECTS_SUBDIR = f"{MANAGED_ROOT}/SkillEffects"`
   - `SKILL_EFFECTS_SHARED_REL_PATH = f"{SKILL_EFFECTS_SUBDIR}/Shared.txt"`
   - `is_skill_effects_path(rel_path: str) -> bool`
2. **Fix `--category Character` Filtering (`ownership.py` + `exporter.py`):**
   - Add `source_categories: frozenset[str] = frozenset()` to `RoutedItem`, populated with `{str(r["category"]) for r in eligible}`.
   - Match `cat_filter` against `category` OR `item.source_categories`.
3. **Non-Blocking Manual-Review Names in Auto-Apply (`ownership.py`):**
   - Add `defer_manual_review_names: bool = False` (default `False` so strict manual `mimi export` & RT-07 tests stay 100% unchanged).
   - When `defer_manual_review_names=True`, if a literal group triggers `v3_manual_review_name_conflict`, defer only that specific key group with a concise `plan.warnings` summary entry instead of raising `ExportConflictError` (genuine EN divergence & protected-human conflicts ALWAYS still hard-fail).
4. **Scoped Orphan Pruning (`exporter.py`):**
   - Add `scope: str = "ordinary"` (`"ordinary" | "skill_effects" | "all"`) to `compute_managed_orphans()`:
     - `"ordinary"`: inspects only `rel.startswith("0_MasterDB/") and not is_skill_effects_path(rel)`.
     - `"skill_effects"`: inspects only `is_skill_effects_path(rel)`.
     - `"all"`: inspects all `0_MasterDB/`.
5. **Shared Transactional Apply Engine (`apply_managed_file_plans()` in `exporter.py`):**
   - Extract lines 673–960 of `export_translations()` into a reusable `apply_managed_file_plans(store, plans, *, scope, tl_root, tl_text_dir, archive_dir, all_active_target_files, min_status, force_overwrite_manual, retire_duplicates, progress)` function.
   - **Ordinary Apply** calls `apply_managed_file_plans(..., scope="ordinary", retire_duplicates="all")` (retiring superseded legacy literal lines with write-ahead archive backup, never touching `SkillEffects/` or legacy `r:`/`sr:` lines).
   - **Skill Effects Apply** (`build_skill_export_plans()` in `skill/workflow.py`) compiles all `VERIFIED` non-removed groups from `data/skill_effects/state.json` into:
     - Single-unit groups -> `0_MasterDB/SkillEffects/<CleanUnitStem>Skill_<uid>.txt` (stripping trailing `_{uid}` from `file_stem` if already present so `Akari_Angel_113701` becomes `Akari_AngelSkill_113701.txt`),
     - Multi-unit shared groups -> `0_MasterDB/SkillEffects/Shared.txt`,
     - Calls `apply_managed_file_plans(..., scope="skill_effects", retire_duplicates="none")` (plus regex-shadow diagnostic against unmanaged `Character/*.txt` regexes; optional reversible retirement if user chooses Option B in Open Question #1).
   - **Result:** BOTH Ordinary Apply and Skill Effects Apply write through the exact same atomic write-ahead `data/archive/<run_id>/manifest.json` + `archive_runs` + `managed_files` ledger, so **`mimi undo --latest` and `mimi undo --recover` work identically for both with zero schema bump and 100% glossary independence**.

---

### Component 5: Streamlined `mimi.bat` Auto-Flow & Upgraded HTML Dashboard

#### [NEW] `src/mimi/ops/auto_flow.py`
Clean orchestration module powering `mimi.bat` and CLI shortcuts (`mimi launcher`, `mimi auto-sync`, `mimi auto-start`, `mimi auto-collect-apply`):
- **`auto_sync(cfg, *, progress)`:**
  - Checks interrupted apply manifests first (`scan_pending_apply_manifests`).
  - Hashes `cfg.derived_db_path` (fast, <100 ms) and compares against `snapshots.db_sha256` (+ `glossary.sha256` under v3).
  - If an active dispatch exists and DB changed -> warns clearly without mutating `mimi.db` (protects in-flight worker bindings).
  - Otherwise, if DB/glossary changed or `mimi.db` missing -> runs `extract_derived_db()` + `materialize_v3_reserved_names()` (v3) + read-only `index_priconnere_tl()` (NEVER `seed`), all with live CLI progress bars.
  - Runs `sync_skill_state()` (fast <50 ms cache load when `derived_db_sha256` unchanged; live progress bar when DB updated).
  - Returns `AutoSyncSummary`.
- **`auto_start(cfg, *, target, mode, category=None, unit_ids=None, max_packs=None, open_browser=True, progress=None)`:**
  - Zero confirmation ceremony, zero `pilot_verified_modes` gate prompt.
  - Selects next smart batch from remaining Mimi delta (`ordinary` or `skill_effects`), freezes, publishes, renders `worker_dashboard.html`, **opens `worker_dashboard.html` automatically** in the default browser for ALL 3 worker modes, and (for single-worker Agent mode) copies the prompt to the Windows clipboard as well.
- **`auto_collect_apply(cfg, *, progress=None)`:**
  - Collects complete + partial valid outputs with `promote_clean=True` and live progress bars (including `.NET` verification spinner for Skill Effects).
  - Immediately applies all verified Mimi translations to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\` using `apply_managed_file_plans()` with write-ahead archive backup.
  - Auto-closes the dispatch if all assigned items are resolved (or prompts `[Y/n]` to close partial dispatch so unfinished items return to the delta queue immediately).
- **`run_launcher(cfg)`:**
  - Runs `auto_sync()` once on startup, displays the compact status banner + 3-action menu (`1. Start / Resume Translation`, `2. Collect & Apply to Game`, `3. Undo Last Apply`, `0. Exit`), and loops cleanly until Exit.

#### [MODIFY] `src/mimi/ops/dashboard.py`
- Support both `job_type == "ordinary"` and `job_type == "skill_effects"`.
- Upgrade card layout (preserving strict `Content-Security-Policy`, `no-referrer`, zero `localStorage`/`sessionStorage`, and HTML escaping):
  - Display clear **Job Type badge** (`Ordinary Text` / `Skill Effects`) and **Built-In Self-Audit** indicator.
  - Place a prominent primary **Copy Prompt** button at the top of each worker card (for Agent, ZIP, and GitHub alike), alongside Copy Job Folder / Copy ZIP Path.
  - Show clear next-step footer: *"When the worker finishes, click Option 2 (Collect & Apply to Game) in `mimi.bat`."*

#### [MODIFY] `mimi.bat`
- Keep CLI passthrough (`if not "%~1"=="" goto run_cli`) untouched so `mimi.bat <any manual command>` still works for power users.
- Replace the 12-option manual menu with:
  ```bat
  @echo off
  setlocal
  chcp 65001 >nul 2>&1
  set "PYTHONUTF8=1"
  set "PYTHONPATH=%~dp0src;%PYTHONPATH%"

  if not "%~1"=="" (
      py -3.12 -m mimi %*
      exit /b %ERRORLEVEL%
  )

  py -3.12 -m mimi launcher
  exit /b %ERRORLEVEL%
  ```
- Update `docs/USAGE_GUIDE.md` with the streamlined 3-step `mimi.bat` workflow and advanced CLI reference.

---

## Phased Delivery Plan

| Phase | Scope | Key Files | Done Signal |
| :--- | :--- | :--- | :--- |
| **Phase 1: Core Auto-Delta, Skill Workflow, Built-In Audit & Scoped Apply** | Stdlib `progress.py`; remove F-01 guard; fix `ownership.py`/`exporter.py` `Character` filter, `defer_manual_review_names`, `scope` orphan seam & shared `apply_managed_file_plans()`; add `materialize.py`; add `skill/{state,workflow}.py` + `compiler.py` flat compiler; extend `ops/{protocol,manifest,agent_job,zip_bundle,github,collector,dashboard}.py` with `job_type="skill_effects"`, strict translation-only prompt fence, built-in self-audit, and partial-recovery `promote_clean`. | `src/mimi/progress.py`, `src/mimi/extract/extractor.py`, `src/mimi/cli.py`, `src/mimi/db/store.py`, `src/mimi/workpack/{materialize,splitter,importer}.py`, `src/mimi/xuat/{ownership,exporter}.py`, `src/mimi/skill/{inventory,compiler,state,workflow}.py`, `src/mimi/ops/{protocol,manifest,agent_job,zip_bundle,github,collector,dashboard}.py` | Real MasterDB (`19d7c6d4`) auto-extracts & computes Mimi-only delta (ordinary + skill effects), ignores manual `PriconneRe-TL`, runs self-auditing Agent/ZIP jobs (incl. `.NET`), applies cleanly to a disposable `PriconneRe-TL` copy without cross-scope orphan deletion, and `undo --latest` restores cleanly. |
| **Phase 2: Streamlined `mimi.bat` Auto-Flow, CLI Progress Integration & Docs** | Add `src/mimi/ops/auto_flow.py` (`launcher`, `auto-sync`, `auto-start`, `auto-collect-apply`), wire progress bars into heavy sync/compile/apply loops, streamline `mimi.bat` to 3-action auto-launcher, polish `worker_dashboard.html`, and refresh `docs/USAGE_GUIDE.md`. | `mimi.bat`, `src/mimi/ops/{auto_flow,dashboard}.py`, `src/mimi/cli.py`, `src/mimi/xuat/indexer.py`, `docs/USAGE_GUIDE.md` | Clicking `mimi.bat` auto-syncs with live progress bars, displays Mimi-only deltas, opens HTML with Copy Prompt on Option `1`, collects & applies directly on Option `2`, and cleanly rolls back on Option `3`. |

---

## Verification Plan

### Automated Tests
1. **Lint & Full Existing Regression Suite:**
   ```powershell
   ruff check --no-cache src tests
   $env:PYTHONUTF8 = "1"; py -3.12 -m pytest -q
   ```
   - Verify all 336+ existing tests pass (with `test_m_skill_01_slice1a.py` updated from asserting F-01 rejection to asserting native 20-slot ordinary extraction succeeds, while `pilot_verified_modes = []`, `glossary_profile = "v2"`, `SCHEMA_VERSION = "2"`, and manual `mimi collect` draft-only tests remain 100% intact).
2. **New Offline Unit & Integration Tests (`tests/test_unified_click_and_apply.py`):**
   - **Auto-Delta & Mimi-Only Tracking:** Verify `SEEDED` / `origin='seed'` rows and unmanaged `PriconneRe-TL` files are NEVER counted as done by Mimi; verify DB hash change triggers delta (`NEW` + `STALE` for both Ordinary and Skill Effects) while unchanged Mimi translations are skipped.
   - **v3 Materialize & Non-Blocking Manual Review:** Verify clean `reserved_from_llm_workpack=True` names auto-materialize as `REVIEWED` (`origin="glossary_v3_deterministic"`), while `requires_manual_review` keys do not block exporting unrelated entries.
   - **Scoped Orphan Pruning & Shared Undo:** Apply Ordinary -> apply Skill Effects -> apply Ordinary again -> assert neither scope deletes the other's files under `0_MasterDB/`, and LIFO `undo --latest` cleanly reverses each run independently.
   - **Category Filter Regression:** Verify `export --stage --category Character` includes `0_MasterDB/Units/*.txt` and `Z_Shared.txt` items sourced from `Character` entries.
   - **Flat Skill Effects Round-Trip + Built-In Self-Audit:** Dispatch Agent & ZIP skill jobs -> verify `next-pack` strips `compile_meta` and empty/zero fields -> verify `save-pack` / `check_bundle.py` reject missing `{2}`, raw `$1`, JP leaks, dummy text, and glossary `avoid` violations with crisp `id`-tagged errors -> verify valid flat output compiles to standard `r:"^...$"=` rules, passes `.NET` verification, commits partial recoveries cleanly, and writes `<Unit>Skill_<uid>.txt` + `Shared.txt`.
   - **CLI Progress Safety:** Verify `ProgressBar` / `Spinner` emit zero bytes to `stdout` (never corrupting `--json` output), handle non-UTF-8 `cp1252` streams with ASCII fallback, and join daemon threads cleanly on both normal exit and exceptions.

### Manual Verification (Disposable Real-Data Dry-Run)
1. Copy `C:\[Gacha]\PriconneRe-TL` into a temporary disposable directory (via Python `tempfile.TemporaryDirectory()`), leaving the real game folder untouched during testing.
2. Point `MIMI_TL_ROOT` at the disposable copy and run `mimi.bat` against the real `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`19d7c6d4`):
   - Confirm startup auto-sync displays live progress bars (no apparent freeze) and second startup completes in `< 1s`.
   - Confirm Option `1` opens `worker_dashboard.html` with Copy Prompt for both Ordinary (Agent & ZIP) and Skill Effects (Agent & ZIP).
   - Complete 1 small Ordinary batch and 1 small Skill Effects batch (e.g. Akari `113701`), click Option `2` (`Collect & Apply`), verify generated files under `0_MasterDB/` and `0_MasterDB/SkillEffects/`, and click Option `3` (`Undo Last Apply`) to confirm clean byte-for-byte restoration.
