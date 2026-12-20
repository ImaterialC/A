# M-SKILL-01 Slice 1A — Peer Review Synthesis & Pre-Staged Verification Runbook

- **Date:** 2026-12-21
- **Author:** Mimi Lead Project AI
- **Decision:** **APPROVE SLICE 1A CODING** (with targeted design considerations below; Smart Agent stops after coding + `py_compile`, then Chores Agent executes Section 3 verification runbook).
- **Pinned Sources Synthesized:**
  - Slice 1A Implementation Plan: `ImaterialC/A@5a4883384a4a8f3276645443f395a3a815d0a5c7`
  - Lead Critique: `ImaterialC/A@57bc8c5add6ec1388b28c15c9a4b370a3f064ab0`
  - Independent Peer Review 1 (`M-SKILL-01_Slice1A_Independent_Technical_Review.md`, 2026-12-21)
  - Independent Peer Review 2 (`Qwen_markdown_20261221_594kdicxn.md`, 2026-12-21 — byte-verified 12 references & Kyouka `db_updater.py`)
  - Mimi Baseline: `ImaterialC/Leave-it-to-Mimi@bfb2f7110eef8c5c7faec05551d867419d9bfd46`
  - Kyouka Slice 0: `ImaterialC/Kyouka-Asset-Explorer-Beta@56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`)
  - Reference Corpus: `ImaterialC/PriconneRe-TL@4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`
  - Local Rebuilt Derived DB (RO): `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`TruthVersion 10071810`, SHA-256 `19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`)

---

## 1. Consolidated Decisions (Agreed Across Plan, Lead & Both Independent Reviews)

- **DB-Write-Free Storage:** Keep Slice 1A/1B completely free of writes to `data/mimi.db`; store private manifests atomically under `data/skill_effects/` (gitignored).
- **CLI Scope:** Register only `mimi skill inventory`, `mimi skill preview`, and `mimi skill verify-refs` (no `stage` stub), dispatched in `cli.main()` before `WorkspaceStore` opens and independent of `v2`/`v3` glossary locks.
- **Confirmed Open Questions:**
  1. Split **1A-Code Exit** (automated/offline + live read-only DB empirical checks) from the manual **Pre-1B Live-Trace Gate**.
  2. Include EX skills (`slot_kind: "ex"`) in inventory for accurate global collision indexing.
  3. Keep glossary `unit_name_en` enrichment strictly optional.
- **Confirmed Empirical References:** Peer 2 byte-verified all 12 reference rules (`KururuX`, `DaringTact`, `AlmondEye`, `GoldenShip`), including `KururuX` S1/S2 label swap, literal-captured `99`s, and constant-folded `{0}` counts.

---

## 2. Targeted Risks & Design Considerations for Smart Agent (Problems, Not Code Recipes)

Smart Agent is invited to weigh these findings critically, check any DB-dependent edge case directly against `10071810`, and push back if a cleaner design exists:

1. **Provenance Contract & Error Taxonomy (P1 — Confirmed False-Fail Fix):**
   - Kyouka `56c68403` emits `unmapped_column_census` on `skill_data`, `skill_action`, and `unit_skill_data`, but only `unit_skill_data` enforces `expected_unmapped_zero_columns = 13` (`other == []`). `skill_data` and `skill_action` legitimately have non-empty `other` columns—failing globally on `other` will false-fail on healthy `10071810`.
   - `unit_skill_data_rf` is `optional=True` in Kyouka (`require_twins=False`, no `unavailable_columns`/`unmapped_column_census` keys). Mimi may still require the RF table & its 5 columns for RF-complete inventory, but should distinguish RF unavailability cleanly without assuming Kyouka guarantees twin/census fields there.
   - Distinguish failure messages across: stale 5-slot/3-value DB (rebuild with Kyouka >= v1.0.124) vs. sparse `unavailable_columns` on a 20-slot DB (Kyouka mapping review required; rebuild alone won't fix) vs. hash/sidecar mismatch.
   - Peer 2 verified `db_updater.py` writes `.meta.json` (with `version`, `sha256`, `adapter_contract_sha256`) on the official-CDB install path, whereas direct `cdb_master_adapter.py` builds do not. Treat `cdb_master_provenance.json` as primary authority and `.meta.json` as optional/advisory (check only keys present, comparing `version`/`truth_version` as strings).

2. **Exact Playable Unit Predicate (P1):**
   - `collect_playable_evidence(conn)` returns raw evidence sets including `unit_skill_data`, which can include non-playable summon/dummy units (e.g., `407701`, `193001`). Reuse the exact `evidence.is_playable(uid, has_comment=...)` predicate from `relations.py` (`unit_data.comment` gate) rather than taking a raw union of evidence IDs.

3. **Minimal F-01 Code Guard for Ordinary Extraction (P1):**
   - Both peers clarified the mechanism: `extract_derived_db()` already scans the full `skill_action` table, so the live F-01 hazard on the rebuilt 20-slot DB is silent **ownership/routing/context/workpack drift** (`relations.py` picks up `action_6..20` & `depend_action_3..20` and lexicographic `skill_slots`).
   - Add a surgical interim guard rejecting ordinary `extract`/`run` against a 20-slot derived DB until Slice 3's column/export policy lands—leaving `dispatch`/`collect`/`finish` and `mimi skill` unaffected.
   - Ensure the guard triggers **before `WorkspaceStore` opens** so rejected CLI runs leave `data/mimi.db` untouched with zero `-wal`/`-shm` creation (and guard `extract_derived_db()` if helpful for non-CLI callers).

4. **Dual Lookup Forms, Unsupported Placeholders & Live Plate-Rule Wiring (P1/P2):**
   - Because Harmony re-entry in `SkillTranslationPatch.Prefix` is unverified until the Pre-1B live trace, store hashes and collision indices for **both** `initial` and `retry` lookup forms separately rather than locking Slices 1B/2 onto a single `primary_lookup_template` (mark any convenience primary field as predicted/unverified).
   - Detect unsupported brace/placeholder patterns (e.g., `{1+}`, unmatched braces) explicitly: mark affected playable popups `HELD` rather than silently treating them as literal text.
   - Wire `apply_skill_text_store_plate_rule()` into the actual assembly path (not just isolated unit tests).

5. **Manifest Contract Readiness for Slices 1B & 2 (P1/P2):**
   - Emit skill-level `skill_cast_time`, `skill_area_width`, `skill_type` (and `skill_data.name` if useful) plus `slot_kind`/`slot_name` as first-class popup fields (not only inside `content_sha256`).
   - Pin an ordered list shape for `captures` (preserving global capture order, `occurrence_id`, `slot_index`, `action_id`, placeholder key, backref flag, spans).
   - Keep lookup collision groups, regex capture groups, and future Slice 2 AI clause groups cleanly separated; include lightweight parameter-divergence metadata (e.g., `action_params_identical` / `action_types_distinct` / `slot_kinds`) in collision summaries.
   - Stamp written manifest JSON files with `derived_db_sha256` + `truth_version` + contract/run metadata (or consolidate inventory+census+provenance) so partial crashes never leave mixed generations.
   - **RF Identity Trade-Off (Evaluate Empirically on `10071810`):** Peer 1 recommends keying `popup_id` on `(unit_id, source_slot, resolved_skill_id, display_variant)` while storing all matching RF intervals/chains in `rf_paths` (coalescing multiple intervals that resolve to the same skill), whereas Peer 2 suggested encoding `rf_chain` in `owner_path_id`. Check real `unit_skill_data_rf` data and pick the cleanest non-duplicating identity.

6. **Storage Safety, `reconstruct.py` Isolation & Lean Scope (P2):**
   - **Output boundary:** Either omit `--out-dir` or strictly refuse targets inside `priconne_tl_root`, `tl_text_dir`, or source DB directories.
   - **`reconstruct.py`:** Keep `action_type` 16/10 constant-folding strictly isolated inside `reconstruct.py`; identify reference rules resiliently (rule fingerprint/anchor rather than fragile `line_no` alone, logging observed `line_no`); label Python `re.fullmatch` results clearly as **reference reconstruction parity** (`.NET` compatibility is Slice 1B).
   - **Lean structure:** Fold census aggregation into `inventory.py`, drop redundant `reports/skill_census.md` generation (JSON + CLI summary is enough), keep `storage.py` tiny or folded (~5–6 focused modules total), and keep synthetic tests focused on ~9–10 high-signal parametrized invariants rather than exhaustive sidecar-mock boilerplate.

7. **Pre-1B Live-Trace Gate Additions (Record in Plan/Docs for Next Gate):**
   - Add a skill with **exactly 2 visible actions** (testing whether `counter <= 2` plates stay as 2 separate UILabels or merge), presence/position of `スキル効果` header in `_detailTextList`, dynamic `\n`/`U+3000` injection by Unity, and exact Harmony re-entry behavior.

---

## 3. Pre-Staged Chores Agent Verification Runbook (Execute After Smart Agent Stops Coding)

### Preconditions & Strict Workspace Hygiene
- **Target repo:** `D:\Leave-it-to-Mimi` (baseline `bfb2f7110eef8c5c7faec05551d867419d9bfd46`).
- **Dirty-tree isolation:** Before staging/committing anything, run `git status --short`. **NEVER** stage, commit, reset, or discard:
  - Pre-existing untracked local files: `Leave-it-to-Mimi.zip`, `TO DO LIST.txt`, `update_docs.py`, `local_config.json`.
  - Pre-existing unrelated local edits (if still present): `docs/USAGE_GUIDE.md`, `src/mimi/ops/wizard.py`, `tests/test_m_ops_01_dispatch_collect.py`.
- **No copyrighted JP dumps / `workspace/` / `data/` / `reports/`** committed to Git.
- **No forbidden literal `_legacy`** anywhere in `src/`, `tests/`, `config/`, `README.md`, `mimi.bat`.
- **Read-only sources (verify SHA-256 unchanged & zero new sidecars):**
  - `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`19d7c6d4499610cb846cdf1de142fd32148706ae1ab8aabfe7230b6ca7c66b90`)
  - `C:\[Gacha]\PriconneRe-TL` (`4f1d8d28`)

### Required Verification Sequence (Single-Pass Mechanical Lint/Fixture Autonomy)
Use environment:
- `PYTHONUTF8=1`
- `PYTHONDONTWRITEBYTECODE=1`
- `PYTEST_ADDOPTS=-p no:cacheprovider`

1. **Static & Regression Checks:**
   - `py -3.12 -m ruff check --no-cache src tests`
   - `py -3.12 -m pytest -q` (if `local_config.json` interferes with default-v2 tests, verify with clean config isolation as in prior runs and record exact command).
   - Check zero `_legacy` literals in modified/added files.
   - *Single-pass mechanical autonomy:* If only trivial static lint nits (`F401`, `B007`, import sort, formatting) or obvious test-fixture typos appear, fix them in the same pass and re-run. Stop and escalate to Smart Agent ONLY on genuine production-logic bugs in `src/`.

2. **Real-Program Empirical Verification (Against Rebuilt Kyouka `v1.0.124` DB & `PriconneRe-TL`):**
   - Record before-SHA (or absence) of `data/mimi.db` and `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`.
   - Run:
     - `py -3.12 -m mimi --json skill inventory`
     - `py -3.12 -m mimi --json skill preview --unit 113701`
     - `py -3.12 -m mimi --json skill verify-refs`
   - Confirm:
     - `skill inventory` exits `0`, writes private manifests under `data/skill_effects/`, reports `0` missing `skill_data`/`skill_action` rows and `0` RF cycles.
     - `skill preview --unit 113701` exits `0` and shows corpus-wide collision visibility for `1137001`/`1137003` + Akari `1137002`/`1137012`/`1137212`/`1137013`.
     - `skill verify-refs` exits `0` with **12/12 PASS** across `KururuX`, `DaringTact`, `AlmondEye`, `GoldenShip` + all Akari (Angel) invariants passing.
     - `data/mimi.db` is byte-unchanged (or still absent) and `master_cdb_derived.db` SHA-256 is unchanged with zero `-wal`/`-shm`/`-journal` sidecars.

3. **Negative Safety Checks (Real CLI):**
   - **Stale 5-slot DB rejection:** If `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db.bak` exists, run `py -3.12 -m mimi --json --derived-db "D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db.bak" skill inventory` and confirm exit `3` with actionable stale-DB rebuild message.
   - **F-01 guard check (temp workspace):** Run `py -3.12 -m mimi --json --workspace-db "<temp>\mimi_f01_test.db" extract` against the 20-slot DB and confirm refusal (exit `3`) with `<temp>\mimi_f01_test.db` NOT created and zero `-wal`/`-shm` sidecars.
   - **Output boundary check (if `--out-dir` exists):** Verify pointing `--out-dir` under `C:\[Gacha]\PriconneRe-TL` is rejected cleanly with zero files written there.

4. **Conditional Branch Publish & Report (NO Direct Push to `main`):**
   - **If ALL checks PASS:**
     - Create/switch to feature branch `feat/m-skill-01-slice1a` from `bfb2f711` (if not already on it; keep any pre-existing unrelated dirty files untouched and unstaged).
     - Stage ONLY the Slice 1A files (`src/mimi/skill/...`, targeted `src/mimi/` edits, Slice 1A tests, and updated plan/docs if in repo), commit cleanly, and push `feat/m-skill-01-slice1a` to `origin` (do NOT push directly to `main` and do NOT merge—Lead Web AI will open/audit/merge the PR).
   - **If ANY genuine production-logic bug or precondition mismatch occurs:**
     - Do NOT push `Leave-it-to-Mimi`.
   - **Always publish** a concise verification report to `ImaterialC/A` at `Mimi/Reports/2026-12-21_M-SKILL-01_Slice1A_Verification.md` with exact branch, commit SHA, command outputs (`PASS`/`FAIL`/`UNVERIFIED`), real-DB summary metrics, and any open issues for Lead Web AI.
