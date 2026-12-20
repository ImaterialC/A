# Leave-it-to-Mimi — Unified Click-and-Apply Architecture Plan (Ordinary + Skill Effects)

- **Date:** 2026-12-21
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `769e0fff8c037bff474923d51a99e8777c376ca9`
- **Superseded & Removed Plans:**
  - `Mimi/Plans/2026-12-21_M-SKILL-01_Slice2_Workflow.md` (deleted `5fcc0ed8`)
  - `Mimi/Plans/2026-12-20_M-OPS-02_Full_Autonomous_Pipeline_And_PriconneReTL_Release_Plan.md` (deleted `474a85e4`)
- **Core Hard Invariants Preserved:** Python 3.12 stdlib-only, `$0` LLM API budget, `SCHEMA_VERSION = "2"` (no SQLite schema bump), `config/default_config.json` defaults unchanged (`v2`, `pilot_verified_modes = []`), read-only MasterDB, glossary-independent LIFO `mimi undo`, zero `_legacy` literals, zero JP dumps committed.

---

## 1. Target Operator Experience (`mimi.bat` Only)

All manual multi-step CLI rituals (`extract`, `index-tl`, `materialize-names`, `split`, `approve`, `export --stage`, `effective-map`, `export --apply`) stay available via `py -3.12 -m mimi <cmd>` for manual/advanced use, **not** as manual chores inside `mimi.bat`.

Opening `mimi.bat` executes one streamlined loop:

1. **Auto-Sync & Auto-Delta (Automatic on Startup):**
   - Mimi reads `master_cdb_derived.db` (read-only) and compares its SHA-256 / `truth_version` against Mimi's last synced state.
   - If the DB is new or updated, Mimi automatically syncs ordinary entries (`extract` + v3 `materialize-names` + read-only `index-tl`, **never `seed`**) and refreshes the skill-effect inventory.
   - Mimi computes the exact remaining work using **Mimi-generated state only** (existing manual translations in `PriconneRe-TL` outside `0_MasterDB/` are **never** treated as completed work).
2. **Select Work & Worker Mode -> Auto-Open HTML Dashboard:**
   - User picks target (**Ordinary Text** or **Skill Effects**, optional category/unit filter or Enter for all remaining delta) and worker mode (**ZIP Web AI** / **Agent** / **GitHub**).
   - Mimi builds the lean workpacks and **automatically opens `worker_dashboard.html`** with a one-click **Copy Prompt** button (and ZIP path or isolated job folder path).
3. **Paste Prompt -> Worker Translates & Self-Audits:**
   - The worker translates only—no coding, no helper scripts, no planning, no extra files.
   - Built-in self-audit runs automatically when the worker saves/bundles (`worker.py save-pack` for Agent, `check_bundle.py` for ZIP): checks JSON, IDs, dynamic placeholders, zero JP leaks, zero dummy/collapse text, and (for Skill Effects) compiles standard `r:"^...$"=` rules and runs `.NET` match verification.
4. **Collect & Apply Directly to Game (`C:\[Gacha]\PriconneRe-TL`):**
   - User clicks **Collect & Apply** in `mimi.bat`.
   - Mimi validates & commits all completed/valid translations (partial recovery: valid items are saved and applied immediately; only failed/missing items remain pending in the delta), marks them permanently as **Mimi-generated**, compiles ordinary files + `0_MasterDB/SkillEffects/<Unit>Skill_<id>.txt` + `Shared.txt`, writes directly to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\` with write-ahead archive backup (retiring superseded legacy literal lines safely), and provides one-click **Undo**.

---

## 2. Automatic Delta Detection & "Mimi-Generated Only" State

### A. Ordinary Text (`data/mimi.db`, `SCHEMA_VERSION = "2"` unchanged)
- **Remove interim F-01 extract guard:** `src/mimi/cli.py` and `src/mimi/extract/extractor.py` currently block ordinary `extract` on the 20-slot DB (`EXTENDED_SKILL_DB_EXTRACT_GUARD`), even though `extractor.py` and `relations.py` already read explicit columns safely. Remove that blocker so ordinary extraction works natively on Kyouka `>= v1.0.124` derived DBs.
- **Automatic DB Delta:** `snapshots.db_sha256` already detects MasterDB updates. Re-running `extract_derived_db()` automatically inserts new rows as `UNTRANSLATED`, marks changed JP rows as `STALE`, and keeps unchanged Mimi translations intact.
- **Ignore Manual `PriconneRe-TL` Translations:** Never auto-run `seed`. Consider an `ACTIVE` ordinary entry **already done by Mimi** ONLY when:
  - `translations.status IN ('REVIEWED', 'APPROVED')`,
  - `translations.origin NOT IN ('seed', '')`, and
  - `translations.source_sha256 == entries.source_sha256`.
  Everything else (`UNTRANSLATED`, `STALE`, `FLAGGED`, `SEEDED`, `DRAFT`) is automatically included in the delta queue.
- **v3 Deterministic Names:** Auto-materialize the ~1,112 `reserved_from_llm_workpack=True` canonical names (`origin = "glossary_v3_deterministic"`, `status = "REVIEWED"`) during auto-sync. Do **not** let the ~71 `requires_manual_review` names block exporting unrelated entries—export all clean rows and surface only pending manual-review names in a concise list.

### B. Skill Effects (`data/skill_effects/state.json`, private & gitignored)
- **Durable Mimi-Generated Store (No Schema Bump):** Maintain `data/skill_effects/state.json` storing accepted Mimi skill-effect translations keyed by canonical `lookup_key` (normalized initial/retry template) alongside:
  - `content_sha256` (includes `skill_data.description`, `skill_cast_time`, `skill_area_width`, and all action params so balance patches/revamps trigger delta automatically),
  - `en_text` (plain formatted English using `{1}`, `{2}`, ... for dynamic captures only),
  - `compiled_rules` (standard `r:"^...$"=` lines verified by `.NET`),
  - `owner_units` (determines `<Unit>Skill_<id>.txt` vs `Shared.txt`),
  - `origin` (`worker_agent` / `worker_zip` / `worker_github`) and `truth_version` / `derived_db_sha256`.
- **Automatic Skill Delta:** On startup or dispatch, compare current `build_skill_inventory()` against `data/skill_effects/state.json`:
  - Existing key with matching `content_sha256` and verified Mimi translation -> **skip automatically**.
  - New skill/unit or changed `content_sha256` / `lookup_key` -> **automatically queued in delta**.
  - Existing hand-written rules in `PriconneRe-TL/Character/*.txt` are **ignored** for completion status (Mimi generates its own clean `0_MasterDB/SkillEffects/`).

---

## 3. Anti-Token-Waste & Anti-Wandering Worker Design

Based directly on the real M-OPS-01 Agent failure forensics (`ImaterialC/A@1f3a79dc`), workers waste tokens or start writing code when given bloated payloads, complex nested JSON schemas, or vague prompts.

### A. Strict "Translation-Only" Prompt Fence (All Modes, Under ~200 Words)
- Explicitly forbid non-translation behavior in `PROMPT.txt` / `README_WORKER.md` / HTML copyable prompt:
  - **Agent mode:** *"TRANSLATION ONLY. Do NOT write Python/shell scripts, helper files, or code. Do NOT plan, inspect other folders, or run extra tools. Only run `worker.py next-pack`, translate genuinely in your head, and submit via `worker.py save-pack --file <tmp.json>` (or stdin)."*
  - **ZIP mode:** *"TRANSLATION ONLY. Translate each assigned pack into `responses/<pack>.response.json`, run `check_bundle.py`, fix any reported item, and return the output ZIP."*
  - Fence off external handoff/report rules (`Report only final counts and stop reason`).

### B. Flat, Minimal JSON Schema (Zero Nested Overengineering)
- **Ordinary packs:** Keep existing lean `[{"entry_id": "...", "en": "..."}]` (empty `placeholders`/`tags`/`avoid` stripped on stdout).
- **Skill Effects packs:** Drop nested `groups`/`fragments`/`clause_id` and drop fake tokens for static numbers. Use a **flat 1-object-per-skill** format:
  - **Input item (lean, empty/zero noise stripped):**
    - `id` (short opaque key), `unit`, `skill_name_jp`, `skill_desc_jp`, `cast_time` (only if > 0 & agreed across shared owners; omitted if disputed),
    - `jp_popup` (assembled JP with dynamic slots pre-numbered `{1}`, `{2}`, ...),
    - `placeholders` (`["{1}", "{2}"]` — ONLY dynamic `{0}` captures, omitted if none),
    - `actions` (compact list of visible + relevant hidden DB rows: `slot`, `type`, `jp`, and non-zero `duration`/`radius`/`range`/`values` so the AI has exact DB facts),
    - `shared_units` (only when shared across >1 unit, noting omitted disputed metadata).
  - **Output item (flat):**
    - `{"id": "<id>", "en": "Cast time: 1.05s.\n►Deal {1} physical damage...\n\nIf ...:\n►..."}` (or `{"id": "<id>", "hold": "<short reason>"}`).
  - **Mimi's Compiler (`src/mimi/skill/compiler.py`):** Automatically converts `{1}` -> `${1}`, escapes literal `$` -> `$$`, builds standard `r:"^...$"=` regexes (for initial & eligible retry forms), and validates them with `.NET`. No 3-line / 65-char dialogue limits apply to skill effects.

### C. Zero-Turn-Waste Built-In Self-Audit
- Validation runs **automatically inside `worker.py save-pack` and `check_bundle.py`** — no separate audit command or extra agent turn:
  - Checks exact IDs, no missing/extra `{1}..{N}` dynamic placeholders, no leaked JP kana/kanji, no dummy/collapse text, valid single-line XUAT encoding.
  - For Skill Effects, compiles `r:"^...$"=` and runs `.NET` match verification on the saved batch (if PowerShell/.NET is available) before confirming `exit 0`.
  - On any defect, returns up to 5 actionable 1-line errors naming the exact failing `id` so the worker fixes only that entry in place.

---

## 4. Direct Apply to Game (`0_MasterDB/`) & Safe Undo

1. **Unified Export Scope:**
   - Ordinary files: `0_MasterDB/Units/*.txt`, `0_MasterDB/<Category>.txt`, `0_MasterDB/Z_Shared.txt` (with the `export --category Character` -> `Units`/`Shared` filter fix from `ownership.py`/`exporter.py`).
   - Skill Effect files: `0_MasterDB/SkillEffects/<Unit>Skill_<unit_id>.txt` and `0_MasterDB/SkillEffects/Shared.txt`.
   - `compute_managed_orphans()` respects explicit scopes so applying Ordinary never deletes `SkillEffects/`, and applying Skill Effects never deletes Ordinary files.
2. **Auto-Promote Clean Worker Output:**
   - When collecting through the `mimi.bat` workflow, translations that pass all local validation gates cleanly (zero hard errors, zero unacknowledged soft warnings, `.NET` PASS for skills) are immediately promoted to `REVIEWED` and eligible for live apply—no manual `pilot_verified_modes` edits or separate `approve` step needed.
   - Any flagged or held item stays out of the export and automatically remains in the delta queue for the next run.
3. **Direct Write + Backup + Undo:**
   - Writes atomically to `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\` using Mimi's existing write-ahead manifest (`data/archive/<run_id>/`).
   - Retires superseded legacy **literal** lines automatically (`retire_duplicates="all"` for ordinary apply), while **never** modifying legacy `r:`/`sr:` lines in `Character/*.txt` unless explicitly requested later.
   - `mimi.bat` Option `3` runs `mimi undo --latest` cleanly (100% glossary-independent).

---

## 5. Lean Delivery Phases (2 Focused Slices, Zero Pilot Bloat)

| Phase | Scope | Key Files | Done Signal |
| :--- | :--- | :--- | :--- |
| **Phase 1: Core Auto-Delta, Skill Packs & Direct Apply** | Remove F-01 guard; fix `ownership.py`/`exporter.py` category filter & `SkillEffects/` scope seam; add v3 `materialize_v3_reserved_names()`; add `data/skill_effects/state.json` + flat Skill Effects workpack/collect/compile/apply reusing `ops/` (`agent_job`, `zip_bundle`, `protocol`, `dashboard`) with built-in worker self-audit and strict translation-only prompt fence. | `src/mimi/extract/extractor.py`, `src/mimi/cli.py`, `src/mimi/xuat/{ownership,exporter}.py`, `src/mimi/workpack/materialize.py`, `src/mimi/skill/{state,workflow,compiler}.py`, `src/mimi/ops/{protocol,agent_job,zip_bundle,collector,dashboard}.py` | Real MasterDB (`19d7c6d4`) auto-extracts & computes delta (ordinary + skill effects), ignores manual `PriconneRe-TL`, produces lean HTML-linked ZIP/Agent jobs, self-audits & compiles standard `r:"^...$"=` `.NET`-verified rules, applies cleanly to disposable copy of `PriconneRe-TL` + `undo --latest` restores cleanly. |
| **Phase 2: Streamlined `mimi.bat` Auto-Flow & HTML Dashboard** | Replace manual menu clutter in `mimi.bat` with the 3-action automatic launcher (`1. Start/Resume Translation`, `2. Collect & Apply to Game`, `3. Undo Last Apply`), auto-sync/auto-delta on open, auto-open `worker_dashboard.html` for every worker mode (Agent/ZIP/GitHub, Ordinary & Skill Effects), and clean delta summary display. | `mimi.bat`, `src/mimi/ops/{auto_flow,wizard,dashboard}.py`, `docs/USAGE_GUIDE.md` | Opening `mimi.bat` auto-detects DB delta & Mimi-generated work, opens HTML with Copy Prompt, and applies collected verified output directly to game with working Undo. |
