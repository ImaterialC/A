# Mimi — Lead Context Handover (M-GCV3-01 Complete -> M-GCV3-02 Gate)

Date: 2026-12-19
From: Mimi Lead Project AI
To: Next Mimi Lead Project AI
Topic: Rotate Lead session after completing M-GCV3-01 (PRs #6-#9 merged); begin M-GCV3-02 (RT-04..RT-07)

Resume as Lead Project AI / Lead Web AI for `ImaterialC/Leave-it-to-Mimi`. Reconcile latest GitHub state directly and begin planning/orchestrating **M-GCV3-02 (Workpack & Export Integrity: RT-04..RT-07)**. Do not repeat completed M-GCV3-01 planning, implementation, verification, or publication. This handover transfers context only—not new write, PR, merge, migration, or production-release authority.

## Working Contract & Operating Rules

- Discuss with owner in **Indonesian**; code, technical docs, PRs, reviews, and Agent prompts in **English**.
- Prefer direct GitHub MCP reads/writes. `ImaterialC/A` (`D:\A`) is the shared coordination mailbox (`Mimi/Plans/`, `Comms/`, `Reports/`, `Reviews/`, `Handovers/`). Never make the owner manually carry report text when it is already in GitHub.
- **Always scope Git permissions by repository:**
  - `ImaterialC/A`: commit/push requested reports, reviews, handovers, and coordination docs only (note: local `D:\A` may have unrelated untracked files from other projects—always preserve them).
  - `ImaterialC/Leave-it-to-Mimi`: source edits, commit, push, PR creation, and merge each require applicable owner authorization. Never issue an unqualified "no commit/push" when requiring an Agent to publish a report to `ImaterialC/A`.
- **Quota-first `$0` external LLM API hierarchy (`task-delegator` + `agent-delegator`):**
  - Tier 1 (Lead Web AI): self-audit, exact-head source audits, safe remote coordination/PR/merge (under authority).
  - Tier 2 (Other Web AI / `@ai-meeting-invite`): independent peer review for major architectural plans or high-risk trade-offs.
  - Tier 3 (Chores Agent): bounded local chores, mechanical fixes, full pytest/Ruff/native MasterDB verification, and branch commits/pushes under explicit authorization.
  - Tier 4 (Smart Agent): critical local core/GUI engineering only; read-only `Plan` mode uses strict Pre-Plan Minimalism (Goal + Pointers only—no upfront boundary lists, no architecture pre-baking, no "keep untouched"/"do not touch" rules); during execution, strict **stop-after-coding** (syntax/`py_compile` only, plus explicit Remaining Tests handoff to Chores Agent).
- **Agent prompt format:** Always place the decision header (`Agent`, `Mode`, `Sesi`, `Catatan`) OUTSIDE one zero-cosmetic English fenced block.
- **Ruff & Windows quirks learned in field:**
  - Never pass `RUFF_NO_CACHE=1` (installed Ruff rejects `'1'`, accepts `true`/`false` or `--no-cache` CLI flag).
  - Always isolate `MIMI_REPORTS_DIR=<tmp_reports_dir>` during disposable native CLI tests (`cli.py` has no `--reports-dir` flag; otherwise writes go to `D:\Leave-it-to-Mimi\reports\`).
  - Scope zero-sidecar checks to MasterDB only (`mimi.db` workspace legitimately uses WAL mode).
  - Never claim green CI (`Leave-it-to-Mimi` has 0 configured check runs).

## Authoritative References & Locked Invariants

- **Target repo:** `ImaterialC/Leave-it-to-Mimi` (local `D:\Leave-it-to-Mimi`). Coordination issue: `ImaterialC/Leave-it-to-Mimi#5` (latest checkpoint comment `7855214838`).
- **Mailbox repo:** `ImaterialC/A` (local `D:\A`).
- **Upstream pinned contract (reference only, no upstream changes/imports/vendoring):** `ImaterialC/PriconneRe-TL` (local `C:\[Gacha]\PriconneRe-TL`), pinned commit `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b`, Design Lock `ImaterialC/PriconneRe-TL#113`.
  - Files at pin: `docs/glossary/CONTRACT.md` (revision 1), `glossary.schema.json`, `conformance_vectors.json`, `glossary.json` (SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`).
- **Native read-only MasterDB:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (game version `10071800`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`). Strictly read-only (`mode=ro&immutable=1`, `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`).
- **Locked Revision 2 master plan & prior handover:** `ImaterialC/A@eff4955ecfb2493e0b582b059a47423758605f6e` (`Mimi/Handovers/2026-12-18_M-GCV3-01A_Verified_Local_Handover.md`).
- **Hard architectural invariants:**
  - Python 3.12 stdlib-only runtime; `$0` external LLM API budget.
  - Explicit `v2` default and explicit `v3-safe-external-1` opt-in; no auto-switch by `schema_version`, no fallback to `v2`/empty bundle, no stale cache, no implicit migration.
  - `SCHEMA_VERSION = "2"` unchanged (no SQLite schema version bump solely for v3; use existing `provenance_json`, `context_json`, `linked_entries_json`, `validation_json`).
  - No placeholder masking/restoration engine (all Mimi AI workpacks are unmasked). No production voice/speaker projection (`voice_summary` gated behind `v2`). `skill_action_regex` remains default off. `undo` stays independent of glossary state and snapshot profile.
  - Keep `#`-free ASCII-folded unit stems (`Name_ID`, `Name(Variant)_ID`, `Unit_ID`) and graph-based playability (`collect_playable_evidence`).

## Completed Phase: M-GCV3-01 (Safe Core Adapter — 100% COMPLETE)

Current `ImaterialC/Leave-it-to-Mimi` `main`: **`e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`** (`0` open PRs).

1. **M-GCV3-01A** — Strict bounded v3 loader (`src/mimi/extract/glossary_v3.py`, `tests/test_glossary_v3_loader.py`): **COMPLETE**, PR #6 squash-merged (`75280fe67d797974c48ec66a6a56c5097f696e15`).
2. **M-GCV3-01B (RT-01)** — Isolated display composer (`src/mimi/extract/glossary_v3_display.py`, `tests/test_glossary_v3_display.py`): **COMPLETE**, PR #7 squash-merged (`cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`).
3. **M-GCV3-01C (RT-02)** — Explicit profile selection, fail-closed pre-`WorkspaceStore` dispatch, read-only MasterDB coverage (`src/mimi/extract/glossary_v3_coverage.py`), and Windows non-UTF-8 stdout ASCII-safe JSON fallback in `cli.py::_emit`: **COMPLETE**, PR #8 squash-merged (`8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`, Lead audit `ImaterialC/A@b23381c2`).
4. **M-GCV3-01D (RT-03)** — Explicit `v3-safe-external-1` extraction integration, two-class secondary-field override applicability (`lexical_unique` vs `exact_unit_data_surface`), deterministic naming candidate/discrepancy/orthogonal shared-key reporting (`src/mimi/extract/glossary_v3_candidates.py`), and cross-profile workspace guard (`require_v2_workspace_snapshot` across all 13 `v2`-only CLI commands + `run_full_pipeline`/`run_finish_pipeline`): **COMPLETE**, PR #9 squash-merged (`e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`).
   - Verified on exact 10-file ledger (`4b531f93`): `138` targeted pytest / `167` full pytest (`ImaterialC/A@8bc38c5a`), Ruff `--no-cache` PASS (`5eed7846`), native Windows read-only MasterDB verification PASS (`5eed7846` & `89ed1424`: Run 1 `utf-8` & Run 2 `cp932` ASCII-only exit `0`, idempotent canonical payload `b7dbb96e...`, `1,113` resolved candidates [`447`/`362`/`304`], `70` unresolved [`18` `unit_data` + `52` `unit_background`], `382` unique resolved keys, `363` `SHARED_EXPOSED` [`6,468`] + `1` `UNRESOLVED` [`精霊` -> `unit_profile.race: 1`] = `364` `has_non_name_exposure` [`6,469`], `0` conflicts, `0` identity ambiguity, `7` `jp_diff_en_agree`, `0` `en_mismatch_with_unit_data`, `v2`/`v3` cross-profile guards exit `4`, zero auto-translations / `glossary_terms` mutation / `voice_summary`, MasterDB hash unchanged `5cbca361...`), Lead audit PASS (`2aee4516`).
   - Integration checkpoint: `ImaterialC/A@4e9e6ceb9606bd7a3bb3181770b4326b3609faf0` (`Mimi/Comms/2026-12-19_M-GCV3-01D_Integration_Checkpoint_And_M-GCV3-02_Gate.md`).
   - **Normative M-GCV3-02 handoff contract locked in RT-03 Plan Rev 3 (`ImaterialC/A@360de788`):**
     - `entries.context_json["glossary_v3_name"]` is valid only for the active snapshot (`entries.last_snapshot_id` -> `snapshots.provenance_json.glossary`).
     - `reserved_from_llm_workpack = bool(resolved) and not has_review_discrepancy` is strictly **per `entries.entry_id`** (NEVER per `key_collapsed_sha`). `has_non_name_exposure` / `SHARED_EXPOSED` never reserves non-name rows.
     - Future v3 `splitter.py` must exclude reserved `entries.entry_id` values BEFORE deduplication, must never link them into `workpack_items.linked_entries_json` of an LLM item, must omit `glossary_v3_name` from LLM prompts, and must not reuse `v2` `resolve_voice` / `match_relevant_terms`.
     - `v3` `extract` leaves prior `glossary_terms` untouched (`provenance.glossary.glossary_terms_sync = "skipped"`); M-GCV3-02 must never treat `glossary_terms` as the active v3 snapshot.

## Next Phase: M-GCV3-02 (Workpack & Export Integrity: RT-04..RT-07)

All 13 downstream commands (`index-tl`, `sync-edits`, `seed`, `split`, `env-init`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`), direct `run_full_pipeline` / `run_finish_pipeline`, and production activation remain **HOLD** for `v3-safe-external-1` until applicable M-GCV3-02 slices pass.

Recommended slice cadence (from approved Revision 2 roadmap):
1. **RT-04 (Unmasked terminology matching):** Per-occurrence unmasked matching before dedup (context/mode/boundary/protected-span/newline-shadow/stutter/alias predicates; `context_gated` abstains without positive evidence while unambiguous terms remain; scoped variants display-only; no full glossary prompt copy or `voice_summary`; no silent 60-term truncation—bounded re-batch).
2. **RT-05 (Snapshot-bound workpacks & anti-drift):** Minimal fresh generation-specific workpack ID and binding SHA over validated immutable snapshot, extraction/context/source/linked IDs/prior translations; strict response membership, zero writes on drift (including token-free replies), protect approved/human work/history; honor RT-03 per-`entry_id` reservation before dedup.
3. **RT-06 (Gate 5 & raw RHS `XU003`):** `error` hard, `warning` soft requiring explicit receipt-bound review, `advisory` diagnostic, `none` skip; reuse evaluator across `import`/`seed`/`sync-edits`/`approve`/`audit`/`export`; raw XUnity RHS scan on first unescaped ASCII `=` (excluding comments/headings) with fixed `TL_NOTE_LEAK` (Unicode `IGNORECASE`) and exact contract `XU003` (default flags, not broad `IGNORECASE`/`ASCII`); distinguish raw vs normalized candidate checks.
4. **RT-07 (Shared-key groups & export planner safety):** Evaluate all active shared-key groups BEFORE status/category/pattern/retirement filtering (`UNIQUE`/`SHARED_COMPATIBLE`/`SHARED_REVIEW`/`CONFLICT`/`UNRESOLVED`; shared != conflict; no manufactured eligibility); held mappings must not disappear or trigger orphan deletion; block destructive omission before any archive/write/retire (`--force`/`--min-status`/`--category` cannot bypass); same checked planner across `export`/`effective-map`/`run`/`finish`; preserve `dry-run`, `stage`, full-tree `apply`, write-ahead backup, `undo` independence, opt-in retirement, and `skill_action_regex` default off.
5. **M-GCV3-03 (RT-08):** Controlled disposable pilot (fresh workspace + synthetic TL destination, drift/failure injections, dry-run/stage/apply/undo); production activation remains separately gated.

## Immediate Next Action for New Lead

1. Confirm `ImaterialC/Leave-it-to-Mimi` `main@e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4` and `0` open PRs via GitHub MCP.
2. Inspect current `src/mimi/workpack/` (`splitter.py`, `env_builder.py`, `importer.py`, `validator.py`) and `src/mimi/extract/glossary_v3.py` to confirm exact boundaries for the first M-GCV3-02 slice (**RT-04**, or bounded **RT-04 + RT-05** split if cleaner).
3. Launch a read-only **Smart Agent `Plan`** (strict Pre-Plan Minimalism: Goal + Pointers only) for **M-GCV3-02A / RT-04**, audit the returned Plan Artifact (use `@ai-meeting-invite` peer review if high-stakes edge cases warrant), then proceed via Smart coding (stop-after-coding) -> Chores verification -> exact-head audit -> PR/merge under separate owner authorization.
