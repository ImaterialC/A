# Kyouka v2 — Critique of GPT Package v1.4 and Patch Pack v1.5

Basis: read of 00–05, all 10 prompts, KAE main (resolver table, legacy `modules/story_codec.py`, tests), PAE `DECISIONS.md`, KAE PR #1, remote tag list. Date: 2026-12-01.

Verdict: the scope, architecture, guardrails and evidence discipline are strong and should be kept. The weakness is the packaging: v1.4 is a patch stack on v1.3, two phases are oversized, the GUI phases are under-specified, and a few P0 items have no owner. These are the things that will cause revisions and wasted tokens.

---

## A. Findings (ranked)

### A1. Will cause revisions (fix before executing)

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | **Orphaned P0 UI.** Nobody implements the top toolbar (DB/CDN status, Sync CDN, Check/Update DB, Delta badge), the unified 3-scope search bar (Catalog / DB→CDN / Extracted), the Raw CDN Path toggle, the include-DB-only toggle, or Smart View contents. 5B-1 and 5B-2 omit them, and the spec lives in `01` §3.1, which Codex is forbidden to load. | 5B-1 scope items 1–7; 5B-2 scope items 1–6 | Patch C4 (put the spec into 5B-1). |
| 2 | **Patch-stack contradictions.** Each prompt has a v1.3 body plus a "v1.4 override" tail. Codex reads both and must reconcile. Stale text still present (see table D). | Phase 2 §1.3/§1.4, Phase 4 §1.1/§1.3, Phase 6 §1.3, `03` title, `01` title, 1A gates | Flatten: rewrite each prompt once with the final text. Table D lists exact replacements. |
| 3 | **`asset_class` has no ground truth.** 1B says "verified icon2/unit2 image paths → texture" with no prefix list. `tree_rules.json` in `03` §3.3 lacks `a/storydata_still_`, `a/storydata_spine_still_` (only in §7.13 prose), `a/unit_chara_name_`, `a/event_shiori_teaser_`. Codex will guess. | `03` §3.3 vs §7.3/§7.13; resolver table | Patch C1: put `asset_class` into `prefix_rules` and ship the complete JSON. |
| 4 | **No composition root.** CLI (5A) and GUI (5B) would each wire StateStore, MasterDB, sync, DB update, runner. Nobody owns "JobSpec → download → pipeline → inventory → handoff → extracted_fts". `handoff.py` is specified but nothing calls it. | 3 §1.4 vs runner spec; 5A/5B | Patch C2: `kyouka/services.py`, built in 5A, reused by GUI. |
| 5 | **Convert stage drops the legacy round-trip check.** Legacy `extract_bundle` verifies `build_story_bytes(text_to_recs(text), orig) == raw` and raises on mismatch. Phase 3 `convert_extracted` omits it, so a bad decode would ship silently. | legacy `story_codec.extract_bundle` vs Phase 3 §1.2.4 | Patch C3. |
| 6 | **Smart Views "Main / Bond / Event / Side Stories" have no verified discriminator.** `STORY-04` (shiori story) is DISABLED and the table is absent. Nothing separates main from bond stories (both come from `story_detail`). Codex will invent a rule. | resolver table | Patch C4: label Smart Views by verified rule ID only. |
| 7 | **Oversized sessions.** Phase 2 (16 KB, 4 modules plus swap protocol) and Phase 3 (13 KB, downloader plus Unity plus process pool plus handoff) break the same rule that split Phase 1 and 5B. Meanwhile 5B-1/2 are only 2.5 KB. | file sizes | Patch C5: split 2→2A/2B, 3→3A/3B. |
| 8 | **Stale preflight.** README step 1 says PR #1 is OPEN. It was merged 2026-11-30 12:57 UTC and `main` already has the deduplicated table. The remote tag list is empty, so step 3 (push `legacy-v1-archive`) is still needed. | PR #1 metadata; `list_tags` = [] | Update README preflight (D-table). |

### A2. Token waste

1. `03` is 34 KB (~9k tokens) loaded in every one of ~11 sessions. About 70% of it is used by one phase only (DDL → 1B, §7.11 SQL → 2B, §7.9 → 5A/5B/6, JSON schemas → 1A/1B). Split into `03-core` (G1–G8, §4 boundaries, A1–A7 one-liners, §6 G8 template; ≈ 3k tokens) plus per-phase annexes. Estimated saving ≈ 60% of per-session context.
2. Prompts restate shared rules verbatim (A3, A5, A6 appear in both `03` and the prompt). Prompts should cite the ID ("per A3") and hold only deltas.
3. Override tails (see A1-2) double the reading cost of every prompt and invite mistakes.
4. Keep: Facts You May Rely On, Allowed Files, G8 summary ≤ 30 lines, G2 three-strike stop. These are the efficient parts.

### A3. Non-blocking risks and cheap improvements

- **Unity version churn.** Legacy Kyouka and PAE used `2021.3.20f1`; v2 uses `6000.0.58f2`. Make it a setting (`pipeline.unity_fallback_version`, default `6000.0.58f2`) read by `configure_unitypy()`. This serves the original goal of no manual code edits after a game update. (Patch C6.)
- **Snapshot growth.** Every changed sync stores a full `cdn_entries` copy (PAE saw ~113k rows over 49 manifests; plan tests 300k). Pruning is PARKED. Cheap, data-driven step: the 1B exit report must state rows and MB per snapshot, and the owner decides on `delta.keep_snapshots` later.
- **Legacy `import json` / `warnings`** will remain unused after the codec port and fail Ruff. Say "remove unused imports" in 1A.
- **1A gate inconsistency:** Commit 1 installs `-e ".[dev]"`, exit gate runs `--no-deps`. Use the full install once in Commit 1; `--no-deps` afterwards.
- **Python range:** `01` says `>=3.11,<3.15`; 1A pyproject says `>=3.12,<3.13`. Pick 3.12 only (what Phase 0 verified).

### A4. Keep as is
Scope/CUT lists, RAW-only Misora handoff, A1–A7, `RULE_BINDINGS` instead of executing Markdown SQL, `manifest/` prefix normalization, no synthetic TruthVersion, reader-lease design, content-only mass-change, G8 summaries, boundary and CUT-absence tests.

---

## B. Execution protocol (efficient order)

Owner preflight (10 min): `git pull` (PR #1 already merged); verify local tag `legacy-v1-archive` = `daf8ac17…`, ZIP `testzip() is None`, then `git push origin legacy-v1-archive`; `git status --ignored --short`.

Package gate (30 s, run once on the new package): grep for stale tokens and require zero hits outside this critique:
`Last Observed`, `First Observed`, `workspace/raw`, `storydata_storydata`, `(v1.3)` in titles, `modified_count`.

Sessions, each loading only `03-core` + its annex + its prompt + previous G8 summary:
`1A → 1B → 2A → 2B → 3A → 3B → 4 → 5A → 5B-1 → 5B-2 → 6`
Slow tests only at phase gates. Three identical failures → G2 stop.

---

## C. Patch blocks (paste into the flattened prompts)

### C1. `config/tree_rules.json` prefix rules with `asset_class`
Longest prefix wins; ties by file order. `asset_class` here is the only classifier for AssetBundles rows; code must not hardcode path families.
```json
"prefix_rules": [
  {"prefix": "a/storydata_spine_still_", "group": "story", "subfolder": "Story Still (Spine)", "asset_class": "texture"},
  {"prefix": "a/storydata_still_",       "group": "story", "subfolder": "Story Stills",        "asset_class": "texture"},
  {"prefix": "a/storydata_",             "group": "story", "subfolder": "ADV Stories",         "asset_class": "story"},
  {"prefix": "a/icon_icon_unit_",        "group": "textures_ui", "subfolder": "Unit Icons",      "asset_class": "texture"},
  {"prefix": "a/icon_icon_item_",        "group": "textures_ui", "subfolder": "Item Icons",      "asset_class": "texture"},
  {"prefix": "a/icon_icon_equipment_",   "group": "textures_ui", "subfolder": "Equipment Icons", "asset_class": "texture"},
  {"prefix": "a/bg_",                    "group": "textures_ui", "subfolder": "Backgrounds",     "asset_class": "texture"},
  {"prefix": "a/unit_chara_name_",       "group": "textures_ui", "subfolder": "Unit Name Art",   "asset_class": "other"},
  {"prefix": "a/event_shiori_teaser_",   "group": "events",      "subfolder": "Shiori Teasers",  "asset_class": "other"}
]
```
Rules: Movie pool → `movie`, Sound pool → `audio` (pool wins over prefix). `a/storydata_` is `story` only if the remainder matches `^\d+\.unity3d$`. No prefix match → `other`. Remove the unverified `a/icon_unit_` prefix. `unit_chara_name_` and `event_shiori_teaser_` stay `other` until someone verifies their object types. Test: every `ManifestEntry` in fixtures gets its class from this table.

### C2. Composition root (`src/kyouka/services.py`, built in Phase 5A)
- May import `core, cdn, db, context, delta, pipeline`; never `ui` or `PySide6`.
- `class AppServices(settings)` owns single instances of `StateStore`, `MasterDB`, `FtsIndex`, `Resolver`, `PipelineRunner`, and exposes: `sync_cdn(force, truth_version) -> SyncResult`, `update_db() -> UpdateResult`, `run_jobs(jobs, progress_cb, cancel_event) -> list[JobResult]`, `index_converted(results)`, `reindex_extracted()`, `close()` (ordered per §7.12).
- `run_jobs` calls the runner; for `handoff=True` it calls `pipeline.handoff` after the verified raw cache exists and before any prune; after `convert` of story/subtitle it calls `extracted_fts.index_converted_file`.
- CLI (`cli.py`) and GUI workers call only `AppServices`. Neither wires services itself. Boundary test: `ui/` and `cli.py` import `services`, not `cdn/db/pipeline` internals for orchestration.

### C3. Phase 3B convert: keep legacy round-trip verification
In `convert_extracted` for `story`: after decoding, compute `build_story_bytes(text_to_recs(text), parse_story(raw)) == raw`. Write the `.txt` regardless; record `roundtrip_ok: true|false` in the `.meta.json` and in the task result; `false` is logged as a warning and shown in Raw Metadata, never silently dropped. Test: a synthetic record set with a lone-surrogate argument round-trips `true`; a deliberately mangled script reports `false`.

### C4. Phase 5B-1 added scope (UI spec the prompt currently lacks)
- **Toolbar:** `Master DB: v<ver|unknown>` + `[Check/Update DB]`; `CDN: v<TruthVersion|none>` + `[Sync CDN]`; `[Delta: N]` badge (wired fully in 5B-2); search bar with scope combo `Catalog | DB → CDN | Extracted`; `[Settings]` placeholder opening 5B-2 dialog.
- Buttons run `AppServices` calls in `ServiceWorker`s; disabled while their worker runs; failures shown as English status text and log.
- **Search:** `Catalog` = indexed query over active snapshot (path/manifest/glossary codename/ID) via `core/selection`; `DB → CDN` = `fts_index.search` then `resolver` expansion, showing `building/missing` status instead of hits when not ready, plus an `Include DB-only` checkbox (default off, from `ui.include_db_only_default`); `Extracted` = `extracted_fts.search_extracted`, labelled local-only. All off the GUI thread, cancellable.
- **Tree:** folders only, plus `Raw CDN Path` toggle (group by path segments instead of `tree_rules`).
- **Smart Views (verified sources only):** `New & Modified` (delta/jobs, 5B-2), `Database-linked` (keys of the reverse index), then one view per verified resolver rule: `story_detail (STORY-01)`, `event_story_detail (STORY-02)`, `tower_story_detail (STORY-03)`, `Unit stories (UNIT-02)`, `Item/Equipment icons (ITEM-01)`, `Story stills (VISUAL-01)`; `Textures & UI` and opt-in `Movies/Sound` by `asset_class`. Do not label any view "Main", "Bond" or "Side" — no verified discriminator exists.
- **Table columns:** checkbox, Asset Name, Resolved Context (first + `(+N)`), Class, Size, CDN Status, Local Stage, optional BepInEx badge. Text-first ordering (story/subtitle/text above texture).

### C5. Phase splits
- **2A — MasterDB + Updater.** Files: `db/master_db.py`, `db/updater.py`, `tests/test_phase2a_*.py`. Gate: lease/exclusive tests, same-SHA and legacy-root migration tests, no FTS dependency (updater calls a `on_swapped` callback; 2B plugs FTS in).
- **2B — FTS + Resolver + Annotator.** Files: `db/fts_index.py`, `db/resolver.py`, `context/annotator.py`, `tests/test_phase2b_*.py`. Needs `03` §7.4/§7.5/§7.11 annex only.
- **3A — Downloader + Preflight + Handoff** (no UnityPy). Files: `cdn/downloader.py`, `pipeline/handoff.py`, `core/fsutil.py` additions, `tests/test_phase3a_*.py`.
- **3B — Unity ops + Runner.** Files: `pipeline/_unity_env.py`, `unity_ops.py`, `subtitle_ops.py`, `runner.py`, `tests/test_phase3b_*.py`. Includes `os._exit(1)` crash-replay test (slow).

### C6. Unity version as setting
`settings.default.json`: `"pipeline": {"unity_fallback_version": "6000.0.58f2", ...}`. `configure_unitypy(settings)` reads it. Same for `cdn.unity_user_agent`'s version token is derived from it. Test: changing the setting changes `UnityPy.config.FALLBACK_UNITY_VERSION`.

---

## D. Stale-text replacements (flatten checklist)

| Where | Replace | With |
|---|---|---|
| `00` §2 step 1 | "Merge PR #1 … still OPEN" | "PR #1 merged 2026-11-30; run `git pull` and confirm the resolver table has one 7-column table." |
| `00` §3 order | 9 phases | 11 phases (C5) |
| `01`, `02`, `03`, `04` titles | `(v1.3)` | `(v1.5)` |
| `01` §2 Python | `>=3.11,<3.15` | `>=3.12,<3.13` |
| 1A Commit 1 vs exit gate | `-e ".[dev]"` vs `--no-deps` | full install once; `--no-deps` later |
| 1A Commit 2 | — | add "remove now-unused imports (`json`, `warnings`, `Path`, `Any`) after stripping UnityPy code" |
| 1B §1.5 classification | "deterministically from pool + manifest + path" | "from C1 `asset_class` table" |
| 2B §1.3 Step 1 | "Set db_status='building'…" | add `DELETE FROM fts_db_text` first |
| 2B §1.3 `<3` fallback | "LIKE over indexed text columns" | "escaped LIKE over `fts_db_text.content` only, LIMIT 500, interruptible" |
| 2B §1.4.3 | `-> ResolvedContext` | `-> list[ResolvedContext]` |
| 4 §1.1 mass change | `modified_count` | `content_count` only |
| 4 §1.3 | "First Observed" | "First Seen / Last Content Change" |
| 6 §1.3 | "locked v1.3 design" | "locked v1.5 design" |
| 5A scope | CLI wires its own services | CLI uses `AppServices` (C2) |
| Every prompt | override tail | merge into body, delete tail |
